"""Shared Lean literal rendering and evidence validation helpers for category handlers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from scripts.analyze import trace_recorte_partes_strict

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

_MAX_LEAN_STR_CHUNK_BYTES = 192
_CHUNKABLE_EVIDENCE_ROLES = frozenset(
    {"recorte_estrutural", "bloco_credito", "fecho_norma"}
)
_CAT_REQUIRED_FIELDS = ("source_id", "urn", "tipo_sigla", "numero", "ano", "data")


@dataclass(frozen=True)
class CategoryHandler:
    """Validation and Lean rendering hooks for a finding category."""

    validate_verified: Callable[[dict, dict, list[dict], str], None] | None = None
    render_verified: (
        Callable[[list[str], dict, str, dict, list[dict], dict[str, dict]], None] | None
    ) = None
    render_unverified: Callable[[list[str], dict, str, dict], str] | None = None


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


def _chunk_lean_text(
    text: str, max_bytes: int = _MAX_LEAN_STR_CHUNK_BYTES
) -> list[str]:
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
        raise ValueError(
            f"Invalid evidence lines: linha_inicio={linha_inicio}, linha_fim={linha_fim}"
        )
    papel = str(ev["papel"])
    trecho = str(ev["trecho_exato"])
    ponteiro = _escape_lean_str(str(ev.get("ponteiro_json") or ""))
    if partes_refs is not None:
        partes_lit = ", ".join(partes_refs)
        trecho_fields = 'trechoExato := "", '
        partes_suffix = f", trechoPartes := [{partes_lit}]"
    elif (
        papel in _CHUNKABLE_EVIDENCE_ROLES
        and len(trecho.encode("utf-8")) > _MAX_LEAN_STR_CHUNK_BYTES
    ):
        partes = _chunk_lean_text(trecho)
        partes_lit = ", ".join(f'"{_escape_lean_str(p)}"' for p in partes)
        trecho_fields = 'trechoExato := "", '
        partes_suffix = f", trechoPartes := [{partes_lit}]"
    else:
        trecho_fields = f'trechoExato := "{_escape_lean_str(trecho)}", '
        partes_suffix = ""
    return (
        f'{{ papel := "{_escape_lean_str(papel)}", '
        f"tipoFonte := {_tipo_fonte_lean(str(ev['tipo_fonte']))}, "
        f'urn := "{_escape_lean_str(str(ev["urn"]))}", '
        f"sourceId := {int(ev['source_id'])}, "
        f'snapshot := "{_escape_lean_str(str(ev["snapshot"]))}", '
        f'sha256 := "{_escape_lean_str(str(ev["sha256"]))}", '
        f"{trecho_fields}"
        f"inicio := {inicio}, fim := {fim}, "
        f"linhaInicio := {linha_inicio}, linhaFim := {linha_fim}, "
        f'ponteiroJson := "{ponteiro}"{partes_suffix} }}'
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


def _lean_linha_rev_pair_lit(
    pair: tuple[tuple[str, str | None, int, bool], bool],
) -> str:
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
            lines.append(
                f"private def {frag_ref} : List Char := {_lean_char_list_lit(frag_rev)}"
            )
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
        scan_chain = f"(BrLaw.Evidencia.escanearPartes_cons_nonempty {thm}_p{idx} (by decide) {scan_chain})"

    lines.append(
        f"theorem {thm} : {prop_expr} := by\n"
        f"  have hScan := {scan_chain}\n"
        f"  exact BrLaw.Evidencia.{of_partes_lemma}\n"
        f"    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)\n"
        f"    hScan.1 {thm}_fim {extra_proof_args}(by decide +kernel)"
    )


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
            raise ValueError(
                f"Verified claim {item_id} has incomplete source evidence ({papel!r})"
            )
        if papel in by_papel:
            raise ValueError(
                f"Verified claim {item_id} has duplicate evidence role {papel!r}"
            )
        by_papel[papel] = ev
    return by_papel


def _require_role(by_papel: dict[str, dict], papel: str, item_id: str) -> dict:
    if papel not in by_papel:
        raise ValueError(
            f"Verified claim {item_id} is missing required evidence role {papel!r}"
        )
    return by_papel[papel]


def _require_catalog_group(
    by_papel: dict[str, dict], prefix: str, item_id: str
) -> None:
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
    raise ValueError(
        f"Verified claim {item_id} has non-verifiable resultado_temporal: {res!r}"
    )


def _validate_text_source_locator(
    ev: dict, item: dict, item_id: str, label: str
) -> None:
    quote = str(ev.get("trecho_exato") or "")
    digest = str(ev.get("sha256") or "")
    urn = str(ev.get("urn") or "")
    snapshot = str(ev.get("snapshot") or "")
    sid = ev.get("source_id")
    if not quote or not urn or not snapshot:
        raise ValueError(
            f"Verified claim {item_id} has incomplete {label} source evidence"
        )
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError(
            f"Verified claim {item_id} has invalid {label} sha256: {digest!r}"
        )
    if type(sid) is not int or sid <= 0:
        raise ValueError(
            f"Verified claim {item_id} has invalid {label} source_id: {sid!r}"
        )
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
    if (
        type(inicio) is not int
        or type(fim) is not int
        or inicio < 0
        or fim - inicio != len(quote)
    ):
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
        ev
        for ev in evidencias
        if ev is not recorte and ev.get("tipo_fonte") == "texto_extraido"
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
            raise ValueError(
                f"Verified claim {item_id} has incomplete source evidence ({field})"
            )


def _find_unique_ev(evidencias: list[dict], papel: str, item_id: str) -> dict:
    matches = [ev for ev in evidencias if ev.get("papel") == papel]
    if len(matches) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected exactly 1 evidence with papel={papel!r}, got {len(matches)}"
        )
    return matches[0]


def _check_ev_kind(
    ev: dict, expected_tipo: str, expected_pointer: str, item_id: str
) -> None:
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


def _check_same_source(
    ev_a: dict, ev_b: dict, same_catalog: bool, item_id: str
) -> None:
    if str(ev_a.get("urn") or "") != str(ev_b.get("urn") or "") or int(
        ev_a.get("source_id", -1)
    ) != int(ev_b.get("source_id", -2)):
        raise ValueError(
            f"Verified claim {item_id} mixes evidence from different sources"
        )
    if same_catalog and (
        str(ev_a.get("snapshot") or "") != str(ev_b.get("snapshot") or "")
        or str(ev_a.get("sha256") or "") != str(ev_b.get("sha256") or "")
    ):
        raise ValueError(
            f"Verified claim {item_id} mixes catalog evidence with different snapshot/sha256"
        )
