# mcr-law-lean (`BrLaw`)

Formal verification in Lean 4 of municipal laws of Marechal Cândido Rondon (PR, Brazil), designed with LexML URNs and LC 95/1998 structure to scale to Paraná and Brazil.

Inspired by [`dg996/dvns-law`](https://github.com/dg996/dvns-law) and [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law).

## Requirements

- [elan](https://github.com/leanprover/elan) (Lean 4.36.0, stdlib only)
- Python 3.11+
- `poppler` (`pdftotext`) or `pypdf` (`uv run`)

```bash
brew install elan-init poppler
elan-init -y
```

## Quick start

1. Verify the Lean 4 core and examples:

```bash
lake build
```

2. Fetch, analyze, and generate Lean theorems for all 153 Leis Complementares of Marechal Cândido Rondon via the official Câmara Municipal SAPL API:

```bash
python3 -m scripts.run_mcr --tipos 2
```

For all Leis Ordinárias, Leis Complementares, Lei Orgânica, and Emendas:

```bash
python3 -m scripts.run_mcr --tipos 1,2,3,11
```

If `pdftotext` is not installed, run via `uv`:

```bash
uv run python -m scripts.run_mcr --tipos 2
```

3. Verify every generated theorem with the Lean 4 kernel:

```bash
lake build
```

## Results

The pipeline writes:

- `resultados/achados.json` and `resultados/achados.csv`: detected faults with official SAPL links and snippets
- `resultados/resumo.json`: coverage and counts by category
- `BrLaw/Achados/Mcr.lean`: one `decide +kernel` theorem per finding

## Scaling to Paraná and Brazil

All norms use LexML URNs (`urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167`). Adding Paraná (`legislacao.pr.gov.br`) or federal laws (Planalto / LexML) only requires a new source adapter under `scripts/sources/` that emits `NormaMeta` and plain text.
