"""Lean category handlers for the Tributario family (BrLaw.Evidencia.Tributario)."""

from __future__ import annotations

from scripts.analyze import (
    VALID_TAX_SPECIES,
    decode_catalog_date_field_strict,
    decode_vigencia_tributaria_strict,
    tax_clause_indicates_burden_strict,
    tax_clause_matches_species_strict,
    tax_violation_kinds,
)
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_anterioridade_tributaria(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 3:
        raise ValueError(
            f"Verified claim {item_id} expected 3 evidences, got {len(evidencias)}"
        )
    ev_trib = _find_unique_ev(evidencias, "clausula_tributaria", item_id)
    ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item_id)
    ev_pub = _find_unique_ev(evidencias, "data_publicacao", item_id)
    _check_ev_kind(ev_trib, "texto_extraido", "", item_id)
    _check_ev_kind(ev_vig, "texto_extraido", "", item_id)
    pub_ptr = ev_pub.get("ponteiro_json") or ""
    if ev_pub.get("tipo_fonte") != "catalogo_sapl" or pub_ptr not in (
        "/data_publicacao",
        "/data",
    ):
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


def _render_verified_anterioridade_tributaria(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_anterioridade_tributaria(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    py, pm, pd = payload["publicacao"]
    ey, em, ed = payload["efeitos"]
    especie = payload["especie"]
    onera = "true" if payload.get("onera_contribuinte", True) else "false"
    return (
        f"BrLaw.Regras.violaAnterioridadeOuIrretroatividade "
        f"⟨BrLaw.Regras.Data.mk {py} {pm} {pd}, BrLaw.Regras.Data.mk {ey} {em} {ed}, "
        f".{especie}, {onera}⟩"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "anterioridade_e_irretroatividade_tributaria": CategoryHandler(
        validate_verified=_validate_anterioridade_tributaria,
        render_verified=_render_verified_anterioridade_tributaria,
        render_unverified=_render_unverified_anterioridade_tributaria,
    ),
}
