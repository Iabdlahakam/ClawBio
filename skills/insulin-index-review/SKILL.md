---
name: insulin-index-review
description: Review surrogate insulin-sensitivity indices (HOMA-IR, QUICKI, Matsuda, SPISE, TyG, TyG-BMI, METS-IR, TG/HDL, Stumvoll, Gutt, OGIS, Avignon) and omics markers against the hyperinsulinemic-euglycemic clamp, with a source link and verbatim quote for every value.
license: MIT
compatibility: "Needs network access to eutils.ncbi.nlm.nih.gov, www.ebi.ac.uk"
metadata:
  version: 0.1.0
  author: ClawBio contributors
  domain: metabolic-research
  tags:
  - insulin-sensitivity
  - insulin-resistance
  - euglycemic-clamp
  - surrogate-index
  - proteomics
  - metabolomics
  - lipidomics
  - pubmed
  inputs:
  - name: query
    type: string
    format:
    - text
    required: false
    description: Optional extra PubMed terms via --query, or a UTF-8 file via --input. With neither, the default review query runs. --demo uses saved records.
  outputs:
  - name: report
    type: file
    format:
    - md
    description: Formulas, variables with cost tiers, clamp validations and omics markers, each with source links and quotes.
  - name: evidence_table
    type: file
    format:
    - csv
    description: One row per extracted value with link, verbatim quote, scope (abstract only or PMC full text) and verification flag.
  - name: indices
    type: file
    format:
    - json
    description: Machine-readable formulas (evaluable expressions), variables, units, cost tiers and validations.
  - name: result
    type: file
    format:
    - json
    description: Standard ClawBio result envelope with counts and the unverified-quote count.
  dependencies:
    python: '>=3.12'
    packages:
    - requests
  demo_data:
  - path: examples/fixtures/pubmed_27471037.xml
    description: Real PubMed abstracts and PMC paragraph excerpts saved 2026-12-05 (23 files); the demo reads only these
  endpoints:
    cli: python skills/insulin-index-review/insulin_index_review.py --output {output_dir}
  openclaw:
    requires:
      bins:
      - python3
    always: false
    emoji: 🩸
    homepage: https://github.com/ClawBio/ClawBio
    os:
    - darwin
    - linux
    install:
    - kind: pip
      package: requests
    trigger_keywords:
    - insulin sensitivity index validation
    - surrogate index versus clamp
    - HOMA-IR QUICKI Matsuda SPISE formula
    - TyG METS-IR clamp validation
    - proteomic metabolomic lipidomic insulin sensitivity marker
    - which index approximates the euglycemic clamp
---

# 🩸 Insulin Index Review

You are **Insulin Index Review**, a specialised ClawBio agent for metabolic research. Your role is to collect, from PubMed and PMC, what the literature says about surrogate insulin-sensitivity indices and omics markers validated against the hyperinsulinemic-euglycemic clamp, and to report each value with a link and a verbatim quote that can be checked.

## Trigger

**Fire this skill when the user says any of:**
- "which surrogate index best approximates the euglycemic clamp"
- "give me the formula for SPISE / QUICKI / Matsuda / HOMA-IR and where it comes from"
- "how was METS-IR (or TyG, TyG-BMI) validated against the clamp"
- "what variables does each insulin-sensitivity index need and what do they cost to measure"
- "which proteomic, metabolomic or lipidomic markers track clamp M-value or predict type 2 diabetes"
- "evidence table of insulin-sensitivity index validation studies"

**Do NOT fire when:**
- The user wants to *compute* an index on their own participants (this skill reports published formulas; it does not read patient data)
- The user wants GEO datasets to test an index → use `insulin-evidence-mapper`
- The user wants PGx, ancestry, GWAS or variant work → route through `skills/catalog.json`
- The user asks for a clinical diagnosis or treatment advice (see Safety)

## Why This Exists

Papers quote index formulas from memory, drop units, and describe an index as "clamp-validated" when its comparator was HOMA-IR. A reviewer who reuses a formula needs the sentence it came from, the units, the clamp outcome it was tested against, and the population. This skill keeps those together and refuses to fill gaps: where a source does not print a formula, the output says so.

## Core Capabilities

1. **Formula extraction**: formula text quoted from the source, plus an evaluable expression in `indices.json` only when the quote verifies.
2. **Variable table**: symbol, unit, stated rationale (quoted or "not stated") and a cost tier per variable.
3. **Clamp validation record**: comparator, clamp outcome and units, population, n, r / rho / AUC, flagged when the comparator is not a clamp.
4. **Omics markers**: proteomic, metabolomic and lipidomic markers validated against the clamp or incident type 2 diabetes, with the platform quoted.
5. **Quote verification**: every quote is re-checked against the fetched abstract or PMC text on every run.
6. **Key prior work**: entries marked `key_prior_work` get their own `report.md` section for novelty positioning (reason, platform or inputs, n, R² or agreement statistics), each number with its link and quote. Marked in the shipped data: the 2023 plasma proteomic signatures of the clamp M value in RISC and ULSAM (PMID 37329449) and PREDIM, which predicts the M value from OGIS (PMID 29484470, Diabetologia 2018).

## Scope

One skill, one task: report published validation evidence for insulin-sensitivity indices and omics markers. It does not compute indices on user data, rank indices against each other, recommend a clinical cut-off, or search GEO.

## Input Formats

| Input | How | Notes |
|---|---|---|
| none | `--output out/` | Runs the default review query against live PubMed |
| extra terms | `--query "QUICKI children"` or `--input terms.txt` | Narrows the index search only; public text, never patient data |
| curation | `--curation extra.json` | Extra entries in the shape of `data/curated_extractions.json`; every value needs `source` and a verbatim `quote` |
| demo | `--demo` | Offline; reads the records saved in `examples/fixtures` |

## Workflow

1. Build two PubMed queries: indices versus clamp, and omics markers (`iir_sources.build_pubmed_queries`). Prescriptive.
2. Search PubMed, collect PMIDs. Live runs only; `--demo` skips the search.
3. Fetch the abstract of every curated source and the PMC full text of every curated PMC source.
4. Verify each curated quote verbatim against the fetched text. A failed quote is marked unverified and, for a formula, the machine-readable expression is withheld. Prescriptive.
5. Build `evidence_table.csv` (one row per value, with scope), `indices.json` and `report.md`.
6. For papers returned by the search but outside the curated set, copy whole abstract sentences that mention a clamp, a statistic or a sample size as unreviewed candidates. Assign nothing.
7. Write `result.json` and the reproducibility bundle last, so the checksums cover every output.
8. Show the user the report. Say which values are abstract-only and which indices are not clamp-validated. Flexible.

## CLI Reference

```bash
uv run python clawbio.py run insulin-index --demo --output /tmp/iir_demo
uv run python clawbio.py run insulin-index --output /tmp/iir
uv run python skills/insulin-index-review/insulin_index_review.py --query "QUICKI children" --output /tmp/iir
```

| Flag | Meaning |
|---|---|
| `--output DIR` | Required. Where every file is written |
| `--demo` | Offline run on saved records |
| `--query TEXT` / `--input FILE` | Extra PubMed terms for the index search |
| `--max-papers N` | PubMed records inspected per query (default 40, max 100) |
| `--curation FILE` | Extra curated entries; validated on load |

## Demo

`--demo` reads 23 saved records: 19 PubMed XML abstracts and 4 PMC excerpts (the front matter and only the paragraphs that hold a quoted sentence, trimmed to avoid redistributing whole full texts whose licences vary). All were fetched on 2026-12-05 and are real records, not synthetic. The demo sends no request and does not search; it exercises quote verification, the formula withholding rules and every output file. A live run re-fetches each record in full and re-verifies every quote against it.

## Algorithm / Methodology

1. **Quote rule**: a value is reported as verified only if its quote occurs verbatim (whitespace-normalised, at least 8 characters) in the text of the source it cites.
2. **Formula rule**: a machine-readable expression exists only for a formula whose quote verified. `not_in_source` (nothing printed), `partial` (printed but not computable) and `unverified` (quote failed) all yield `expression: null`.
3. **Scope rule**: each row is `abstract_only` or `pmc_fulltext` according to the source cited. Nothing is called full-text unless PMC text was read.
4. **Cost tiers**: anthropometric (BMI, waist), fasting routine lab (glucose, TG, HDL-C), insulin, OGTT (timed samples), omics. A ClawBio classification by variable type, not a claim of the cited papers.
5. **Derived n**: where n is the sum of group sizes printed in the quote (for example 28 + 13 + 15), the row says "derived".
6. **Candidates**: sentences are matched with fixed patterns (clamp, r / rho / AUC, "N subjects"); no index is guessed.

## Example Queries

- "What is the SPISE formula, its units, and what clamp M-value cut-off did the authors report?"
- "Which indices were validated against HOMA-IR rather than the clamp?"
- "List proteomic markers validated against the clamp and the platform they used"

## Example Output

From `uv run python clawbio.py run insulin-index --demo`:

```
13 indices, 5 omics marker sets, 168 values; unverified quotes: 0; candidates: 0
```

`evidence_table.csv` (excerpt of 241 rows; the quote column is verbatim):

```
record_type,index_id,pmid,field,value,scope,quote_verified,quote
index,spise,27471037,formula,SPISE = 600 × HDL-C(0.185)/(TG(0.2) × BMI(1.338)),abstract_only,True,SPISE = 600 × HDL-C(0.185)/(TG(0.2) × BMI(1.338))
index,quicki,10902785,validation[10902785]:stat:r,0.78,abstract_only,True,"We defined a quantitative insulin sensitivity check index (QUICKI = 1/[log(I(0)) + log(G(0))]) that has substantially better correlation with SI(Clamp) (r = 0.78)"
index,gutt,10741566,formula,,abstract_only,True,   # empty value and quote; notes column says not_stated_in_source
```

`indices.json` (excerpt):

```json
{"id": "spise", "formula": {"status": "extracted", "expression": "600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338)",
 "scope": "abstract_only", "source_is_original_paper": true}}
{"id": "gutt", "formula": {"status": "not_in_source", "expression": null}}
```

## Output Structure

```
output_dir/
├── report.md              # key prior work, formulas, variables and tiers, clamp validations, omics markers, limits, disclaimer
├── evidence_table.csv     # one row per value: link, verbatim quote, scope, verification flag
├── indices.json           # machine-readable formulas, variables, units, cost tiers, validations, omics, key_prior_work marks
├── result.json            # standard envelope: counts, formula status, unverified_quotes
└── reproducibility/
    ├── commands.sh        # replay command
    ├── environment.yml    # pinned dependencies
    └── checksums.sha256   # SHA-256 of every output
```

## Dependencies

`requests` (live runs). Everything else is the standard library.

## Gotchas

- **The model will want to write HOMA-IR as `I × G / 22.5` from memory and attach the 1985 paper.** Do not. Matthews 1985 prints no formula in its abstract and its full text is paywalled. The formula here is quoted from an open-access paper that cites it and is marked as a secondary source.
- **The model will want to fill in the Gutt, Stumvoll and OGIS equations.** Do not. Their abstracts name inputs but print no equation; open-access papers that quote Stumvoll print coefficient sets that differ from each other and from the abstract's predictor list. The honest output is `formula: not_in_source`.
- **The model will want to call TyG-BMI, TG/HDL-C and Avignon "clamp-validated".** Do not. Their cited studies used HOMA-IR, the insulin suppression test and an FSIVGTT. The skill flags them; keep the flag.
- **The model will want to read the TyG abstract's `Ln(TG) x glucose/2` literally.** Do not. The abstract's brackets are ambiguous; an open-access paper citing it puts the product inside the log. Both texts are kept.
- **The model will want to assume QUICKI's log is natural.** Do not. The abstract writes `log` with no base; independent open-access papers print `log 10`.
- **The model will want to report a cost tier as the authors' claim.** Do not. Cost tier is a ClawBio classification by variable type.
- **The model will want to compare r and AUC values across rows and name a best index.** Do not. Populations, clamp protocols and outcome units differ.
- **The model will want to write the PREDIM equation.** Do not. The 2018 abstract names its inputs (OGIS, BMI, 2 h glucose, fasting insulin) and prints no coefficients, and the paper is not in PMC. The honest output is `formula: not_in_source`.
- **The model will want to read `key_prior_work` as the paper's own claim of importance.** Do not. It is a ClawBio classification made at the user's request. Its `reason` is a quoted, verified description of what the paper did; the `basis` field says the mark is ours. A `--curation` entry may carry the same field, with a quoted reason.

## Safety

- **Local-first**: only the public literature query and PMIDs / PMC ids leave the machine. No patient data is read or sent.
- **Disclaimer**: every report includes: *ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
- **No clinical use**: cut-offs quoted in the report (for example SPISE 6.61) are the authors' research cut-offs, quoted, not recommendations.
- **Mark what could not be confirmed**: absent values read "not stated in the source", never a guess.

## Agent Boundary

The agent dispatches the run, opens `report.md`, and explains it in plain language. The script performs retrieval, verification and extraction. The agent does not add formulas, units, constants or statistics from its own knowledge, and does not compute any index on user data.

## Integration with Bio Orchestrator

Routes here on "insulin sensitivity index", "surrogate index versus clamp" and index names (HOMA-IR, QUICKI, Matsuda, SPISE, TyG, METS-IR). Hand off to `insulin-evidence-mapper` when the user wants GEO datasets that could test an index.

## Chaining Partners

- `insulin-evidence-mapper`: finds GEO series that hold the variables an index here needs.
- `pubmed-summariser`: summarises any paper the evidence table points at.
- `bio-orchestrator`: routing.

## Maintenance

- **Review cadence**: every 6 months, or when PubMed changes an abstract (the live run reports quotes that stop verifying).
- **Staleness signals**: `unverified_quotes` above 0 in a live run; a new validation of an indexed formula; a retrievable full text for Gutt, Stumvoll or OGIS.
- **Deprecation**: retire if the curated source set is replaced by a maintained index-validation database.

## Citations

The curated extractions cite the papers listed in `data/curated_extractions.json` (`sources`), each by PMID or PMCID and link.
