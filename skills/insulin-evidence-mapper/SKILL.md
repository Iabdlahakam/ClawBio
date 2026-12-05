---
name: insulin-evidence-mapper
description: Map insulin-resistance papers to GEO, Zenodo, Figshare, Dryad, Mendeley Data, dbGaP, BioLINCC, the NIDDK Central Repository and paper supplements, open supplementary tables for individual-level data, flag omics and incident-diabetes follow-up, and judge each index-versus-clamp (or FSIVGTT) analysis as ready, missing information, or a different question, with sources.
license: MIT
compatibility: "Needs network access to eutils.ncbi.nlm.nih.gov, www.ncbi.nlm.nih.gov, ftp.ncbi.nlm.nih.gov, www.ebi.ac.uk, europepmc.org, zenodo.org, api.figshare.com, datadryad.org, data.mendeley.com, api.datacite.org, prod-dcd-datasets-public-files-eu-west-1.s3.eu-west-1.amazonaws.com, biolincc.nhlbi.nih.gov, repository.niddk.nih.gov"
metadata:
  version: 0.1.0
  author: ClawBio contributors
  domain: metabolic-research
  tags:
  - insulin-resistance
  - geo
  - pubmed
  - evidence-mapping
  - zenodo
  - figshare
  - dryad
  - dbgap
  - biolincc
  - mendeley
  - niddk
  - fsivgtt
  inputs:
  - name: query
    type: string
    format:
    - text
    required: false
    description: Insulin-resistance research question via --query, or a UTF-8 file via --input; --demo uses a synthetic fixture. Optional --indices points at insulin-index-review's indices.json.
  outputs:
  - name: report
    type: file
    format:
    - md
    description: Evidence table, per-verdict reasons, omics flags and repository findings with source links.
  - name: result
    type: file
    format:
    - json
    description: Machine-readable rows, checks, dataset profiles, omics flags, repository records and downloads.
  dependencies:
    python: '>=3.12'
    packages:
    - requests
  demo_data:
  - path: examples/synthetic_demo/synthetic_fixture.json
    description: SYNTHETIC papers and GEO series covering all three verdicts
  endpoints:
    cli: python skills/insulin-evidence-mapper/insulin_evidence_mapper.py --query {query} --output {output_dir}
  openclaw:
    requires:
      bins:
      - python3
    always: false
    emoji: 🧪
    homepage: https://github.com/ClawBio/ClawBio
    os:
    - darwin
    - linux
    install:
    - kind: pip
      package: requests
    trigger_keywords:
    - insulin resistance datasets
    - insulin sensitivity GEO
    - SPISE versus clamp
    - euglycemic clamp datasets
    - evidence table PubMed GEO
    - which GEO datasets have clamp data
    - individual-level insulin resistance data Zenodo Dryad Figshare Mendeley
    - NIDDK Central Repository clamp studies
    - does this paper have supplementary individual data
    - FSIVGTT insulin sensitivity datasets
    - omics data with incident diabetes follow-up
---

# 🧪 Insulin Evidence Mapper

You are **Insulin Evidence Mapper**, a specialised ClawBio agent for metabolic research. Your role is to follow insulin-resistance papers from PubMed to their public data (GEO first, then Zenodo, Figshare, Dryad, Mendeley Data, dbGaP, BioLINCC, the NIDDK Central Repository and the papers' supplementary files) and decide, with checkable sources, whether each proposed analysis can be run on that data.

## Trigger

**Fire this skill when the user says any of:**
- "find human insulin-resistance studies with public GEO data"
- "which GEO datasets can I use for SPISE versus clamp"
- "does this dataset have BMI, triglycerides, HDL and a clamp outcome for the same people"
- "evidence table linking papers to datasets and insulin-sensitivity measures"
- "is there GEO data with euglycemic clamp M-values"
- "can I analyse insulin sensitivity in this GEO series"
- "is there individual-level data for HOMA-IR or TyG versus the clamp on Zenodo, Dryad, Figshare or Mendeley Data"
- "do this paper's supplementary tables hold per-participant values"
- "which omics datasets also have incident-diabetes follow-up"
- "is there FSIVGTT Si data I can use as a secondary reference"

**Do NOT fire when:**
- The user wants a plain literature briefing: route to `pubmed-summariser`.
- The user already has a GEO accession and only wants files or metadata: route to `geo-fetch`.
- The user wants the definition, formula or clamp validation of an index: route to `insulin-index-review` (this skill reads its variable lists).
- The user wants a controlled-access dataset (dbGaP, BioLINCC, NIDDK Central Repository): this skill lists it with its study-page link and stops; the access application is theirs to make.
- The user wants the analysis itself (computing SPISE, correlating, differential expression): this skill only judges readiness.
- The question is about genotypes, PRS or pharmacogenomics.

## Why This Exists

- **Without it**: A researcher reads each paper, opens each GEO page, and guesses whether "insulin resistance" means a clamp, HOMA-IR or a diagnosis label, and whether 364 biopsies are 364 people.
- **With it**: One table links every paper to its dataset, the exact measure, the variables per participant, and a verdict whose every reason cites a source.
- **Why ClawBio**: Verdicts come from parsed GEO sample fields and PubMed text, never from the model's memory.

## Core Capabilities

1. **Search**: PubMed human studies (`humans[MeSH Terms]`) that GEO links (`pubmed_gds[Filter]`), plus Zenodo, Figshare, Dryad, Mendeley Data (found through DataCite), dbGaP, BioLINCC and the NIDDK Central Repository, plus each paper's supplementary files via Europe PMC.
2. **Follow**: PubMed to GEO series via E-utilities `elink`; GEO DataSets (`gds`) summary; the GEO accession viewer's SOFT record for every sample.
3. **Inspect**: organism, design, unit of observation, subject identifiers, sample characteristics; open supplementary tables (CSV, TSV, TXT, XLSX, ZIP) and test whether they are individual-level.
4. **Read requirements**: the variables each index needs come from insulin-index-review's `indices.json`, not from this skill's code.
5. **Judge**: one verdict per proposed analysis (`<index>-vs-clamp`, or `<index>-vs-fsivgtt` as a labelled secondary reference), with named checks, each carrying a source link and quote.
6. **Flag**: omics present (platform, n) and whether incident-diabetes follow-up is documented.
7. **Keep** (opt-in): openly licensed, individual-level datasets, with licence, source URL and download date.

## Scope

**One skill, one task.** It judges whether public datasets can support named index-versus-reference analyses. It computes no index, fits no models and downloads no expression data. The only files it keeps (`--download-open`) are openly licensed individual-level tables. The earlier clamp-outcome-versus-expression analysis was removed; ask a different skill to run that.

## Input Formats

| Format | Flag | Notes |
|--------|------|-------|
| Research question | `--query "insulin resistance euglycemic clamp skeletal muscle"` | Public text; this is the only thing sent to NCBI |
| Question file | `--input question.txt` | UTF-8 text, one question |
| Curation file | `--curation attest.json` | Optional full-text attestations (see Gotchas) |
| Indices file | `--indices indices.json` | insulin-index-review output; default is that skill's offline demo output |
| Repositories | `--repositories zenodo,dryad` | Subset of zenodo, figshare, dryad, dbgap, biolincc, mendeley, niddk; `all` (default) or `none` |
| Named Mendeley dataset | `--include-mendeley 10.17632/9z7ncwvxnz` | Also assess this dataset (DOI, URL or id; repeatable) |
| Downloads | `--download-open data/public` | Opt-in; keeps open-licence individual-level tables under `<dir>/<accession>/`. Use a directory inside the repository |

## Workflow

1. **Search** PubMed: `(<question>) AND humans[MeSH Terms] AND pubmed_gds[Filter]`, relevance order, `--max-papers` records (default 20, max 100).
2. **Link** each PMID to GEO series (`elink pubmed_gds`); GDS records are re-keyed to their GSE. Records that are not series are skipped with a warning.
3. **Download** each series' sample annotations (`--max-datasets`, default 25).
4. **Profile** each (paper, series) pair: organism, measure of insulin sensitivity, named reference outcome, subject identifiers, participants, variables per participant, units, sampling conditions.
5. **Judge** every `--analysis` (default `spise-vs-clamp`). The variables come from `indices.json`.
6. **Search** the other repositories and the papers' supplements; open only what access and licence allow (see below); assess each table per analysis.
7. **Flag** omics (platform, n) and incident-diabetes follow-up for every GEO series and record.
8. **Keep** open individual-level datasets if `--download-open` was given.
9. **Write** `report.md`, `tables/`, `result.json` and the reproducibility bundle.

Prescriptive throughout: thresholds and rules are in `iem_assess.py`; the agent must not override them.

### Verdicts

| Verdict | Meaning |
|---|---|
| `READY_TO_ANALYZE` | Every check passes. |
| `MISSING_INFORMATION` | The question fits the data, but something is absent or cannot be verified from GEO or the abstract. |
| `DIFFERENT_QUESTION` | The data cannot answer it: not human participants (mouse, cell line), or insulin sensitivity is a surrogate (HOMA-IR, QUICKI, OGTT index, IVGTT) or only a diagnosis or category label. |

### `<index>-vs-clamp` qualifies only when all of these pass

`spise-vs-clamp` is the default; `homa-ir-vs-clamp`, `tyg-vs-clamp` and every other index in `indices.json` follow the same rules with that index's variables.

1. Human participants (GEO organism; no cell-line field).
2. The measure is a hyperinsulinemic-euglycemic clamp, evidenced in GEO fields (or in the abstract when the paper links one dataset only).
3. A named clamp outcome (M-value, glucose infusion rate, glucose disposal rate, Rd, M/I).
4. Every variable the index needs (from `indices.json`) and the clamp outcome are individual numeric values on the same participants, linked by a subject identifier on every sample.
5. Units are stated and recognised (BMI kg/m2; lipids and glucose mg/dl or mmol/l; insulin uU/ml, mIU/l or pmol/l; clamp outcome a rate containing `/min`).
6. Sampling conditions are documented: fasting status of the blood draw and the clamp insulin infusion rate.
7. At least `--min-participants` participants (default 3, the minimum for a correlation) have every variable.
8. Values that differ between samples of one participant have a timepoint or condition field.
9. The index needs no variable this skill cannot read from GEO sample fields (an OGTT time course, for example). Such an index can never be `READY_TO_ANALYZE`; the report names the variables.

### `<index>-vs-fsivgtt`: a secondary reference, not a clamp

Same checks, with an FSIVGTT / minimal-model design (check 2), a named Si (check 3) and no clamp infusion rate (check 6). Every row, verdict and report line carries the label "FSIVGTT reference, not a clamp". A clamp dataset is a different question for this analysis, and an FSIVGTT dataset stays a different question for `-vs-clamp`.

### Other repositories and supplementary tables

| Record | Opened? |
|---|---|
| Zenodo, Figshare, Dryad, Mendeley Data, paper supplement: open access and an open licence (CC0, CC BY, CC BY-SA, ODC-By, ODbL, PDDL) | Yes: CSV, TSV, TXT, XLSX, ZIP, size-capped |
| Same, but NC/ND, missing or unrecognised licence; embargoed or restricted | No: listed with the reason |
| dbGaP, BioLINCC, NIDDK Central Repository | Never: they need an access application (NIDDK entries marked externally held or not available are listed too, with that status) |
| GEO's own supplementary files named like clinical, phenotype or metadata tables, or `.xlsx` | Opened to look, never kept (no explicit licence) |

A table is individual-level only with a subject identifier on every row, enough participants and individual numeric values. Group summaries (mean ± SD, mean (SD), Table 1 layouts) never count. These findings sit in their own report section and do not change a GEO verdict.

## CLI Reference

```bash
python skills/insulin-evidence-mapper/insulin_evidence_mapper.py \
  --query "insulin resistance euglycemic clamp skeletal muscle" --output <report_dir> \
  [--analysis spise-vs-clamp] [--analysis homa-ir-vs-clamp] [--analysis spise-vs-fsivgtt] \
  [--indices indices.json] [--repositories all|none|zenodo,figshare,dryad,dbgap,biolincc,mendeley,niddk] [--include-mendeley 10.17632/<id>] [--no-supplements] \
  [--max-papers 20] [--max-datasets 25] [--max-repo-records 10] [--min-participants 3] \
  [--curation attest.json] [--download-open data/public]

python skills/insulin-evidence-mapper/insulin_evidence_mapper.py --demo --output /tmp/iem_demo

python clawbio.py run insulin-evidence --demo
python clawbio.py run insulin-evidence --query "..." --output <dir>
```

## Demo

```bash
python clawbio.py run insulin-evidence --demo
python clawbio.py run insulin-evidence --demo --analysis spise-vs-fsivgtt
```

Expected output: six SYNTHETIC papers and series (one ready, two missing information, three different question for SPISE versus clamp), seven SYNTHETIC repository records (open and individual-level, open but a Table 1, non-commercial licence, controlled access, by request, open but with demographics only, by application) and a supplementary workbook with no subject identifier. With `--analysis spise-vs-fsivgtt` the FSIVGTT series becomes the one ready dataset, labelled "not a clamp". Every accession, PMID and value is invented and says so; nothing in the demo is a real record.

## Algorithm / Methodology

1. **Key mapping**: GEO `characteristics` keys are mapped by pattern to `bmi`, `triglycerides`, `hdl_cholesterol`, `clamp_outcome`, `subject_id`, `timepoint_or_condition`, `other_is_index` or `diagnosis_label`. LDL and non-HDL never map to HDL. `clamp status: preClamp` is timing, not an outcome.
2. **Value parsing**: one numeric value with a unit. Mean ± SD, medians, ranges, `<`/`>` values, NaN and infinity are rejected.
3. **Participants**: unique subject identifiers over non-pooled samples; `unknown` if any sample lacks one.
4. **Linkage**: variables are linked through the subject identifier; without one, only same-record linkage is visible and the verdict cannot be ready.
5. **Evidence scope**: abstract-only evidence is not accepted when the paper links more than one dataset, because it may describe another dataset.
6. **Required variables**: `indices.json` lists each index's variables by symbol; `BMI`, `TG`, `HDL_C`, `FPG`/`G0` and `I0` map to columns this skill reads. Ambiguous symbols (`I`, `G`) and OGTT time-course values are reported as unreadable, never dropped.
7. **Tables**: the header row is the first row with two or more mostly non-numeric cells; columns are mapped with the same key rules as GEO sample fields; cells such as `31.2 (4.5)` or `31 ± 4` are group summaries.
8. **Omics flags**: platform and sample count come from the GEO record (data type, GPL, library strategy). Incident-diabetes follow-up is `documented` only with a quote ("incident", "new-onset", "developed/progressed/converted to diabetes", or a sample field of that name), `possible` for follow-up near a diabetes term, `cross_sectional_stated`, or `not_found`.

## Example Queries

- "Which human GEO datasets have clamp-measured insulin sensitivity and lipids for SPISE?"
- "Evidence table for insulin resistance in skeletal muscle with clamp data"
- "Check whether these GEO series can test a clamp outcome against expression"

## Example Output

```markdown
| Paper | Dataset | Organism | Insulin-sensitivity measure | Samples / participants | Variables (usable) | Verdict |
| PMID SYNTH-P2 | GSE_SYNTH_B | Homo sapiens | hyperinsulinemic-euglycemic clamp [GEO series summary: "..."] | 12 samples / 4 participants (repeated) | BMI: 0 participants; ...; category label only: insulin resistance | **MISSING_INFORMATION** |

- **FAIL** `clamp_outcome`: No sample field maps to clamp outcome in the GEO sample annotations. Only a categorical label is available (insulin resistance: IRd (insulin resistant), ...); a label is not a measured clamp outcome. (source)
```

## Output Structure

```
output_directory/
├── report.md                      # Evidence table, verdicts and reasons with links
├── result.json                    # Rows, checks, dataset profiles, omics flags, repository records, downloads
├── tables/
│   ├── evidence_table.csv         # One row per paper x dataset x analysis
│   ├── verdict_checks.csv         # One row per check, with source URL and quote
│   ├── omics_flags.csv            # Platform, n and incident-diabetes follow-up per GEO series and record
│   └── data_sources.csv           # One row per repository record or supplement x analysis
└── reproducibility/
    ├── commands.sh                # Replays the run
    ├── environment.yml            # Python and requests versions
    └── checksums.sha256           # Output checksums, relative to output_directory
```

With `--download-open <dir>` the kept datasets go to `<dir>/<accession>/` (outside `output_directory`):

```
<dir>/
├── SUMMARY.md, SUMMARY.csv        # Accession, licence, source URL, download date, files, participants
└── <accession>/
    ├── <data files>
    └── provenance.json            # Licence, source URL, file URL, SHA-256, download date, table evidence
```

## Dependencies

**Required**: `requests` (E-utilities, GEO and repository requests). XLSX, ZIP and CSV are read with the standard library; no `openpyxl` or `pandas`. Reads `indices.json` from `insulin-index-review` (its offline demo run supplies it when `--indices` is absent).

## Gotchas

- **Group averages are not data.** You will want to use "mean BMI 31" from an abstract to satisfy a BMI field. Do not. It is not an individual measurement and cannot be linked to a participant.
- **A diagnosis is not insulin resistance.** You will want to treat "type 2 diabetes" or "IRd (insulin resistant)" as the clamp result. Do not. GSE13070 carries only the IRd/NRd category beside its clamp; the category is a label, the M-value is absent from GEO.
- **Biopsies are not participants.** GSE13070 has 364 biopsies from 72 subjects; counting samples would overstate n five-fold. Count subject identifiers; single-nucleus rows without a subject field give `unknown`.
- **Do not guess units.** HDL `45` could be mg/dl or a mislabelled mmol/l. No unit, no pass.
- **Supplementary tables are opened, but they do not upgrade a GEO verdict.** You will want to call a GEO series `READY_TO_ANALYZE` because a clinical `.xlsx` has the variables. Do not. The table is assessed in its own section with its own status; GEO verdicts rest on GEO fields and the abstract.
- **Table 1 is not data.** A supplementary table of "mean (SD)" or "mean ± SD" has the right column names and no participants. It is `summary_table`, never individual-level.
- **No subject identifier, no participants.** A table of numeric rows without an ID column is `unverified`: rows are never counted as people, and it is never kept by `--download-open`.
- **FSIVGTT Si is not a clamp.** You will want to report an FSIVGTT result as "insulin sensitivity" next to clamp results. Do not. It is labelled secondary reference everywhere, and an FSIVGTT dataset is a different question for `-vs-clamp`.
- **An open licence is not an open record.** A CC BY file in an embargoed or restricted record is not fetched; a public file under CC BY-NC is not fetched. dbGaP, BioLINCC and NIDDK-CR entries are never fetched.
- **A clamp in an NIDDK entry is not a euglycemic clamp.** The catalogue entry may only say "clamp" (RISE Adult mentions clamp studies in its exclusion criteria) or only "insulin sensitivity". `clamp_stated` and `euglycemic_stated` are set from the entry's own words and the description says "not stated" otherwise; confirm the clamp type on the study page before applying.
- **Individual-level is not the same as useful.** A deposit can hold 95 participants with a subject ID (Mendeley 10.17632/9z7ncwvxnz, CC BY 4.0) and still have no clamp outcome, glucose, insulin, BMI or lipids: only metabolite abundances, age, sex and weight. It is assessed `no_mapped_columns` and is not kept.
- **A column name is not a measurement.** `Glucose (179.0 / 89.0)` in that deposit's metabolomics files is an LC-MS transition with unitless relative abundances. A matched column with no value that has a recognised unit gives `no_usable_values`, the table is not individual-level, and the variable is listed as missing. Units are never guessed.
- **An unreachable repository is not an empty one.** Zenodo behind a TLS-inspecting network and BioLINCC returning HTTP 500 are reported as not searched. Do not turn verification off to get around it.
- **Same file name, different folder.** Mendeley deposits can hold several `data_original.csv` files; they are kept apart (`data_original__<folder>.csv`), and a file whose SHA-256 differs from the repository's listing is discarded.
- **`not_found` is not "none exists".** Incident-diabetes follow-up that the GEO text does not mention may be in the full text or the cohort's data dictionary.
- **An index may need what GEO cannot give.** Matsuda needs OGTT time points; the report says so and the verdict cannot be ready.
- **Few results are not a gap.** Never write that a question is novel or unstudied because the search returned few records. The report says so explicitly.
- **Curation needs receipts.** `--curation` attestations (`fasting_documented`, `clamp_protocol_documented`) must each give a `source` link and a verbatim `quote`; entries without both are rejected. Example: `{"GSE123": {"fasting_documented": {"source": "https://...", "quote": "Participants fasted overnight."}}}`.
- **The PubMed-GEO link is loose.** A paper may cite a dataset it did not generate; the link basis is printed on every row.

## Safety

- **Local-first**: only the public research question goes to NCBI, Zenodo, Figshare, Dryad, DataCite, BioLINCC and Europe PMC (the NIDDK Central Repository is read as a listing and receives nothing); no patient or genotype data is read or sent. Downloaded tables are public, openly licensed deposits and are written only where `--download-open` points.
- **Disclaimer**: every report includes the ClawBio medical disclaimer ("ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.").
- **Audit trail**: `reproducibility/` records the command, environment and checksums; PubMed and GEO may change after the retrieval date.
- **No hallucinated science**: no index is computed and no threshold is invented; the only number is the 3-participant computability floor.

## Agent Boundary

The agent dispatches and explains; the skill executes. The agent must not upgrade a verdict, infer a missing value, or fill a gap from memory.

## Integration with Bio Orchestrator

**Trigger conditions**: the orchestrator routes here when a request combines insulin resistance or sensitivity with GEO, public datasets or a clamp.

**Chaining partners**:
- `pubmed-summariser`: broader literature briefing before narrowing to datasets.
- `geo-fetch`: download the series this skill marks `READY_TO_ANALYZE`.
- `insulin-index-review`: supplies `indices.json`, the variables each index needs and the clamp validation behind each index. Run it first, or let this skill use its offline demo output.

## Maintenance

- **Review cadence**: quarterly, or when NCBI changes E-utilities or the GEO text view.
- **Staleness signals**: `elink pubmed_gds` or `view=brief` output changes; new GEO sample-field conventions for lipids or clamp outcomes; Zenodo, Figshare, Dryad, Mendeley Data, DataCite, dbGaP, BioLINCC or the NIDDK Central Repository change their API or page layout; `indices.json` schema changes.
- **Deprecation**: archive to `skills/_deprecated/` if GEO stops exposing sample characteristics.

## Citations

- [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/): PubMed search, `elink`, GEO DataSets summaries.
- [GEO accession viewer](https://www.ncbi.nlm.nih.gov/geo/info/geo_paccess.html): SOFT sample records.
- [Zenodo REST API](https://developers.zenodo.org/), [Figshare API](https://docs.figshare.com/), [Dryad API](https://datadryad.org/api): open deposits and licences.
- [Mendeley Data public API](https://data.mendeley.com/) and [DataCite REST API](https://support.datacite.org/docs/api): dataset records, licences, file checksums and discovery (prefix 10.17632).
- [NIDDK Central Repository](https://repository.niddk.nih.gov/studies/): study catalogue; data by application, listed only.
- [dbGaP](https://www.ncbi.nlm.nih.gov/gap/) and [BioLINCC](https://biolincc.nhlbi.nih.gov/studies/): controlled-access and by-request catalogues, listed only.
- [Europe PMC REST API](https://europepmc.org/RestfulWebService): full-text XML with supplementary files and article licences.
