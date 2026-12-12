# mcr-law-lean

Lean 4 formal verification for the municipal laws of Marechal Cândido Rondon (PR, Brazil). Uses LexML URNs and LC 95/1998 rules so the same core extends to Paraná and Brazil.

Adapts the approach of [`dg996/dvns-law`](https://github.com/dg996/dvns-law) and [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law).

## From PDFs to auditable findings

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/pipeline-infographic-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/pipeline-infographic.png">
  <img alt="Seven stages from SAPL through PDF, text, parsing, rules, and the Lean 4 kernel to the public dashboard. SAPL metadata takes a dashed path directly to the rules. Lean 4 kernel checks span all categories on verified runs." src="docs/pipeline-infographic.png">
</picture>

[Editable SVG](docs/pipeline-infographic.svg)

The dashed path takes SAPL catalog metadata directly to the rules without PDF text extraction. On verified runs (`task analyze` or `python3 -m scripts.run_mcr --verify-lean`), the Lean 4 kernel (`decide +kernel`) checks propositions across all categories (decoding the quoted excerpt when applicable, and checking the rule over analyzer-extracted values in the remaining cases) and promotes rows to `kernel_verified` after `lake build` succeeds on the exact generated modules.

Real example from the cached text snapshot of LO 2157/1989 ([SAPL record 12952](https://sapl.marechalcandidorondon.pr.leg.br/norma/12952), line 145): the extracted quote `31 de novembro de 1989` feeds a `DataExtraidaConfere` proposition where Lean checks both that the cached quote decodes to `(31, 11, 1989)` (`decodificarDataExtenso`) and that November has no day 31 (`dataValida 31 11 1989 = false`). Neither check authenticates the official PDF, OCR output, or SAPL metadata; confirming those still requires inspecting the source. See [Source evidence and proof scope](#source-evidence-and-proof-scope).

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

3. Re-analyze the cached corpus, verify the generated propositions with the Lean 4 kernel, and regenerate the dashboard with `kernel_verified` statuses (requires an existing cache and Lean installed):

```bash
task analyze
```

`task analyze` and `task build` use half the logical CPUs for Lake workers (six on a 12-CPU machine, at least one). Each generated proof module uses one Lean thread. Lake reuses unchanged modules. To override the worker count, run `LEAN_NUM_THREADS=2 task analyze`.

Direct `python3 -m scripts.run_mcr` calls without `--verify-lean` emit structural findings (`structurally_checked`). Standalone `lake build` checks the generated Lean modules without publishing statuses to `resultados/` or `docs/`. Standalone `task site` regenerates the static dashboard bundle (`docs/index.html` and `docs/assets/`) from `resultados/achados.json` and preserves each finding's persisted `evidencia` status without upgrading it.

## Source evidence and proof scope

Every finding emitted by `scripts/analyze.py` carries structured source evidence (`evidencias`) and an explicit extraction status (`extracao`):

- **Exact text spans (`texto_extraido`)**: Each text-based finding records the exact substring (`trecho_exato`), 0-based half-open Unicode codepoint offsets (`inicio`, `fim`), 1-based inclusive line numbers (`linha_inicio`, `linha_fim`), and the SHA-256 digest (`sha256`) of the full UTF-8 text snapshot (`data/mcr/txt/<source_id>.txt`) computed before any parser trimming.
- **Canonical catalog snapshots (`catalogo_sapl`)**: Metadata-based findings (`publicacao_anterior_sancao`, `revogacao_duplicada`, `remissao_futura`, `quorum_insuficiente`) reference the SAPL catalog record by explicit source-ID selector (`catalog.json?source_id=<source_id>`, matching the object with `source_id` in the `catalog.json` array saved by `save_catalog`). Reconstruct the hashed record with `json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))`; each span records its RFC 6901 JSON Pointer (`ponteiro_json`, e.g. `/data`), codepoint offsets inside that canonical string, and SHA-256 digest.
- **Kernel-verified extraction (`verificada_no_kernel` / `*Confere` propositions)**: Across supported categories (`VERIFIED_CATEGORIES` in `scripts/gen_lean.py`, including `data_impossivel` via `DataExtraidaConfere` and `formatacao_artigo_lc95` via `ArtigoFormatacaoLC95Confere`), the Lean 4 kernel decodes the quoted source text or canonical SAPL JSON snippet directly and proves the rule over the decoded values. Mismatched or missing evidence fails generation.
- **Rule proved over extracted data (`nao_verificada` / `RegraSobreDadosExtraidos`)**: Every audit category generates `decide +kernel` propositions in Lean 4; for the remaining rule-only categories and unsupported text variants, the Lean 4 kernel checks only the formal rule over the extracted/normalized values emitted by Python while attaching the exact source evidence records, without verifying the Python extraction step itself.

## Results

The pipeline writes:

- `resultados/achados.json`: findings with SAPL links, source evidence spans (`evidencias`), snapshot hashes, extraction status (`extracao`), and `evidencia` status
- `resultados/achados.csv`: tabular export of findings with SAPL links, short `trecho` snippets, and `evidencia` status
- `resultados/faixas_multa.json`: machine-readable audit evidence for extracted fine ranges and checked pairs
- `resultados/resumo.json`: coverage and counts by category and extraction mode
- `resultados/quorum.json`: separate quorum verification report when `--quorum-config` is supplied (keeps unavailable records as `desconhecido` and malformed counts as `dadosInvalidos`)
- `BrLaw/Achados/Mcr*.lean`: sharded `decide +kernel` proposition files (one theorem per finding)
- `docs/index.html` and `docs/assets/`: static data dashboard bundle (`styles.css`, `data.js`, `app.js`, plus versioned `laws.json`, `search/`, and `txt/` shards)

Finding IDs now use a hash of the claim and its source evidence. Adding or reordering unrelated findings keeps existing IDs and theorem names intact. Replace saved dashboard links that use sequential `MCR-…` IDs with links from the new results.

For large runs, the generator groups proofs by category and splits large groups by theorem hash. Each shard imports the rule families it needs, so Lake can reuse unrelated proofs when you change a rule.

## Evidence states and trust boundary

Each finding records an `evidencia` status describing the stage of the encoded claim, not trust in the official source:

| Status | Dashboard label | Meaning |
| --- | --- | --- |
| `source_extracted` | Dado extraído | The pipeline extracted text or metadata; no rule was checked for this item. |
| `structurally_checked` | Regra checada pelo analisador | The Python analyzer applied a rule to extracted values; it does not confirm extraction fidelity or a Lean kernel build. |
| `kernel_verified` | Proposição codificada verificada pelo Lean | `lake build` accepted the encoded `decide +kernel` proposition in Lean 4; it does not confirm that those encoded values match the official PDF or SAPL metadata. |

Legacy or unrecognized values render as **Evidência não registrada** and are never upgraded automatically.

**Trust boundary:** `PDF / OCR / SAPL -> Python parser & analyzer -> encoded Lean 4 propositions`.
Every audit category generates `decide +kernel` propositions in Lean 4. For `verificada_no_kernel` findings, the Lean kernel decodes the quoted text or canonical SAPL JSON snippet and proves the rule over the decoded values; for `nao_verificada` findings, it checks only the encoded rule over the extracted/normalized values emitted by Python. In neither case does Lean certify upstream PDF, OCR, or SAPL transcription fidelity. Source URLs and short snippets (`trecho`, sometimes the `ementa`) provide review context, not formal source binding. Direct `python3 -m scripts.run_mcr` without `--verify-lean` emits `structurally_checked`, and standalone `lake build` checks modules without publishing statuses; `task analyze` (or passing `--verify-lean` directly) promotes rows to `kernel_verified` only after `lake build` succeeds on the exact generated modules, and `task site` preserves persisted statuses.

## Written-out numerals check

The analyzer compares standalone numeric amounts against an immediately following flat parenthetical written in Brazilian Portuguese (`numeral_extenso_divergente`):

- **Supported forms:**
  - **BRL (`R$ ...`)** normalized to exact centavos (`Nat`): integer and comma-decimal BRL (`R$ 1.000,00`, `R$ 0,50`), plus strict ungrouped two-digit dot-decimal BRL (`R$ 30.00`, `R$ 500.00`), paired with `real`/`reais`, `centavo`/`centavos`, centavos-only forms, scale commas, and explicit `de` after exact million multiples (e.g. `um milhão de reais`). Brazilian three-digit dot grouping (`R$ 30.000`) keeps its thousands meaning.
  - **Historic Brazilian currencies (`Cr$`, `Cz$`/`CZ$`, `NCz$`/`NCZ$`, `NCr$`/`NCR$`/`Ncr$`, `CR$`)** normalized to exact centavos (`Nat`) with same-currency exact unit agreement (`cruzeiro(s)`, `cruzado(s)`, `cruzado(s) novo(s)`, `cruzeiro(s) novo(s)`, `cruzeiro(s) real/reais`) and historic `hum` in cardinal positions only:
    - `CR$` is never case-folded with `Cr$` and requires a trusted ISO catalog date (`NormaMeta.data`): `1993-08-01` to `1994-06-30` selects Cruzeiro Real (`CR$`); older Cruzeiro circulation windows (`1942-11-01`–`1967-02-12`, `1970-05-15`–`1986-02-27`, `1990-03-16`–`1993-07-31`) treat uppercase `CR$` as legacy Cruzeiro (`Cr$`); out-of-window or undated `CR$` is skipped.
    - For `Cr$` periods where the centavo was abolished (`1964-12-02`–`1967-02-12` under Lei 4.511/1964, `1984-08-16`–`1986-02-27` under Lei 7.214/1984) or when the date is unknown, integer and `,00` amounts are allowed while nonzero centavos and explicit `centavo(s)` words are rejected.
  - **Percentages (`...%`)** normalized to hundredths of a percentage point (`Nat`): integer and 1–2 comma-decimal percentages paired with `por cento`, explicit `décimo(s)`/`centésimo(s)` (standalone or after `<cardinal> inteiro(s) e`), `vírgula` followed by a single digit (tenths), a 10–99 cardinal (hundredths), or `zero <dígito>` (leading-zero hundredths), and explicit halves (`meio por cento` and `<masculine cardinal> e meio por cento`).
- **Exclusions:** Skips cross-currency mismatches, partial or misspelled unit qualifiers, dot-decimal amounts outside ungrouped 2-digit BRL (e.g. `R$ 30.0`, `R$ 30.0000`, `R$ 1,234.56`, `R$ 1.234.56`, `1.5%`, historic dot decimals), `meia` and monetary halves (`um real e meio`), other informal fractions, one-parenthetical ranges (`5 a 10% (...)`, `entre 5% e 10% (...)`, `R$ 5 a R$ 10 (...)`), signed values (`+`/`-`/Unicode `−`), and values with more than two decimal digits.
- **OCR caveat:** Source texts may come from OCR; findings carry `grau = "provavel"` and must be confirmed against the official PDF before asserting a legal-text error.
- **Kernel trust boundary:** Lean's `decide +kernel` proves the arithmetic inequality `(A : Nat) ≠ B` between the normalized integers. Extracting and parsing the Portuguese text into `A` and `B` runs in Python outside the Lean kernel.

## Quorum verification

`BrLaw/Quorum.lean` formalizes absolute-majority (`membros / 2 + 1`) and two-thirds (`(2 * membros + 2) / 3`) thresholds over total membership (`membros`), treating valid votes as `sim + nao` and abstentions as recorded ballots that do not reduce the denominator. General symbolic theorems over arbitrary `Nat` use stdlib `omega` (an intentional exception to the `decide +kernel` rule, which applies to concrete findings and examples).

Quorum rules and total membership are supplied separately from SAPL vote records via `--quorum-config <path.json>`. Vote fetching from SAPL `sessao/registrovotacao/` is opt-in (`--fetch-votacoes`) and caches results offline in `data/mcr/votacoes.json`:

```bash
python3 -m scripts.run_mcr --tipos 2 --skip-fetch --skip-download --no-ocr --quorum-config quorum.json --fetch-votacoes
```

## Fine-range verification

The analyzer extracts fine ranges from enacting article clauses (split by caput, paragraphs, Roman incisos, and lower subclause boundaries, before amendment-quote truncation) with source offsets and line numbers:

- **Supported forms**: fine-anchored ranges (`multa ... de X a/até Y`, `multa ... entre X e Y`, `multa ... mínimo X e máximo Y`).
- **Supported units**: `BRL` (`R$`), `UFM`, and `VR`, normalized to scaled integers with 2 decimal places (`Nat`). Mixed or missing units, fixed single amounts, percentages, installment tiers, and malformed numeric tokens are rejected. Bounds are never silently sorted.
- **Ordering check (`multa_faixa_invertida`)**: every operative range is checked against `faixaOrdenada minVal maxVal` (`minVal <= maxVal`). Inverted ranges emit a finding and are excluded from pair checks.
- **High-confidence pair matching (`multa_faixas_incompativeis`, `grau = "provavel"`)**: two ordered ranges are compared only when they come from distinct unrepealed, unsuperseded clauses in the same verifiable snapshot and resolve unambiguously to the same explicit offense provision, the same unit, the same explicit liable party, and the same applicability qualifiers (such as recidivism, severity tier, or periodicity). Disjoint pairs (`¬(max lo1 lo2 <= min hi1 hi2)`) are reported once per pair; touching or overlapping ranges are compatible.
- **Arithmetic vs. legal boundary**: Lean proves interval ordering (`min <= max`) and inclusive overlap (`max lo1 lo2 <= min hi1 hi2`) over `Nat` via `decide +kernel`. Legal interpretation (implicit repeal, *lex specialis*, or statutory context) remains a human review step.

## Scaling to Paraná and Brazil

Norms use LexML URNs (`urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167`). To add Paraná (`legislacao.pr.gov.br`) or federal laws (Planalto / LexML), write a source adapter under `scripts/sources/` that emits `NormaMeta` and plain text.

## Opt-in AI-drafting triage (non-Lean)

`scripts/screen_ai_drafting.py` is a standalone, opt-in triage script that scores SAPL `materialegislativa` justification sections with TypeSafe System One (pinned to `jev-1.14.0`). It redacts years, dates, and law or project numbers before scoring to avoid temporal priors, caches responses under gitignored `data/mcr/ai_drafting/`, and writes solely to `resultados/ai_drafting.json` with `evidencia: "heuristic_unverified"`. It is isolated from the Lean 4 pipeline, `resultados/achados.json`, and the public dashboard.

Estimate token and USD cost without calling the API:

```bash
python3 -m scripts.screen_ai_drafting --years 2023-2026 --dry-run
```

Run calibration (20 date-masked pre-2022 vs recent documents) and screening with `TYPESAFE_AI_API_KEY`:

```bash
TYPESAFE_AI_API_KEY=... task screen-ai -- --years 2023-2026 --calibrate
```
