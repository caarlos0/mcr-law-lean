# AGENTS.md

## Generated artifacts (do not edit directly)

- `BrLaw/Achados/*.lean`, `BrLaw/Achados.lean`, `resultados/*`: edit `scripts/analyze.py` or `scripts/gen_lean.py`, then run `task analyze`.
- `docs/index.html`, `docs/assets/`, `docs/laws.json`, `docs/search/`, `docs/txt/`, and `data/mcr/` are gitignored generated/cached data (regenerate the site with `task site`).

## Constraints

- Keep `BrLaw/` Lean 4 stdlib-only (no Mathlib); every theorem proves by `decide +kernel`.
- Do not use `BrLaw` as user-facing product branding in `README.md` or dashboard UI (the Lean namespace remains `BrLaw`).
- Do not use arrow glyphs (such as ↗ or →) in UI links.

## Validation

- Python tests (includes dashboard JS syntax and zero-`sorry` checks): `task test`
- Lean 4 kernel check: `task build`
- Full local check: `task check`
