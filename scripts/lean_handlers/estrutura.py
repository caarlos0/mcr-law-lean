"""Lean category handlers for the Estrutura family (BrLaw.Evidencia.Estrutura)."""

from __future__ import annotations

from scripts.analyze import (
    verify_coexistencia_paragrafo_unico_strict,
    verify_comando_alterador_divergente_strict,
    verify_duplicado_recorte_strict,
    verify_paragrafo_unico_numerado_strict,
    verify_salto_recorte_strict,
)
from scripts.lean_handlers.common import (
    _DUP_CATEGORY_TIPO,
    _SALTO_CATEGORY_TIPO,
    CategoryHandler,
    _check_ev_kind,
    _emit_recorte_theorem,
    _escape_lean_str,
    _find_recorte_evidence,
    _find_unique_ev,
    _fonte_trecho_lit,
    _validate_text_source_locator,
)


def _validate_comando_alterador_divergente(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}"
        )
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
        raise ValueError(
            f"Verified claim {item_id} has invalid comando_alterador_divergente payload"
        )
    if not verify_comando_alterador_divergente_strict(
        str(ev_cmd["trecho_exato"]), art_cmd, art_trans, txt_cmd, txt_trans
    ):
        raise ValueError(
            f"Verified claim {item_id} comando_alterador_divergente evidence failed strict verification"
        )


def _render_verified_comando_alterador_divergente(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_comando_alterador_divergente(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    txt_cmd = _escape_lean_str(str(payload["texto_comando"]))
    txt_trans = _escape_lean_str(str(payload["texto_transcrito"]))
    return (
        f"BrLaw.Regras.comandoDivergente "
        f"{{ artComando := {int(payload['art_comando'])}, "
        f"artTranscrito := {int(payload['art_transcrito'])}, "
        f'textoComando := "{txt_cmd}", '
        f'textoTranscrito := "{txt_trans}" }}'
    )


def _validate_duplicado(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    cat = item["categoria"]
    recorte = _find_recorte_evidence(evidencias, item, item_id)
    tipo = _DUP_CATEGORY_TIPO[cat]
    dups = [int(d) for d in payload.get("duplicados") or []]
    if not verify_duplicado_recorte_strict(str(recorte["trecho_exato"]), tipo, dups):
        raise ValueError(
            f"Verified duplicate claim {item_id} ({cat}) failed strict structural verification for {dups}"
        )


def _render_verified_duplicado(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    recorte = _find_recorte_evidence(evidencias, item, item["id"])
    tipo = _DUP_CATEGORY_TIPO[item["categoria"]]
    dups = ", ".join(str(int(d)) for d in payload["duplicados"])
    _emit_recorte_theorem(
        lines,
        thm,
        recorte,
        f"BrLaw.Evidencia.DuplicadoExtraidoConfere {thm}_evidencia .{tipo} [{dups}]",
        "duplicadoExtraidoConfere_of_partes",
    )


def _render_unverified_numeracao_duplicada(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    xs = ", ".join(str(x) for x in payload["artigos_ordem"])
    dups_list = payload.get("duplicados") or []
    if not dups_list:
        raise ValueError(
            f"Fallback duplicate claim {item.get('id', '?')} has empty duplicados"
        )
    dups = ", ".join(str(int(d)) for d in dups_list)
    return f"BrLaw.todosDuplicados [{xs}] [{dups}] = true"


def _render_unverified_sub_duplicado(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    xs = ", ".join(str(x) for x in payload["sequencia"])
    dups_list = payload.get("duplicados") or []
    if not dups_list:
        raise ValueError(
            f"Fallback duplicate claim {item.get('id', '?')} has empty duplicados"
        )
    dups = ", ".join(str(int(d)) for d in dups_list)
    return f"BrLaw.todosDuplicados [{xs}] [{dups}] = true"


def _validate_salto(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    cat = item["categoria"]
    recorte = _find_recorte_evidence(evidencias, item, item_id)
    tipo = _SALTO_CATEGORY_TIPO[cat]
    ant = int(payload["anterior"])
    post = int(payload["posterior"])
    if not verify_salto_recorte_strict(str(recorte["trecho_exato"]), tipo, ant, post):
        raise ValueError(
            f"Verified gap claim {item_id} ({cat}) failed strict structural verification for ({ant}, {post})"
        )


def _render_verified_salto(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    recorte = _find_recorte_evidence(evidencias, item, item["id"])
    tipo = _SALTO_CATEGORY_TIPO[item["categoria"]]
    _emit_recorte_theorem(
        lines,
        thm,
        recorte,
        f"BrLaw.Evidencia.SaltoExtraidoConfere {thm}_evidencia .{tipo} "
        f"{int(payload['anterior'])} {int(payload['posterior'])}",
        "saltoExtraidoConfere_of_partes",
    )


def _render_unverified_salto(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    xs = ", ".join(str(x) for x in payload["sequencia"])
    ant = payload["anterior"]
    post = payload["posterior"]
    return f"(BrLaw.saltos [{xs}]).contains ({ant}, {post}) = true"


def _validate_paragrafo_unico_com_numerado(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    cat = item["categoria"]
    recorte = _find_recorte_evidence(evidencias, item, item_id)
    pars = [int(p) for p in payload.get("paragrafos") or []]
    if not verify_coexistencia_paragrafo_unico_strict(
        str(recorte["trecho_exato"]), pars
    ):
        raise ValueError(
            f"Verified claim {item_id} ({cat}) failed strict structural verification for {pars}"
        )


def _render_verified_paragrafo_unico_com_numerado(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    recorte = _find_recorte_evidence(evidencias, item, item["id"])
    ps = ", ".join(str(int(p)) for p in payload["paragrafos"])
    _emit_recorte_theorem(
        lines,
        thm,
        recorte,
        f"BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere {thm}_evidencia [{ps}]",
        "coexistenciaParagrafoUnicoConfere_of_partes",
    )


def _render_unverified_paragrafo_unico_com_numerado(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    ps = ", ".join(str(x) for x in payload["paragrafos"])
    return f"BrLaw.Regras.conflitoParagrafoUnico [{ps}] = true"


def _validate_paragrafo_unico_numerado(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    cat = item["categoria"]
    recorte = _find_recorte_evidence(evidencias, item, item_id)
    art = int(item["artigo"])
    if not verify_paragrafo_unico_numerado_strict(str(recorte["trecho_exato"]), art):
        raise ValueError(
            f"Verified claim {item_id} ({cat}) failed strict structural verification for artigo {art}"
        )


def _render_verified_paragrafo_unico_numerado(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    recorte = _find_recorte_evidence(evidencias, item, item["id"])
    _emit_recorte_theorem(
        lines,
        thm,
        recorte,
        f"BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere {thm}_evidencia {int(item['artigo'])}",
        "paragrafoUnicoNumeradoConfere_of_partes",
    )


def _render_unverified_paragrafo_unico_numerado(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    ativos = ", ".join(str(x) for x in payload["ativos"])
    revs = ", ".join(str(x) for x in payload["revogados"])
    return f"BrLaw.Regras.paragrafoNumeradoIsolado [{ativos}] [{revs}] = true"


HANDLERS: dict[str, CategoryHandler] = {
    "comando_alterador_divergente": CategoryHandler(
        validate_verified=_validate_comando_alterador_divergente,
        render_verified=_render_verified_comando_alterador_divergente,
        render_unverified=_render_unverified_comando_alterador_divergente,
    ),
    "paragrafo_unico_com_numerado": CategoryHandler(
        validate_verified=_validate_paragrafo_unico_com_numerado,
        render_verified=_render_verified_paragrafo_unico_com_numerado,
        render_unverified=_render_unverified_paragrafo_unico_com_numerado,
    ),
    "paragrafo_unico_numerado": CategoryHandler(
        validate_verified=_validate_paragrafo_unico_numerado,
        render_verified=_render_verified_paragrafo_unico_numerado,
        render_unverified=_render_unverified_paragrafo_unico_numerado,
    ),
    "numeracao_duplicada": CategoryHandler(
        validate_verified=_validate_duplicado,
        render_verified=_render_verified_duplicado,
        render_unverified=_render_unverified_numeracao_duplicada,
    ),
    **{
        cat: CategoryHandler(
            validate_verified=_validate_duplicado,
            render_verified=_render_verified_duplicado,
            render_unverified=_render_unverified_sub_duplicado,
        )
        for cat in ("paragrafo_duplicado", "inciso_duplicado", "alinea_duplicada")
    },
    **{
        cat: CategoryHandler(
            validate_verified=_validate_salto,
            render_verified=_render_verified_salto,
            render_unverified=_render_unverified_salto,
        )
        for cat in _SALTO_CATEGORY_TIPO
    },
}
