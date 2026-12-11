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

3. Check the generated propositions with the Lean 4 kernel:

```bash
lake build
```

Or run analysis, Lean generation, kernel verification, and dashboard generation together so verified findings are promoted to `kernel_verified`:

```bash
task analyze -- --verify-lean
```

Standalone `task site` regenerates `docs/index.html` from `resultados/achados.json` and preserves each finding's persisted `evidencia` status without upgrading it.

## Results

The pipeline writes:

- `resultados/achados.json` and `resultados/achados.csv`: findings with SAPL links, source snippets, and `evidencia` status
- `resultados/resumo.json`: coverage and counts by category
- `BrLaw/Achados/Mcr*.lean`: sharded `decide +kernel` proposition files (one theorem per finding)
- `docs/index.html`: static data dashboard

## Evidence states and trust boundary

Each finding records an `evidencia` status describing the stage of the encoded claim, not trust in the official source:

| Status | Dashboard label | Meaning |
| --- | --- | --- |
| `source_extracted` | Dado extraído | The pipeline extracted text or metadata; no rule was checked for this item. |
| `structurally_checked` | Regra checada pelo analisador | The Python analyzer applied a rule to extracted values; it does not confirm extraction fidelity or a Lean kernel build. |
| `kernel_verified` | Proposição codificada verificada pelo Lean | `lake build` accepted the encoded `decide +kernel` proposition in Lean 4; it does not confirm that those encoded values match the official PDF or SAPL metadata. |

Legacy or unrecognized values render as **Evidência não registrada** and are never upgraded automatically.

**Trust boundary:** `PDF / OCR / SAPL -> Python parser & analyzer -> encoded Lean 4 propositions`.
The Lean kernel verifies only the mathematical/logical proposition over the values emitted by Python. Source URLs and short snippets (`trecho`, sometimes the `ementa`) provide review context, not formal source binding. Default `task analyze` emits `structurally_checked`; only `task analyze -- --verify-lean` promotes rows to `kernel_verified` after `lake build` succeeds on the exact generated modules.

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
