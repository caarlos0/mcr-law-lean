"""Lean category handlers for the Quorum family (BrLaw.Quorum)."""

from __future__ import annotations

from scripts.lean_handlers.common import (
    CategoryHandler,
    _evidencia_catalogo_lit,
    _fonte_trecho_lit,
    _index_verified_evidences,
    _require_catalog_group,
    _require_role,
)


def _validate_quorum_insuficiente(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    by_papel = _index_verified_evidences(evidencias, item_id)
    _require_catalog_group(by_papel, "cat_norma", item_id)
    vote_ev = _require_role(by_papel, "votacao_sapl", item_id)
    cfg_ev = _require_role(by_papel, "config_quorum", item_id)
    if vote_ev.get("tipo_fonte") != "votacao_sapl" or "?id=" not in str(
        vote_ev.get("snapshot") or ""
    ):
        raise ValueError(
            f"Verified claim {item_id} votacao_sapl must have a unique positive vote id locator"
        )
    if cfg_ev.get("tipo_fonte") != "config_quorum":
        raise ValueError(f"Verified claim {item_id} config_quorum has wrong tipo_fonte")
    if payload.get("regra") not in ("maioriaAbsoluta", "doisTercos"):
        raise ValueError(
            f"Verified claim {item_id} has invalid quorum rule {payload.get('regra')!r}"
        )
    if int(payload.get("membros") or 0) <= 0 or int(payload.get("limiar") or 0) <= 0:
        raise ValueError(f"Verified claim {item_id} has invalid membros/limiar")
    if (
        int(payload.get("materia_id") or 0) <= 0
        or int(payload.get("votacao_id") or 0) <= 0
    ):
        raise ValueError(
            f"Verified claim {item_id} requires positive materia_id and votacao_id"
        )


def _render_verified_quorum_insuficiente(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    lines.append(
        f"def {thm}_cat_norma : BrLaw.Evidencia.EvidenciaCatalogo := {_evidencia_catalogo_lit(by_papel, 'cat_norma')}"
    )
    lines.append(
        f"def {thm}_votacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['votacao_sapl'])}"
    )
    lines.append(
        f"def {thm}_config : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(by_papel['config_quorum'])}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Quorum.QuorumInsuficienteConfere "
        f"{thm}_cat_norma {thm}_votacao {thm}_config "
        f".{payload['regra']} {int(payload['membros'])} {int(payload['limiar'])} "
        f"{int(payload['sim'])} {int(payload['nao'])} {int(payload['abstencoes'])} "
        f"{int(payload['materia_id'])} {int(payload['votacao_id'])} := by decide +kernel"
    )


def _render_unverified_quorum_insuficiente(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Quorum.avaliar .{payload['regra']} "
        f"(some {payload['membros']}) "
        f"(some ⟨{payload['sim']}, {payload['nao']}, {payload['abstencoes']}⟩) "
        f"= .insuficiente"
    )


HANDLERS: dict[str, CategoryHandler] = {
    "quorum_insuficiente": CategoryHandler(
        validate_verified=_validate_quorum_insuficiente,
        render_verified=_render_verified_quorum_insuficiente,
        render_unverified=_render_unverified_quorum_insuficiente,
    ),
}
