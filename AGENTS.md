# AGENTS.md

## Generated artifacts (do not edit directly)

- `BrLaw/Achados/*.lean`, `BrLaw/Achados.lean`, `resultados/*`: edit `scripts/analyze.py` or `scripts/gen_lean.py`, then run `task analyze`.
- `docs/index.html`, `docs/404.html`, `docs/{inicio,auditoria,achados,catalogo}/`, `docs/assets/`, `docs/laws.json`, `docs/search/`, `docs/txt/`, and `data/mcr/` are gitignored generated/cached data (regenerate the site with `task site`).

## Incremental Lean builds

- Add rules and evidence checks to the matching family in `BrLaw/Regras/` and `BrLaw/Evidencia/`. Import new families in the corresponding umbrella files. Map categories in `scripts/gen_lean.py` (`_EVIDENCE_FAMILY` or `_RULE_ONLY_FAMILY`) so proof shards import only their dependencies.
- Derive finding IDs and theorem names from the claim and its evidence, never from corpus order or shard paths. Keep proofs in a common namespace and shards flat under `BrLaw/Achados/` for proof links and verification. Use `import BrLaw.Achados` instead of importing individual shards by filename.
- Split oversized shards by category and theorem hash. Bound both finding count and text scanned by the kernel. Preserve byte-identical files so Lake can reuse them. Never skip the Lake build or digest checks when publishing `kernel_verified`.
- Use half the logical CPUs for Lake by default (`LEAN_NUM_THREADS` overrides this). Keep generated modules at one Lean thread and the 2 GiB memory limit per process.

## Constraints

- Enforced by `tests/test_invariants.py` (run in `task test` and CI): keep `BrLaw/` Lean 4 stdlib-only (no Mathlib, no escape hatches), prove `BrLaw/Achados/*.lean` theorems by `decide +kernel`, keep umbrella imports complete, and keep `BrLaw` product branding and link arrow glyphs out of `README.md` and `scripts/site/` (the Lean namespace remains `BrLaw`).

## Validation

- Python tests (includes dashboard JS syntax and `tests/test_invariants.py`): `task test`
- Lean 4 kernel check: `task build`
- Full local check: `task check`
