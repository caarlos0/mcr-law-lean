"""Registry of Lean evidence validation and rendering handlers grouped by BrLaw/Evidencia family."""

from __future__ import annotations

from scripts.lean_handlers import (
    anexos,
    delegacao,
    estrutura,
    lrf,
    quorum,
    remissoes,
    salario,
    tecnica,
    tributario,
    valores,
)
from scripts.lean_handlers.common import CategoryHandler

_FAMILY_MODULES = (
    valores,
    tecnica,
    tributario,
    salario,
    anexos,
    delegacao,
    lrf,
    estrutura,
    remissoes,
    quorum,
)

CATEGORY_HANDLERS: dict[str, CategoryHandler] = {}
for _mod in _FAMILY_MODULES:
    for _cat, _handler in _mod.HANDLERS.items():
        if _cat in CATEGORY_HANDLERS:
            raise RuntimeError(
                f"Duplicate Lean category handler registered for {_cat!r}"
            )
        CATEGORY_HANDLERS[_cat] = _handler

__all__ = ["CATEGORY_HANDLERS", "CategoryHandler"]
