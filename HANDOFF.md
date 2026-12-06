# HANDOFF: diabetes-reclassifier

Branch `insulin-index`. Nothing has been pushed. Skill folder: `skills/diabetes-reclassifier/` (CLI alias `diabetes-reclass`). Written 2026-12-06 from the state at commit `2f719da5`.

## What it does

From a VCF (full function) or a 23andMe/AncestryDNA array (reduced function), plus optional clinical inputs (age at diagnosis, BMI, autoantibodies, C-peptide, family history, duration), it reports a type 1 genetic risk score, a monogenic-diabetes screen, partitioned type 2 scores, and **one** recommended confirmatory test. It does not diagnose, choose treatment or classify variants itself. Every number is a verbatim, hash-pinned quote or is withheld with a reason code. Ancestry decides REPORT / RAW_ONLY / ABSTAIN. Everything runs locally; the report carries the ClawBio disclaimer.

## Modules and status

| Module | Code | Status |
|---|---|---|
| 1. Type 1 score: GRS2 (Sharp 2019, PGS000024), interval, Table 1 centile bracket | `dbr_t1d.py`, `dbr_gate.py`, `dbr_pgs.py` | Implemented, **VCF only**. Array input is UNSUPPORTED (`ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE`: 4 of 14 DR-DQ tags, rs12527228, rs17843689, rs1794265, rs9275490, are strand-ambiguous without a REF base). Gate is European-only: EUR reports, AMR raw only, AFR/SAS/EAS/MID abstain. The PGS Catalog comparison (34 scores), rules, selection history and fixtures are kept as provenance in every report. Oram 2016 / Patel 2016 weights were **not obtainable** (papers not open access); only the PubMed abstracts are quoted, and `dbr_oram.py` is off the reported path. |
| 2. Monogenic screen (GCK, HNF1A, HNF4A, ClinGen MDEP expert-panel ClinVar records returned unchanged) | `dbr_monogenic.py` | Implemented, VCF only (arrays are refused). Refuted genes (BLK, KLF11, PAX4, APPL1) are never read. |
| 3. Partitioned PGS (Udler 2018, five clusters) plus the recommendation list (ISPAD 2022 quotes; one rule marked a design choice) | `dbr_partition.py`, `dbr_clinical.py` | Implemented. Works for arrays and VCFs. |

I did not re-read the original three-module brief while writing this. The table follows what SKILL.md and the code say. If your numbering of modules differs, SKILL.md "Core Capabilities" is authoritative.

## Commits (skill folder)

1. `09eb16ed` the skill: GRS2 score, ClinGen MDEP screen, partitioned PGS, confirm-next. Also touched `clawbio/cli.py`, `docs/data-handling.md`, `skills.html`, `skills/catalog.json`, `skills/directory.json`.
2. `35d3b067` Oram 2016 module with weights withheld (source not open access).
3. `931a98b2` type 1 score from the PGS Catalog (PGS004174) in place of Oram weights.
4. `2f719da5` GRS2 (PGS000024) reported; catalogue comparison kept as provenance; array path documented as unsupported; mutation check re-run (38 of 38 killed).

Rule history (also in the report and SKILL.md): the first selection chose PGS004174 (AUROC 0.71, n=45,334). It was revised to rank by evaluation sample size, and ancestry breadth is documented in the gate table instead of filtering. The first result is deliberately kept on record.

## Verification design

- **Quote resolution** (`dbr_sources.py`, `curation/curation.json`): each source excerpt has a pinned SHA-256; every number, row and quote must appear word for word in its saved excerpt. A claim that fails is withheld with a reason code, never repaired. Tests: `tests/test_dbr_sources.py`.
- **Known-answer tests**: expected values come from outside the repo, with the source cited in each docstring. Examples: GRS2 against the published Table 1 centile rows, PGS catalogue file row counts and weights (`test_dbr_pgs.py`), Ensembl alleles from saved fixtures. Hypothesis property tests cover maths and parsing.
- **Negative controls**: neutral and low-risk synthetic genomes must not score high, a non-European genome must abstain, an unusable or missing DR-DQ tag must give no score, and an array must give no type 1 score whatever the genotype (`tests/test_dbr_pipeline.py`).
- **Strand/build tests**: the same synthetic person (`dbr_synthetic.py`) is fed in eight ways (array or VCF, GRCh37 or GRCh38, forward or flipped strand) and results must be byte-identical. A VCF REF base settles strand; an array needs both strands to agree, otherwise `ambiguous_strand` (`tests/test_dbr_genotype.py`, pipeline tests).
- **Catalogue cross-check**: curated GRS2 betas versus the catalogue file (51 of 51 same allele, 46 within 0.005, 5 HLA betas differ by up to 0.009, unexplained). It is reported, not corrected.
- **Mutation script** (`dbr_mutation.py`, `mutation/mutations.json`): 38 mutations of the safety rules applied to a copy of the skill; each must make the suite fail. Last run: 38 of 38 killed, recorded in `mutation/mutation_result_2026-12-06.json`. A mutation's `old` text must occur exactly once in its file, so refactoring a mutated line breaks `test_dbr_mutation.py` until the mutation is updated.
- **Reproducibility replay**: every run writes `reproducibility/` (`commands.sh`, `environment.yml`, `checksums.sha256`), last. Replay and checksum verification were run on the demo output and passed.
- **`--verify-live`: does not exist.** I could not find that flag anywhere in the skill. Live checks are the maintainer fetch tools (`dbr_fetch.py`, `dbr_fetch_pgs.py`), which re-download sources into dated fixtures. Say whether you want a `--verify-live` mode added.

## Commands

Run from the repo root (`uv sync` first).

```bash
# Skill tests / whole suite / demo snapshot only
uv run pytest skills/diabetes-reclassifier/tests -q
uv run pytest tests/ skills/diabetes-reclassifier/tests -q
uv run pytest skills/diabetes-reclassifier/tests -m demo_snapshot -q
# re-pin the snapshot only when a number is meant to move
uv run pytest skills/diabetes-reclassifier/tests -m demo_snapshot --inline-snapshot=fix

# Conformance and catalogue
uv run agentskills validate skills/diabetes-reclassifier
uv run python scripts/generate_catalog.py

# Demo (output dir must be empty or a previous run)
uv run python clawbio.py run diabetes-reclass --demo --output <dir>

# Reproducibility replay and checksums
cd <dir> && CLAWBIO_ROOT=<repo root> bash reproducibility/commands.sh
cd <dir> && sha256sum -c reproducibility/checksums.sha256

# Mutation check (about 38 suite runs; slow)
uv run python skills/diabetes-reclassifier/dbr_mutation.py --output skills/diabetes-reclassifier/mutation
uv run python skills/diabetes-reclassifier/dbr_mutation.py --output <dir> --only M01 M37

# Maintainer tools (network; refresh dated fixtures)
uv run python skills/diabetes-reclassifier/dbr_fetch.py --downloads <dir>
uv run python skills/diabetes-reclassifier/dbr_curate.py --downloads <dir> --date YYYY-MM-DD
uv run python skills/diabetes-reclassifier/dbr_fetch_pgs.py --work <dir> --date YYYY-MM-DD
```

Last full result: 1132 passed, 5 skipped, 2 xfailed (`tests/` plus the skill tests). I did not investigate the skips and xfails.

## Open items

- Missing VCF sites: the workflow in `skills/diabetes-reclassifier/SKILL.md` says to count an absent site as homozygous reference, while this handoff says it counts as missing. Leave the workflow and logic as they are in this session and follow the existing tests. An absent record alone cannot establish callability. Treat it as missing unless there is positive, sample-specific evidence of callability, such as a gVCF reference block or a callable-regions file. Only a reference call supported by the file can establish the reference genotype.

- `--verify-live` is not implemented (see above).
- Whether common consumer arrays carry all 14 DR-DQ tag probes was not checked.
- Whether exome VCFs contain the 14 DR-DQ tags and the other score variants was not measured (no exome target file).
- 5 HLA-locus betas differ from the catalogue by 0.006 to 0.009; the cause is unexplained.
- The selection rules, the MHC rule, the ranking by sample size, the 0.005 tolerance and `MIN_COVERAGE` of 0.9 are design choices, not published rules.
- Oram 2016 weights remain uncurated. Getting them needs the full text (or the supplement) from a legitimate source; do not substitute.
- PGS000833 (positions but no rsIDs) is rejected by this pipeline's allele lookup, not by a fault of the score.
- The gwas-prs skill's `calculate_prs` matches rsIDs without strand, build or VCF handling and mis-scores opposite-strand files. Here it is only a test oracle on forward-strand files.
- The gate admits Europeans only; the catalogue's African American (0.851, n=366) and Hispanic (0.935, n=412) evaluations are shown for information.
- `skills.html` and `skills/directory.json` are generated or drift-tested; regenerate the catalogue after any SKILL.md front-matter change.
- Nothing has been pushed or opened as a PR.

## House rules (from AGENTS.md and this work)

- Tests first, red then green, for every change; Hypothesis property for maths and parsing; at least one known-answer test whose expected value comes from outside the repo, with its source cited.
- Run Python through `uv run`. Write only under `--output`. Paths: `pathlib`, no absolute input paths in reports or `result.json` (only `reproducibility/commands.sh` may hold real paths).
- The reproducibility bundle goes through `clawbio.common.reproducibility` and is written last.
- SKILL.md stays under 500 lines (now about 320) and keeps every template section.
- Every report carries the disclaimer: "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
- No invented science: a value that cannot be quote-verified is withheld, not repaired or guessed. Mark what was not confirmed.
- A missing VCF site is missing, never assumed reference for coverage counting; coverage below the threshold means no score.
- Do not hide history: keep superseded selections and withheld modules on record.
- Commit only, **do not push**. Commit trailer: `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`. Keep summaries short.
- One skill per PR when this goes up; fill in `.github/PULL_REQUEST_TEMPLATE.md` and report test counts.
