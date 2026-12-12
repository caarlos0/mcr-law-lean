"""Lean category handlers for the Salario family (BrLaw.Evidencia.Salario)."""

from __future__ import annotations

from scripts.analyze import (
    CF88_EFFECTIVE_DATE,
    decode_sanction_date_strict,
    decode_sm_multiplier_bps_strict,
    is_sm_indexation_clause_strict,
)
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_vinculacao_salario_minimo(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}"
        )
    ev_clausula = _find_unique_ev(
        evidencias, "clausula_vinculacao_salario_minimo", item_id
    )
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


def _render_verified_vinculacao_salario_minimo(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_clausula = _find_unique_ev(
        evidencias, "clausula_vinculacao_salario_minimo", item["id"]
    )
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


def _render_unverified_vinculacao_salario_minimo(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Regras.violaVedacaoSalarioMinimo "
        f"⟨{int(payload['data_norma'])}, .{payload['uso']}, {int(payload['multiplicador_bps'])}⟩ = true"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "vinculacao_salario_minimo": CategoryHandler(
        validate_verified=_validate_vinculacao_salario_minimo,
        render_verified=_render_verified_vinculacao_salario_minimo,
        render_unverified=_render_unverified_vinculacao_salario_minimo,
    ),
}
