"""Generate Lean 4 theorem candidates (for checking with `decide +kernel`) from resultados/achados.json."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from pathlib import Path

from scripts.analyze import (  # noqa: F401
    CF88_EFFECTIVE_DATE,
    LC95_EFFECTIVE_DATE,
    VALID_TAX_SPECIES,
    decode_article_header_strict,
    decode_brl_value_strict,
    decode_catalog_date_field_strict,
    decode_citation_strict,
    decode_deadline_strict,
    decode_delegation_clause_strict,
    decode_device_citation_strict,
    decode_fixed_vigencia_clause_strict,
    decode_lc95_article_heading_strict,
    decode_repeal_clause_strict,
    decode_repeated_word_pair_strict,
    decode_sanction_date_strict,
    decode_signature_date_strict,
    decode_sm_multiplier_bps_strict,
    decode_vigencia_tributaria_strict,
    decode_written_date_dia_strict,
    decode_written_date_strict,
    is_complete_closing_strict,
    is_generic_repeal_clause_strict,
    is_sanction_formula_strict,
    is_self_annex_reference_strict,
    is_sm_indexation_clause_strict,
    is_supported_credit_block_strict,
    is_supported_fine_range_strict,
    is_supported_numeral_quote_strict,
    tax_clause_indicates_burden_strict,
    tax_clause_matches_species_strict,
    tax_violation_kinds,
    trace_recorte_partes_strict,
    verify_coexistencia_paragrafo_unico_strict,
    verify_comando_alterador_divergente_strict,
    verify_duplicado_recorte_strict,
    verify_paragrafo_unico_numerado_strict,
    verify_remissao_dispositivo_duplicado_alvo_strict,
    verify_salto_recorte_strict,
    violates_lrf_art21,
)
from scripts.lean_handlers import CATEGORY_HANDLERS, CategoryHandler  # noqa: F401
from scripts.lean_handlers.common import (  # noqa: F401
    _CAT_REQUIRED_FIELDS,
    _CHUNKABLE_EVIDENCE_ROLES,
    _DUP_CATEGORY_TIPO,
    _MAX_LEAN_STR_CHUNK_BYTES,
    _MOEDA_LEAN,
    _SALTO_CATEGORY_TIPO,
    _UNIDADE_MULTA_LEAN,
    _VALID_UNIDADES_NUMERAL,
    _artigo_lit,
    _atree,
    _base_data_lean,
    _check_ev_kind,
    _check_same_source,
    _chunk_lean_text,
    _dtree,
    _emit_recorte_theorem,
    _escape_lean_str,
    _evidencia_catalogo_lit,
    _find_recorte_evidence,
    _find_unique_ev,
    _fonte_trecho_lit,
    _index_verified_evidences,
    _lean_bool,
    _lean_char_list_lit,
    _lean_cursor_scan_lit,
    _lean_linha_escaneada_lit,
    _lean_linha_rev_pair_lit,
    _require_catalog_group,
    _require_complete_ev,
    _require_role,
    _resultado_temporal_lean,
    _tipo_fonte_lean,
    _validate_text_source_locator,
)

_EVIDENCE_FAMILY = {
    "data_impossivel": "Valores",
    "formatacao_artigo_lc95": "Tecnica",
    "clausula_revogacao_generica": "Tecnica",
    "anterioridade_e_irretroatividade_tributaria": "Tributario",
    "vinculacao_salario_minimo": "Salario",
    "anexo_normativo_ausente": "Anexos",
    "delegacao_decreto_reserva_legal": "Delegacao",
    "comando_alterador_divergente": "Estrutura",
    "despesa_pessoal_periodo_eleitoral_lrf": "Lrf",
    "publicacao_anterior_sancao": "Valores",
    "vigencia_anterior_sancao": "Valores",
    "prazo_vencido_na_publicacao": "Valores",
    "numeral_extenso_divergente": "Valores",
    "credito_adicional_soma_incorreta": "Valores",
    "multa_faixa_invertida": "Valores",
    "palavra_repetida": "Valores",
    "paragrafo_unico_com_numerado": "Estrutura",
    "paragrafo_unico_numerado": "Estrutura",
    "remissao_norma_revogada": "Remissoes",
    "remissao_futura": "Remissoes",
    "revogacao_duplicada": "Remissoes",
    "remissao_artigo_revogado": "Remissoes",
    "remissao_dispositivo_duplicado": "Remissoes",
    **dict.fromkeys(_DUP_CATEGORY_TIPO, "Estrutura"),
    **dict.fromkeys(_SALTO_CATEGORY_TIPO, "Estrutura"),
}
VERIFIED_CATEGORIES = frozenset(_EVIDENCE_FAMILY) | {"quorum_insuficiente"}

_RULE_ONLY_FAMILY = {
    "credito_adicional_sem_fonte_ou_ilimitado": "Valores",
    "multa_faixas_incompativeis": "Valores",
    "colisao_normativa_simultanea": "Remissoes",
    "hierarquia_normativa": "Remissoes",
    "remissao_artigo_inexistente": "Remissoes",
}


def _validate_item_evidence(item: dict) -> tuple[str, list[dict]]:
    extracao = item.get("extracao", "nao_verificada")
    evidencias = item.get("evidencias") or []
    item_id = item.get("id", "<unknown>")
    if extracao not in ("verificada_no_kernel", "nao_verificada"):
        raise ValueError(f"Unsupported extracao mode for {item_id}: {extracao!r}")
    if extracao != "verificada_no_kernel":
        if item.get("categoria") == "remissao_dispositivo_duplicado":
            raise ValueError(
                f"Category 'remissao_dispositivo_duplicado' requires extracao='verificada_no_kernel' ({item_id})"
            )
        return extracao, evidencias

    cat = item.get("categoria")
    if cat not in VERIFIED_CATEGORIES:
        raise ValueError(
            f"Category {cat!r} cannot use extracao='verificada_no_kernel' ({item_id})"
        )
    if not evidencias:
        raise ValueError(f"Verified claim {item_id} is missing source evidence")
    payload = item.get("payload")
    if not isinstance(payload, dict):
        raise ValueError(f"Verified claim {item_id} has invalid payload")

    handler = CATEGORY_HANDLERS.get(str(cat))
    if handler is None or handler.validate_verified is None:
        raise ValueError(f"Unhandled verified category: {cat!r}")
    handler.validate_verified(item, payload, evidencias, item_id)
    return extracao, evidencias


def _render_module(mod: str, items: list[dict]) -> tuple[str, int]:
    imports = {"BrLaw.Evidencia.Base"}
    for item in items:
        cat = item["categoria"]
        if cat == "quorum_insuficiente":
            imports.add("BrLaw.Quorum")
        elif cat in _EVIDENCE_FAMILY:
            imports.add(f"BrLaw.Evidencia.{_EVIDENCE_FAMILY[cat]}")
        elif cat in _RULE_ONLY_FAMILY:
            imports.add(f"BrLaw.Regras.{_RULE_ONLY_FAMILY[cat]}")
    lines = [
        *(f"import {dep}" for dep in sorted(imports)),
        "",
        "/-!",
        f"# BrLaw.Achados.{mod}",
        "",
        "Arquivo gerado automaticamente por `scripts/gen_lean.py`.",
        "Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),",
        "distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de",
        "regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).",
        "-/",
        f"namespace BrLaw.Achados.{mod}",
        "",
    ]

    seen: set[str] = set()
    count = 0
    for item in items:
        cat = item["categoria"]
        thm = item.get("teorema") or ""
        if not thm or thm in seen:
            raise ValueError(
                f"Teorema duplicado ou vazio: {thm!r} (achado {item.get('id', '?')})"
            )
        seen.add(thm)
        payload = item["payload"]
        extracao, evidencias = _validate_item_evidence(item)
        comment = " ".join(
            f"{item['norma_origem']} | {extracao} | {item['detalhe']}".split()
        )
        lines.append(f"-- {comment}")

        handler = CATEGORY_HANDLERS.get(cat)
        if extracao == "verificada_no_kernel":
            by_papel = {str(ev["papel"]): ev for ev in evidencias}
            if handler is None or handler.render_verified is None:
                raise ValueError(f"Unhandled verified category: {cat!r}")
            handler.render_verified(lines, item, thm, payload, evidencias, by_papel)
            count += 1
        else:
            ev_list = ", ".join(_fonte_trecho_lit(ev) for ev in evidencias)
            lines.append(
                f"def {thm}_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ev_list}]"
            )
            if handler is None or handler.render_unverified is None:
                raise ValueError(
                    f"Categoria desconhecida para geração Lean: {cat!r} (achado {item.get('id', '?')})"
                )
            rule_prop = handler.render_unverified(lines, item, thm, payload)
            lines.append(
                f"theorem {thm} : BrLaw.Evidencia.RegraSobreDadosExtraidos {thm}_evidencias "
                f"({rule_prop}) := by decide +kernel"
            )
            count += 1

        lines.append("")

    lines.append(f"end BrLaw.Achados.{mod}")
    lines.append("")
    return "\n".join(lines), count


def _render_fine_witnesses(mod: str, fine_audit: dict) -> tuple[str, int]:
    """Render passing-witness theorems for ordered fine ranges and compatible pairs."""
    ordered_ranges = [
        r
        for r in fine_audit.get("ranges", [])
        if r.get("operative") and r.get("ordered")
    ]
    compat_pairs = [p for p in fine_audit.get("pairs", []) if p.get("compatible")]
    if not ordered_ranges and not compat_pairs:
        return "", 0

    lines = [
        "import BrLaw.Regras.Valores",
        "",
        "/-!",
        f"# BrLaw.Achados.{mod}",
        "",
        "Provas de testemunho positivo para faixas de multa ordenadas e pares compatíveis.",
        "Não alteram a contagem de achados problemáticos.",
        "-/",
        f"namespace BrLaw.Achados.{mod}",
        "",
    ]
    count = 0
    for idx, r in enumerate(ordered_ranges, start=1):
        lines.append(
            f"-- {r['norma']} | art={r['artigo']} par={r['paragrafo']} inc={r['inciso']} | {r['unit']}"
        )
        lines.append(
            f"theorem faixa_ok_{idx:05d} : BrLaw.Regras.faixaOrdenada "
            f"{r['min_value']} {r['max_value']} = true := by decide +kernel"
        )
        lines.append("")
        count += 1

    for idx, p in enumerate(compat_pairs, start=1):
        lines.append(
            f"-- {p['norma1']} x {p['norma2']} | {p['unit']} | {p['liable_party']}"
        )
        lines.append(
            f"theorem faixas_comp_ok_{idx:05d} : BrLaw.Regras.faixasCompativeis "
            f"{p['lo1']} {p['hi1']} {p['lo2']} {p['hi2']} = true := by decide +kernel"
        )
        lines.append("")
        count += 1

    lines.append(f"end BrLaw.Achados.{mod}")
    lines.append("")
    return "\n".join(lines), count


def _fits_shard(items: list[dict], shard_size: int) -> bool:
    if len(items) > shard_size:
        return False
    # Long excerpts can exhaust Lean's per-process memory limit even with few findings.
    scan_chars = sum(
        len(ev.get("trecho_exato") or "")
        for item in items
        if item.get("extracao") == "verificada_no_kernel"
        for ev in item.get("evidencias") or []
        if ev.get("tipo_fonte") == "texto_extraido"
    )
    return scan_chars <= 4_000 or len(items) == 1


def _proof_shards(
    module_name: str, items: list[dict], shard_size: int
) -> Iterator[tuple[str, list[dict]]]:
    if shard_size < 1:
        raise ValueError("shard_size must be positive")
    if _fits_shard(items, shard_size):
        yield module_name, sorted(items, key=lambda item: item.get("teorema") or "")
        return

    # Only an overflowing bucket splits; names in other buckets stay put.
    def split(
        name: str, bucket: list[dict], depth: int
    ) -> Iterator[tuple[str, list[dict]]]:
        if _fits_shard(bucket, shard_size):
            yield name, bucket
            return
        if depth == 256:
            raise ValueError(f"Cannot split duplicate theorem hashes in {name}")
        halves: tuple[list[dict], list[dict]] = ([], [])
        for item in bucket:
            halves[(hashes[item["teorema"]] >> depth) & 1].append(item)
        for bit, half in enumerate(halves):
            if half:
                yield from split(f"{name}{bit}", half, depth + 1)

    groups: dict[str, list[dict]] = {}
    hashes: dict[str, int] = {}
    for item in items:
        thm = item.get("teorema")
        if not thm or thm in hashes:
            raise ValueError(
                f"Teorema duplicado ou vazio: {thm!r} (achado {item.get('id', '?')})"
            )
        hashes[thm] = int.from_bytes(hashlib.sha256(thm.encode()).digest(), "big")
        groups.setdefault(item["categoria"], []).append(item)
    for cat, group in sorted(groups.items()):
        group.sort(key=lambda item: item["teorema"])
        yield from split(f"{module_name}_{cat}", group, 0)


def _write_if_changed(path: Path, content: str) -> None:
    data = content.encode("utf-8")
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)


def generate_lean(
    achados_path: Path,
    repo_root: Path,
    module_name: str = "Mcr",
    shard_size: int = 80,
) -> int:
    """Generate proof shards under a common namespace and update their root imports."""
    achados = json.loads(achados_path.read_text(encoding="utf-8"))

    # Render and validate all modules in memory before mutating any generated files.
    rendered_modules: list[tuple[str, str]] = []
    total = 0

    for shard_mod, items in _proof_shards(module_name, achados, shard_size):
        content, n = _render_module(module_name, items)
        rendered_modules.append((shard_mod, content))
        total += n

    if total != len(achados):
        raise ValueError(
            f"Contagem de teoremas gerados ({total}) difere dos achados ({len(achados)})"
        )

    faixas_path = achados_path.parent / "faixas_multa.json"
    if faixas_path.exists():
        fine_audit = json.loads(faixas_path.read_text(encoding="utf-8"))
        witness_mod = f"{module_name}Faixas"
        witness_content, witness_n = _render_fine_witnesses(witness_mod, fine_audit)
        if witness_n > 0:
            rendered_modules.append((witness_mod, witness_content))

    modules = [mod for mod, _ in rendered_modules]
    root_lines = [
        "import BrLaw.Model",
        "import BrLaw.Texto",
        "import BrLaw.Historico",
        "import BrLaw.Regras",
        "import BrLaw.Evidencia",
        "import BrLaw.Quorum",
    ]
    for mod in modules:
        root_lines.append(f"import BrLaw.Achados.{mod}")
    root_lines.append("")
    root_content = "\n".join(root_lines)

    out_dir = repo_root / "BrLaw" / "Achados"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob(f"{module_name}*.lean"):
        suffix = old.stem.removeprefix(module_name)
        if old.stem not in modules and (
            suffix in ("", "Faixas") or suffix.isdigit() or suffix.startswith("_")
        ):
            old.unlink()

    for mod, content in rendered_modules:
        _write_if_changed(out_dir / f"{mod}.lean", content)

    root_file = repo_root / "BrLaw" / "Achados.lean"
    _write_if_changed(root_file, root_content)
    return total
