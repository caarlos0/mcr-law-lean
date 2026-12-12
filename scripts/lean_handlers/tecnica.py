"""Lean category handlers for the Tecnica family (BrLaw.Evidencia.Tecnica)."""

from __future__ import annotations

from scripts.analyze import (
    LC95_EFFECTIVE_DATE,
    decode_lc95_article_heading_strict,
    decode_sanction_date_strict,
    is_generic_repeal_clause_strict,
)
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_formatacao_artigo_lc95(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} requires exactly 2 evidence records, got {len(evidencias)}"
        )
    art_ev, data_ev = evidencias[0], evidencias[1]
    if (
        art_ev.get("papel") != "artigo_formatacao"
        or art_ev.get("tipo_fonte") != "texto_extraido"
    ):
        raise ValueError(
            f"Verified claim {item_id} has invalid heading evidence role/type"
        )
    if (
        data_ev.get("papel") != "metadado_sancao"
        or data_ev.get("tipo_fonte") != "catalogo_sapl"
        or data_ev.get("ponteiro_json") != "/data"
    ):
        raise ValueError(
            f"Verified claim {item_id} has invalid sanction metadata evidence"
        )
    art_quote = str(art_ev.get("trecho_exato") or "")
    art_digest = str(art_ev.get("sha256") or "")
    art_urn = str(art_ev.get("urn") or "")
    data_quote = str(data_ev.get("trecho_exato") or "")
    data_digest = str(data_ev.get("sha256") or "")
    data_urn = str(data_ev.get("urn") or "")
    if (
        not art_quote
        or not art_digest
        or not art_urn
        or not data_quote
        or not data_digest
        or not data_urn
    ):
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
    if (
        type(art_sid) is not int
        or type(data_sid) is not int
        or art_sid != data_sid
        or art_urn != data_urn
    ):
        raise ValueError(
            f"Verified claim {item_id} has mismatched source identity across evidence records"
        )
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
    valid_fmt = usa_prefixo_art and (
        (numero <= 9 and usa_ordinal) or (numero >= 10 and not usa_ordinal)
    )
    if valid_fmt:
        raise ValueError(
            f"Verified claim {item_id} payload {expected_head} does not violate LC 95 article formatting"
        )


def _render_verified_formatacao_artigo_lc95(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_formatacao_artigo_lc95(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    pref = "true" if payload["usa_prefixo_art"] else "false"
    ordi = "true" if payload["usa_ordinal"] else "false"
    return f"BrLaw.Regras.formatacaoArtigoLC95Valida {payload['numero']} {pref} {ordi} = false"


def _validate_clausula_revogacao_generica(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}"
        )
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


def _render_verified_clausula_revogacao_generica(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_clausula_revogacao_generica(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Regras.clausulaRevogacaoGenericaProibida {payload['data_norma']} = true"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "formatacao_artigo_lc95": CategoryHandler(
        validate_verified=_validate_formatacao_artigo_lc95,
        render_verified=_render_verified_formatacao_artigo_lc95,
        render_unverified=_render_unverified_formatacao_artigo_lc95,
    ),
    "clausula_revogacao_generica": CategoryHandler(
        validate_verified=_validate_clausula_revogacao_generica,
        render_verified=_render_verified_clausula_revogacao_generica,
        render_unverified=_render_unverified_clausula_revogacao_generica,
    ),
}
