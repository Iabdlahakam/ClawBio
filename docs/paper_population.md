---
title: "Effect-allele frequencies and the evidence gap for GLP-1 receptor agonist pharmacogenomic variants in Middle Eastern populations"
status: DRAFT; not peer reviewed; authors and affiliations to be added
---

> **Provenance rule.** Every figure names its source file. `population_analysis.csv`, `gap_map.csv` and `figures/population_forest.png` are outputs of `uv run python clawbio.py run glp1 --gap-map --population-analysis --output <dir>` (run 2026-12-05, `glp1-response` skill, uncommitted; the figure is copied to `docs/figures/glp1_population_forest.png`). Inputs are `skills/glp1-response/fixtures/gnomad_r4_2026-12-05.json` and `.../pubmed_gap_search_2026-12-05.json`. No number is from memory.

# Abstract

**Background.** Genetic predictors of GLP-1 receptor agonist response were discovered in cohorts recorded as European-ancestry for all six variants curated by the skill (`gap_map.csv`). **Methods.** We read effect-allele counts for the Middle Eastern gnomAD v4 group from a fixture fetched 2026-12-05, computed Wilson 95% intervals, Katz-method frequency ratios against eight other groups, Hardy-Weinberg expectations and an exact Hardy-Weinberg test, and ran one dated PubMed title/abstract query per variant. **Results.** The ARRB1 allele rs140226575 (reported with a greater HbA1c fall) had 0 effect alleles in 3,770 Middle Eastern exome alleles (95% CI upper bound 0.001018). rs10305420 (GLP1R) was at 0.379 in the Middle Eastern group, near the non-Finnish European 0.389; rs6923761 was 0.239 against 0.342 (ratio 0.701, 0.669 to 0.734), and all 8 Hardy-Weinberg tests below a Bonferroni threshold of 0.000926 (of 54) showed more homozygotes than expected, including rs6923761 in three groups (exact p = 3.80901e-06 in the Middle Eastern group), which we treat as a data-quality caveat on the frequency estimates and not as a finding about any population. Of six variants, four had no qualifying Middle Eastern study in the search, one had a single small study and one carried a conflicting-evidence flag. **Conclusion.** For at least one variant the reported effect allele is rarer or not observed in the Middle Eastern gnomAD group; effect sizes remain untested in Middle Eastern cohorts. Allele frequency is not clinical response.

# Introduction

The Nature 2026 discovery paper (PMC13190316) is quoted by the skill as reporting "GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry" (`synthetic_all_six/report.md`, from `curation/variants.json`). The cohorts behind the six curated variants are predominantly European: the weight-loss GWAS is a self-reported survey cohort with European-ancestry discovery and other groups retested, n = 15,237; the side-effect analyses come from a survey cohort of which "Most respondents were of European ancestry (78.3%)"; the HbA1c analyses pool 4,571 adults of whom 3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native and 471 (10%) other (`gap_map.csv`, columns `discovery_population`, `discovery_n`, `discovery_*_quote`). The rs10305420 paper states it retested the variant in five additional populations "Latino, African American, East Asian, South Asian and Middle Eastern" (`gap_map.csv`). Gulf clinicians applying these findings therefore need two facts: how common each effect allele is in Middle Eastern genomes, and whether anyone has studied it there. This paper reports both, using the skill's `--population-analysis` and `--gap-map` sections.

# Methods

**Variants.** Six curated variants: rs10305420 (GLP1R, T), rs1800437 (GIPR, C), rs11760106 (T), rs9357296 (G), rs6923761 (GLP1R, A), rs140226575 (ARRB1, A) (`population_analysis.csv`, columns `rsid`, `gene`, `effect_allele`). Each effect and its direction come from a verbatim, source-resolved quote (`curation/variants.json`).

**Allele frequencies.** gnomAD v4 (`dataset` = `gnomad_r4`), fetched 2026-12-05 (`population_analysis.csv`, column `fetched`; fixture `gnomad_r4_2026-12-05.json`). Exome or genome is used per group, whichever has the larger allele number, never summed (`SKILL.md`; column `source`). Frequency = effect-allele count / allele number. The Middle Eastern group is gnomAD's `mid` label and is not a claim about Arab or Gulf populations.

**Intervals.** Wilson score 95% interval per frequency (`af_ci_low`, `af_ci_high`). Ratio of Middle Eastern to each other group by the Katz log method (`ratio_mid_vs_population`, `ratio_ci_low`, `ratio_ci_high`); no interval is given for a zero count or a frequency of 1 (`ratio_note`). Hardy-Weinberg expectations (1-p)^2, 2p(1-p), p^2 and carrier proportion 1-(1-p)^2 (`hwe_*` columns), with observed homozygotes beside expected (`homozygotes_observed`, `homozygotes_expected_hwe`). **Hardy-Weinberg test.** For every variant and group with a gnomAD homozygote count, a two-sided exact test (Wigginton, Cutler & Abecasis 2005) on genotype counts derived from the allele count (AC), allele number (AN) and alternate-homozygote count: people = AN/2, heterozygotes = AC - 2 x homozygotes, reference homozygotes = people - heterozygotes - homozygotes. The p-value is the summed probability of all heterozygote counts no more probable under HWE than the observed one, conditional on the allele counts (`hwe_exact_p`, `hwe_het_observed`). The implementation was checked against a hand-worked case and an independent log-gamma enumeration (`test_glp1_popgen.py`). All 54 variant-by-group tests are reported; we also give a Bonferroni threshold of 0.05 / 54 = 0.000926 for orientation. The threshold is our choice and the tests are not independent (the same variants appear in nine groups).

**Gap-map search (the authors' policy, not a published standard).** Middle Eastern evidence is (a) a retest in the discovery paper naming the Middle Eastern group, or (b) a PubMed record whose title or abstract names the variant (rsID or protein change; the gene alone does not count), a Middle Eastern or Gulf population term, a GLP-1 drug term and an outcome term. A record naming the variant and a population but lacking another facet is listed as *related, not counted*. Verdict: nothing found = "no data in this population"; "conflicting" if the variant's own grade is CONFLICTING or retests disagree; one item = "small single study"; two or more = "adequately studied". The verdict counts studies and does not weigh size, quality or direction. Search run 2026-12-05 on PubMed (esearch/efetch), one query per variant, six of a maximum of ten (`pubmed_gap_search_2026-12-05.json`: `run_date`, `queries_run`, `max_queries`). Population terms in every query: `(Arab*[tiab] OR "Middle East"[tiab] OR "Middle Eastern"[tiab] OR Gulf[tiab] OR Saudi[tiab] OR Emirati[tiab] OR Qatari[tiab] OR Kuwaiti[tiab] OR Bahraini[tiab] OR Omani[tiab] OR Yemeni[tiab] OR Iraqi[tiab] OR Jordanian[tiab] OR Lebanese[tiab] OR Egyptian[tiab] OR Iranian[tiab])`; drug terms in every query: `(GLP-1[tiab] OR GLP1[tiab] OR semaglutide[tiab] OR tirzepatide[tiab] OR liraglutide[tiab] OR dulaglutide[tiab] OR exenatide[tiab] OR "glucagon-like peptide"[tiab])`. Variant clause, which differs by variant:

| Variant | Variant clause | Records matched |
|---|---|---|
| rs10305420 | `("rs10305420"[tiab] OR GLP1R[tiab] OR Pro7Leu[tiab])` | 5 |
| rs1800437 | `("rs1800437"[tiab] OR GIPR[tiab] OR Glu354Gln[tiab])` | 1 |
| rs11760106 | `("rs11760106"[tiab] OR GLP1R[tiab])` | 5 |
| rs9357296 | `("rs9357296"[tiab] OR GLP1R[tiab])` | 5 |
| rs6923761 | `("rs6923761"[tiab] OR GLP1R[tiab] OR Gly168Ser[tiab])` | 5 |
| rs140226575 | `("rs140226575"[tiab] OR ARRB1[tiab] OR Thr370Met[tiab])` | 0 |

(counts: `pubmed_gap_search_2026-12-05.json`, `searches.<rsid>.count`; each query is `variant clause AND population terms AND drug terms`). All matched records were examined (`gap_map.csv`, `pubmed_records_examined`).

# Results

**ARRB1 rs140226575: zero Middle Eastern count.** The effect allele (A, greater HbA1c reduction in the source) has 0 alleles of 3,770 in the Middle Eastern exome group; frequency 0, Wilson 95% CI 0 to 0.001018; all three genotype classes are expected at their no-allele values and 0 homozygotes were observed (`population_analysis.csv`, rows `rs140226575,...,mid`). This is a count, not proof of absence. The Hardy-Weinberg departures below do not affect this result: it is an observed allele count (0 of 3,770), not an estimate derived from genotype proportions, and the exact test is uninformative for it (p = 1, no copies observed). Because the reference count is zero, ratios against other groups are not estimable and the file labels them `zero_allele_count` (`ratio_note`); the printed ratio of 0 must not be read as a measure. Other groups: non-Finnish European 64 of 964,486 (0.000066), South Asian 7 of 83,210, African/African American 96 of 40,594 (0.002365), Admixed American 4,330 of 41,162 (0.105194), and 0 in Finnish, East Asian, Ashkenazi Jewish and Amish (`population_analysis.csv`). No PubMed record matched the ARRB1 query (0 records, `gap_map.csv`, `pubmed_records_matched`; verdict "no data in this population").

**Other variants, Middle Eastern frequency** (`population_analysis.csv`, `mid` rows; gnomAD sample size per row is the allele number):

| Variant | Effect allele | Count / AN | Frequency (Wilson 95%) | Source |
|---|---|---|---|---|
| rs10305420 | T | 1757 / 4632 | 0.379318 (0.365450 to 0.393386) | exome |
| rs1800437 | C | 971 / 5266 | 0.184390 (0.174148 to 0.195093) | exome |
| rs11760106 | T | 122 / 286 | 0.426573 (0.370600 to 0.484493) | genome |
| rs9357296 | G | 83 / 294 | 0.282313 (0.233924 to 0.336317) | genome |
| rs6923761 | A | 1377 / 5752 | 0.239395 (0.228544 to 0.250594) | exome |
| rs140226575 | A | 0 / 3770 | 0 (0 to 0.001018) | exome |

**Ratios against non-Finnish Europeans** (Middle Eastern ÷ group; `ratio_*` columns): rs10305420 0.974 (0.939 to 1.011); rs1800437 0.934 (0.882 to 0.988); rs11760106 1.044 (0.912 to 1.194); rs9357296 0.822 (0.685 to 0.987); rs6923761 0.701 (0.669 to 0.734). Against East Asian, rs6923761 is 56.483 (48.239 to 66.136) because that group has 168 of 39,638 alleles. Against African/African American, rs10305420 is 4.916 (4.678 to 5.166), rs11760106 4.454 (3.881 to 5.111) and rs9357296 4.089 (3.396 to 4.924).

**Hardy-Weinberg.** Expected carrier proportion in the Middle Eastern group: rs10305420 0.614754, rs1800437 0.334781, rs11760106 0.671182, rs9357296 0.484925, rs6923761 0.421480 (`hwe_carrier`). Observed vs expected homozygotes and exact-test p in the Middle Eastern group (`homozygotes_observed`, `homozygotes_expected_hwe`, `hwe_exact_p`):

| Variant | Observed het | Hom observed / expected | Exact p |
|---|---|---|---|
| rs10305420 | 1031 | 363 / 333.231 | 0.00919863 |
| rs1800437 | 797 | 87 / 89.522 | 0.795532 |
| rs11760106 | 68 | 27 / 26.021 | 0.734371 |
| rs9357296 | 55 | 14 / 11.716 | 0.41411 |
| rs6923761 | 955 | 211 / 164.823 | 3.80901e-06 |
| rs140226575 | 0 | 0 / 0 | 1 (no copies; uninformative) |

**Hardy-Weinberg departures are systematic in direction (a data-quality caveat, not a finding about any population).** Of the 54 tests, 14 have p < 0.05 and 8 are below the Bonferroni threshold of 0.000926 (`hwe_exact_p`). In all 8 the observed homozygote count exceeds the expected count (`homozygotes_observed`, `homozygotes_expected_hwe`): rs6923761 in the Middle Eastern (p = 3.80901e-06; 211 observed vs 164.823 expected), non-Finnish European (0.000278415; 64,405 vs 63,800.277) and South Asian (2.01e-08; 1,106 vs 955.926) groups; rs10305420 in South Asian (9.37973e-08) and African/African American (0.000636885); rs1800437 in South Asian (4.48106e-07); and rs11760106 in East Asian (0.00049137) and African/African American (1.1184e-09). The same direction across different variants and different groups is what pooling of sub-populations with different allele frequencies within a gnomAD group (a Wahlund effect), or a genotyping or aggregation artefact, would produce. Neither was tested here and the files do not distinguish them; no cause is claimed, and the departures say nothing biological about the Middle Eastern group or any other. They are reported as a caveat on how far the frequency estimates, and the Hardy-Weinberg-based expected carrier and genotype proportions, can be trusted for the variants and groups concerned (notably rs6923761).

**Forest figure.** `docs/figures/glp1_population_forest.png` (from `figures/population_forest.png`) shows one panel per variant, with Middle Eastern frequency against every other gnomAD group.

![Forest-style figure](figures/glp1_population_forest.png)

**Gap map** (`gap_map.csv`, columns `verdict`, `me_evidence_count`, `pubmed_qualifying`):

| Variant | Verdict | Reason (`verdict_reason`) |
|---|---|---|
| rs10305420 | conflicting | variant's own evidence grade is CONFLICTING in the source; 1 curated retest, 0 qualifying PubMed records of 5 examined |
| rs1800437 | no data in this population | no Middle Eastern study found (1 record examined, 0 qualifying) |
| rs11760106 | no data in this population | no Middle Eastern study found (5 examined, 0 qualifying) |
| rs9357296 | no data in this population | no Middle Eastern study found (5 examined, 0 qualifying) |
| rs6923761 | small single study | 1 independent item (PMID 38172377, Iranian liraglutide study); direction not assessed |
| rs140226575 | no data in this population | no Middle Eastern study found (0 matched) |

Related, not counted: PMID 38172377 for rs10305420 (names the variant and an Iranian population, lacks an outcome term; quoted conclusion: "GLP-1R rs10305420 polymorphism can explain some of the inter-individual differences in glycemic response to liraglutide in a population of Iranian people with T2DM"); PMID 28744963 for rs1800437 (Egyptian type 2 diabetes study, lacks an outcome term); PMID 35598685 for rs6923761 (papillary thyroid carcinoma, lacks GLP-1 and outcome terms) (`gap_map.csv`, `related_records_not_counted`).

# Discussion

**An absent or rarer effect allele.** For ARRB1 rs140226575 the Middle Eastern gnomAD exome group shows 0 of 3,770 alleles. If that pattern held in Gulf populations, the HbA1c-response effect attributed to this allele would have almost no carriers to apply to, and a clinician or a consumer report could not use it; but this follows only if the gnomAD Middle Eastern label represents Gulf populations, which `population_analysis.csv` explicitly does not claim. For rs6923761 the allele is rarer than in non-Finnish Europeans (0.239 vs 0.342, ratio 0.701), so fewer people carry the variant associated with a smaller HbA1c fall; for rs10305420, rs11760106 and rs1800437 the Middle Eastern frequency is close to non-Finnish European (ratios 0.974, 1.044, 0.934). The expected carrier proportion for rs6923761 (0.421480) assumes Hardy-Weinberg proportions, and the exact test rejects them in this group (p = 3.80901e-06; see the Results caveat), so that proportion should be read as approximate. Equal frequency is not equal effect: the effect sizes come from non-Middle-Eastern cohorts (`gap_map.csv`).

**What the gap map shows is missing.** Four of six variants have no qualifying Middle Eastern study in the title/abstract search; the ARRB1 query returned no records at all. The single qualifying item for rs6923761 is an Iranian liraglutide HbA1c study whose direction was not extracted. The rs10305420 verdict is "conflicting" because the discovery paper itself notes earlier work "although with opposite directionality to our study" (`gap_map.csv`, `conflict_quote`). Missing: any study reporting weight-loss, nausea or vomiting outcomes for semaglutide or tirzepatide in a Gulf cohort that names one of these variants in title or abstract.

# Limitations

- **Allele frequency is not clinical response.** gnomAD frequencies say how common an allele is, not whether the drug works in carriers (`SKILL.md`, "Gotchas").
- **Effect sizes untested in Middle Eastern cohorts.** All effect sizes come from non-Middle-Eastern cohorts; nothing here measures an effect in a Middle Eastern cohort. The Nature retest is described by the paper as including a Middle Eastern group, but its result was not extracted here (`gap_map.csv`: `me_evidence_summary` flagged `directional`).
- **Small gnomAD Middle Eastern genome sample.** The two intronic variants use genome data with allele numbers of 286 (rs11760106) and 294 (rs9357296), giving wide intervals (0.370600 to 0.484493; 0.233924 to 0.336317) (`population_analysis.csv`). Exome allele numbers are 3,770 to 5,752.
- **Title/abstract-only search.** One query per variant on one database on one date. A study naming the variant only in its full text, or only by gene, is invisible, and the "no data" verdicts mean no qualifying record was found, not that none exists. Verdicts count studies; they do not weigh quality.
- **Policy, not standard.** The evidence definition and verdict rules are the authors' policy.
- **Hardy-Weinberg departures are a data-quality caveat on the frequency estimates.** All 8 tests below the Bonferroni threshold (0.000926 of 54) show more homozygotes than expected, in the same direction across four variants and five groups; rs6923761 is affected in the Middle Eastern, non-Finnish European and South Asian groups. A systematic excess like this is what substructure within an aggregated gnomAD group (a Wahlund effect) or a genotyping or aggregation artefact could produce; we did not test either, cannot tell them apart from these files, and make no causal claim in either direction. It is not a finding about Gulf or any other population and is not evidence about drug response. It bears on the reliability of allele-frequency estimates and of Hardy-Weinberg-derived expected proportions for the affected variant-and-group pairs, not on the ARRB1 zero-count result, which is an observed allele count (0 of 3,770). The exact test uses derived genotype counts, assumes diploid autosomal data, and the 54 tests are not independent; the threshold is the authors' choice and is orientation only.
- Non-Finnish and Finnish Europeans, Ashkenazi Jewish and Amish are gnomAD labels; Katz ratios treat groups as independent samples.

# Conclusion

Under the skill's pinned gnomAD v4 data (2026-12-05), the ARRB1 effect allele had no observed copies in the Middle Eastern exome group (0/3,770), and the other variants ranged from near-European (rs10305420) to lower (rs6923761) frequency. A dated PubMed title/abstract search found a qualifying Middle Eastern study for one of six variants. Whether these variants alter GLP-1 response in Gulf patients is not established by either dataset; a Gulf cohort with measured response is the missing evidence.

# Data and code

Skill: `skills/glp1-response/`. Fixtures: `gnomad_r4_2026-12-05.json`, `pubmed_gap_search_2026-12-05.json`. Sources: `curation/sources/NOTICE.md`.

*ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
