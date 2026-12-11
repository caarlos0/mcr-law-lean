"""End-to-end pipeline for Marechal Cândido Rondon (PR) via official SAPL API.

Usage:
  python3 -m scripts.run_mcr --tipos 2            # All Leis Complementares (153)
  python3 -m scripts.run_mcr --tipos 1,2,3,11     # LO + LC + Lei Orgânica + Emendas
  python3 -m scripts.run_mcr --tipos 2 --limit 20 # Quick smoke test
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None

from scripts.analyze import Achado, analyze_corpus, write_results
from scripts.extract_text import extract_pdf_text, is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import generate_lean
from scripts.gen_site import generate_site
from scripts.parse_norma import ParsedNorma, parse_norma_text
from scripts.quorum import (
    evaluate_corpus_quorum,
    load_quorum_config,
    select_materia_ids_for_quorum,
)
from scripts.sources.sapl import (
    MCR_CONFIG,
    NormaMeta,
    download_pdf,
    fetch_votacoes_materias,
    iter_normas,
    load_catalog,
    load_votacoes_cache_data,
    save_catalog,
    save_votacoes_cache,
)


def _process_one(
    meta: NormaMeta,
    pdf_dir: Path,
    txt_dir: Path,
    skip_download: bool,
    ocr: bool,
    ocr_max_pages: int,
    reocr_bad: bool = False,
) -> tuple[str, str | None, str]:
    pdf_path = pdf_dir / f"{meta.source_id}.pdf"
    txt_path = txt_dir / f"{meta.source_id}.txt"
    no_text_path = txt_dir / f"{meta.source_id}.notext"

    if txt_path.exists():
        cached_text = txt_path.read_text(encoding="utf-8")
        if is_placeholder_text(cached_text):
            return meta.urn, None, "placeholder"
        if not (reocr_bad and ocr and pdf_path.exists() and looks_like_bad_ocr(cached_text)):
            return meta.urn, cached_text, "cached"
        text, method = extract_pdf_text(pdf_path, ocr=True, ocr_max_pages=ocr_max_pages)
        if method == "placeholder":
            return meta.urn, None, "placeholder"
        if text:
            txt_path.write_text(text, encoding="utf-8")
            return meta.urn, text, "reocr" if method == "ocr" else "cached"
        return meta.urn, cached_text, "cached"

    if not skip_download and meta.url_pdf:
        download_pdf(meta.url_pdf, pdf_path, delay_seconds=0.1)

    if not pdf_path.exists():
        return meta.urn, None, "no_pdf"

    if no_text_path.exists() and not ocr:
        return meta.urn, None, "cached_none"

    text, method = extract_pdf_text(pdf_path, ocr=ocr, ocr_max_pages=ocr_max_pages)
    if method == "placeholder":
        return meta.urn, None, "placeholder"
    if text:
        txt_path.parent.mkdir(parents=True, exist_ok=True)
        txt_path.write_text(text, encoding="utf-8")
        if no_text_path.exists():
            no_text_path.unlink()
        return meta.urn, text, method

    no_text_path.parent.mkdir(parents=True, exist_ok=True)
    no_text_path.write_text("", encoding="utf-8")
    return meta.urn, None, "none"


def extract_corpus_texts(
    catalog: list,
    pdf_dir: Path,
    txt_dir: Path,
    *,
    skip_download: bool,
    use_ocr: bool,
    ocr_max_pages: int = 30,
    reocr_bad: bool = False,
    workers: int = 4,
    progress: bool = False,
) -> tuple[dict[str, ParsedNorma], set[int], dict[str, int | bool]]:
    parsed_by_urn: dict[str, ParsedNorma] = {}
    counts: dict[str, int | bool] = {
        "cached": 0,
        "pdftotext": 0,
        "pypdf": 0,
        "ocr": 0,
        "reocr": 0,
        "placeholder": 0,
        "none": 0,
        "no_pdf": 0,
        "no_pdf_sem_url": 0,
        "cached_none": 0,
        "skip_download": bool(skip_download),
    }
    usable_text_source_ids: set[int] = set()
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        future_to_meta = {
            pool.submit(
                _process_one,
                meta,
                pdf_dir,
                txt_dir,
                skip_download,
                use_ocr,
                ocr_max_pages,
                reocr_bad,
            ): meta
            for meta in catalog
        }
        done = 0
        for fut in as_completed(future_to_meta):
            meta = future_to_meta[fut]
            urn, text, method = fut.result()
            counts[method] = int(counts.get(method, 0)) + 1
            if method == "no_pdf" and not meta.url_pdf:
                counts["no_pdf_sem_url"] = int(counts["no_pdf_sem_url"]) + 1
            if text and text.strip():
                usable_text_source_ids.add(meta.source_id)
                parsed_by_urn[urn] = parse_norma_text(
                    text,
                    norma_data=meta.data,
                )
            done += 1
            if progress and (done % 100 == 0 or done == len(catalog)):
                print(
                    f"      Processed {done}/{len(catalog)} "
                    f"(text={len(parsed_by_urn)}, ocr={counts['ocr']}, none={int(counts['none']) + int(counts['no_pdf'])})",
                    flush=True,
                )
    counts["sem_url_pdf"] = sum(1 for m in catalog if not m.url_pdf)
    return parsed_by_urn, usable_text_source_ids, counts


def _run_lake_build(repo_root: Path) -> int:
    try:
        res = subprocess.run(["lake", "build"], cwd=repo_root, check=False)
    except FileNotFoundError:
        print("      Error: `lake` executable not found in PATH.", file=sys.stderr, flush=True)
        return 127
    return res.returncode


_PUBLISH_LOCKS_GUARD = threading.Lock()
_PUBLISH_LOCKS: dict[str, threading.Lock] = {}


def _repo_publish_lock_path(repo_root: Path) -> Path:
    return repo_root.resolve() / ".run_mcr.lock"


@contextmanager
def _repo_publish_lock(repo_root: Path) -> Iterator[None]:
    """Serialize output generation, Lean verification, and promotion per checkout."""
    resolved_root = repo_root.resolve()
    key = str(resolved_root)
    with _PUBLISH_LOCKS_GUARD:
        thread_lock = _PUBLISH_LOCKS.setdefault(key, threading.Lock())
    with thread_lock:
        if fcntl is None:
            yield
            return
        lock_path = _repo_publish_lock_path(resolved_root)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("a+", encoding="utf-8") as fh:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _lean_outputs_digest(repo_root: Path) -> str:
    """Hash generated BrLaw/Achados.lean and BrLaw/Achados/*.lean to detect mid-build mutations."""
    h = hashlib.sha256()
    root_file = repo_root / "BrLaw" / "Achados.lean"
    achados_dir = repo_root / "BrLaw" / "Achados"
    paths: list[Path] = []
    if root_file.exists():
        paths.append(root_file)
    if achados_dir.is_dir():
        paths.extend(sorted(achados_dir.glob("*.lean")))
    for p in paths:
        rel = p.relative_to(repo_root).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def emit_and_verify_outputs(
    achados: list[Achado],
    summary: dict,
    out_dir: Path,
    repo_root: Path,
    *,
    verify_lean: bool = False,
    module_name: str = "Mcr",
    quorum_report: dict | None = None,
    lean_builder: Callable[[Path], int] | None = None,
    generate_lean_fn: Callable[[Path, Path, str], int] | None = None,
    generate_site_fn: Callable[[Path, Path], int] | None = None,
) -> int:
    """Write unverified outputs, generate Lean + site, and optionally verify and promote."""
    gen_lean = generate_lean_fn or (
        lambda achados_path, root, mod: generate_lean(achados_path, root, module_name=mod)
    )
    gen_site = generate_site_fn or generate_site
    build_lean = lean_builder or _run_lake_build
    docs_index = repo_root / "docs" / "index.html"

    with _repo_publish_lock(repo_root):
        for item in achados:
            if item.evidencia == "kernel_verified":
                item.evidencia = "structurally_checked"
        write_results(achados, summary, out_dir, quorum_report=quorum_report)
        print("      Summary:", json.dumps(summary, ensure_ascii=False), flush=True)

        print("[4/5] Generating Lean 4 theorem candidates...", flush=True)
        try:
            n_theorems = gen_lean(out_dir / "achados.json", repo_root, module_name)
        except Exception as exc:
            gen_site(out_dir, docs_index)
            print(f"      Error generating Lean modules: {exc}", file=sys.stderr, flush=True)
            return 1
        print(f"      Generated {n_theorems} Lean theorem candidates in BrLaw/Achados/", flush=True)

        print("[5/5] Generating static dashboard...", flush=True)
        n_rows = gen_site(out_dir, docs_index)
        print(f"      Generated docs/index.html ({n_rows} findings, evidencia=structurally_checked)", flush=True)

        if n_theorems != len(achados):
            print(
                f"      Error: generated declaration count ({n_theorems}) does not match findings ({len(achados)}).",
                file=sys.stderr,
                flush=True,
            )
            return 1

        if not verify_lean:
            print(
                "      Next: run `lake build` (or `task analyze -- --verify-lean`) to check encoded propositions with the Lean 4 kernel.",
                flush=True,
            )
            return 0

        digest_before = _lean_outputs_digest(repo_root)
        print("[6/6] Verifying generated propositions with `lake build`...", flush=True)
        rc = build_lean(repo_root)
        if rc != 0:
            print(
                f"      Lean build failed (exit {rc}); findings remain structurally_checked.",
                file=sys.stderr,
                flush=True,
            )
            return rc

        digest_after = _lean_outputs_digest(repo_root)
        if digest_after != digest_before:
            print(
                "      Error: generated Lean modules changed during `lake build`; findings remain structurally_checked.",
                file=sys.stderr,
                flush=True,
            )
            return 1

        for item in achados:
            item.evidencia = "kernel_verified"
        write_results(achados, summary, out_dir, quorum_report=quorum_report)
        n_rows = gen_site(out_dir, docs_index)
        print(
            f"      Verified {n_theorems} encoded propositions with Lean 4 kernel; "
            f"promoted {n_rows} findings to kernel_verified.",
            flush=True,
        )
        return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch, analyze, and generate Lean theorems for MCR laws.")
    parser.add_argument(
        "--tipos",
        default="2",
        help="Comma-separated SAPL tipo IDs (1=LO, 2=LC, 3=LOM, 11=ELO). Default: 2",
    )
    parser.add_argument("--limit", type=int, default=None, help="Limit number of norms (for smoke tests).")
    parser.add_argument("--skip-fetch", action="store_true", help="Reuse cached data/mcr/catalog.json.")
    parser.add_argument("--skip-download", action="store_true", help="Do not download missing PDFs.")
    parser.add_argument("--no-ocr", action="store_true", help="Disable tesseract OCR fallback for scanned PDFs.")
    parser.add_argument("--reocr-bad", action="store_true", help="Re-OCR cached .txt files that fail quality checks.")
    parser.add_argument("--ocr-max-pages", type=int, default=30, help="Max pages per scanned PDF to OCR.")
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker threads for download/OCR.")
    parser.add_argument(
        "--verify-lean",
        action="store_true",
        help="Run `lake build` on generated modules and promote verified findings to kernel_verified.",
    )
    parser.add_argument(
        "--quorum-config",
        default=None,
        help="Path to JSON file specifying quorum rules and house membership (separate from SAPL votes).",
    )
    parser.add_argument(
        "--votacoes",
        default=None,
        help="Path to cached SAPL vote records JSON (default: data/mcr/votacoes.json).",
    )
    parser.add_argument(
        "--fetch-votacoes",
        action="store_true",
        help="Opt-in: fetch SAPL sessao/registrovotacao/ records for matters selected by --quorum-config.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    data_dir = repo_root / "data" / "mcr"
    pdf_dir = data_dir / "pdfs"
    txt_dir = data_dir / "txt"
    catalog_path = data_dir / "catalog.json"
    out_dir = repo_root / "resultados"

    tipo_ids = [int(t.strip()) for t in args.tipos.split(",") if t.strip()]

    if args.skip_fetch and catalog_path.exists():
        catalog = load_catalog(catalog_path)
    else:
        print(f"[1/4] Fetching SAPL catalog for tipos={tipo_ids}...", flush=True)
        catalog = iter_normas(MCR_CONFIG, tipo_ids=tipo_ids, limit=args.limit)
        save_catalog(catalog, catalog_path)
    print(f"      Catalog entries: {len(catalog)}", flush=True)

    use_ocr = not args.no_ocr
    print(f"[2/4] Downloading PDFs and extracting text (workers={args.workers}, ocr={use_ocr})...", flush=True)
    parsed_by_urn, usable_text_source_ids, counts = extract_corpus_texts(
        catalog,
        pdf_dir,
        txt_dir,
        skip_download=args.skip_download,
        use_ocr=use_ocr,
        ocr_max_pages=args.ocr_max_pages,
        reocr_bad=args.reocr_bad,
        workers=args.workers,
        progress=True,
    )

    print("[3/4] Analyzing corpus...", flush=True)
    quorum_config = load_quorum_config(Path(args.quorum_config)) if args.quorum_config else None
    quorum_config_source = Path(args.quorum_config).name if args.quorum_config else None
    votacoes_source: str | None = None
    votacoes_bundle: dict | None = None
    quorum_report: dict | None = None
    if quorum_config is not None:
        votacoes_path = Path(args.votacoes) if args.votacoes else (data_dir / "votacoes.json")
        votacoes_source = votacoes_path.name
        if args.fetch_votacoes:
            selected_materias = select_materia_ids_for_quorum(catalog, quorum_config)
            print(
                f"      Fetching SAPL vote records for {len(selected_materias)} selected matters...",
                flush=True,
            )
            votacoes_bundle = fetch_votacoes_materias(MCR_CONFIG, selected_materias)
            save_votacoes_cache(votacoes_bundle, votacoes_path)
        else:
            votacoes_bundle = load_votacoes_cache_data(votacoes_path)
        quorum_report = evaluate_corpus_quorum(
            catalog, quorum_config=quorum_config, votacoes=votacoes_bundle
        )

    achados, summary = analyze_corpus(
        catalog,
        parsed_by_urn,
        quorum_config=quorum_config,
        votacoes=votacoes_bundle,
        quorum_config_source=quorum_config_source,
        votacoes_source=votacoes_source,
        usable_text_source_ids=usable_text_source_ids,
    )
    summary["extracao"] = counts
    por_ano: dict[int, int] = {}
    for m in catalog:
        if m.ano:
            por_ano[m.ano] = por_ano.get(m.ano, 0) + 1
    summary["normas_por_ano"] = {str(y): por_ano[y] for y in sorted(por_ano)}
    rc = emit_and_verify_outputs(
        achados,
        summary,
        out_dir,
        repo_root,
        verify_lean=args.verify_lean,
        quorum_report=quorum_report,
    )
    if rc != 0:
        sys.exit(rc)


if __name__ == "__main__":
    main()
