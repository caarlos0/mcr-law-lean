"""End-to-end pipeline for Marechal Cândido Rondon (PR) via official SAPL API.

Usage:
  python3 -m scripts.run_mcr --tipos 2            # All Leis Complementares (153)
  python3 -m scripts.run_mcr --tipos 1,2,3,11     # LO + LC + Lei Orgânica + Emendas
  python3 -m scripts.run_mcr --tipos 2 --limit 20 # Quick smoke test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from pathlib import Path

try:
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None

from scripts.analyze import Achado, analyze_corpus, write_results
from scripts.extract_text import (
    extract_pdf_text_with_provenance,
    has_pending_ocr_retry,
    is_complete_ocr_result,
    is_placeholder_text,
    looks_like_bad_ocr,
    mark_ocr_retry_completed,
    ocr_engine_errors,
    should_replace_cached_text,
    write_provenance,
    write_text_atomic,
)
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


def _parse_source_ids(values: list[str] | None) -> set[int]:
    ids: set[int] = set()
    if not values:
        return ids
    for raw in values:
        for part in raw.split(","):
            part = part.strip()
            if part:
                ids.add(int(part))
    return ids


def _process_one(
    meta: NormaMeta,
    pdf_dir: Path,
    txt_dir: Path,
    skip_download: bool,
    ocr: bool,
    ocr_max_pages: int,
    reocr_bad: bool = False,
    *,
    dry_run: bool = False,
    force_reocr: bool = False,
    ocr_dpi: int = 220,
    ocr_psm: int = 6,
    ocr_engine: str = "auto",
    ocr_grayscale: bool = False,
    allow_eng_fallback: bool = False,
    verified_legal_values: list[str] | None = None,
    report_out: list[dict[str, object]] | None = None,
    report_lock: threading.Lock | None = None,
) -> tuple[str, str | None, str]:
    pdf_path = pdf_dir / f"{meta.source_id}.pdf"
    txt_path = txt_dir / f"{meta.source_id}.txt"
    no_text_path = txt_dir / f"{meta.source_id}.notext"

    def _record_report(entry: dict[str, object]) -> None:
        if report_out is None:
            return
        if report_lock is not None:
            with report_lock:
                report_out.append(entry)
        else:
            report_out.append(entry)

    if txt_path.exists():
        cached_text = txt_path.read_text(encoding="utf-8")
        if is_placeholder_text(cached_text):
            return meta.urn, None, "placeholder"
        retry_pending = ocr and pdf_path.exists() and has_pending_ocr_retry(txt_path)
        should_try_reocr = (
            ocr
            and pdf_path.exists()
            and (
                retry_pending
                or (reocr_bad and (force_reocr or looks_like_bad_ocr(cached_text)))
            )
        )
        if not should_try_reocr:
            if dry_run:
                _record_report(
                    {
                        "source_id": meta.source_id,
                        "urn": meta.urn,
                        "action": "skip",
                        "reason": "no_cached_pdf"
                        if (reocr_bad and ocr and not pdf_path.exists())
                        else "not_flagged",
                    }
                )
            return meta.urn, cached_text, "cached"

        result = extract_pdf_text_with_provenance(
            pdf_path,
            ocr=True,
            ocr_max_pages=ocr_max_pages,
            ocr_dpi=ocr_dpi,
            ocr_psm=ocr_psm,
            ocr_engine=ocr_engine,
            ocr_grayscale=ocr_grayscale,
            allow_eng_fallback=allow_eng_fallback,
            force_ocr=True,
        )
        if result.method == "placeholder":
            return meta.urn, None, "placeholder"

        engine_errors = ocr_engine_errors(result.provenance)
        if engine_errors:
            _record_report(
                {
                    "source_id": meta.source_id,
                    "urn": meta.urn,
                    "action": "engine_error",
                    "reason": "ocr_engine_failed",
                    "errors": engine_errors,
                    "dry_run": dry_run,
                    "provenance": result.provenance.to_dict(),
                }
            )
            return meta.urn, cached_text, "ocr_error"

        accepted, reason, existing_metrics, candidate_metrics = (
            should_replace_cached_text(
                cached_text,
                result.text,
                result.provenance,
                verified_legal_values=verified_legal_values,
            )
        )
        _record_report(
            {
                "source_id": meta.source_id,
                "urn": meta.urn,
                "action": "accept" if accepted else "reject",
                "reason": reason,
                "dry_run": dry_run,
                "existing": existing_metrics.to_dict(),
                "candidate": candidate_metrics.to_dict() if candidate_metrics else None,
                "provenance": result.provenance.to_dict(),
            }
        )
        if dry_run:
            return (
                meta.urn,
                cached_text,
                "dry_run_accept" if accepted else "dry_run_reject",
            )
        if accepted and result.text:
            write_text_atomic(txt_path, result.text)
            write_provenance(txt_path, result.provenance)
            return meta.urn, result.text, "reocr"
        if retry_pending and is_complete_ocr_result(result):
            mark_ocr_retry_completed(txt_path, reason=reason)
        return meta.urn, cached_text, "reocr_rejected"

    if not pdf_path.exists() and not skip_download and meta.url_pdf and not dry_run:
        download_pdf(meta.url_pdf, pdf_path, delay_seconds=0.1)

    if not pdf_path.exists():
        return meta.urn, None, "no_pdf"

    if no_text_path.exists() and not ocr:
        return meta.urn, None, "cached_none"

    result = extract_pdf_text_with_provenance(
        pdf_path,
        ocr=ocr,
        ocr_max_pages=ocr_max_pages,
        ocr_dpi=ocr_dpi,
        ocr_psm=ocr_psm,
        ocr_engine=ocr_engine,
        ocr_grayscale=ocr_grayscale,
        allow_eng_fallback=allow_eng_fallback,
    )
    if result.method == "placeholder":
        return meta.urn, None, "placeholder"

    engine_errors = ocr_engine_errors(result.provenance)
    if engine_errors:
        _record_report(
            {
                "source_id": meta.source_id,
                "urn": meta.urn,
                "action": "engine_error",
                "reason": "ocr_engine_failed",
                "errors": engine_errors,
                "dry_run": dry_run,
                "provenance": result.provenance.to_dict(),
            }
        )
        if not (result.text and result.method in {"pdftotext", "pypdf"}):
            return meta.urn, None, "ocr_error"

    if result.text:
        if dry_run:
            _record_report(
                {
                    "source_id": meta.source_id,
                    "urn": meta.urn,
                    "action": "extract",
                    "reason": "no_cached_text",
                    "dry_run": True,
                    "provenance": result.provenance.to_dict(),
                }
            )
            return meta.urn, result.text, result.method
        write_text_atomic(txt_path, result.text)
        write_provenance(txt_path, result.provenance)
        if no_text_path.exists():
            no_text_path.unlink()
        return meta.urn, result.text, result.method

    if not dry_run:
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
    target_source_ids: set[int] | None = None,
    dry_run: bool = False,
    ocr_dpi: int = 220,
    ocr_psm: int = 6,
    ocr_engine: str = "auto",
    ocr_grayscale: bool = False,
    allow_eng_fallback: bool = False,
    verified_legal_values: list[str] | None = None,
    report_out: list[dict[str, object]] | None = None,
) -> tuple[dict[str, ParsedNorma], set[int], dict[str, int | bool]]:
    parsed_by_urn: dict[str, ParsedNorma] = {}
    counts: dict[str, int | bool] = {
        "cached": 0,
        "pdftotext": 0,
        "pypdf": 0,
        "ocr": 0,
        "reocr": 0,
        "reocr_rejected": 0,
        "ocr_error": 0,
        "dry_run_accept": 0,
        "dry_run_reject": 0,
        "placeholder": 0,
        "none": 0,
        "no_pdf": 0,
        "no_pdf_sem_url": 0,
        "cached_none": 0,
        "skip_download": bool(skip_download),
    }
    report_lock = threading.Lock()
    usable_text_source_ids: set[int] = set()
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        future_to_meta = {}
        for meta in catalog:
            is_targeted = not target_source_ids or meta.source_id in target_source_ids
            meta_reocr = reocr_bad and is_targeted
            meta_force_reocr = (
                bool(target_source_ids)
                and meta.source_id in target_source_ids
                and reocr_bad
            )
            fut = pool.submit(
                _process_one,
                meta,
                pdf_dir,
                txt_dir,
                skip_download,
                use_ocr if is_targeted else False,
                ocr_max_pages,
                meta_reocr,
                dry_run=dry_run,
                force_reocr=meta_force_reocr,
                ocr_dpi=ocr_dpi,
                ocr_psm=ocr_psm,
                ocr_engine=ocr_engine,
                ocr_grayscale=ocr_grayscale,
                allow_eng_fallback=allow_eng_fallback,
                verified_legal_values=verified_legal_values,
                report_out=report_out
                if (report_out is not None and (dry_run or use_ocr or meta_reocr))
                else None,
                report_lock=report_lock,
            )
            future_to_meta[fut] = meta
        done = 0
        for fut in as_completed(future_to_meta):
            meta = future_to_meta[fut]
            urn, text, method = fut.result()
            counts[method] = int(counts.get(method, 0)) + 1
            if method == "no_pdf" and not meta.url_pdf:
                counts["no_pdf_sem_url"] = int(counts["no_pdf_sem_url"]) + 1
            if text and text.strip():
                usable_text_source_ids.add(meta.source_id)
                if not dry_run:
                    parsed_by_urn[urn] = parse_norma_text(
                        text,
                        norma_data=meta.data,
                    )
            done += 1
            if progress and (done % 100 == 0 or done == len(catalog)):
                print(
                    f"      Processed {done}/{len(catalog)} "
                    f"(text={len(usable_text_source_ids)}, ocr={counts['ocr']}, ocr_error={counts['ocr_error']}, "
                    f"none={int(counts['none']) + int(counts['no_pdf'])})",
                    flush=True,
                )
    counts["sem_url_pdf"] = sum(1 for m in catalog if not m.url_pdf)
    return parsed_by_urn, usable_text_source_ids, counts


def _run_lake_build(repo_root: Path) -> int:
    env = os.environ.copy()
    if not env.get("LEAN_NUM_THREADS"):
        env["LEAN_NUM_THREADS"] = str(max(1, (os.cpu_count() or 1) // 2))
    try:
        res = subprocess.run(
            ["lake", "--fail-fast", "build"], cwd=repo_root, env=env, check=False
        )
    except FileNotFoundError:
        print(
            "      Error: `lake` executable not found in PATH.",
            file=sys.stderr,
            flush=True,
        )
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
        lambda achados_path, root, mod: generate_lean(
            achados_path, root, module_name=mod
        )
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
            print(
                f"      Error generating Lean modules: {exc}",
                file=sys.stderr,
                flush=True,
            )
            return 1
        print(
            f"      Generated {n_theorems} Lean theorem candidates in BrLaw/Achados/",
            flush=True,
        )

        print("[5/5] Generating static dashboard...", flush=True)
        n_rows = gen_site(out_dir, docs_index)
        print(
            f"      Generated docs/index.html ({n_rows} findings, evidencia=structurally_checked)",
            flush=True,
        )

        if n_theorems != len(achados):
            print(
                f"      Error: generated declaration count ({n_theorems}) does not match findings ({len(achados)}).",
                file=sys.stderr,
                flush=True,
            )
            return 1

        if not verify_lean:
            print(
                "      Next: run `lake build` to check encoded propositions without publishing status, "
                "or run `task analyze` (or pass `--verify-lean` directly) to verify and publish kernel_verified status.",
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


def main(argv: list[str] | None = None, *, repo_root: Path | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Fetch, analyze, and generate Lean theorems for MCR laws."
    )
    parser.add_argument(
        "--tipos",
        default="2",
        help="Comma-separated SAPL tipo IDs (1=LO, 2=LC, 3=LOM, 11=ELO). Default: 2",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of norms (for smoke tests).",
    )
    parser.add_argument(
        "--skip-fetch", action="store_true", help="Reuse cached data/mcr/catalog.json."
    )
    parser.add_argument(
        "--skip-download", action="store_true", help="Do not download missing PDFs."
    )
    parser.add_argument(
        "--no-ocr",
        action="store_true",
        help="Disable tesseract OCR fallback for scanned PDFs.",
    )
    parser.add_argument(
        "--reocr-bad",
        action="store_true",
        help="Re-OCR cached .txt files that fail quality checks.",
    )
    parser.add_argument(
        "--source-id",
        action="append",
        default=None,
        help="Target specific SAPL source_id(s) (repeatable or comma-separated) for extraction or re-OCR.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run extraction/re-OCR candidate comparison without modifying cached texts or regenerating outputs.",
    )
    parser.add_argument(
        "--ocr-engine",
        choices=("auto", "vision", "tesseract"),
        default="auto",
        help="OCR engine selection (default: auto = Vision on macOS with Tesseract fallback).",
    )
    parser.add_argument(
        "--ocr-dpi", type=int, default=220, help="OCR render DPI (default: 220)."
    )
    parser.add_argument(
        "--ocr-psm", type=int, default=6, help="Tesseract PSM mode (default: 6)."
    )
    parser.add_argument(
        "--ocr-grayscale",
        action="store_true",
        help="Render PDFs in grayscale for Tesseract OCR.",
    )
    parser.add_argument(
        "--allow-eng-fallback",
        action="store_true",
        help="Explicitly allow Tesseract fallback to English ('eng') when Portuguese ('por') fails (logged in provenance).",
    )
    parser.add_argument(
        "--verified-field",
        action="append",
        default=None,
        help="Verified source legal value (e.g. 'Cr$ 4.560,00' or '17 de agosto de 1972') authorizing a changed value during re-OCR promotion.",
    )
    parser.add_argument(
        "--ocr-max-pages",
        type=int,
        default=30,
        help="Max pages per scanned PDF to OCR.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Parallel worker threads for download/OCR.",
    )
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
    args = parser.parse_args(argv)

    repo_root = repo_root or Path(__file__).resolve().parent.parent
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
    target_source_ids = _parse_source_ids(args.source_id)
    work_catalog = (
        [m for m in catalog if m.source_id in target_source_ids]
        if (args.dry_run and target_source_ids)
        else catalog
    )
    print(
        f"[2/4] Downloading PDFs and extracting text (workers={args.workers}, ocr={use_ocr})...",
        flush=True,
    )
    report_entries: list[dict[str, object]] = []
    parsed_by_urn, usable_text_source_ids, counts = extract_corpus_texts(
        work_catalog,
        pdf_dir,
        txt_dir,
        skip_download=args.skip_download,
        use_ocr=use_ocr,
        ocr_max_pages=args.ocr_max_pages,
        reocr_bad=args.reocr_bad,
        workers=args.workers,
        progress=True,
        target_source_ids=target_source_ids,
        dry_run=args.dry_run,
        ocr_dpi=args.ocr_dpi,
        ocr_psm=args.ocr_psm,
        ocr_engine=args.ocr_engine,
        ocr_grayscale=args.ocr_grayscale,
        allow_eng_fallback=args.allow_eng_fallback,
        verified_legal_values=args.verified_field,
        report_out=report_entries,
    )

    if args.dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "counts": counts,
                    "entries": sorted(
                        report_entries, key=lambda e: int(e.get("source_id", 0))
                    ),
                },
                ensure_ascii=False,
                indent=2,
            ),
            flush=True,
        )
        return

    engine_error_entries = sorted(
        (e for e in report_entries if e.get("action") == "engine_error"),
        key=lambda e: int(e.get("source_id", 0)),
    )
    if engine_error_entries:
        for entry in engine_error_entries:
            err_list = entry.get("errors") or []
            err_text = "; ".join(str(err) for err in err_list)
            print(
                f"      Error: OCR engine failure for source_id={entry['source_id']}: {err_text}",
                file=sys.stderr,
                flush=True,
            )
        if args.reocr_bad or target_source_ids:
            sys.exit(1)

    print("[3/4] Analyzing corpus...", flush=True)
    quorum_config = (
        load_quorum_config(Path(args.quorum_config)) if args.quorum_config else None
    )
    quorum_config_source = Path(args.quorum_config).name if args.quorum_config else None
    votacoes_source: str | None = None
    votacoes_bundle: dict | None = None
    quorum_report: dict | None = None
    if quorum_config is not None:
        votacoes_path = (
            Path(args.votacoes) if args.votacoes else (data_dir / "votacoes.json")
        )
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
