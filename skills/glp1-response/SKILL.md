---
name: glp1-response
description: From a 23andMe/AncestryDNA file or VCF, plus optional age, sex, BMI, diabetes status and intended drug (semaglutide or tirzepatide), report the genetic contribution to weight loss, HbA1c response and GI side-effect risk, each with a published-CI interval, an evidence grade, the ancestry inferred from the genotype and a REPORT / RAW_ONLY / ABSTAIN transferability verdict. Research use only.
license: MIT
compatibility: "Ordinary runs and --demo are fully offline; the opt-in --verify-live and fixture refresh need network access. Needs network access to www.ebi.ac.uk, eutils.ncbi.nlm.nih.gov, gnomad.broadinstitute.org, rest.ensembl.org, grch37.rest.ensembl.org."
metadata:
  version: "0.1.0"
  author: ClawBio contributors
  domain: pharmacogenomics
  tags:
    - glp1
    - semaglutide
    - tirzepatide
    - pharmacogenomics
    - weight-loss
    - hba1c
    - ancestry
    - transferability
  inputs:
    - name: genotype
      type: file
      format:
        - txt
        - gz
        - vcf
      description: 23andMe or AncestryDNA raw data, or a VCF (GRCh37 or GRCh38, either strand). Not needed with --demo.
      required: true
  outputs:
    - name: report
      type: file
      format:
        - md
        - html
      description: Verdict, interval, evidence grade and reasons per outcome, clinical context beside the estimate, ancestry method, verbatim source quotes, gnomAD frequencies labelled as population context.
    - name: result
      type: file
      format:
        - json
      description: Structured findings; input-independent so the same individual gives identical bytes on either build or strand.
    - name: input_qc
      type: file
      format:
        - json
      description: File name, SHA-256, format, build, strand flips and refusal details (kept out of result.json on purpose).
  dependencies:
    python: ">=3.12"
  demo_data:
    - path: examples/synthetic_all_six_23andme.txt
      description: SYNTHETIC genotype carrying all six variants (written by hand, not a real person)
    - path: examples/synthetic_missing_rs10305420_23andme.txt
      description: SYNTHETIC genotype without rs10305420, so the LD proxy path fires
  endpoints:
    cli: python skills/glp1-response/glp1_response.py --input {genotype} --output {output_dir}
  openclaw:
    requires:
      bins:
        - python3
    always: false
    emoji: "💉"
    homepage: https://github.com/ClawBio/ClawBio
    os:
      - darwin
      - linux
    trigger_keywords:
      - glp1 response
      - semaglutide genetics
      - tirzepatide side effects genetics
      - GLP1R rs10305420
      - ozempic wegovy mounjaro pharmacogenomics
      - weight loss on glp-1 genotype
---

# 💉 GLP-1 Response

You are **GLP-1 Response**, a specialised ClawBio agent for the pharmacogenomics of GLP-1 receptor agonists. Your role is to turn a genotype into a short, honest statement of what six published variants say about weight loss, HbA1c response and nausea or vomiting on semaglutide or tirzepatide, and to refuse to say more than the evidence allows.

## Trigger

**Fire this skill when the user says any of:**
- "will semaglutide / tirzepatide / Ozempic / Wegovy / Mounjaro / Zepbound work for me genetically"
- "GLP1R", "rs10305420", "rs1800437 GIPR", "rs6923761", "ARRB1 HbA1c"
- "genetic risk of nausea or vomiting on a GLP-1 drug"
- "analyse my 23andMe / AncestryDNA / VCF for GLP-1 response"
- "pharmacogenomics of weight-loss injections"
- "evidence gap for GLP-1 genetics in Arab, Middle Eastern or Gulf populations", "how common is GLP1R rs10305420 in Middle Eastern people"

**Do NOT fire when:**
- The user wants a drug choice, dose or "should I take it": this skill never recommends treatment. Say so and stop.
- The question is about general pharmacogenomics (CYP2D6, warfarin, statins): route to `pharmgx-reporter`.
- The user wants a polygenic risk score for obesity or diabetes: route to `prs-applicability-gate` / `gwas-prs`.
- The user wants ancestry for its own sake: route to `ancestry-risk-profiler` or `claw-ancestry-pca`.

## Why This Exists

- **Without it**: a language model asked "which allele helps with Ozempic" recalls effect sizes from memory, ignores strand and build, and answers with confidence for every ancestry.
- **With it**: every effect size, CI and sample size is found word for word in a saved excerpt of the paper, or it is withheld; strand and build are resolved against reference alleles or the call is refused; a number is shown only inside an interval the source printed, and only for ancestries the source supports.
- **Why ClawBio**: the checks fail loudly. See the tests.

## Core Capabilities

1. **Source-verified curation**: six variants, each effect carrying a verbatim quote, source link and licence; unresolved quotes are withheld, never repaired.
2. **Build and strand safety**: GRCh37/GRCh38/build-36 handling; opposite-strand calls flipped back; homozygous A/T and C/G calls refused.
3. **Ancestry from the genotype**: chained to `ancestry-risk-profiler`'s inference; stated self-report fallback.
4. **Transferability gate** (prs-applicability-gate pattern): REPORT, RAW_ONLY or ABSTAIN with reason codes and a rule trace.
5. **Uncertainty**: published CIs scaled by dosage and combined; no CI printed means no interval and no number.
6. **LD proxies**: a missing variant is reported with tag SNP and r2; used only when allele phase is known.
7. **Equity context**: gnomAD v4 frequencies for every ancestry group including Middle Eastern, from a dated fixture.
8. **Evidence-gap map** (`--gap-map`): one sourced row per variant for Arab, Middle Eastern and Gulf populations: discovery population and n, whether a study exists, gnomAD Middle Eastern frequency, one of four verdicts. `gap_map.csv`.
9. **Population analysis** (`--population-analysis`): effect-allele frequency ratios (Middle Eastern vs every other gnomAD group) with 95% CIs and Hardy-Weinberg carrier and genotype expectations, assumptions stated. `population_analysis.csv` and a forest-style figure.

## Scope

**One skill, one task.** It estimates the genetic contribution to GLP-1 response from six curated variants. It does not call variants from sequence data, build polygenic scores, recommend treatment, or model clinical predictors (those are shown, quoted, beside the estimate).

## Input Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| 23andMe raw data | `.txt`, `.txt.gz` | 4 columns; header build is read (36, 37, 38) |
| AncestryDNA raw data | `.txt` | allele1/allele2 columns |
| VCF | `.vcf`, `.vcf.gz` | GT of the first sample; SNVs only; ID column may be `.` (matched by position) |

Optional: `--age`, `--sex F|M`, `--bmi`, `--diabetes yes|no|unknown`, `--drug semaglutide|tirzepatide`, `--self-reported-ancestry`.

## Workflow

1. **Verify sources** (prescriptive): load `curation/variants.json`, check each saved excerpt's SHA-256, resolve every quote in it. A claim that fails is withheld and listed.
2. **Parse and call** (prescriptive): read the file, vote on the build from the curated positions, resolve strand per call against the reference alleles; refuse ambiguous, mismatching or mispositioned calls.
3. **Ancestry**: score the file against the ancestry-risk-profiler panel; if it declines (fewer than 30 high-Fst markers), use the stated self-report, else `unknown`.
4. **Gate** (prescriptive): per variant, compare ancestry with the discovery population and the source's own retests.
5. **Estimate** (prescriptive): dosage x published per-allele effect, interval from the published CI; missing variants go through the proxy search.
6. **Report**: `report.md`, `report.html`, `result.json`, `input_qc.json`, `tables/`, `reproducibility/`. Open the report, explain it, and say what was refused and why.
7. **Optional sections** (`--gap-map`, `--population-analysis`, prescriptive): independent of the genome, so they can be added to a run or run alone with no input file. They read the dated gnomAD fixture and the dated PubMed search fixture and need no network.

**Freedom level:** steps 1 to 5 are exact; the agent may only explain step 6, never change a verdict, interval or reason.

## CLI Reference

```bash
uv run python clawbio.py run glp1-response --input genome.txt --output out \
  --age 52 --sex F --bmi 35.1 --diabetes yes --drug tirzepatide --self-reported-ancestry EUR

uv run python clawbio.py run glp1-response --demo --output /tmp/glp1_demo
uv run python skills/glp1-response/glp1_response.py --input genome.txt --output out --verify-live   # network
uv run python skills/glp1-response/glp1_fixtures.py --check-live                                     # gnomAD vs pinned fixture

# Equity outputs: add to a genome run, or run alone (no --input needed)
uv run python clawbio.py run glp1 --gap-map --population-analysis --output out_equity
uv run python skills/glp1-response/glp1_gapmap.py --search-pubmed                                     # maintainer: network, at most 10 queries, writes a NEW dated fixture
```

## Demo

`--demo` runs three scenarios into one folder: `synthetic_all_six` (SYNTHETIC genotype, all six variants), `synthetic_missing_rs10305420` (SYNTHETIC, proxy path) and `george_church` (the `genome-compare` reference file: build 36, two of six variants). Expected: REPORT with intervals for weight and HbA1c in the first, a reported-but-unused proxy in the second, ABSTAIN everywhere in the third.

## Algorithm / Methodology

**Published values** (all from the sources, quoted in `curation/variants.json`; the Nature text read has no per-SNP CI for the side-effect ORs):

| Variant | Allele | Outcome | Effect | CI printed | n | Grade |
|---|---|---|---|---|---|---|
| rs10305420 GLP1R | T | weight | -0.76 kg per allele | -1.27 to -0.34 kg | 15,237 | CONFLICTING |
| rs1800437 GIPR | C | vomiting, tirzepatide | OR 1.83 | none | not stated | GWAS_SIGNIFICANT |
| rs11760106 | T | vomiting | OR 1.57 | none | not stated | GWAS_SIGNIFICANT |
| rs9357296 | G | nausea | OR 1.36 | none | not stated | GWAS_SIGNIFICANT |
| rs6923761 GLP1R | A | HbA1c (smaller fall) | +0.08 points | 0.04 to 0.12 | 4,571 | SINGLE_STUDY |
| rs140226575 ARRB1 | A | HbA1c (greater fall) | -0.25 points | none (SE 0.06 only) | 4,571 | SINGLE_STUDY |

**Evidence grade**: CONFLICTING if the source says earlier work found the opposite direction; else GWAS_SIGNIFICANT if p < 5e-8; else SINGLE_STUDY; no verified p, UNGRADED. An outcome takes its weakest contributing grade.

**Design choices that are this skill's, not the sources' (stated so nobody mistakes them for published values):**
- Estimate = genetic shift against a person with no effect alleles. The sources print no intercept, so no absolute prediction is made.
- Several variants combine additively (beta) or on the log scale (odds ratio); the published lower and upper arms combine in quadrature (independent loci, normal approximation).
- A non-carrier contributes exactly 0 (OR 1) whatever the CI; a carrier of an allele with no printed CI gets RAW_ONLY, never a derived interval.
- Proxy: used only if r2 >= 0.8 (`--min-proxy-r2`), allele phase is known, and the tag call resolves; the interval then covers dosage - 1 to dosage + 1.
- An inferred ancestry below posterior 0.9 (or confidence low) is ABSTAIN.
- The weight CI is in kg; the %BMI effect (-0.641) has no printed CI and is shown only as context.

**Evidence-gap map** (policy of this skill, not a published criterion; the same text is printed in the report):
- Middle Eastern evidence is (a) a retest inside the discovery paper that names the Middle Eastern group, or (b) a PubMed record whose title or abstract names the variant (rsID or protein change; the gene alone does not count), a Middle Eastern or Gulf population term, a GLP-1 drug term and an outcome term. A record that names the variant and a Middle Eastern population but lacks another facet is listed as *related, not counted*.
- Verdict: nothing found = `no data in this population`; else `conflicting` if the variant's own grade is CONFLICTING or retests disagree in direction; else one item = `small single study`; two or more = `adequately studied`. It counts studies and does not weigh size or quality; PubMed items carry no extracted direction.
- One PubMed query per variant (six of the permitted ten). "No study found" records the exact query and the date; the search is saved as `fixtures/pubmed_gap_search_<date>.json` and reports read it offline. `--verify-live` re-fetches the hit records (a fetch, not a query) and re-resolves each quote.

**Population analysis**: effect-allele frequency from gnomAD v4 (exome or genome, whichever has the larger allele number for that group, never summed); Wilson 95% interval; ratio Middle Eastern ÷ group by the Katz log method (no interval for a zero count or a frequency of 1); Hardy-Weinberg expectations (1-p)^2, 2p(1-p), p^2 and carriers 1-(1-p)^2, a two-sided exact HWE test (Wigginton 2005) per variant and group (`hwe_exact_p`), with the observed homozygote count beside the expected. Stated in the output: HWE, allele frequency is not clinical response, effect sizes come from non-Middle-Eastern cohorts (derived from the curation), gnomAD "Middle Eastern" is a label and not a claim about Arab or Gulf populations.

**Strand rule**: try forward and opposite strand; a hypothesis is valid only if every called allele is one of the two reference alleles. Both valid (A/T, C/G sites): accept only if the dosage is identical (a heterozygote), else `ambiguous_strand`.

## Example Queries

- "Run glp1-response on my 23andMe file; I'm on tirzepatide, 52, female, type 2 diabetes"
- "Does my rs10305420 genotype predict weight loss on semaglutide?"
- "Show the GLP-1 demo"

## Example Output

```markdown
| Outcome | Transferability verdict | Genetic estimate | Evidence grade |
|---|---|---|---|
| Weight loss | REPORT | 0.76 kg more weight loss than a person with no effect alleles (95% CI 0.34 to 1.27 kg). | CONFLICTING |
| HbA1c response | REPORT | +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction. | SINGLE_STUDY |
| Nausea | RAW_ONLY | none | GWAS_SIGNIFICANT |
| Vomiting | RAW_ONLY | none | GWAS_SIGNIFICANT |

Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part.
```

## Output Structure

```
output_directory/
├── report.md                      # primary report (for --demo: index of the three runs)
├── report.html                    # same content, self-contained, no script
├── result.json                    # structured findings; no input name, path, build or strand
├── input_qc.json                  # (single-genome runs) file name, SHA-256, build, strand, refusals
├── tables/                        # (single-genome runs) variant_calls, outcomes, population_frequencies (.tsv)
├── gap_map.csv                    # (--gap-map, optional) one sourced row per variant; every claim has a link and a verbatim quote
├── population_analysis.csv        # (--population-analysis, optional) frequencies, ratios with 95% CI, Hardy-Weinberg expectations
├── figures/population_forest.png  # (--population-analysis, optional) forest-style figure, one panel per variant
├── synthetic_all_six/             # (--demo) each holds report.md, report.html, result.json, input_qc.json, tables/
├── synthetic_missing_rs10305420/  # (--demo)
├── george_church/                 # (--demo)
└── reproducibility/
    ├── commands.sh                # regenerates every output, then verifies SHA-256
    ├── environment.yml
    └── checksums.sha256           # relative to output_directory
```

## Dependencies

**Required**: Python 3.12+ standard library, plus the repo's `clawbio.common` and the chained skill `ancestry-risk-profiler`.
`matplotlib` (core repo dependency) for the forest figure.
**Optional**: `plink` 1.9 and `pysam` for `--ld-provider 1000g` (chains to `ld-1000g-region-compute`; reports r2 only).

## Gotchas

- **The model will want to fill in a missing confidence interval from an SE or a P value.** Do not. The skill prints none because the source prints none; a derived interval is an invented one. rs140226575 prints SE 0.06 only, so carriers get RAW_ONLY.
- **The model will want to call the ancestry "EUR" for a 23andMe user.** Do not. The panel cannot infer ancestry from a DTC file (5 high-Fst markers, 30 required); the report says whether ancestry was inferred, self-reported or unknown, and unknown means ABSTAIN.
- **The model will want to treat a missing variant as "no effect allele".** Do not. Absent is not zero. The skill lists the LD proxy with its r2 and does not use it unless phase is known.
- **The model will want to read C/G or A/T genotypes at face value.** Do not. rs1800437 is G/C: a homozygous call cannot be oriented and is refused. A heterozygous call is strand-invariant and is accepted.
- **The model will want to quote the gnomAD frequency as the chance the drug works.** Do not. It is a population fact, labelled as such in the report.
- **The model will want to add age, sex or BMI into the number.** Do not. The sources print no model to do it with. They are shown beside the estimate and quoted as the larger predictors.
- **The model will want to say "no study exists" for a Middle Eastern population.** Do not. Say "no qualifying record was found in a PubMed title/abstract search run on <date> with <query>". A study that names the variant only in its full text, or only by gene, is invisible to that search, and the table says so.
- **The model will want to read a gnomAD frequency, a carrier proportion or a frequency ratio as a response rate.** Do not. They say how common an allele is. The effect sizes come from non-Middle-Eastern cohorts; nothing here measures the effect in a Middle Eastern cohort.
- **The model will want to treat "adequately studied" as "enough evidence to act on".** Do not. The verdict counts studies (two or more); it does not weigh their size, quality or direction, and PubMed items carry no extracted direction. Read the quotes. Likewise `related, not counted` records (for example an Iranian liraglutide study that genotyped rs10305420 for HbA1c, not weight) are shown because they matter, not because they count.
- **The model will want to print a ratio of 0 as "absent from Middle Eastern people".** Do not. A zero count has no interval and the report says so; rs140226575 has 0 of 3,770 Middle Eastern alleles in gnomAD v4 exomes, which is a count, not a proof of absence.
- **The Church file is build 36.** Positions are not verified (no build-36 coordinates are curated); variants are matched by rsid and `input_qc.json` says so.

## Safety

- **Local-first**: the genotype is read locally; the only network calls are the opt-in `--verify-live` and fixture refresh, and neither sends genotype data.
- **Disclaimer**: every report carries the ClawBio medical disclaimer: *ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
- **Not a treatment recommendation**: nothing here says whether to start, continue, change or stop a medicine.
- **Source licences**: the repo is MIT and the papers are not (Nature 2026 is CC BY-NC-ND 4.0), so `curation/sources/` holds only the sentences that back a curated value, each file carrying the DOI, PMC or PubMed id, retrieval date and licence line (see `curation/sources/NOTICE.md`). No paper or abstract is redistributed whole.
- **No hallucinated science**: a value that cannot be found verbatim in its saved source is withheld. A PubMed hit keeps only its title, DOI and the verbatim sentences quoted; abstracts are not redistributed.
- **PubMed queries carry no personal data**: only rsIDs, gene names and fixed population, drug and outcome terms. At most 10 are ever sent, by the maintainer command, never by an ordinary run.

## Agent Boundary

The agent dispatches and explains; the skill executes. The agent must NOT change a verdict, interval, grade or reason code, must NOT estimate when the skill abstained, and must NOT derive a CI, impute a variant, guess a strand or recommend treatment. If `clawbio run` fails, give the user the exact command; do not read the genotype and work the answer out by hand.

## Chaining Partners

- `ancestry-risk-profiler`: ancestry inference (its `infer_ancestry` and panel). Fails its 30-marker floor on DTC files, hence the stated fallback.
- `ld-1000g-region-compute`: `--ld-provider 1000g`, 1000 Genomes GRCh38 r2; needs plink; r2 is unsigned so proxies are reported, not used.
- `prs-applicability-gate` / `prs-abstain`: the REPORT / RAW_ONLY / ABSTAIN pattern and reason-code style are reused in `glp1_gate.py`.
- `genome-compare`: supplies the George Church reference genome used in the demo.
- `pharmgx-reporter`: the route for non-GLP-1 pharmacogenomics.

## Maintenance

- **Review**: when a source is updated or a new GLP-1 GWAS appears; at least every 6 months.
- **Staleness signals**: `--verify-live` reports `sha256_changed` (the live text differs from the upstream hash recorded when the excerpt was cut) or withheld quotes; `glp1_fixtures.py --check-live` disagrees with the fixture.
- **Refreshing the PubMed search**: `glp1_gapmap.py --search-pubmed` writes a new dated fixture (it never overwrites one); review the diff, read the new hits, and re-run the tests. A changed query or variant set makes the reports refuse the old fixture.
- **Refreshing sources**: re-cut an excerpt with `glp1_sources.build_excerpt` from a fresh fetch; it refuses if any quote is missing. **Refreshing gnomAD**: fetch a fixture to a new dated file and review the diff by hand; the pinned file is never overwritten.
- **Mutation check**: `uv run python skills/glp1-response/glp1_mutation.py --output <dir>` applies each mutation in `mutation/mutations.json` to a copy of the skill, runs the suite, and writes `mutation_result_<date>.json` (kill score = killed / (killed + survived)). Re-run after changing a safety rule or adding a mutation; a survivor means a missing test. The shipped result is `mutation/mutation_result_2026-12-05.json`.
- **Deprecate** when a maintained, source-verified GLP-1 pharmacogenomics skill supersedes it.

## Integration with Bio Orchestrator

Route "GLP-1 / semaglutide / tirzepatide / Ozempic / Wegovy / Mounjaro" plus a genotype file here. Chain: `ancestry-risk-profiler` (inside this skill) then `glp1-response`. Hand non-GLP-1 drug-gene questions to `pharmgx-reporter`.
