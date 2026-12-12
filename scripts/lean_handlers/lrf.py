"""Lean category handlers for the Lrf family (BrLaw.Evidencia.Lrf)."""

from __future__ import annotations

from scripts.analyze import (
    decode_brl_value_strict,
    decode_sanction_date_strict,
    decode_written_date_dia_strict,
    is_sanction_formula_strict,
    violates_lrf_art21,
)
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_despesa_pessoal_lrf(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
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
        raise ValueError(
            f"Verified claim {item_id} baseline norm must differ from target norm"
        )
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
        raise ValueError(
            f"Verified claim {item_id} invalid BRL value ({v_ant}, {v_novo})"
        )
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


def _render_verified_despesa_pessoal_lrf(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_despesa_pessoal_lrf(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Regras.violaLrfArt21 "
        f"{{ dataSancao := {int(payload['data_sancao'])}, "
        f"dataEficacia := {int(payload['data_eficacia'])}, "
        f"valorAnterior := {int(payload['valor_anterior'])}, "
        f"valorNovo := {int(payload['valor_novo'])} }} = true"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "despesa_pessoal_periodo_eleitoral_lrf": CategoryHandler(
        validate_verified=_validate_despesa_pessoal_lrf,
        render_verified=_render_verified_despesa_pessoal_lrf,
        render_unverified=_render_unverified_despesa_pessoal_lrf,
    ),
}
