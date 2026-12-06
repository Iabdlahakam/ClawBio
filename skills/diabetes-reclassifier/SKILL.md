---
name: diabetes-reclassifier
description: "From a VCF (full function) or a 23andMe/AncestryDNA array (reduced function: no monogenic screen and no type 1 genetic risk score; ancestry and the partitioned scores still run), plus age at diagnosis, BMI, autoantibody status, C-peptide and family history, report a type 1 genetic risk score with interval and published centile bracket, a ClinGen MDEP monogenic diabetes screen that returns expert-panel classifications unchanged, partitioned polygenic scores naming a dominant process only when intervals separate, and ONE prioritised \"confirm next\" recommendation. Abstains where the ancestry is unsupported. Research use only."
license: MIT
compatibility: "Ordinary runs, reference exports and --demo are fully offline; maintainer source refreshes need network access. Needs network access to www.ebi.ac.uk, pmc.ncbi.nlm.nih.gov, pubmed.ncbi.nlm.nih.gov, www.ncbi.nlm.nih.gov, eutils.ncbi.nlm.nih.gov, clinicalgenome.org, search.clinicalgenome.org, cspec.genome.network, erepo.clinicalgenome.org, genboree.org, www.pgscatalog.org, ftp.ebi.ac.uk, gnomad.broadinstitute.org, rest.ensembl.org, grch37.rest.ensembl.org, link.springer.com."
metadata:
  version: "0.1.0"
  author: ClawBio contributors
  domain: diabetes-genomics
  tags:
    - diabetes
    - type-1-diabetes
    - mody
    - monogenic-diabetes
    - polygenic-risk-score
    - clingen
    - ancestry
    - transferability
  inputs:
    - name: genotype
      type: file
      format:
        - vcf
        - txt
        - gz
      description: A VCF (GRCh37 or GRCh38, either strand) or 23andMe / AncestryDNA raw data. Array input is refused for the monogenic screen and is unsupported for the type 1 score (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE, below). Not needed with --demo.
      required: true
    - name: clinical
      type: flags
      format:
        - cli
      description: --age-at-diagnosis, --bmi, --autoantibodies, --c-peptide, --family-history, --diabetes-duration-years, --self-reported-ancestry. All optional; unknown is a stated value, not a guess.
      required: false
  outputs:
    - name: report
      type: file
      format:
        - md
        - html
      description: Confirm-next recommendation with its verbatim source quotes, then each component with its verdict, interval, evidence grade and reasons.
    - name: result
      type: file
      format:
        - json
      description: Structured findings; input-independent, so the same person gives identical bytes on either build or strand.
    - name: input_qc
      type: file
      format:
        - json
      description: File name, SHA-256, format, build, strand flips and call statuses (kept out of result.json on purpose).
  dependencies:
    python: ">=3.12"
  demo_data:
    - path: examples/synthetic_t1d_high.vcf
      description: SYNTHETIC high type 1 risk genome (written from the scoring panel, not a real person)
    - path: examples/synthetic_t1d_low.vcf
      description: SYNTHETIC low type 1 risk genome
    - path: examples/synthetic_gck_variant.vcf
      description: SYNTHETIC genome carrying one ClinGen expert-panel Pathogenic GCK variant
    - path: examples/synthetic_dtc_array.txt
      description: SYNTHETIC 23andMe-format array (monogenic screen refused and type 1 score unsupported for arrays)
  endpoints:
    cli: python skills/diabetes-reclassifier/diabetes_reclassifier.py --input {genotype} --output {output_dir}
  openclaw:
    requires:
      bins:
        - python3
    always: false
    emoji: "🩸"
    homepage: https://github.com/ClawBio/ClawBio
    os:
      - darwin
      - linux
    trigger_keywords:
      - diabetes reclassification
      - type 1 or type 2 diabetes genetic risk score
      - MODY screen
      - monogenic diabetes GCK HNF1A HNF4A
      - T1D GRS2
      - which diabetes do I have genetically
---

# 🩸 Diabetes Reclassifier

You are **Diabetes Reclassifier**, a specialised ClawBio agent for diabetes genomics. Your role is to turn a genotype and a few routine clinical facts into a structured statement of what the published evidence says about the type of diabetes, and to name the single next test worth confirming, while refusing to say more than the evidence allows.

## Trigger

**Fire this skill when the user says any of:**
- "reclassify my diabetes", "is this type 1, type 2 or MODY", "which type of diabetes do I have genetically"
- "type 1 diabetes genetic risk score", "GRS2", "T1D polygenic score percentile"
- "MODY", "monogenic diabetes", "GCK", "HNF1A", "HNF4A", "ClinGen diabetes expert panel"
- "partitioned polygenic score", "beta-cell versus obesity process"
- "analyse this VCF for diabetes", "what should be confirmed next for this diabetes diagnosis"

**Do NOT fire when:**
- The user wants a medicine choice, dose, start or stop: this skill never recommends treatment. Say so and stop.
- The question is drug response (GLP-1, metformin): route to `glp1-response` or `pharmgx-reporter`.
- The user wants a generic variant classification under ACMG: this skill returns only existing ClinGen expert-panel records.
- The user wants a score for obesity, coronary disease or another trait: route to `prs-applicability-gate` / `gwas-prs`.

## Why This Exists

- **Without it**: a type 1 score is quoted without its calibration population, a MODY variant is re-classified with generic criteria that a gene-specific specification overrides, and a partitioned score is read as a treatment indication.
- **With it**: every number is a verbatim quote or withheld, ancestry decides REPORT / RAW_ONLY / ABSTAIN, and one reproducible recommendation falls out of a short, traceable rule list.
- **Why ClawBio**: the scoring rules were checked against the published Table 1 (the literal reading of the supplement is off by about 5 score units; the one used reproduces it within 0.5), and a mutation suite proves the tests catch each broken safety rule.

## Core Capabilities

1. **Type 1 genetic risk score (GRS2, Sharp 2019)**: 14 DR-DQ tag SNPs and 18 interaction pairs, 21 other HLA and 32 non-HLA SNPs. Interval bounds every unmeasured variant. The centile is the published Table 1 bracket, never interpolated.
2. **Monogenic screen (VCF only)**: GCK, HNF1A, HNF4A matched to the ClinGen MDEP's own ClinVar records (`reviewed by expert panel`); the record's classification is returned unchanged. Genes ClinGen refuted (BLK, KLF11, PAX4, APPL1) are never read.
3. **Partitioned polygenic scores (Udler 2018)**: five clusters; the dominant process is named only when the leader's lowest share exceeds every other cluster's highest.
4. **One recommendation**: a fixed priority list, each rule tied to a verified ISPAD 2022 quote or flagged as a design choice.
5. **Ancestry gate**: inferred from the genotype (array) or self-reported (VCF); EUR reports, AMR gives the raw type 1 score only, everything else abstains.

## Scope

**One skill, one task.** This skill reclassifies diabetes type from genotype plus routine clinical data and names one next confirmatory test. It does not diagnose, choose treatment, classify variants itself, or score other traits.

## Input Formats

| Format | Extension | Required Fields | Example |
|--------|-----------|-----------------|---------|
| VCF | `.vcf`, `.vcf.gz` | CHROM POS REF ALT GT (GRCh37 or GRCh38) | `examples/synthetic_gck_variant.vcf` |
| 23andMe / AncestryDNA | `.txt`, `.gz` | rsid, chromosome, position, genotype | `examples/synthetic_dtc_array.txt` |

## Workflow

1. **Verify sources**: load `curation/curation.json`, check each excerpt's pinned SHA-256, and require every quote verbatim in its saved excerpt. A claim that fails is withheld with a reason code, never repaired. (Prescriptive.)
2. **Read the genotype**: vote the build from panel positions, settle strand from a VCF REF base (an array needs both strands to agree or the call is `ambiguous_strand`). A VCF site that is absent is assumed homozygous reference and counted. (Prescriptive.)
3. **Call ancestry**: infer from the array's ancestry-informative SNPs (30 high-Fst markers needed), else use `--self-reported-ancestry`, else unknown. (Prescriptive.)
4. **Gate**: type 1 and partitioned scores run through the REPORT / RAW_ONLY / ABSTAIN verdict; the monogenic screen is refused and the type 1 score unsupported for array input. (Prescriptive.)
5. **Score and screen**: GRS2 with interval and centile bracket; partitioned clusters with intervals; monogenic matches against the expert-panel fixture. (Prescriptive.)
6. **Recommend**: apply the priority list (below) to the clinical inputs and findings; emit one recommendation, list other rules by id. (Prescriptive.)
7. **Write**: `result.json`, `report.md`, `report.html`, `input_qc.json`, `tables/`, then the reproducibility bundle last. (Prescriptive; wording of the narrative is flexible.)

**Recommendation priority** (first rule that fires wins):

| # | Id | Fires when | Basis |
|---|----|-----------|-------|
| 1 | `CONFIRM_VARIANT` | an expert-panel Pathogenic or Likely pathogenic finding | referral quote |
| 2 | `CONFIRM_MONOGENIC_TESTING_NEONATAL` | diagnosis before 6 months | ISPAD quote |
| 3 | `CONFIRM_MODY_TESTING` | antibody negative and (parent-plus-relatives family history, or detectable C-peptide at 5+ years) | ISPAD quotes |
| 4 | `CONFIRM_AUTOANTIBODIES` | antibody status unknown | ISPAD quote |
| 5 | `REPEAT_AUTOANTIBODIES` | antibody negative and the whole GRS2 interval is at or above 14.60 | **design choice** (Table 1 row for the median T1D case) |
| 6 | `NO_PRIORITY_TEST` | none of the above | none |

## CLI Reference

```bash
uv run python skills/diabetes-reclassifier/diabetes_reclassifier.py \
  --input genome.vcf.gz --output out/ --autoantibodies negative \
  --age-at-diagnosis 12 --family-history parent_and_relatives --self-reported-ancestry EUR

uv run python skills/diabetes-reclassifier/diabetes_reclassifier.py --demo --output /tmp/dbr_demo

uv run python clawbio.py run diabetes-reclass --input <file> --output <dir>
uv run python clawbio.py run diabetes-reclass --demo --output <dir>
```

## Conditional clinical synthesis and triage

The report can say findings are consistent with a pattern. It quotes only verified published implications after stating the required clinical or laboratory confirmation. It withholds unsupported topics. The quotes describe published findings and are not individual treatment instructions.

Before a VCF variant screen, the clinical triage checks islet autoantibodies, C-peptide, calibrated high GRS2, and a reported insulin-resistance phenotype with negative antibodies and detectable C-peptide. The neonatal testing rule takes precedence. Use `--insulin-resistance-pattern` to record that phenotype and `--override-monogenic-triage` to request the VCF screen despite the triage; the report records the override. Array screening remains unavailable.

When a monogenic candidate remains unresolved, the report can identify accredited molecular testing and explain how family segregation can add evidence. With an unmatched candidate and Middle Eastern ancestry, it states the limits of the local regional frequency evidence.

## Demo

```bash
uv run python clawbio.py run diabetes-reclass --demo --output /tmp/dbr_demo
```

Expected output: five synthetic clinical cases (GCK-MODY, HNF1A-MODY, type 1, type 2, an ambiguous Qatari case), each in its own folder with `report.md` written as a clinical workup (data entered, clinical assessment, gate decision, genetic data or variant analysis, interpretation) and `technical_report.md` holding the module-by-module output, plus an index report. The cases and their VCFs are in `clinical_cases/` and say SYNTHETIC; the four technical genomes in `examples/` remain what `dbr_make_examples.py` writes and `run_demo()` runs. The MODY probability from the published calculator is not curated here, so the workup says it is not computed.

## Algorithm / Methodology

1. **GRS2**: DR-DQ pair with a Table S3 row gets that single beta, otherwise haplotype betas add; HLA SNPs score beta x listed (minor) allele; non-HLA SNPs score beta x risk alleles, where a negative beta means the risk allele is the non-listed one. Four repeat-length variants cannot be scored, so each adds `[min(0,2b), max(0,2b)]` to the interval.
2. **Centile bracket**: the published UK Biobank European grid (70.2, 79.4, 90.6, 96.8, 99.1, 99.8, 99.9) bounds the interval; the score is never placed between grid points.
3. **HLA tag allele**: not printed in the supplement; taken from the gnomAD v4 NFE fixture as the one allele within a factor of 3 of the Table S1 haplotype frequency and at most 0.5.
4. **Partition**: dosage x cluster weight for weights at or above the published 0.75 cutoff; share = fraction of the maximum attainable weighted dosage.
5. **Monogenic matching**: key = build, chromosome, trimmed position, alleles; GRCh37 by the exact per-gene coordinate offset (tested constant); SNV strand flips matched by complement.

**Key thresholds / parameters**:
- Ancestry posterior floor 0.9 (design choice).
- High type 1 score: 14.60 (design choice, from Sharp 2019 Table 1).
- Weight cutoff 0.75 (Udler 2018, verified quote).
- Specifications: GCK GN086 v3.1, HNF1A GN017 v3.1, HNF4A GN085 v4.0 (ClinGen CSpec).

## Example Queries

- "Run the diabetes reclassifier on my VCF, antibodies negative, diagnosed at 14"
- "Is there a MODY variant in this genome that ClinGen has classified?"
- "What is this person's type 1 genetic risk percentile, and can it be trusted for their ancestry?"

## Example Output

```markdown
## Confirm next
Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

## Monogenic diabetes screen (ClinGen MDEP)
Status: SCREENED.
| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 4 | yes | Definitive |
| ClinVar | Classification (expert panel) | Review status | Last evaluated | Zygosity |
| VCV000016132 | Pathogenic | reviewed by expert panel | 2026-10-29 | heterozygous |

*ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
```

## Type 1 score: choice, array limit and provenance

The type 1 score is **GRS2 (Sharp 2019, PGS Catalog PGS000024)**, implemented by `dbr_t1d.py` from the open-access supplement. This section records how it was chosen and what it does not support. Nothing from the comparison was removed: the candidate table, the rules, the history and the catalogue fixtures are part of the method and are reproduced in every report and in `tables/pgs_candidates.tsv`.

### Selection history

- 2026-12-06, first selection: the Oram 2016 weights could not be curated (both papers are not open access; the PubMed abstracts print no weight). The PGS Catalog was searched instead. Five rules (the four below, with COVERABLE meaning every row scoreable, plus at least 50% European development ancestry), ranked by fewest variants, chose **PGS004174** (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the side-by-side comparison showed **PGS000024 (GRS2)** with AUROC 0.921 in 374,000 UK Biobank Europeans, plus evaluations in African American (0.851, n=366) and Hispanic (0.935, n=412) samples. Ancestry breadth is documented (gate table, evaluations by ancestry) and not used to filter, so the development-ancestry rule was dropped. COVERABLE now accepts a score this skill implements; the ranking changed from fewest variants to evidence volume. The first result stays on record.

### Rules (`dbr_pgs.select_candidate`, over all 34 catalogue scores for MONDO_0005147, retrieved 2026-12-06)

1. **NOT_INSPECTED**: the scoring file must have been read (at most 1,000 variants).
2. **COVERABLE**: every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented here. GRS2's 32 imputed HLA rows are replaced by 14 tag SNPs and 18 interaction rows from the supplement; its 2 non-SNV rows widen the interval. PGS000021 (the catalogue's Oram score, 8 imputed HLA rows nothing here can score) fails. A score with positions but no rsID (PGS000833) also fails this rule: that is a limit of this pipeline's allele lookup, not a defect of the score.
3. **TAGS_HLA_REGION** (design choice): at least one variant in chr6:25-34 Mb (GRCh37).
4. **HAS_AUROC**: the catalogue reports an AUROC.
5. **Ranking** (design choice): the largest evaluation sample with an AUROC, then the higher AUROC, then the lower PGS ID. It ranks evidence volume, not performance on its own; the cohorts and case definitions differ, so the figures are not strictly comparable.

### Cross-check and percentile

The catalogue file for PGS000024 is an independent source for the betas curated from the supplement: all 51 scoreable rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals) and 5 HLA-locus betas differ by 0.006 to 0.009 (not explained by rounding, not investigated). Nothing was changed on that basis. The PGS Catalog provides no reference distribution for any of the 34 scores (175 performance records: AUROC, OR, HR, R-squared and similar), so the centile bracket comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Gate by ancestry

The gate is unchanged: EUR reports, AMR gives the raw score only, AFR, SAS, EAS and MID abstain. Every report prints the gate table next to the catalogue's own evaluations by ancestry, so an abstention reads as a documented caution and not as a finding that the score fails. The catalogue evaluations do not relax the gate.

### Array input: unsupported for the type 1 score

An array (23andMe, AncestryDNA) is accepted, but **no type 1 score is reported from it** (`UNSUPPORTED`, reason `ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE`). The reason: the DR-DQ term needs all 14 HLA tag SNPs read, an array has no REF base, and four of the tags have allele sets that overlap their own complement (`rs17843689` T/A/C/G, `rs12527228` C/A/G/T, `rs1794265` C/A/G/T, `rs9275490` C/G/T), so a homozygous call can read two ways on opposite strands and is counted ambiguous. A missing tag makes the DR-DQ term unscoreable (`MISSING_DRDQ`). In the demo array two of the four were ambiguous. The refusal applies even when the tags happen to resolve, because that depends on the person's genotype. The report lists each tag's call status. A VCF carries REF and has no such limit. Arrays still get ancestry inference and the partitioned score. Whether a given array carries all 14 tag probes was not checked.

### Catalogue-file scorer (not on the reported path)

`dbr_pgs.load_score` and `score_from_calls` score any catalogue file with this skill's strand/build handling (the gwas-prs skill matches rsID strings only and mis-scores opposite-strand files; the tests use it as an oracle on forward-strand files). It is tested machinery for scores without HLA rows (for example PGS004174, PGS000023) and is not used for the reported score. Refresh the fixtures with `uv run python skills/diabetes-reclassifier/dbr_fetch_pgs.py --work DIR --date YYYY-MM-DD` (network; uses the gwas-prs `PGSCatalogClient`).

### Oram 2016 and Patel 2016

Only their PubMed abstracts are quoted (AUC 0.88 T1D vs T2D, AUC 0.87 MODY vs T1D, cut-offs 0.280 and 0.234). The Oram weights are not curated, and the cut-offs are published context for that score on its own scale, so they are not applied. `dbr_oram.py` and `dbr_gate.oram_verdict` are kept as provenance and are not on the reported path.

## Output Structure

```
output_directory/
├── report.md              # Primary markdown report
├── report.html            # Same content, self-contained HTML
├── result.json            # Machine-readable results (input-independent)
├── input_qc.json          # File name, SHA-256, build, strand, call statuses
├── tables/
│   ├── monogenic_findings.tsv
│   ├── pgs_candidates.tsv       # all 34 catalogue candidates with their rule results and evidence
│   └── partitioned_scores.tsv   # (optional) only when the partitioned score is reported
└── reproducibility/
    ├── commands.sh         # Replays the run and verifies every checksum
    ├── environment.yml     # Environment snapshot
    └── checksums.sha256    # Output checksums, relative to output_directory
```

With `--demo` the same tree is written once per scenario folder, plus an index `report.md`, `report.html` and `result.json` at the top.

## Dependencies

**Required**: `numpy`-free core; standard library plus the ClawBio common modules and `skills/ancestry-risk-profiler` (chained for the ancestry call).

**Optional (maintainer tools only)**: `openpyxl` via `uv run --with openpyxl` (it is not a project dependency), `pdftotext`.

## Gotchas

- **Do not read the supplement's "beta x listed allele" literally for non-HLA SNPs.** A negative beta means the listed allele is protective, so the term is |beta| x (2 - copies). The literal reading is off by about 5 score units at every Table 1 centile; the scale-check test pins the reading that matches within 0.5.
- **Do not fill in the Oram 2016 weights.** The model will want to recall the 30 weights from memory. Do not: they are not verifiable from open-access text. The score comes from the PGS Catalog file instead, and a remembered weight is an invented one.
- **Do not score a catalogue file with the gwas-prs skill.** It matches rsIDs without strand, build or VCF handling and gives a wrong number on an opposite-strand file. Use `dbr_pgs.score_from_calls`.
- **Do not quietly drop the array path or quietly score it.** The model will want to either delete array support or report a GRS2 when the tags happen to resolve. Do neither: the array verdict is UNSUPPORTED with its reason, shown in the report with each tag's status.
- **Do not hide the first selection.** The model will want to rewrite the history to say GRS2 was always the choice. It was not: PGS004174 came first and the rules were then revised. Keep both in the record.
- **Do not interpolate a centile.** Table 1 covers the 70th to 99.9th only; the report gives a bracket between published points, or "below the 70.2th".
- **Do not classify a variant that has no expert-panel record.** The model will want to apply ACMG criteria; a gene-specific specification overrides them and this skill implements none. Unmatched variants are counted only.
- **Do not read "no finding" as "negative".** A refused screen (array), a gene with no records, and a VCF with no records in the genes are NOT_ASSESSABLE or REFUSED, never clear.
- **Do not read an expert-panel VUS as a result to act on.** It is shown with its own classification and does not trigger `CONFIRM_VARIANT`.
- **Do not let BMI suppress a monogenic recommendation.** ISPAD says monogenic causes are to be considered even when obesity is present; a test and a mutation cover this.
- **Do not call a partitioned score a treatment indication,** and do not call the dominant process a published ranking: the separation rule is this skill's own.
- **Do not repair a withheld quote.** If a source sentence fails verification, the rule or value it supports is dropped and listed under "Source claims withheld".

## Safety

- **Local-first**: genotype data is read locally and never uploaded; only the maintainer fetch tools use the network, and only for public sources.
- **Disclaimer**: every report, `report.html` and `result.json` carries the ClawBio medical disclaimer: *ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
- **No treatment advice**: no output starts, stops or changes a medicine; a property test scans every recommendation against a denylist.
- **Audit trail**: the reproducibility bundle replays the run and checks every output checksum.
- **No hallucinated science**: every weight, effect size and criterion is a verbatim quote from a saved, hash-pinned excerpt, or the value is withheld.

## Agent Boundary

The agent (LLM) dispatches and explains. The skill (Python) executes. The agent must NOT override the gate verdict, recompute a score by hand, classify a variant, soften an ABSTAIN, or add a treatment suggestion. If the run fails or is denied, say why and give the user the exact command; do not read their data and work out the results yourself.

## Integration with Bio Orchestrator

**Trigger conditions**: the orchestrator routes here when:
- a VCF or DTC file arrives with a diabetes-type, MODY or type 1 risk question
- keywords: MODY, GRS2, monogenic diabetes, diabetes reclassification

**Chaining partners**:
- `ancestry-risk-profiler`: supplies the ancestry inference used by the gate
- `glp1-response`: a separate question (drug response) on the same genome
- `prs-applicability-gate`: the general transferability check this gate follows in style

## Maintenance

- **Review cadence**: re-run `dbr_fetch.py` and `dbr_curate.py` when ClinGen publishes a new MDEP specification version or ClinVar expert-panel records change; at least every six months.
- **Staleness signals**: a new CSpec version for GN017, GN085 or GN086; a changed ClinGen gene-validity classification; a new GRS2 supplement; a failed quote or hash check.
- **Mutation check**: `uv run python skills/diabetes-reclassifier/dbr_mutation.py --output skills/diabetes-reclassifier/mutation`; any surviving mutation is a gap in the tests.
- **Deprecation**: archive to `skills/_deprecated/` if the underlying guidance is superseded and no maintainer remains.

## Citations

- [Sharp et al. 2019, Diabetes Care](https://pmc.ncbi.nlm.nih.gov/articles/PMC6341291/); GRS2 and Table 1 centiles
- [Udler et al. 2018, PLoS Med](https://pmc.ncbi.nlm.nih.gov/articles/PMC6150463/); partitioned polygenic scores
- [ClinGen Monogenic Diabetes Expert Panel specifications (CSpec)](https://cspec.genome.network/); GCK GN086, HNF1A GN017, HNF4A GN085
- [ClinGen gene-disease validity](https://search.clinicalgenome.org/kb/gene-validity); refuted genes
- [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/); expert-panel records
- [ISPAD 2022 Clinical Practice Consensus Guidelines, Greeley et al.](https://doi.org/10.1111/pedi.13426); recommendation rules
- Licence terms of the ClinGen and ClinVar data were not re-verified for this skill.
