"""Lean category handlers for the Delegacao family (BrLaw.Evidencia.Delegacao)."""

from __future__ import annotations

from scripts.analyze import decode_delegation_clause_strict
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_delegacao_decreto(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}"
        )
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


def _render_verified_delegacao_decreto(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_delegacao_decreto(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    mat = payload["materia"]
    inst = payload["instrumento"]
    lim = "true" if payload["possui_limite_inflacao_ou_faixa_legal"] else "false"
    return (
        f"BrLaw.Regras.violaReservaLegal {{ materia := .{mat}, instrumento := .{inst}, "
        f"possuiLimiteInflacaoOuFaixaLegal := {lim} }}"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "delegacao_decreto_reserva_legal": CategoryHandler(
        validate_verified=_validate_delegacao_decreto,
        render_verified=_render_verified_delegacao_decreto,
        render_unverified=_render_unverified_delegacao_decreto,
    ),
}
