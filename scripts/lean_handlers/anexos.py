"""Lean category handlers for the Anexos family (BrLaw.Evidencia.Anexos)."""

from __future__ import annotations

from scripts.analyze import is_complete_closing_strict, is_self_annex_reference_strict
from scripts.lean_handlers.common import (
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _escape_lean_str,
    _find_unique_ev,
    _fonte_trecho_lit,
)


def _validate_anexo_normativo_ausente(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}"
        )
    ev_ref = _find_unique_ev(evidencias, "referencia_anexo", item_id)
    ev_fecho = _find_unique_ev(evidencias, "fecho_norma", item_id)
    _check_ev_kind(ev_ref, "texto_extraido", "", item_id)
    _check_ev_kind(ev_fecho, "texto_extraido", "", item_id)
    _check_same_source(ev_ref, ev_fecho, True, item_id)
    if int(ev_ref["fim"]) > int(ev_fecho["fim"]):
        raise ValueError(
            f"Verified claim {item_id} annex reference follows closing span"
        )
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


def _render_verified_anexo_normativo_ausente(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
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


def _render_unverified_anexo_normativo_ausente(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    refs_lit = ", ".join(
        f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_referenciados"]
    )
    pres_lit = ", ".join(
        f'"{_escape_lean_str(str(x))}"' for x in payload["anexos_presentes"]
    )
    anexo_lit = _escape_lean_str(str(payload["anexo"]))
    return (
        "BrLaw.Regras.anexoAusente "
        f"{{ textoCompleto := true, anexosReferenciados := [{refs_lit}], "
        f'anexosPresentes := [{pres_lit}] }} "{anexo_lit}"'
    )


HANDLERS: dict[str, CategoryHandler] = {
    "anexo_normativo_ausente": CategoryHandler(
        validate_verified=_validate_anexo_normativo_ausente,
        render_verified=_render_verified_anexo_normativo_ausente,
        render_unverified=_render_unverified_anexo_normativo_ausente,
    ),
}
