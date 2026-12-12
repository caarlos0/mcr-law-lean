"""Generate Lean 4 theorem candidates (for checking with `decide +kernel`) from resultados/achados.json."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from pathlib import Path

from scripts.analyze import (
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
    is_sm_indexation_clause_strict,
    is_self_annex_reference_strict,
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

_DUP_CATEGORY_TIPO: dict[str, str] = {
    "numeracao_duplicada": "artigo",
    "paragrafo_duplicado": "paragrafo",
    "inciso_duplicado": "inciso",
    "alinea_duplicada": "alinea",
}

_SALTO_CATEGORY_TIPO: dict[str, str] = {
    "salto_numeracao_artigo": "artigo",
    "salto_numeracao_paragrafo": "paragrafo",
    "salto_numeracao_inciso": "inciso",
    "salto_numeracao_alinea": "alinea",
}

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

_VALID_UNIDADES_NUMERAL = frozenset({"centavos", "centesimos_percentuais"})

_MOEDA_LEAN = {
    None: ".brl",
    "BRL": ".brl",
    "Cr$": ".cr",
    "Cz$": ".cz",
    "NCz$": ".ncz",
    "NCr$": ".ncr",
    "CR$": ".crReal",
}

_UNIDADE_MULTA_LEAN = {
    "BRL": ".brl",
    "UFM": ".ufm",
    "VR": ".vr",
}


def _dtree(nums: list[int]) -> str:
    if not nums:
        return ".leaf"
    mid = len(nums) // 2
    left = _dtree(nums[:mid])
    right = _dtree(nums[mid + 1 :])
    return f"(.node {left} {nums[mid]} {right})"


def _artigo_lit(a: dict) -> str:
    rev = "true" if a["revogado"] else "false"
    pars = _dtree(a.get("paragrafos", []))
    pars_rev = _dtree(a.get("paragrafos_revogados", []))
    has_pars = "true" if a.get("paragrafos") else "false"
    return (
        f"{{ num := {a['num']}, revogado := {rev}, "
        f"paragrafosEnumerados := {has_pars}, paragrafos := {pars}, "
        f"paragrafosRevogados := {pars_rev}, "
        f"incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf }}"
    )


def _atree(artigos: list[dict]) -> str:
    if not artigos:
        return ".leaf"
    mid = len(artigos) // 2
    left = _atree(artigos[:mid])
    right = _atree(artigos[mid + 1 :])
    return f"(.node {left} {_artigo_lit(artigos[mid])} {right})"


def _escape_lean_str(s: str) -> str:
    out: list[str] = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    return "".join(out)


def _tipo_fonte_lean(tipo_fonte: str) -> str:
    if tipo_fonte == "texto_extraido":
        return ".textoExtraido"
    if tipo_fonte == "catalogo_sapl":
        return ".catalogoSapl"
    if tipo_fonte == "votacao_sapl":
        return ".votacaoSapl"
    if tipo_fonte == "config_quorum":
        return ".configQuorum"
    raise ValueError(f"Unsupported tipo_fonte: {tipo_fonte!r}")


_MAX_LEAN_STR_CHUNK_BYTES = 192
_CHUNKABLE_EVIDENCE_ROLES = frozenset({"recorte_estrutural", "bloco_credito", "fecho_norma"})


def _chunk_lean_text(text: str, max_bytes: int = _MAX_LEAN_STR_CHUNK_BYTES) -> list[str]:
    """Split text into contiguous non-empty chunks bounded by UTF-8 byte length.

    Lean 4.36's kernel expands a single String literal into a List UInt8 AST whose
    depth grows with byte length, hitting default maxRecDepth on multi-kilobyte
    literals. Splitting into bounded UTF-8 chunks keeps AST depth well under 512.
    """
    if max_bytes < 4:
        raise ValueError(f"max_bytes must be >= 4, got {max_bytes}")
    chunks: list[str] = []
    n = len(text)
    idx = 0
    while idx < n:
        end = idx
        byte_count = 0
        last_newline_end = -1
        while end < n:
            ch_bytes = len(text[end].encode("utf-8"))
            if byte_count + ch_bytes > max_bytes:
                break
            byte_count += ch_bytes
            end += 1
            if text[end - 1] == "\n":
                last_newline_end = end
        if end < n and last_newline_end > idx:
            end = last_newline_end
        chunks.append(text[idx:end])
        idx = end
    return chunks


def _fonte_trecho_lit(ev: dict, *, partes_refs: list[str] | None = None) -> str:
    inicio = int(ev["inicio"])
    fim = int(ev["fim"])
    linha_inicio = int(ev["linha_inicio"])
    linha_fim = int(ev["linha_fim"])
    if inicio < 0 or fim < inicio:
        raise ValueError(f"Invalid evidence offsets: inicio={inicio}, fim={fim}")
    if linha_inicio < 1 or linha_fim < linha_inicio:
        raise ValueError(f"Invalid evidence lines: linha_inicio={linha_inicio}, linha_fim={linha_fim}")
    papel = str(ev["papel"])
    trecho = str(ev["trecho_exato"])
    ponteiro = _escape_lean_str(str(ev.get("ponteiro_json") or ""))
    if partes_refs is not None:
        partes_lit = ", ".join(partes_refs)
        trecho_fields = 'trechoExato := "", '
        partes_suffix = f", trechoPartes := [{partes_lit}]"
    elif papel in _CHUNKABLE_EVIDENCE_ROLES and len(trecho.encode("utf-8")) > _MAX_LEAN_STR_CHUNK_BYTES:
        partes = _chunk_lean_text(trecho)
        partes_lit = ", ".join(f'"{_escape_lean_str(p)}"' for p in partes)
        trecho_fields = 'trechoExato := "", '
        partes_suffix = f", trechoPartes := [{partes_lit}]"
    else:
        trecho_fields = f'trechoExato := "{_escape_lean_str(trecho)}", '
        partes_suffix = ""
    return (
        f"{{ papel := \"{_escape_lean_str(papel)}\", "
        f"tipoFonte := {_tipo_fonte_lean(str(ev['tipo_fonte']))}, "
        f"urn := \"{_escape_lean_str(str(ev['urn']))}\", "
        f"sourceId := {int(ev['source_id'])}, "
        f"snapshot := \"{_escape_lean_str(str(ev['snapshot']))}\", "
        f"sha256 := \"{_escape_lean_str(str(ev['sha256']))}\", "
        f"{trecho_fields}"
        f"inicio := {inicio}, fim := {fim}, "
        f"linhaInicio := {linha_inicio}, linhaFim := {linha_fim}, "
        f"ponteiroJson := \"{ponteiro}\"{partes_suffix} }}"
    )


def _lean_bool(v: bool) -> str:
    return "true" if v else "false"


def _lean_char_list_lit(chars: list[str]) -> str:
    return "[" + ", ".join(f"Char.ofNat {ord(ch)}" for ch in chars) + "]"


def _lean_cursor_scan_lit(cursor: tuple[list[str], int, int, bool, bool, bool]) -> str:
    cur_rev, char_count, line_count, prev_ref_art, prev_ref_sub, _ = cursor
    frags_lit = f"[{_lean_char_list_lit(cur_rev)}]" if cur_rev else "[]"
    return (
        f"{{ curFragsRev := {frags_lit}, charCount := {char_count}, lineCount := {line_count}, "
        f"prevRefArt := {_lean_bool(prev_ref_art)}, prevRefSub := {_lean_bool(prev_ref_sub)} }}"
    )


def _lean_linha_escaneada_lit(item: tuple[str, str | None, int, bool]) -> str:
    kind, ltipo, desig, rev = item
    if kind == "cabecalho":
        return f".cabecalho .{ltipo} {desig} {_lean_bool(rev)}"
    if kind == "fim_norma":
        return ".fimNorma"
    if kind == "texto":
        return ".texto"
    return ".invalida"


def _lean_linha_rev_pair_lit(pair: tuple[tuple[str, str | None, int, bool], bool]) -> str:
    item, rev_marker = pair
    return f"({_lean_linha_escaneada_lit(item)}, {_lean_bool(rev_marker)})"


def _emit_recorte_theorem(
    lines: list[str],
    thm: str,
    recorte: dict,
    prop_expr: str,
    of_partes_lemma: str,
    extra_proof_args: str = "",
) -> None:
    trecho = str(recorte["trecho_exato"])
    if len(trecho.encode("utf-8")) <= _MAX_LEAN_STR_CHUNK_BYTES:
        ev_lit = _fonte_trecho_lit(recorte)
        lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
        lines.append(f"theorem {thm} : {prop_expr} := by decide +kernel")
        return

    partes = _chunk_lean_text(trecho)
    traced = trace_recorte_partes_strict(partes)
    if traced is None:
        raise ValueError(f"Failed to trace chunked structural excerpt for {thm}")
    steps, ultima = traced
    chunk_refs: list[str] = []
    for idx, chunk in enumerate(partes):
        ref = f"{thm}_c{idx}"
        chunk_refs.append(ref)
        lines.append(f'private def {ref} : String := "{_escape_lean_str(chunk)}"')

    ev_lit = _fonte_trecho_lit(recorte, partes_refs=chunk_refs)
    lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")

    prev_cursor_expr = "BrLaw.Evidencia.cursorScanInicial"
    for idx, (cursor, emitidas) in enumerate(steps):
        frag_rev, char_count, line_count, prev_ref_art, prev_ref_sub, is_no_nl = cursor
        state_ref = f"{thm}_s{idx}"
        if is_no_nl:
            frag_ref = f"{thm}_f{idx}"
            lines.append(f"private def {frag_ref} : List Char := {_lean_char_list_lit(frag_rev)}")
            lines.append(
                f"private def {state_ref} : BrLaw.Evidencia.CursorScan := "
                f"{{ curFragsRev := {frag_ref} :: {prev_cursor_expr}.curFragsRev, "
                f"charCount := {char_count}, lineCount := {line_count}, "
                f"prevRefArt := {_lean_bool(prev_ref_art)}, prevRefSub := {_lean_bool(prev_ref_sub)} }}"
            )
            lines.append(
                f"private theorem {thm}_p{idx} : "
                f"BrLaw.Evidencia.escanearParte {prev_cursor_expr} {chunk_refs[idx]} = "
                f"some ({state_ref}, []) :=\n"
                f"  BrLaw.Evidencia.escanearParte_sem_quebra "
                f"(st := {prev_cursor_expr}) (p := {chunk_refs[idx]}) "
                f"(frag := {frag_ref}) (n := {len(frag_rev)}) "
                f"(by decide +kernel) rfl (by decide)"
            )
        else:
            lines.append(
                f"private def {state_ref} : BrLaw.Evidencia.CursorScan := {_lean_cursor_scan_lit(cursor)}"
            )
            emit_lit = ", ".join(_lean_linha_rev_pair_lit(pair) for pair in emitidas)
            lines.append(
                f"private theorem {thm}_p{idx} : "
                f"BrLaw.Evidencia.escanearParte {prev_cursor_expr} {chunk_refs[idx]} = "
                f"some ({state_ref}, [{emit_lit}]) := by decide +kernel"
            )
        prev_cursor_expr = state_ref

    lines.append(
        f"private theorem {thm}_fim : "
        f"BrLaw.Evidencia.finalizarScan {prev_cursor_expr} = "
        f"some {_lean_linha_rev_pair_lit(ultima)} := by decide +kernel"
    )

    scan_chain = f"(BrLaw.Evidencia.escanearPartes_nil_nonempty {prev_cursor_expr})"
    for idx in range(len(steps) - 1, -1, -1):
        scan_chain = (
            f"(BrLaw.Evidencia.escanearPartes_cons_nonempty {thm}_p{idx} (by decide) {scan_chain})"
        )

    lines.append(
        f"theorem {thm} : {prop_expr} := by\n"
        f"  have hScan := {scan_chain}\n"
        f"  exact BrLaw.Evidencia.{of_partes_lemma}\n"
        f"    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)\n"
        f"    hScan.1 {thm}_fim {extra_proof_args}(by decide +kernel)"
    )


_CAT_REQUIRED_FIELDS = ("source_id", "urn", "tipo_sigla", "numero", "ano", "data")


def _evidencia_catalogo_lit(ev_by_papel: dict[str, dict], prefix: str) -> str:
    pub = ev_by_papel.get(f"{prefix}_data_publicacao")
    mat = ev_by_papel.get(f"{prefix}_materia_id")
    pub_lit = f"some ({_fonte_trecho_lit(pub)})" if pub is not None else "none"
    mat_lit = f"some ({_fonte_trecho_lit(mat)})" if mat is not None else "none"
    return (
        "{ "
        f"evSourceId := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_source_id'])}, "
        f"evUrn := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_urn'])}, "
        f"evTipoSigla := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_tipo_sigla'])}, "
        f"evNumero := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_numero'])}, "
        f"evAno := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_ano'])}, "
        f"evData := {_fonte_trecho_lit(ev_by_papel[f'{prefix}_data'])}, "
        f"evDataPublicacao := {pub_lit}, "
        f"evMateriaId := {mat_lit}"
        " }"
    )


def _index_verified_evidences(evidencias: list[dict], item_id: str) -> dict[str, dict]:
    if not evidencias:
        raise ValueError(f"Verified claim {item_id} is missing source evidence")
    by_papel: dict[str, dict] = {}
    for ev in evidencias:
        papel = str(ev.get("papel") or "")
        quote = str(ev.get("trecho_exato") or "")
        digest = str(ev.get("sha256") or "")
        if not papel or not quote or not digest:
            raise ValueError(f"Verified claim {item_id} has incomplete source evidence ({papel!r})")
        if papel in by_papel:
            raise ValueError(f"Verified claim {item_id} has duplicate evidence role {papel!r}")
        by_papel[papel] = ev
    return by_papel


def _require_role(by_papel: dict[str, dict], papel: str, item_id: str) -> dict:
    if papel not in by_papel:
        raise ValueError(f"Verified claim {item_id} is missing required evidence role {papel!r}")
    return by_papel[papel]


def _require_catalog_group(by_papel: dict[str, dict], prefix: str, item_id: str) -> None:
    for field_name in _CAT_REQUIRED_FIELDS:
        ev = _require_role(by_papel, f"{prefix}_{field_name}", item_id)
        if ev.get("tipo_fonte") != "catalogo_sapl":
            raise ValueError(
                f"Verified claim {item_id} role {prefix}_{field_name} must be catalogo_sapl"
            )


def _base_data_lean(base: str, item_id: str) -> str:
    if base == "sancaoCatalogo":
        return ".sancaoCatalogo"
    if base == "publicacaoEvidenciada":
        return ".publicacaoEvidenciada"
    raise ValueError(f"Verified claim {item_id} has invalid base_data: {base!r}")


def _resultado_temporal_lean(res: str, item_id: str) -> str:
    if res in ("jaQuebradaNaOrigem", "quebrouEmVida"):
        return f".{res}"
    raise ValueError(f"Verified claim {item_id} has non-verifiable resultado_temporal: {res!r}")


def _validate_text_source_locator(ev: dict, item: dict, item_id: str, label: str) -> None:
    quote = str(ev.get("trecho_exato") or "")
    digest = str(ev.get("sha256") or "")
    urn = str(ev.get("urn") or "")
    snapshot = str(ev.get("snapshot") or "")
    sid = ev.get("source_id")
    if not quote or not urn or not snapshot:
        raise ValueError(f"Verified claim {item_id} has incomplete {label} source evidence")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError(f"Verified claim {item_id} has invalid {label} sha256: {digest!r}")
    if type(sid) is not int or sid <= 0:
        raise ValueError(f"Verified claim {item_id} has invalid {label} source_id: {sid!r}")
    if snapshot != f"txt/{sid}.txt":
        raise ValueError(
            f"Verified claim {item_id} {label} snapshot {snapshot!r} does not match txt/{sid}.txt"
        )
    urn_origem = str(item.get("urn_origem") or "")
    if urn_origem and urn != urn_origem:
        raise ValueError(
            f"Verified claim {item_id} {label} urn {urn!r} disagrees with urn_origem {urn_origem!r}"
        )
    inicio = ev.get("inicio")
    fim = ev.get("fim")
    if type(inicio) is not int or type(fim) is not int or inicio < 0 or fim - inicio != len(quote):
        raise ValueError(
            f"Verified claim {item_id} {label} span [{inicio}, {fim}) does not match quote length {len(quote)}"
        )
    linha_inicio = ev.get("linha_inicio")
    linha_fim = ev.get("linha_fim")
    if (
        type(linha_inicio) is not int
        or type(linha_fim) is not int
        or linha_inicio < 1
        or linha_fim < linha_inicio
    ):
        raise ValueError(
            f"Verified claim {item_id} {label} line range [{linha_inicio}, {linha_fim}] is invalid"
        )


def _find_recorte_evidence(evidencias: list[dict], item: dict, item_id: str) -> dict:
    recortes = [ev for ev in evidencias if ev.get("papel") == "recorte_estrutural"]
    if len(recortes) != 1:
        raise ValueError(
            f"Verified structural claim {item_id} must have exactly 1 'recorte_estrutural' evidence, found {len(recortes)}"
        )
    recorte = recortes[0]
    if recorte.get("tipo_fonte") != "texto_extraido":
        raise ValueError(
            f"Verified structural claim {item_id} 'recorte_estrutural' must use tipo_fonte='texto_extraido'"
        )
    _validate_text_source_locator(recorte, item, item_id, "recorte_estrutural")
    companions = [
        ev for ev in evidencias if ev is not recorte and ev.get("tipo_fonte") == "texto_extraido"
    ]
    if not companions:
        raise ValueError(
            f"Verified structural claim {item_id} is missing companion text evidence for 'recorte_estrutural'"
        )
    for comp in companions:
        for field_name in ("urn", "source_id", "snapshot", "sha256"):
            if comp.get(field_name) != recorte.get(field_name):
                raise ValueError(
                    f"Verified structural claim {item_id} 'recorte_estrutural' disagrees with companion evidence on {field_name!r}"
                )
    return recorte


def _require_complete_ev(ev: dict, item_id: str) -> None:
    for field in ("trecho_exato", "sha256", "urn", "snapshot"):
        if not str(ev.get(field) or ""):
            raise ValueError(f"Verified claim {item_id} has incomplete source evidence ({field})")


def _find_unique_ev(evidencias: list[dict], papel: str, item_id: str) -> dict:
    matches = [ev for ev in evidencias if ev.get("papel") == papel]
    if len(matches) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected exactly 1 evidence with papel={papel!r}, got {len(matches)}"
        )
    return matches[0]


def _check_ev_kind(ev: dict, expected_tipo: str, expected_pointer: str, item_id: str) -> None:
    _require_complete_ev(ev, item_id)
    if str(ev.get("tipo_fonte") or "") != expected_tipo:
        raise ValueError(
            f"Verified claim {item_id} evidence {ev.get('papel')!r} has tipo_fonte={ev.get('tipo_fonte')!r}, "
            f"expected {expected_tipo!r}"
        )
    pointer = str(ev.get("ponteiro_json") or "")
    if pointer != expected_pointer:
        raise ValueError(
            f"Verified claim {item_id} evidence {ev.get('papel')!r} has ponteiro_json={pointer!r}, "
            f"expected {expected_pointer!r}"
        )


def _check_same_source(ev_a: dict, ev_b: dict, same_catalog: bool, item_id: str) -> None:
    if (
        str(ev_a.get("urn") or "") != str(ev_b.get("urn") or "")
        or int(ev_a.get("source_id", -1)) != int(ev_b.get("source_id", -2))
    ):
        raise ValueError(f"Verified claim {item_id} mixes evidence from different sources")
    if same_catalog and (
        str(ev_a.get("snapshot") or "") != str(ev_b.get("snapshot") or "")
        or str(ev_a.get("sha256") or "") != str(ev_b.get("sha256") or "")
    ):
        raise ValueError(f"Verified claim {item_id} mixes catalog evidence with different snapshot/sha256")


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

    if cat == "data_impossivel":
        if len(evidencias) != 1:
            raise ValueError(f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}")
        ev0 = _find_unique_ev(evidencias, "data_citada", item_id)
        _check_ev_kind(ev0, "texto_extraido", "", item_id)
        quote = str(ev0.get("trecho_exato") or "")
        expected = (int(payload["dia"]), int(payload["mes"]), int(payload["ano"]))
        decoded = decode_written_date_strict(quote)
        if decoded != expected:
            raise ValueError(
                f"Verified claim {item_id} source quote {quote!r} decodes to {decoded}, expected {expected}"
            )
    elif cat == "formatacao_artigo_lc95":
        if len(evidencias) != 2:
            raise ValueError(
                f"Verified claim {item_id} requires exactly 2 evidence records, got {len(evidencias)}"
            )
        art_ev, data_ev = evidencias[0], evidencias[1]
        if art_ev.get("papel") != "artigo_formatacao" or art_ev.get("tipo_fonte") != "texto_extraido":
            raise ValueError(f"Verified claim {item_id} has invalid heading evidence role/type")
        if (
            data_ev.get("papel") != "metadado_sancao"
            or data_ev.get("tipo_fonte") != "catalogo_sapl"
            or data_ev.get("ponteiro_json") != "/data"
        ):
            raise ValueError(f"Verified claim {item_id} has invalid sanction metadata evidence")
        art_quote = str(art_ev.get("trecho_exato") or "")
        art_digest = str(art_ev.get("sha256") or "")
        art_urn = str(art_ev.get("urn") or "")
        data_quote = str(data_ev.get("trecho_exato") or "")
        data_digest = str(data_ev.get("sha256") or "")
        data_urn = str(data_ev.get("urn") or "")
        if not art_quote or not art_digest or not art_urn or not data_quote or not data_digest or not data_urn:
            raise ValueError(f"Verified claim {item_id} has incomplete source evidence")
        for ev_label, ev_rec, ev_quote in (
            ("heading", art_ev, art_quote),
            ("sanction", data_ev, data_quote),
        ):
            inicio = ev_rec.get("inicio")
            fim = ev_rec.get("fim")
            if (
                type(inicio) is not int
                or type(fim) is not int
                or inicio < 0
                or fim - inicio != len(ev_quote)
            ):
                raise ValueError(
                    f"Verified claim {item_id} {ev_label} span [{inicio}, {fim}) "
                    f"does not match quote length {len(ev_quote)}"
                )
        art_sid = art_ev.get("source_id")
        data_sid = data_ev.get("source_id")
        if type(art_sid) is not int or type(data_sid) is not int or art_sid != data_sid or art_urn != data_urn:
            raise ValueError(f"Verified claim {item_id} has mismatched source identity across evidence records")
        numero = payload.get("numero")
        usa_prefixo_art = payload.get("usa_prefixo_art")
        usa_ordinal = payload.get("usa_ordinal")
        data_sancao = payload.get("data_sancao")
        if (
            type(numero) is not int
            or numero <= 0
            or type(usa_prefixo_art) is not bool
            or type(usa_ordinal) is not bool
            or type(data_sancao) is not int
        ):
            raise ValueError(f"Verified claim {item_id} has invalid payload types")
        decoded_head = decode_lc95_article_heading_strict(art_quote)
        expected_head = (numero, usa_prefixo_art, usa_ordinal)
        if decoded_head != expected_head:
            raise ValueError(
                f"Verified claim {item_id} heading quote {art_quote!r} decodes to {decoded_head}, expected {expected_head}"
            )
        decoded_sancao = decode_sanction_date_strict(data_quote)
        if decoded_sancao != data_sancao:
            raise ValueError(
                f"Verified claim {item_id} sanction quote {data_quote!r} decodes to {decoded_sancao}, expected {data_sancao}"
            )
        if data_sancao < LC95_EFFECTIVE_DATE:
            raise ValueError(
                f"Verified claim {item_id} sanction date {data_sancao} precedes LC 95 cutoff {LC95_EFFECTIVE_DATE}"
            )
        valid_fmt = usa_prefixo_art and ((numero <= 9 and usa_ordinal) or (numero >= 10 and not usa_ordinal))
        if valid_fmt:
            raise ValueError(
                f"Verified claim {item_id} payload {expected_head} does not violate LC 95 article formatting"
            )
    elif cat == "publicacao_anterior_sancao":
        if len(evidencias) != 2:
            raise ValueError(f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}")
        ev_sancao = _find_unique_ev(evidencias, "metadado_sancao", item_id)
        ev_pub = _find_unique_ev(evidencias, "metadado_publicacao", item_id)
        _check_ev_kind(ev_sancao, "catalogo_sapl", "/data", item_id)
        _check_ev_kind(ev_pub, "catalogo_sapl", "/data_publicacao", item_id)
        _check_same_source(ev_sancao, ev_pub, True, item_id)
        d_sancao = decode_catalog_date_field_strict("data", str(ev_sancao["trecho_exato"]))
        d_pub = decode_catalog_date_field_strict("data_publicacao", str(ev_pub["trecho_exato"]))
        if d_sancao != int(payload["data_sancao"]) or d_pub != int(payload["data_publicacao"]):
            raise ValueError(
                f"Verified claim {item_id} catalog dates ({d_sancao}, {d_pub}) do not match payload"
            )
    elif cat == "vigencia_anterior_sancao":
        if len(evidencias) != 3:
            raise ValueError(f"Verified claim {item_id} expected 3 evidences, got {len(evidencias)}")
        ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item_id)
        ev_ass = _find_unique_ev(evidencias, "data_assinatura_texto", item_id)
        ev_san = _find_unique_ev(evidencias, "data_sancao_catalogo", item_id)
        _check_ev_kind(ev_vig, "texto_extraido", "", item_id)
        _check_ev_kind(ev_ass, "texto_extraido", "", item_id)
        _check_ev_kind(ev_san, "catalogo_sapl", "/data", item_id)
        _check_same_source(ev_vig, ev_ass, True, item_id)
        _check_same_source(ev_vig, ev_san, False, item_id)
        decoded_vig = decode_fixed_vigencia_clause_strict(str(ev_vig["trecho_exato"]))
        d_ass = decode_signature_date_strict(str(ev_ass["trecho_exato"]))
        d_san = decode_catalog_date_field_strict("data", str(ev_san["trecho_exato"]))
        expected_vig = payload.get("data_vigencia")
        expected_san = payload.get("data_sancao_catalogo")
        expected_ass = payload.get("data_assinatura_texto")
        expected_retro = payload.get("declara_retroatividade")
        if (
            type(expected_vig) is not int
            or type(expected_san) is not int
            or type(expected_ass) is not int
            or type(expected_retro) is not bool
            or decoded_vig != (expected_vig, expected_retro)
            or d_ass != expected_ass
            or d_san != expected_san
        ):
            raise ValueError(
                f"Verified claim {item_id} vigência/assinatura/sanção ({decoded_vig}, {d_ass}, {d_san}) do not match payload"
            )
        if expected_retro or not (expected_vig < expected_san and expected_vig < expected_ass):
            raise ValueError(
                f"Verified claim {item_id} does not satisfy vigenciaAnteriorSancao"
            )
    elif cat == "clausula_revogacao_generica":
        if len(evidencias) != 2:
            raise ValueError(f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}")
        ev_clausula = _find_unique_ev(evidencias, "clausula_revogacao_generica", item_id)
        ev_data = _find_unique_ev(evidencias, "data_norma", item_id)
        _check_ev_kind(ev_clausula, "texto_extraido", "", item_id)
        _check_ev_kind(ev_data, "catalogo_sapl", "/data", item_id)
        _check_same_source(ev_clausula, ev_data, False, item_id)
        clausula_quote = str(ev_clausula["trecho_exato"])
        if not is_generic_repeal_clause_strict(clausula_quote):
            raise ValueError(
                f"Verified claim {item_id} clause quote {clausula_quote!r} is not a strict generic repeal clause"
            )
        d_norma = decode_sanction_date_strict(str(ev_data["trecho_exato"]))
        expected_data = payload.get("data_norma")
        if type(expected_data) is not int or d_norma != expected_data:
            raise ValueError(
                f"Verified claim {item_id} sanction date {d_norma} does not match payload {expected_data!r}"
            )
        if d_norma < 20010427:
            raise ValueError(
                f"Verified claim {item_id} sanction date {d_norma} precedes LC 107/2001 cutoff 20010427"
            )
    elif cat == "anterioridade_e_irretroatividade_tributaria":
        if len(evidencias) != 3:
            raise ValueError(f"Verified claim {item_id} expected 3 evidences, got {len(evidencias)}")
        ev_trib = _find_unique_ev(evidencias, "clausula_tributaria", item_id)
        ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item_id)
        ev_pub = _find_unique_ev(evidencias, "data_publicacao", item_id)
        _check_ev_kind(ev_trib, "texto_extraido", "", item_id)
        _check_ev_kind(ev_vig, "texto_extraido", "", item_id)
        pub_ptr = ev_pub.get("ponteiro_json") or ""
        if ev_pub.get("tipo_fonte") != "catalogo_sapl" or pub_ptr not in ("/data_publicacao", "/data"):
            raise ValueError(
                f"Verified claim {item_id} data_publicacao evidence must be catalogo_sapl /data_publicacao or /data"
            )
        _check_same_source(ev_trib, ev_pub, False, item_id)
        _check_same_source(ev_vig, ev_pub, False, item_id)
        especie = payload.get("especie")
        if especie not in VALID_TAX_SPECIES:
            raise ValueError(f"Verified claim {item_id} invalid tax species {especie!r}")
        pub_arr = payload.get("publicacao")
        eff_arr = payload.get("efeitos")
        if (
            not isinstance(pub_arr, list)
            or len(pub_arr) != 3
            or not all(type(x) is int for x in pub_arr)
            or not isinstance(eff_arr, list)
            or len(eff_arr) != 3
            or not all(type(x) is int for x in eff_arr)
        ):
            raise ValueError(f"Verified claim {item_id} invalid publicacao/efeitos payload")
        pub_t = (pub_arr[0], pub_arr[1], pub_arr[2])
        eff_t = (eff_arr[0], eff_arr[1], eff_arr[2])
        onera = payload.get("onera_contribuinte")
        if type(onera) is not bool or not onera:
            raise ValueError(f"Verified claim {item_id} onera_contribuinte must be True")
        pub_field = pub_ptr.lstrip("/")
        d_pub_int = decode_catalog_date_field_strict(pub_field, str(ev_pub["trecho_exato"]))
        expected_pub_int = pub_t[0] * 10000 + pub_t[1] * 100 + pub_t[2]
        if d_pub_int != expected_pub_int or expected_pub_int < 19881005:
            raise ValueError(
                f"Verified claim {item_id} pub date {d_pub_int} does not match payload {expected_pub_int}"
            )
        if decode_vigencia_tributaria_strict(str(ev_vig["trecho_exato"]), pub_t) != eff_t:
            raise ValueError(
                f"Verified claim {item_id} vigencia clause does not decode to {eff_t}"
            )
        if not tax_clause_matches_species_strict(str(ev_trib["trecho_exato"]), especie):
            raise ValueError(
                f"Verified claim {item_id} tax clause does not match species {especie}"
            )
        if not tax_clause_indicates_burden_strict(str(ev_trib["trecho_exato"])):
            raise ValueError(
                f"Verified claim {item_id} tax clause does not indicate institution/increase/alteration"
            )
        if not tax_violation_kinds(pub_t, eff_t, especie, onera):
            raise ValueError(
                f"Verified claim {item_id} does not violate CF/88 art. 150, III"
            )
    elif cat == "despesa_pessoal_periodo_eleitoral_lrf":
        ev_sancao = _find_unique_ev(evidencias, "formula_sancao", item_id)
        ev_data = _find_unique_ev(evidencias, "data_norma", item_id)
        ev_valor_novo = _find_unique_ev(evidencias, "valor_novo", item_id)
        ev_valor_ant = _find_unique_ev(evidencias, "valor_anterior", item_id)
        ev_data_ant = _find_unique_ev(evidencias, "data_norma_anterior", item_id)
        eff_evs = [ev for ev in evidencias if ev.get("papel") == "data_eficacia"]
        if len(eff_evs) > 1 or len(evidencias) != 5 + len(eff_evs):
            raise ValueError(f"Verified claim {item_id} has unexpected evidence roles")
        ev_eff = eff_evs[0] if eff_evs else None
        _check_ev_kind(ev_sancao, "texto_extraido", "", item_id)
        _check_ev_kind(ev_data, "catalogo_sapl", "/data", item_id)
        _check_ev_kind(ev_valor_novo, "texto_extraido", "", item_id)
        _check_ev_kind(ev_valor_ant, "texto_extraido", "", item_id)
        _check_ev_kind(ev_data_ant, "catalogo_sapl", "/data", item_id)
        _check_same_source(ev_sancao, ev_data, False, item_id)
        _check_same_source(ev_sancao, ev_valor_novo, True, item_id)
        _check_same_source(ev_valor_ant, ev_data_ant, False, item_id)
        if str(ev_valor_ant.get("urn") or "") == str(ev_valor_novo.get("urn") or ""):
            raise ValueError(f"Verified claim {item_id} baseline norm must differ from target norm")
        if not is_sanction_formula_strict(str(ev_sancao["trecho_exato"])):
            raise ValueError(
                f"Verified claim {item_id} formula_sancao {ev_sancao['trecho_exato']!r} is not a strict sanction formula"
            )
        d_sancao = decode_sanction_date_strict(str(ev_data["trecho_exato"]))
        d_ant = decode_sanction_date_strict(str(ev_data_ant["trecho_exato"]))
        v_novo = decode_brl_value_strict(str(ev_valor_novo["trecho_exato"]))
        v_ant = decode_brl_value_strict(str(ev_valor_ant["trecho_exato"]))
        if d_sancao is None or d_ant is None or d_ant >= d_sancao:
            raise ValueError(
                f"Verified claim {item_id} invalid/non-earlier baseline date ({d_ant}, {d_sancao})"
            )
        if v_novo is None or v_ant is None:
            raise ValueError(f"Verified claim {item_id} invalid BRL value ({v_ant}, {v_novo})")
        if ev_eff is not None:
            _check_ev_kind(ev_eff, "texto_extraido", "", item_id)
            _check_same_source(ev_sancao, ev_eff, True, item_id)
            d_eff = decode_written_date_dia_strict(str(ev_eff["trecho_exato"]))
            if d_eff is None:
                raise ValueError(
                    f"Verified claim {item_id} invalid data_eficacia {ev_eff['trecho_exato']!r}"
                )
        else:
            d_eff = 0
        for key, actual in (
            ("data_sancao", d_sancao),
            ("data_norma_anterior", d_ant),
            ("data_eficacia", d_eff),
            ("valor_anterior", v_ant),
            ("valor_novo", v_novo),
        ):
            expected = payload.get(key)
            if type(expected) is not int or expected != actual:
                raise ValueError(
                    f"Verified claim {item_id} {key}={actual} does not match payload {expected!r}"
                )
        viola_ii, viola_iii_iv = violates_lrf_art21(d_sancao, d_eff, v_ant, v_novo)
        if not (viola_ii or viola_iii_iv):
            raise ValueError(
                f"Verified claim {item_id} does not violate LRF art. 21 ({d_sancao}, {d_eff}, {v_ant}, {v_novo})"
            )
    elif cat == "vinculacao_salario_minimo":
        if len(evidencias) != 2:
            raise ValueError(f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}")
        ev_clausula = _find_unique_ev(evidencias, "clausula_vinculacao_salario_minimo", item_id)
        ev_data = _find_unique_ev(evidencias, "data_norma", item_id)
        _check_ev_kind(ev_clausula, "texto_extraido", "", item_id)
        _check_ev_kind(ev_data, "catalogo_sapl", "/data", item_id)
        _check_same_source(ev_clausula, ev_data, False, item_id)
        clausula_quote = str(ev_clausula["trecho_exato"])
        if not is_sm_indexation_clause_strict(clausula_quote):
            raise ValueError(
                f"Verified claim {item_id} clause quote {clausula_quote!r} is not a strict SM indexation clause"
            )
        bps = decode_sm_multiplier_bps_strict(clausula_quote)
        expected_bps = payload.get("multiplicador_bps")
        if type(expected_bps) is not int or expected_bps <= 0 or bps != expected_bps:
            raise ValueError(
                f"Verified claim {item_id} multiplier bps {bps} does not match payload {expected_bps!r}"
            )
        if payload.get("uso") != "indexadorAuxilioBolsaTaxa":
            raise ValueError(f"Verified claim {item_id} invalid uso {payload.get('uso')!r}")
        d_norma = decode_sanction_date_strict(str(ev_data["trecho_exato"]))
        expected_data = payload.get("data_norma")
        if type(expected_data) is not int or d_norma != expected_data:
            raise ValueError(
                f"Verified claim {item_id} sanction date {d_norma} does not match payload {expected_data!r}"
            )
        if d_norma < CF88_EFFECTIVE_DATE:
            raise ValueError(
                f"Verified claim {item_id} sanction date {d_norma} precedes CF/88 cutoff {CF88_EFFECTIVE_DATE}"
            )
    elif cat == "anexo_normativo_ausente":
        if len(evidencias) != 2:
            raise ValueError(f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}")
        ev_ref = _find_unique_ev(evidencias, "referencia_anexo", item_id)
        ev_fecho = _find_unique_ev(evidencias, "fecho_norma", item_id)
        _check_ev_kind(ev_ref, "texto_extraido", "", item_id)
        _check_ev_kind(ev_fecho, "texto_extraido", "", item_id)
        _check_same_source(ev_ref, ev_fecho, True, item_id)
        if int(ev_ref["fim"]) > int(ev_fecho["fim"]):
            raise ValueError(f"Verified claim {item_id} annex reference follows closing span")
        anexo = str(payload.get("anexo", ""))
        refs = [str(x) for x in payload.get("anexos_referenciados", [])]
        presentes = [str(x) for x in payload.get("anexos_presentes", [])]
        if not anexo or anexo not in refs or anexo in presentes:
            raise ValueError(
                f"Verified claim {item_id} annex payload inconsistent: anexo={anexo!r} refs={refs!r} presentes={presentes!r}"
            )
        if not is_self_annex_reference_strict(str(ev_ref["trecho_exato"]), anexo):
            raise ValueError(
                f"Verified claim {item_id} annex reference quote does not prove self-reference to {anexo!r}"
            )
        if not is_complete_closing_strict(str(ev_fecho["trecho_exato"])):
            raise ValueError(
                f"Verified claim {item_id} closing quote does not prove complete non-truncated act"
            )
    elif cat == "delegacao_decreto_reserva_legal":
        if len(evidencias) != 1:
            raise ValueError(f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}")
        ev_clausula = _find_unique_ev(evidencias, "clausula_delegacao_decreto", item_id)
        _check_ev_kind(ev_clausula, "texto_extraido", "", item_id)
        clausula_quote = str(ev_clausula["trecho_exato"])
        decoded = decode_delegation_clause_strict(clausula_quote)
        expected = (
            payload.get("materia"),
            payload.get("instrumento"),
            payload.get("possui_limite_inflacao_ou_faixa_legal"),
        )
        if decoded is None or decoded != expected:
            raise ValueError(
                f"Verified claim {item_id} delegation clause {decoded!r} does not match payload {expected!r}"
            )
        if decoded[1] != "decreto" or decoded[2] is not False:
            raise ValueError(
                f"Verified claim {item_id} delegation clause {decoded!r} does not violate reserva legal"
            )
    elif cat == "comando_alterador_divergente":
        if len(evidencias) != 1:
            raise ValueError(f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}")
        ev_cmd = _find_unique_ev(evidencias, "comando_alterador_divergente", item_id)
        _check_ev_kind(ev_cmd, "texto_extraido", "", item_id)
        _validate_text_source_locator(ev_cmd, item, item_id, "comando_alterador_divergente")
        art_cmd = payload.get("art_comando")
        art_trans = payload.get("art_transcrito")
        txt_cmd = payload.get("texto_comando")
        txt_trans = payload.get("texto_transcrito")
        if (
            type(art_cmd) is not int
            or type(art_trans) is not int
            or not isinstance(txt_cmd, str)
            or not isinstance(txt_trans, str)
        ):
            raise ValueError(f"Verified claim {item_id} has invalid comando_alterador_divergente payload")
        if not verify_comando_alterador_divergente_strict(
            str(ev_cmd["trecho_exato"]), art_cmd, art_trans, txt_cmd, txt_trans
        ):
            raise ValueError(
                f"Verified claim {item_id} comando_alterador_divergente evidence failed strict verification"
            )
    elif cat == "prazo_vencido_na_publicacao":
        if len(evidencias) != 2:
            raise ValueError(f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}")
        ev_prazo = _find_unique_ev(evidencias, "prazo_citado", item_id)
        ev_pub = _find_unique_ev(evidencias, "data_publicacao", item_id)
        _check_ev_kind(ev_prazo, "texto_extraido", "", item_id)
        _check_ev_kind(ev_pub, "catalogo_sapl", "/data_publicacao", item_id)
        _check_same_source(ev_prazo, ev_pub, False, item_id)
        d_prazo = decode_deadline_strict(str(ev_prazo["trecho_exato"]))
        d_pub = decode_catalog_date_field_strict("data_publicacao", str(ev_pub["trecho_exato"]))
        if d_prazo != int(payload["prazo"]) or d_pub != int(payload["publicacao"]):
            raise ValueError(
                f"Verified claim {item_id} deadline/pub ({d_prazo}, {d_pub}) do not match payload"
            )
    elif cat == "numeral_extenso_divergente":
        ev_num = _find_unique_ev(evidencias, "numeral_extenso", item_id)
        _check_ev_kind(ev_num, "texto_extraido", "", item_id)
        data_evs = [ev for ev in evidencias if ev.get("papel") == "data_norma"]
        if len(data_evs) > 1 or len(evidencias) != 1 + len(data_evs):
            raise ValueError(f"Verified claim {item_id} has unexpected evidence roles")
        ev_data = data_evs[0] if data_evs else None
        if ev_data is not None:
            _check_ev_kind(ev_data, "catalogo_sapl", "/data", item_id)
            _check_same_source(ev_num, ev_data, False, item_id)
            if decode_catalog_date_field_strict("data", str(ev_data["trecho_exato"])) is None:
                raise ValueError(f"Verified claim {item_id} has invalid data_norma catalog date")
        unidade = payload.get("unidade")
        if unidade not in _VALID_UNIDADES_NUMERAL:
            raise ValueError(f"Verified claim {item_id} has unsupported unidade {unidade!r}")
        quote = str(ev_num["trecho_exato"])
        if not is_supported_numeral_quote_strict(quote):
            raise ValueError(f"Verified claim {item_id} quote is not kernel-decodable: {quote!r}")
        if unidade == "centavos":
            if payload.get("moeda") not in _MOEDA_LEAN:
                raise ValueError(f"Verified claim {item_id} has unsupported moeda {payload.get('moeda')!r}")
            if quote.startswith(("Cr$", "CR$")) and ev_data is None:
                raise ValueError(f"Verified claim {item_id} contextual currency requires data_norma evidence")
        else:
            if payload.get("moeda") is not None or ev_data is not None:
                raise ValueError(f"Verified claim {item_id} percent claim cannot carry moeda/data_norma")
    elif cat == "credito_adicional_soma_incorreta":
        ev_bloco = _find_unique_ev(evidencias, "bloco_credito", item_id)
        _check_ev_kind(ev_bloco, "texto_extraido", "", item_id)
        declarado = int(payload["declarado"])
        parcelas = [int(x) for x in payload["parcelas"]]
        if not is_supported_credit_block_strict(str(ev_bloco["trecho_exato"]), declarado, parcelas):
            raise ValueError(f"Verified claim {item_id} bloco_credito does not match declared/parcelas")
    elif cat == "multa_faixa_invertida":
        if len(evidencias) != 1:
            raise ValueError(f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}")
        ev_faixa = _find_unique_ev(evidencias, "faixa_multa", item_id)
        _check_ev_kind(ev_faixa, "texto_extraido", "", item_id)
        if payload.get("unit") not in _UNIDADE_MULTA_LEAN:
            raise ValueError(f"Verified claim {item_id} has unsupported fine unit {payload.get('unit')!r}")
        if not is_supported_fine_range_strict(str(ev_faixa["trecho_exato"])):
            raise ValueError(f"Verified claim {item_id} faixa_multa is not kernel-decodable")
    elif cat == "palavra_repetida":
        ev0 = evidencias[0]
        if ev0.get("tipo_fonte") != "texto_extraido" or ev0.get("papel") != "palavra_repetida":
            raise ValueError(f"Verified claim {item_id} has invalid palavra_repetida evidence")
        _validate_text_source_locator(ev0, item, item_id, "palavra_repetida")
        quote = str(ev0.get("trecho_exato") or "")
        palavras = payload.get("palavras") or []
        if len(palavras) != 2 or not palavras[0] or palavras[0] != palavras[1]:
            raise ValueError(f"Verified claim {item_id} has invalid palavras payload: {palavras!r}")
        decoded_pair = decode_repeated_word_pair_strict(quote)
        if decoded_pair != (str(palavras[0]), str(palavras[1])):
            raise ValueError(
                f"Verified claim {item_id} quote {quote!r} decodes to {decoded_pair}, expected {(palavras[0], palavras[1])}"
            )
    elif cat in _DUP_CATEGORY_TIPO:
        recorte = _find_recorte_evidence(evidencias, item, item_id)
        tipo = _DUP_CATEGORY_TIPO[cat]
        dups = [int(d) for d in payload.get("duplicados") or []]
        if not verify_duplicado_recorte_strict(str(recorte["trecho_exato"]), tipo, dups):
            raise ValueError(
                f"Verified duplicate claim {item_id} ({cat}) failed strict structural verification for {dups}"
            )
    elif cat in _SALTO_CATEGORY_TIPO:
        recorte = _find_recorte_evidence(evidencias, item, item_id)
        tipo = _SALTO_CATEGORY_TIPO[cat]
        ant = int(payload["anterior"])
        post = int(payload["posterior"])
        if not verify_salto_recorte_strict(str(recorte["trecho_exato"]), tipo, ant, post):
            raise ValueError(
                f"Verified gap claim {item_id} ({cat}) failed strict structural verification for ({ant}, {post})"
            )
    elif cat == "paragrafo_unico_com_numerado":
        recorte = _find_recorte_evidence(evidencias, item, item_id)
        pars = [int(p) for p in payload.get("paragrafos") or []]
        if not verify_coexistencia_paragrafo_unico_strict(str(recorte["trecho_exato"]), pars):
            raise ValueError(
                f"Verified claim {item_id} ({cat}) failed strict structural verification for {pars}"
            )
    elif cat == "paragrafo_unico_numerado":
        recorte = _find_recorte_evidence(evidencias, item, item_id)
        art = int(item["artigo"])
        if not verify_paragrafo_unico_numerado_strict(str(recorte["trecho_exato"]), art):
            raise ValueError(
                f"Verified claim {item_id} ({cat}) failed strict structural verification for artigo {art}"
            )
    elif cat in (
        "remissao_norma_revogada",
        "remissao_futura",
        "revogacao_duplicada",
        "remissao_artigo_revogado",
        "quorum_insuficiente",
    ):
        by_papel = _index_verified_evidences(evidencias, item_id)
        if cat == "remissao_norma_revogada":
            cit_ev = _require_role(by_papel, "remissao_origem", item_id)
            rev_ev = _require_role(by_papel, "revogacao_alvo", item_id)
            _require_catalog_group(by_papel, "cat_origem", item_id)
            _require_catalog_group(by_papel, "cat_alvo", item_id)
            _require_catalog_group(by_papel, "cat_revogadora", item_id)
            _base_data_lean(str(payload.get("base_data") or ""), item_id)
            _resultado_temporal_lean(str(payload.get("resultado_temporal") or ""), item_id)
            if int(payload.get("data_corte") or 0) <= 0:
                raise ValueError(f"Verified claim {item_id} is missing valid data_corte")
            rem = payload["remissao"]
            dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
            if dec_cit is None or dec_cit["artigo"] != int(rem["artigo"]) or dec_cit["paragrafo"] != int(rem["paragrafo"]):
                raise ValueError(f"Verified claim {item_id} citation quote does not decode to expected target")
            dec_rev = decode_repeal_clause_strict(str(rev_ev["trecho_exato"]))
            if dec_rev is None or dec_rev["artigo"] != 0:
                raise ValueError(f"Verified claim {item_id} repeal quote is not an operative whole-norm repeal")
        elif cat == "remissao_futura":
            cit_ev = _require_role(by_papel, "remissao_origem", item_id)
            _require_catalog_group(by_papel, "cat_origem", item_id)
            _require_catalog_group(by_papel, "cat_alvo", item_id)
            dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
            art_exp = int(payload.get("artigo", item.get("artigo", 0)))
            par_exp = int(payload.get("paragrafo", item.get("paragrafo", 0)))
            if dec_cit is None or dec_cit["artigo"] != art_exp or dec_cit["paragrafo"] != par_exp:
                raise ValueError(f"Verified claim {item_id} citation quote does not decode to expected target")
            if int(payload["data_origem"]) >= int(payload["data_alvo"]):
                raise ValueError(f"Verified claim {item_id} does not satisfy data_origem < data_alvo")
        elif cat == "revogacao_duplicada":
            rev1_ev = _require_role(by_papel, "primeira_revogacao", item_id)
            rev2_ev = _require_role(by_papel, "segunda_revogacao", item_id)
            _require_catalog_group(by_papel, "cat_alvo", item_id)
            _require_catalog_group(by_papel, "cat_rev1", item_id)
            _require_catalog_group(by_papel, "cat_rev2", item_id)
            _base_data_lean(str(payload.get("base_data") or ""), item_id)
            dec1 = decode_repeal_clause_strict(str(rev1_ev["trecho_exato"]))
            dec2 = decode_repeal_clause_strict(str(rev2_ev["trecho_exato"]))
            if dec1 is None or dec1["artigo"] != 0 or dec2 is None or dec2["artigo"] != 0:
                raise ValueError(f"Verified claim {item_id} repeal quotes must be operative whole-norm repeals")
            if int(payload["primeira"]) >= int(payload["segunda"]):
                raise ValueError(f"Verified claim {item_id} does not satisfy primeira < segunda")
        elif cat == "remissao_artigo_revogado":
            cit_ev = _require_role(by_papel, "remissao_origem", item_id)
            art_ev = _require_role(by_papel, "artigo_alvo_revogado", item_id)
            rev_ev = _require_role(by_papel, "revogacao_artigo_alvo", item_id)
            _require_catalog_group(by_papel, "cat_origem", item_id)
            _require_catalog_group(by_papel, "cat_alvo", item_id)
            _require_catalog_group(by_papel, "cat_revogadora", item_id)
            _base_data_lean(str(payload.get("base_data") or ""), item_id)
            _resultado_temporal_lean(str(payload.get("resultado_temporal") or ""), item_id)
            if int(payload.get("data_corte") or 0) <= 0:
                raise ValueError(f"Verified claim {item_id} is missing valid data_corte")
            rem = payload["remissao"]
            art_exp = int(rem["artigo"])
            dec_cit = decode_citation_strict(str(cit_ev["trecho_exato"]))
            if dec_cit is None or dec_cit["artigo"] != art_exp or dec_cit["paragrafo"] != int(rem["paragrafo"]):
                raise ValueError(f"Verified claim {item_id} citation quote does not decode to expected article")
            if decode_article_header_strict(str(art_ev["trecho_exato"])) != art_exp:
                raise ValueError(f"Verified claim {item_id} baseline article header does not match {art_exp}")
            dec_rev = decode_repeal_clause_strict(str(rev_ev["trecho_exato"]))
            if dec_rev is None or dec_rev["artigo"] != art_exp:
                raise ValueError(f"Verified claim {item_id} article repeal quote does not match {art_exp}")
        elif cat == "quorum_insuficiente":
            _require_catalog_group(by_papel, "cat_norma", item_id)
            vote_ev = _require_role(by_papel, "votacao_sapl", item_id)
            cfg_ev = _require_role(by_papel, "config_quorum", item_id)
            if vote_ev.get("tipo_fonte") != "votacao_sapl" or "?id=" not in str(vote_ev.get("snapshot") or ""):
                raise ValueError(f"Verified claim {item_id} votacao_sapl must have a unique positive vote id locator")
            if cfg_ev.get("tipo_fonte") != "config_quorum":
                raise ValueError(f"Verified claim {item_id} config_quorum has wrong tipo_fonte")
            if payload.get("regra") not in ("maioriaAbsoluta", "doisTercos"):
                raise ValueError(f"Verified claim {item_id} has invalid quorum rule {payload.get('regra')!r}")
            if int(payload.get("membros") or 0) <= 0 or int(payload.get("limiar") or 0) <= 0:
                raise ValueError(f"Verified claim {item_id} has invalid membros/limiar")
            if int(payload.get("materia_id") or 0) <= 0 or int(payload.get("votacao_id") or 0) <= 0:
                raise ValueError(f"Verified claim {item_id} requires positive materia_id and votacao_id")
    elif cat == "remissao_dispositivo_duplicado":
        by_papel = _index_verified_evidences(evidencias, item_id)
        cit_ev = _require_role(by_papel, "remissao_origem", item_id)
        alvo_ev = _require_role(by_papel, "recorte_estrutural", item_id)
        _check_ev_kind(cit_ev, "texto_extraido", "", item_id)
        _check_ev_kind(alvo_ev, "texto_extraido", "", item_id)
        modo = str(payload.get("modo") or "")
        if modo not in ("interna_explicita", "interna_nomeada", "externa"):
            raise ValueError(f"Verified claim {item_id} has invalid modo {modo!r}")
        caminho = payload.get("caminho")
        if not isinstance(caminho, dict):
            raise ValueError(f"Verified claim {item_id} is missing caminho dict")
        art = int(caminho.get("artigo", 0))
        par = int(caminho.get("paragrafo", 0))
        inc = int(caminho.get("inciso", 0))
        ali = int(caminho.get("alinea", 0))
        pos1 = payload.get("pos1")
        pos2 = payload.get("pos2")
        if type(pos1) is not int or type(pos2) is not int or not (0 <= pos1 < pos2):
            raise ValueError(f"Verified claim {item_id} has invalid target positions ({pos1!r}, {pos2!r})")
        dec_cit = decode_device_citation_strict(str(cit_ev["trecho_exato"]))
        if (
            dec_cit is None
            or dec_cit["artigo"] != art
            or dec_cit["paragrafo"] != par
            or dec_cit["inciso"] != inc
            or dec_cit["alinea"] != ali
        ):
            raise ValueError(f"Verified claim {item_id} citation quote does not decode to expected caminho")
        if modo == "interna_explicita":
            if dec_cit["modo"] != "interna_explicita":
                raise ValueError(f"Verified claim {item_id} expected interna_explicita citation")
            if (
                cit_ev.get("source_id") != alvo_ev.get("source_id")
                or str(cit_ev.get("urn") or "") != str(alvo_ev.get("urn") or "")
                or str(cit_ev.get("snapshot") or "") != str(alvo_ev.get("snapshot") or "")
                or str(cit_ev.get("sha256") or "") != str(alvo_ev.get("sha256") or "")
                or not str(cit_ev.get("sha256") or "")
            ):
                raise ValueError(f"Verified claim {item_id} internal citation/target identity mismatch")
        else:
            if dec_cit["modo"] != "nomeada":
                raise ValueError(f"Verified claim {item_id} expected named citation for modo {modo!r}")
            _require_catalog_group(by_papel, "cat_origem", item_id)
            _require_catalog_group(by_papel, "cat_alvo", item_id)
            if modo == "interna_nomeada":
                if (
                    cit_ev.get("source_id") != alvo_ev.get("source_id")
                    or str(cit_ev.get("urn") or "") != str(alvo_ev.get("urn") or "")
                    or str(cit_ev.get("snapshot") or "") != str(alvo_ev.get("snapshot") or "")
                    or str(cit_ev.get("sha256") or "") != str(alvo_ev.get("sha256") or "")
                ):
                    raise ValueError(f"Verified claim {item_id} interna_nomeada identity mismatch")
            else:
                if (
                    cit_ev.get("source_id") == alvo_ev.get("source_id")
                    or str(cit_ev.get("urn") or "") == str(alvo_ev.get("urn") or "")
                ):
                    raise ValueError(f"Verified claim {item_id} externa requires distinct source and target")
        if not verify_remissao_dispositivo_duplicado_alvo_strict(
            str(alvo_ev["trecho_exato"]),
            {"artigo": art, "paragrafo": par, "inciso": inc, "alinea": ali},
            pos1,
            pos2,
        ):
            raise ValueError(f"Verified claim {item_id} failed strict target duplicate witness verification")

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
            raise ValueError(f"Teorema duplicado ou vazio: {thm!r} (achado {item.get('id', '?')})")
        seen.add(thm)
        payload = item["payload"]
        extracao, evidencias = _validate_item_evidence(item)
        comment = " ".join(f"{item['norma_origem']} | {extracao} | {item['detalhe']}".split())
        lines.append(f"-- {comment}")

        if extracao == "verificada_no_kernel":
            by_papel = {str(ev["papel"]): ev for ev in evidencias}
            if cat == "data_impossivel":
                ev_lit = _fonte_trecho_lit(evidencias[0])
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.DataExtraidaConfere {thm}_evidencia "
                    f"{payload['dia']} {payload['mes']} {payload['ano']} := by decide +kernel"
                )
            elif cat == "publicacao_anterior_sancao":
                ev_sancao = _find_unique_ev(evidencias, "metadado_sancao", item["id"])
                ev_pub = _find_unique_ev(evidencias, "metadado_publicacao", item["id"])
                lines.append(
                    f"def {thm}_evidencia_sancao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_sancao)}"
                )
                lines.append(
                    f"def {thm}_evidencia_publicacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_pub)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.PublicacaoAnteriorSancaoExtraidaConfere "
                    f"{thm}_evidencia_sancao {thm}_evidencia_publicacao "
                    f"{payload['data_sancao']} {payload['data_publicacao']} := by decide +kernel"
                )
            elif cat == "vigencia_anterior_sancao":
                ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item["id"])
                ev_ass = _find_unique_ev(evidencias, "data_assinatura_texto", item["id"])
                ev_san = _find_unique_ev(evidencias, "data_sancao_catalogo", item["id"])
                retro = "true" if payload["declara_retroatividade"] else "false"
                lines.append(
                    f"def {thm}_evidencia_vigencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_vig)}"
                )
                lines.append(
                    f"def {thm}_evidencia_assinatura : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_ass)}"
                )
                lines.append(
                    f"def {thm}_evidencia_sancao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_san)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.VigenciaAnteriorSancaoExtraidaConfere "
                    f"{thm}_evidencia_vigencia {thm}_evidencia_assinatura {thm}_evidencia_sancao "
                    f"⟨{payload['data_vigencia']}, {payload['data_sancao_catalogo']}, "
                    f"{payload['data_assinatura_texto']}, {retro}⟩ := by decide +kernel"
                )
            elif cat == "prazo_vencido_na_publicacao":
                ev_prazo = _find_unique_ev(evidencias, "prazo_citado", item["id"])
                ev_pub = _find_unique_ev(evidencias, "data_publicacao", item["id"])
                lines.append(
                    f"def {thm}_evidencia_prazo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_prazo)}"
                )
                lines.append(
                    f"def {thm}_evidencia_publicacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_pub)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.PrazoVencidoExtraidoConfere "
                    f"{thm}_evidencia_prazo {thm}_evidencia_publicacao "
                    f"{payload['prazo']} {payload['publicacao']} := by decide +kernel"
                )
            elif cat == "numeral_extenso_divergente":
                ev_num = _find_unique_ev(evidencias, "numeral_extenso", item["id"])
                data_evs = [ev for ev in evidencias if ev.get("papel") == "data_norma"]
                lines.append(
                    f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_num)}"
                )
                if data_evs:
                    lines.append(
                        f"def {thm}_evidencia_data : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(data_evs[0])}"
                    )
                    ev_data_arg = f"(some {thm}_evidencia_data)"
                else:
                    ev_data_arg = "none"
                if payload["unidade"] == "centavos":
                    unidade_arg = f"(.centavos {_MOEDA_LEAN[payload.get('moeda')]})"
                else:
                    unidade_arg = ".centesimosPercentuais"
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
                    f"{thm}_evidencia {ev_data_arg} {unidade_arg} "
                    f"{payload['numerico']} {payload['por_extenso']} := by decide +kernel"
                )
            elif cat == "credito_adicional_soma_incorreta":
                ev_bloco = _find_unique_ev(evidencias, "bloco_credito", item["id"])
                ps = ", ".join(str(x) for x in payload["parcelas"])
                lines.append(
                    f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_bloco)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere "
                    f"{thm}_evidencia {payload['declarado']} [{ps}] := by decide +kernel"
                )
            elif cat == "multa_faixa_invertida":
                ev_faixa = _find_unique_ev(evidencias, "faixa_multa", item["id"])
                unit_lean = _UNIDADE_MULTA_LEAN[payload["unit"]]
                lines.append(
                    f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_faixa)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.FaixaMultaInvertidaExtraidaConfere "
                    f"{thm}_evidencia {payload['min_value']} {payload['max_value']} {unit_lean} "
                    f":= by decide +kernel"
                )
            elif cat == "formatacao_artigo_lc95":
                art_lit = _fonte_trecho_lit(evidencias[0])
                sancao_lit = _fonte_trecho_lit(evidencias[1])
                pref = "true" if payload["usa_prefixo_art"] else "false"
                ordi = "true" if payload["usa_ordinal"] else "false"
                lines.append(f"def {thm}_cabecalho : BrLaw.Evidencia.FonteTrecho := {art_lit}")
                lines.append(f"def {thm}_sancao : BrLaw.Evidencia.FonteTrecho := {sancao_lit}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.ArtigoFormatacaoLC95Confere "
                    f"{thm}_cabecalho {thm}_sancao "
                    f"{payload['numero']} {pref} {ordi} {payload['data_sancao']} := by decide +kernel"
                )
            elif cat == "clausula_revogacao_generica":
                ev_clausula = _find_unique_ev(evidencias, "clausula_revogacao_generica", item["id"])
                ev_data = _find_unique_ev(evidencias, "data_norma", item["id"])
                lines.append(
                    f"def {thm}_clausula : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_clausula)}"
                )
                lines.append(
                    f"def {thm}_data : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_data)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.ClausulaRevogacaoGenericaConfere "
                    f"{thm}_clausula {thm}_data {int(payload['data_norma'])} := by decide +kernel"
                )
            elif cat == "anterioridade_e_irretroatividade_tributaria":
                ev_trib = _find_unique_ev(evidencias, "clausula_tributaria", item["id"])
                ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item["id"])
                ev_pub = _find_unique_ev(evidencias, "data_publicacao", item["id"])
                py, pm, pd = payload["publicacao"]
                ey, em, ed = payload["efeitos"]
                especie = payload["especie"]
                onera = "true" if payload.get("onera_contribuinte", True) else "false"
                lines.append(
                    f"def {thm}_tributo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_trib)}"
                )
                lines.append(
                    f"def {thm}_vigencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_vig)}"
                )
                lines.append(
                    f"def {thm}_publicacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_pub)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.AnterioridadeTributariaConfere "
                    f"{thm}_tributo {thm}_vigencia {thm}_publicacao "
                    f"⟨BrLaw.Regras.Data.mk {py} {pm} {pd}, BrLaw.Regras.Data.mk {ey} {em} {ed}, "
                    f".{especie}, {onera}⟩ := by decide +kernel"
                )
            elif cat == "despesa_pessoal_periodo_eleitoral_lrf":
                ev_sancao = _find_unique_ev(evidencias, "formula_sancao", item["id"])
                ev_data = _find_unique_ev(evidencias, "data_norma", item["id"])
                ev_valor_novo = _find_unique_ev(evidencias, "valor_novo", item["id"])
                ev_valor_ant = _find_unique_ev(evidencias, "valor_anterior", item["id"])
                ev_data_ant = _find_unique_ev(evidencias, "data_norma_anterior", item["id"])
                eff_evs = [ev for ev in evidencias if ev.get("papel") == "data_eficacia"]
                lines.append(
                    f"def {thm}_sancao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_sancao)}"
                )
                lines.append(
                    f"def {thm}_data : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_data)}"
                )
                lines.append(
                    f"def {thm}_valor_novo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_valor_novo)}"
                )
                lines.append(
                    f"def {thm}_valor_ant : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_valor_ant)}"
                )
                lines.append(
                    f"def {thm}_data_ant : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_data_ant)}"
                )
                if eff_evs:
                    lines.append(
                        f"def {thm}_eficacia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(eff_evs[0])}"
                    )
                    eff_arg = f"(some {thm}_eficacia)"
                else:
                    eff_arg = "none"
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.DespesaPessoalPeriodoEleitoralLrfConfere "
                    f"{thm}_sancao {thm}_data {thm}_valor_novo {thm}_valor_ant {thm}_data_ant {eff_arg} "
                    f"{int(payload['data_sancao'])} {int(payload['data_norma_anterior'])} "
                    f"{int(payload['data_eficacia'])} "
                    f"{int(payload['valor_anterior'])} {int(payload['valor_novo'])} := by decide +kernel"
                )
            elif cat == "vinculacao_salario_minimo":
                ev_clausula = _find_unique_ev(evidencias, "clausula_vinculacao_salario_minimo", item["id"])
                ev_data = _find_unique_ev(evidencias, "data_norma", item["id"])
                lines.append(
                    f"def {thm}_clausula : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_clausula)}"
                )
                lines.append(
                    f"def {thm}_data : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_data)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.VinculacaoSalarioMinimoConfere "
                    f"{thm}_clausula {thm}_data "
                    f"⟨{int(payload['data_norma'])}, .{payload['uso']}, {int(payload['multiplicador_bps'])}⟩ := by decide +kernel"
                )
            elif cat == "anexo_normativo_ausente":
                ev_ref = _find_unique_ev(evidencias, "referencia_anexo", item["id"])
                ev_fecho = _find_unique_ev(evidencias, "fecho_norma", item["id"])
                refs_lit = ", ".join(
                    f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_referenciados"]
                )
                pres_lit = ", ".join(
                    f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_presentes"]
                )
                anexo_lit = _escape_lean_str(str(payload["anexo"]))
                lines.append(
                    f"def {thm}_ref : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_ref)}"
                )
                lines.append(
                    f"def {thm}_fecho : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_fecho)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.AnexoNormativoAusenteConfere "
                    f'{thm}_ref {thm}_fecho [{refs_lit}] [{pres_lit}] "{anexo_lit}" := by decide +kernel'
                )
            elif cat == "delegacao_decreto_reserva_legal":
                ev_clausula = _find_unique_ev(evidencias, "clausula_delegacao_decreto", item["id"])
                mat = payload["materia"]
                inst = payload["instrumento"]
                lim = "true" if payload["possui_limite_inflacao_ou_faixa_legal"] else "false"
                lines.append(
                    f"def {thm}_clausula : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_clausula)}"
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere "
                    f"{thm}_clausula {{ materia := .{mat}, instrumento := .{inst}, "
                    f"possuiLimiteInflacaoOuFaixaLegal := {lim} }} := by decide +kernel"
                )
            elif cat == "comando_alterador_divergente":
                ev_cmd = _find_unique_ev(evidencias, "comando_alterador_divergente", item["id"])
                txt_cmd = _escape_lean_str(str(payload["texto_comando"]))
                txt_trans = _escape_lean_str(str(payload["texto_transcrito"]))
                lines.append(
                    f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_cmd)}"
                )
                lines.append(
                    f"def {thm}_comando : BrLaw.Regras.ComandoAlterador := "
                    f"{{ artComando := {int(payload['art_comando'])}, "
                    f"artTranscrito := {int(payload['art_transcrito'])}, "
                    f'textoComando := "{txt_cmd}", '
                    f'textoTranscrito := "{txt_trans}" }}'
                )
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.ComandoAlteradorDivergenteConfere "
                    f"{thm}_evidencia {thm}_comando := by decide +kernel"
                )
            elif cat == "palavra_repetida":
                ev_lit = _fonte_trecho_lit(evidencias[0])
                p1 = _escape_lean_str(str(payload["palavras"][0]))
                p2 = _escape_lean_str(str(payload["palavras"][1]))
                lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
                lines.append(
                    f'theorem {thm} : BrLaw.Evidencia.PalavraRepetidaExtraidaConfere {thm}_evidencia '
                    f'"{p1}" "{p2}" := by decide +kernel'
                )
            elif cat in _DUP_CATEGORY_TIPO:
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                tipo = _DUP_CATEGORY_TIPO[cat]
                dups = ", ".join(str(int(d)) for d in payload["duplicados"])
                _emit_recorte_theorem(
                    lines,
                    thm,
                    recorte,
                    f"BrLaw.Evidencia.DuplicadoExtraidoConfere {thm}_evidencia .{tipo} [{dups}]",
                    "duplicadoExtraidoConfere_of_partes",
                )
            elif cat in _SALTO_CATEGORY_TIPO:
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                tipo = _SALTO_CATEGORY_TIPO[cat]
                _emit_recorte_theorem(
                    lines,
                    thm,
                    recorte,
                    f"BrLaw.Evidencia.SaltoExtraidoConfere {thm}_evidencia .{tipo} "
                    f"{int(payload['anterior'])} {int(payload['posterior'])}",
                    "saltoExtraidoConfere_of_partes",
                )
            elif cat == "paragrafo_unico_com_numerado":
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                ps = ", ".join(str(int(p)) for p in payload["paragrafos"])
                _emit_recorte_theorem(
                    lines,
                    thm,
                    recorte,
                    f"BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere {thm}_evidencia [{ps}]",
                    "coexistenciaParagrafoUnicoConfere_of_partes",
                )
            elif cat == "paragrafo_unico_numerado":
                recorte = _find_recorte_evidence(evidencias, item, item["id"])
                _emit_recorte_theorem(
                    lines,
                    thm,
                    recorte,
                    f"BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere {thm}_evidencia {int(item['artigo'])}",
                    "paragrafoUnicoNumeradoConfere_of_partes",
                )
            elif cat == "remissao_norma_revogada":
                rem = payload["remissao"]
                base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
                res_lean = _resultado_temporal_lean(str(payload["resultado_temporal"]), item["id"])
                lines.append(f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}")
                lines.append(f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}")
                lines.append(f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}")
                lines.append(f"def {thm}_revogacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['revogacao_alvo'])}")
                lines.append(f"def {thm}_cat_rev : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_revogadora')}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.RemissaoNormaRevogadaConfere "
                    f"{thm}_citacao {thm}_cat_orig {thm}_cat_alvo {thm}_revogacao {thm}_cat_rev "
                    f"{base_lean} {int(payload['data_corte'])} {int(rem['artigo'])} {int(rem['paragrafo'])} "
                    f"{res_lean} := by decide +kernel"
                )
            elif cat == "remissao_futura":
                art_val = int(payload.get("artigo", item.get("artigo", 0)))
                par_val = int(payload.get("paragrafo", item.get("paragrafo", 0)))
                lines.append(f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}")
                lines.append(f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}")
                lines.append(f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.RemissaoFuturaConfere "
                    f"{thm}_citacao {thm}_cat_orig {thm}_cat_alvo "
                    f"{art_val} {par_val} {int(payload['data_origem'])} {int(payload['data_alvo'])} "
                    f":= by decide +kernel"
                )
            elif cat == "revogacao_duplicada":
                base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
                lines.append(f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}")
                lines.append(f"def {thm}_rev1 : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['primeira_revogacao'])}")
                lines.append(f"def {thm}_cat_rev1 : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_rev1')}")
                lines.append(f"def {thm}_rev2 : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['segunda_revogacao'])}")
                lines.append(f"def {thm}_cat_rev2 : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_rev2')}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.RevogacaoDuplicadaConfere "
                    f"{thm}_cat_alvo {thm}_rev1 {thm}_cat_rev1 {thm}_rev2 {thm}_cat_rev2 "
                    f"{base_lean} {int(payload['primeira'])} {int(payload['segunda'])} := by decide +kernel"
                )
            elif cat == "remissao_artigo_revogado":
                rem = payload["remissao"]
                base_lean = _base_data_lean(str(payload["base_data"]), item["id"])
                res_lean = _resultado_temporal_lean(str(payload["resultado_temporal"]), item["id"])
                lines.append(f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['remissao_origem'])}")
                lines.append(f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_origem')}")
                lines.append(f"def {thm}_art_alvo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['artigo_alvo_revogado'])}")
                lines.append(f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_alvo')}")
                lines.append(f"def {thm}_rev_art : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['revogacao_artigo_alvo'])}")
                lines.append(f"def {thm}_cat_rev : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_revogadora')}")
                lines.append(
                    f"theorem {thm} : BrLaw.Evidencia.RemissaoArtigoRevogadoConfere "
                    f"{thm}_citacao {thm}_cat_orig {thm}_art_alvo {thm}_cat_alvo {thm}_rev_art {thm}_cat_rev "
                    f"{base_lean} {int(payload['data_corte'])} {int(rem['artigo'])} {int(rem['paragrafo'])} "
                    f"{res_lean} := by decide +kernel"
                )
            elif cat == "quorum_insuficiente":
                lines.append(f"def {thm}_cat_norma : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_norma')}")
                lines.append(f"def {thm}_votacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['votacao_sapl'])}")
                lines.append(f"def {thm}_config : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['config_quorum'])}")
                lines.append(
                    f"theorem {thm} : BrLaw.Quorum.QuorumInsuficienteConfere "
                    f"{thm}_cat_norma {thm}_votacao {thm}_config "
                    f".{payload['regra']} {int(payload['membros'])} {int(payload['limiar'])} "
                    f"{int(payload['sim'])} {int(payload['nao'])} {int(payload['abstencoes'])} "
                    f"{int(payload['materia_id'])} {int(payload['votacao_id'])} := by decide +kernel"
                )
            elif cat == "remissao_dispositivo_duplicado":
                modo = str(payload["modo"])
                caminho = payload["caminho"]
                art = int(caminho["artigo"])
                par = int(caminho["paragrafo"])
                inc = int(caminho["inciso"])
                ali = int(caminho["alinea"])
                pos1 = int(payload["pos1"])
                pos2 = int(payload["pos2"])
                lines.append(
                    f"def {thm}_citacao : BrLaw.Evidencia.FonteTrecho := "
                    f"{_fonte_trecho_lit(by_papel['remissao_origem'])}"
                )
                if modo == "interna_explicita":
                    ctx_expr = ".internaExplicita"
                else:
                    lines.append(
                        f"def {thm}_cat_orig : BrLaw.Evidencia.EvidenciaCatalogo := "
                        f"{_evidencia_catalogo_lit(by_papel, 'cat_origem')}"
                    )
                    lines.append(
                        f"def {thm}_cat_alvo : BrLaw.Evidencia.EvidenciaCatalogo := "
                        f"{_evidencia_catalogo_lit(by_papel, 'cat_alvo')}"
                    )
                    ctor = "internaNomeada" if modo == "interna_nomeada" else "externa"
                    ctx_expr = f"(.{ctor} {thm}_cat_orig {thm}_cat_alvo)"
                caminho_lit = (
                    f"{{ artigo := {art}, paragrafo := {par}, inciso := {inc}, alinea := {ali} }}"
                )
                _emit_recorte_theorem(
                    lines,
                    thm,
                    by_papel["recorte_estrutural"],
                    f"BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere "
                    f"{thm}_citacao {thm}_evidencia {ctx_expr} {caminho_lit} {pos1} {pos2}",
                    "remissaoDispositivoDuplicadoConfere_of_partes",
                    extra_proof_args="(by decide +kernel) ",
                )
            else:
                raise ValueError(f"Unhandled verified category: {cat!r}")
            count += 1
        else:
            ev_list = ", ".join(_fonte_trecho_lit(ev) for ev in evidencias)
            lines.append(f"def {thm}_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ev_list}]")
            rule_prop: str | None = None
            if cat == "data_impossivel":
                rule_prop = (
                    f"BrLaw.Texto.dataValida {payload['dia']} {payload['mes']} {payload['ano']} = false"
                )
            elif cat == "prazo_vencido_na_publicacao":
                rule_prop = (
                    f"BrLaw.Texto.prazoVencidoNaPublicacao {payload['prazo']} {payload['publicacao']} = true"
                )
            elif cat == "palavra_repetida":
                ws = ", ".join(f'"{_escape_lean_str(w)}"' for w in payload["palavras"])
                rule_prop = f"BrLaw.Texto.palavrasRepetidas [{ws}] = [0]"
            elif cat == "numeracao_duplicada":
                xs = ", ".join(str(x) for x in payload["artigos_ordem"])
                dups_list = payload.get("duplicados") or []
                if not dups_list:
                    raise ValueError(
                        f"Fallback duplicate claim {item.get('id', '?')} has empty duplicados"
                    )
                dups = ", ".join(str(int(d)) for d in dups_list)
                rule_prop = f"BrLaw.todosDuplicados [{xs}] [{dups}] = true"
            elif cat in ("remissao_norma_revogada", "remissao_artigo_revogado", "remissao_artigo_inexistente"):
                rev = "true" if payload["revogada"] else "false"
                ver = "true" if payload["verificavel"] else "false"
                op = "true" if payload["anexos_opacos"] else "false"
                atree = _atree(payload["artigos"])
                rem = payload["remissao"]
                esp = payload["esperado"]
                lines.append(f"def {thm}_alvo : BrLaw.Norma :=")
                lines.append(
                    f"  {{ revogada := {rev}, artigos := {atree}, somenteOriginal := .leaf, "
                    f"anexos := .leaf, verificavel := {ver}, anexosOpacos := {op} }}"
                )
                rule_prop = (
                    f"BrLaw.avaliar {thm}_alvo "
                    f"⟨1, {rem['artigo']}, {rem['paragrafo']}, {rem['inciso']}⟩ = .{esp}"
                )
            elif cat == "hierarquia_normativa":
                rule_prop = f"BrLaw.Regras.podeAlterar .{payload['origem']} .{payload['alvo']} = false"
            elif cat == "paragrafo_unico_com_numerado":
                ps = ", ".join(str(x) for x in payload["paragrafos"])
                rule_prop = f"BrLaw.Regras.conflitoParagrafoUnico [{ps}] = true"
            elif cat == "revogacao_duplicada":
                rule_prop = f"BrLaw.Regras.revogacaoDuplicada {payload['primeira']} {payload['segunda']} = true"
            elif cat == "remissao_futura":
                rule_prop = f"BrLaw.Regras.remissaoFutura {payload['data_origem']} {payload['data_alvo']} = true"
            elif cat == "credito_adicional_soma_incorreta":
                ps = ", ".join(str(x) for x in payload["parcelas"])
                rule_prop = f"BrLaw.Regras.somaConfere {payload['declarado']} [{ps}] = false"
            elif cat == "credito_adicional_sem_fonte_ou_ilimitado":
                eh_loa = "true" if payload.get("eh_loa") else "false"
                eh_ext = "true" if payload.get("eh_extraordinario") else "false"
                teto = payload.get("teto_centavos")
                teto_lean = "none" if teto is None else f"(some {int(teto)})"
                fonte = payload.get("fonte")
                if fonte == "ausente":
                    fonte_lean = ".ausente"
                elif fonte == "delegadaDecreto":
                    fonte_lean = ".delegadaDecreto"
                elif fonte == "dotacaoGenerica":
                    fonte_lean = ".dotacaoGenerica"
                elif fonte == "art43Especificada":
                    cob_raw = payload.get("cobertura_centavos")
                    cob = 0 if cob_raw is None else int(cob_raw)
                    fonte_lean = f"(.art43Especificada {cob})"
                else:
                    raise ValueError(
                        f"FonteCredito desconhecida: {fonte!r} (achado {item.get('id', '?')})"
                    )
                rule_prop = (
                    f"BrLaw.Regras.creditoIlegal "
                    f"{{ ehLoa := {eh_loa}, ehExtraordinario := {eh_ext}, "
                    f"tetoCentavos := {teto_lean}, fonte := {fonte_lean} }}"
                )
            elif cat == "publicacao_anterior_sancao":
                rule_prop = (
                    f"BrLaw.Regras.publicacaoAnteriorSancao "
                    f"{payload['data_sancao']} {payload['data_publicacao']} = true"
                )
            elif cat == "vigencia_anterior_sancao":
                retro = "true" if payload["declara_retroatividade"] else "false"
                rule_prop = (
                    f"BrLaw.Regras.vigenciaAnteriorSancao "
                    f"⟨{payload['data_vigencia']}, {payload['data_sancao_catalogo']}, "
                    f"{payload['data_assinatura_texto']}, {retro}⟩ = true"
                )
            elif cat == "clausula_revogacao_generica":
                rule_prop = f"BrLaw.Regras.clausulaRevogacaoGenericaProibida {payload['data_norma']} = true"
            elif cat == "anterioridade_e_irretroatividade_tributaria":
                py, pm, pd = payload["publicacao"]
                ey, em, ed = payload["efeitos"]
                especie = payload["especie"]
                onera = "true" if payload.get("onera_contribuinte", True) else "false"
                rule_prop = (
                    f"BrLaw.Regras.violaAnterioridadeOuIrretroatividade "
                    f"⟨BrLaw.Regras.Data.mk {py} {pm} {pd}, BrLaw.Regras.Data.mk {ey} {em} {ed}, "
                    f".{especie}, {onera}⟩"
                )
            elif cat == "despesa_pessoal_periodo_eleitoral_lrf":
                rule_prop = (
                    f"BrLaw.Regras.violaLrfArt21 "
                    f"{{ dataSancao := {int(payload['data_sancao'])}, "
                    f"dataEficacia := {int(payload['data_eficacia'])}, "
                    f"valorAnterior := {int(payload['valor_anterior'])}, "
                    f"valorNovo := {int(payload['valor_novo'])} }} = true"
                )
            elif cat == "vinculacao_salario_minimo":
                rule_prop = (
                    f"BrLaw.Regras.violaVedacaoSalarioMinimo "
                    f"⟨{int(payload['data_norma'])}, .{payload['uso']}, {int(payload['multiplicador_bps'])}⟩ = true"
                )
            elif cat == "anexo_normativo_ausente":
                refs_lit = ", ".join(
                    f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_referenciados"]
                )
                pres_lit = ", ".join(
                    f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_presentes"]
                )
                anexo_lit = _escape_lean_str(str(payload["anexo"]))
                rule_prop = (
                    "BrLaw.Regras.anexoAusente "
                    f"{{ textoCompleto := true, anexosReferenciados := [{refs_lit}], "
                    f'anexosPresentes := [{pres_lit}] }} "{anexo_lit}"'
                )
            elif cat == "delegacao_decreto_reserva_legal":
                mat = payload["materia"]
                inst = payload["instrumento"]
                lim = "true" if payload["possui_limite_inflacao_ou_faixa_legal"] else "false"
                rule_prop = (
                    f"BrLaw.Regras.violaReservaLegal {{ materia := .{mat}, instrumento := .{inst}, "
                    f"possuiLimiteInflacaoOuFaixaLegal := {lim} }}"
                )
            elif cat == "comando_alterador_divergente":
                txt_cmd = _escape_lean_str(str(payload["texto_comando"]))
                txt_trans = _escape_lean_str(str(payload["texto_transcrito"]))
                rule_prop = (
                    f"BrLaw.Regras.comandoDivergente "
                    f"{{ artComando := {int(payload['art_comando'])}, "
                    f"artTranscrito := {int(payload['art_transcrito'])}, "
                    f'textoComando := "{txt_cmd}", '
                    f'textoTranscrito := "{txt_trans}" }}'
                )
            elif cat == "formatacao_artigo_lc95":
                pref = "true" if payload["usa_prefixo_art"] else "false"
                ordi = "true" if payload["usa_ordinal"] else "false"
                rule_prop = f"BrLaw.Regras.formatacaoArtigoLC95Valida {payload['numero']} {pref} {ordi} = false"
            elif cat == "paragrafo_unico_numerado":
                ativos = ", ".join(str(x) for x in payload["ativos"])
                revs = ", ".join(str(x) for x in payload["revogados"])
                rule_prop = f"BrLaw.Regras.paragrafoNumeradoIsolado [{ativos}] [{revs}] = true"
            elif cat in ("paragrafo_duplicado", "inciso_duplicado", "alinea_duplicada"):
                xs = ", ".join(str(x) for x in payload["sequencia"])
                dups_list = payload.get("duplicados") or []
                if not dups_list:
                    raise ValueError(
                        f"Fallback duplicate claim {item.get('id', '?')} has empty duplicados"
                    )
                dups = ", ".join(str(int(d)) for d in dups_list)
                rule_prop = f"BrLaw.todosDuplicados [{xs}] [{dups}] = true"
            elif cat in (
                "salto_numeracao_artigo",
                "salto_numeracao_paragrafo",
                "salto_numeracao_inciso",
                "salto_numeracao_alinea",
            ):
                xs = ", ".join(str(x) for x in payload["sequencia"])
                ant = payload["anterior"]
                post = payload["posterior"]
                rule_prop = f"(BrLaw.saltos [{xs}]).contains ({ant}, {post}) = true"
            elif cat == "numeral_extenso_divergente":
                rule_prop = f"({payload['numerico']} : Nat) ≠ {payload['por_extenso']}"
            elif cat == "quorum_insuficiente":
                rule_prop = (
                    f"BrLaw.Quorum.avaliar .{payload['regra']} "
                    f"(some {payload['membros']}) "
                    f"(some ⟨{payload['sim']}, {payload['nao']}, {payload['abstencoes']}⟩) "
                    f"= .insuficiente"
                )
            elif cat == "multa_faixa_invertida":
                rule_prop = f"BrLaw.Regras.faixaOrdenada {payload['min_value']} {payload['max_value']} = false"
            elif cat == "multa_faixas_incompativeis":
                rule_prop = (
                    f"BrLaw.Regras.faixasCompativeis "
                    f"{payload['lo1']} {payload['hi1']} {payload['lo2']} {payload['hi2']} = false"
                )
            elif cat == "colisao_normativa_simultanea":
                a = payload["a"]
                b = payload["b"]
                a_rev = "true" if a["revoga_outra"] else "false"
                b_rev = "true" if b["revoga_outra"] else "false"
                a_disp = _escape_lean_str(str(a["dispositivo"]))
                b_disp = _escape_lean_str(str(b["dispositivo"]))
                a_lit = (
                    f'⟨{int(a["norma_id"])}, {int(a["data_vigencia"])}, {int(a["alvo_id"])}, '
                    f'"{a_disp}", .{a["op"]}, {a_rev}⟩'
                )
                b_lit = (
                    f'⟨{int(b["norma_id"])}, {int(b["data_vigencia"])}, {int(b["alvo_id"])}, '
                    f'"{b_disp}", .{b["op"]}, {b_rev}⟩'
                )
                pred = (
                    "BrLaw.Regras.autocontradicaoMesmoAto"
                    if payload.get("modo") == "mesmo_ato"
                    else "BrLaw.Regras.colisaoMesmaData"
                )
                rule_prop = f"{pred} {a_lit} {b_lit} = true"
            else:
                raise ValueError(
                    f"Categoria desconhecida para geração Lean: {cat!r} (achado {item.get('id', '?')})"
                )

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
        r for r in fine_audit.get("ranges", []) if r.get("operative") and r.get("ordered")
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
    def split(name: str, bucket: list[dict], depth: int) -> Iterator[tuple[str, list[dict]]]:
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
            raise ValueError(f"Teorema duplicado ou vazio: {thm!r} (achado {item.get('id', '?')})")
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
        raise ValueError(f"Contagem de teoremas gerados ({total}) difere dos achados ({len(achados)})")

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
        if old.stem not in modules and (suffix in ("", "Faixas") or suffix.isdigit() or suffix.startswith("_")):
            old.unlink()

    for mod, content in rendered_modules:
        _write_if_changed(out_dir / f"{mod}.lean", content)

    root_file = repo_root / "BrLaw" / "Achados.lean"
    _write_if_changed(root_file, root_content)
    return total
