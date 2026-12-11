# mcr-law-lean

Lean 4 formal verification for the municipal laws of Marechal Cândido Rondon (PR, Brazil). Uses LexML URNs and LC 95/1998 rules so the same core extends to Paraná and Brazil.

Adapts the approach of [`dg996/dvns-law`](https://github.com/dg996/dvns-law) and [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law).

## Requirements

- [elan](https://github.com/leanprover/elan) (Lean 4.36.0, stdlib only)
- Python 3.11+
- `poppler` (`pdftotext`) or `pypdf` (`uv run`)

```bash
brew install elan-init poppler
elan-init -y
```

## Quick start

1. Build the Lean 4 core and proofs:

```bash
lake build
```

2. Fetch, analyze, and generate Lean theorems for the 153 Leis Complementares of Marechal Cândido Rondon from the Câmara Municipal SAPL API:

```bash
python3 -m scripts.run_mcr --tipos 2
```

For Leis Ordinárias, Leis Complementares, Lei Orgânica, and Emendas:

```bash
python3 -m scripts.run_mcr --tipos 1,2,3,11
```

Without `pdftotext`, run via `uv`:

```bash
uv run python -m scripts.run_mcr --tipos 2
```

3. Check the generated theorems with the Lean 4 kernel:

```bash
lake build
```

## Source evidence and proof scope

Every finding emitted by `scripts/analyze.py` carries structured source evidence (`evidencias`) and an explicit extraction status (`extracao`):

- **Exact text spans (`texto_extraido`)**: Each text-based finding records the exact substring (`trecho_exato`), 0-based half-open Unicode codepoint offsets (`inicio`, `fim`), 1-based inclusive line numbers (`linha_inicio`, `linha_fim`), and the SHA-256 digest (`sha256`) of the full UTF-8 text snapshot (`data/mcr/txt/<source_id>.txt`) computed before any parser trimming.
- **Canonical catalog snapshots (`catalogo_sapl`)**: Metadata-based findings (`publicacao_anterior_sancao`, `revogacao_duplicada`, `remissao_futura`) quote the exact field from the deterministic sorted-key JSON serialization of the SAPL catalog record (`catalog.json#/<source_id>`), recording its JSON Pointer (`ponteiro_json`), codepoint offsets, and SHA-256 digest.
- **Kernel-verified extraction (`verificada_no_kernel` / `DataExtraidaConfere`)**: For written Portuguese dates (`<dia> de <mês> de <ano>`) in `data_impossivel`, the Lean 4 kernel decodes the quoted source text directly (`BrLaw.Evidencia.decodificarDataExtenso`) and proves the calendar rule over the decoded values. Mismatched or missing evidence fails generation.
- **Rule proved over extracted data (`nao_verificada` / `RegraSobreDadosExtraidos`)**: For all other finding categories (and unsupported date text variants), the Lean 4 kernel proves the rule over the values extracted by the Python parser while attaching the exact source evidence records; the Python extraction step itself is not verified by the kernel.

## Results

The pipeline writes:

- `resultados/achados.json` and `resultados/achados.csv`: findings with SAPL links, source evidence spans, snapshot hashes, and extraction status
- `resultados/resumo.json`: coverage and counts by category and extraction mode
- `BrLaw/Achados/Mcr001.lean`..`Mcr005.lean`: one `decide +kernel` theorem per finding (357 total)
- `docs/index.html`: static data dashboard

## Written-out numerals check

The analyzer compares standalone numeric amounts against an immediately following flat parenthetical written in Brazilian Portuguese (`numeral_extenso_divergente`):

- **Supported forms:**
  - **BRL (`R$ ...`)** normalized to exact centavos (`Nat`): integer and comma-decimal BRL (`R$ 1.000,00`, `R$ 0,50`) paired with `real`/`reais`, `centavo`/`centavos`, centavos-only forms, scale commas, and explicit `de` after exact million multiples (e.g. `um milhão de reais`).
  - **Percentages (`...%`)** normalized to hundredths of a percentage point (`Nat`): integer and 1–2 comma-decimal percentages paired with `por cento`, explicit `décimo(s)`/`centésimo(s)` (standalone or after `<cardinal> inteiro(s) e`), and `vírgula` followed by a single digit (tenths), a 10–99 cardinal (hundredths), or `zero <dígito>` (leading-zero hundredths).
- **Exclusions:** Skips historic currencies (`Cr$`, `Cz$`, `NCz$`), dot-decimal BRL (e.g. `R$ 30.00`), malformed units, informal fractions (`um e meio`), ranges, signed values, and values with more than two decimal digits.
- **OCR caveat:** Source texts may come from OCR; findings carry `grau = "provavel"` and should be confirmed against the official PDF.
- **Kernel trust boundary:** Lean's `decide +kernel` proves the arithmetic inequality `(A : Nat) ≠ B` between the normalized integers. Extracting and parsing the Portuguese text into `A` and `B` runs in Python outside the Lean kernel.

## Scaling to Paraná and Brazil

Norms use LexML URNs (`urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167`). To add Paraná (`legislacao.pr.gov.br`) or federal laws (Planalto / LexML), write a source adapter under `scripts/sources/` that emits `NormaMeta` and plain text.
