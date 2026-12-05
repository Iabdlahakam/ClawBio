---
title: "glp1-response: a source-verified, ancestry-aware pharmacogenomic estimate for GLP-1 receptor agonists"
status: DRAFT (JOSS-style); not peer reviewed; authors and affiliations to be added
---

> **Provenance rule for this draft.** Every number below names the file it came from. Files marked *(regenerate)* are skill outputs produced by `uv run python clawbio.py run glp1-response --demo --output <dir>` or `... run glp1 --gap-map --population-analysis --output <dir>` on 2026-12-05; they are not committed. Nothing here is recalled from memory.

# Summary

`glp1-response` is a ClawBio skill that reads a 23andMe, AncestryDNA or VCF genotype and reports the genetic contribution to weight loss, HbA1c response and gastrointestinal side-effect risk on semaglutide or tirzepatide, from six curated variants (`skills/glp1-response/SKILL.md`, "Algorithm / Methodology"). Each outcome carries a published confidence interval or no number at all, an evidence grade, the ancestry used, and one of three transferability verdicts: REPORT, RAW_ONLY or ABSTAIN. It is for research use and does not recommend treatment (`SKILL.md`, "Safety").

# Statement of need

Per the skill's own rationale (`SKILL.md`, "Why This Exists"), a language model asked which allele helps with a GLP-1 drug recalls effect sizes from memory, ignores strand and genome build, and answers with confidence for every ancestry. Three failure modes follow, and each has a mechanism in the skill:

1. **Unreliable recall of effect sizes.** Every effect, interval and sample size must be found word for word in a saved excerpt of the paper, or it is withheld (`skills/glp1-response/curation/variants.json`, excerpts in `curation/sources/`).
2. **Strand and build.** Opposite-strand calls are flipped back against reference alleles; homozygous A/T and C/G calls cannot be oriented and are refused; a declared build that contradicts the curated positions is refused (`SKILL.md`, "Strand rule"; `skills/glp1-response/tests/test_glp1_genotype.py`).
3. **Ancestry transferability.** The discovery cohorts are recorded as `EUR` for all six variants (`gap_map.csv`, column `discovery_ancestry_codes`, *regenerate*). A verdict is REPORT only when the person's ancestry is inside the discovery population, and ABSTAIN when ancestry is unknown or inferred with posterior below 0.9 (`SKILL.md`, "Design choices").

# What the skill does

Pipeline (`SKILL.md`, "Workflow"): verify sources, parse and call genotypes, infer ancestry (chained to `ancestry-risk-profiler`, with a stated self-report fallback), gate per variant, estimate, report. Outputs are `report.md`, `report.html`, `result.json`, `input_qc.json`, `tables/` and a `reproducibility/` bundle. The file name, hash, build and strand live in `input_qc.json`, not `result.json`, so the same individual gives identical bytes on either build or strand (`SKILL.md`, frontmatter `outputs`).

Design choices that are the skill's and not the sources' are listed in `SKILL.md`: the estimate is a shift against a person with no effect alleles (no absolute prediction); intervals combine published arms in quadrature; a carrier of an allele whose source prints no interval gets RAW_ONLY, never a derived interval; LD proxies are used only at r2 >= 0.8 with known phase.

Two optional, genome-independent sections (`--gap-map`, `--population-analysis`) support the companion population paper (`docs/paper_population.md`).

# Verification design

Test suite: `skills/glp1-response/tests/`, 306 passed and 1 skipped in a `uv run pytest skills/glp1-response/tests -q` run on 2026-12-05 (terminal output; not saved to a file).

- **Verbatim-quote resolution.** `test_glp1_sources.py` and `test_glp1_curation.py`: a claim passes only if its quote is in the saved source, its value appears in the quote and agrees with its token; otherwise it is withheld, not repaired (`test_quote_not_in_source_fails`, `test_value_not_in_quote_fails`, `test_unresolved_claim_is_withheld_not_repaired`, `test_every_shipped_claim_resolves_in_the_saved_source`). Source hashes are pinned and tampering is refused (`test_tampering_with_a_saved_source_is_refused`, `test_a_changed_number_in_the_curation_is_withheld`).
- **Hand-computed known answers.** Expected values come from outside the code, cited in the test docstrings (`test_glp1_popgen.py`): Katz log ratio worked by hand (20/100 vs 10/100 gives ratio 2, CI 0.98656 to 4.05448), Wilson interval (50/100 gives 0.404 to 0.596) and Hardy-Weinberg proportions (p = 0.2 gives 0.64, 0.32, 0.04). Estimate known answers: `test_weight_known_answer`, `test_hba1c_known_answer` in `test_glp1_estimate.py`. Hypothesis properties cover ratio, interval, HWE and order-independence.
- **Negative controls.** A genome with no effect alleles returns the baseline, not a signal (`test_negative_control_genome_returns_baseline`, `test_a_genome_with_no_effect_alleles_returns_the_baseline_not_a_signal`); unknown ancestry abstains everywhere (`test_unknown_ancestry_abstains_everywhere`); a missing variant is never imputed as zero (`test_a_missing_variant_is_never_imputed_as_zero`); no output is a treatment recommendation (`test_no_output_is_a_treatment_recommendation`).
- **Adversarial strand and build tests.** `test_same_person_gives_the_same_calls_in_either_build_and_either_strand`, `test_vcf_without_rsids_is_matched_by_position_in_either_build_and_strand`, `test_homozygous_c_g_variant_refuses_whichever_strand`, `test_declared_build_that_contradicts_the_positions_is_refused`, `test_rsid_at_the_wrong_position_is_refused_for_that_variant_only`, `test_third_allele_at_a_multiallelic_site_is_refused` (`test_glp1_genotype.py`).
- **Provenance round-trip.** `test_glp1_fixtures.py` ("provenance round trip"): a refetch that agrees passes; one that disagrees fails loudly and does not update the pinned fixture; a variant that vanished upstream fails. Excerpts are rebuilt from upstream text and refused if a quote is missing (`test_glp1_sources.py`). `--verify-live` re-resolves every quote against the live full text. The reproducibility bundle replays and verifies checksums (`test_reproducibility_bundle_replays_and_verifies_checksums`, `test_replay_fails_loudly_if_an_output_differs`).
- **Mutation testing.** `skills/glp1-response/glp1_mutation.py` applies the 28 mutations listed in `skills/glp1-response/mutation/mutations.json` one at a time to a copy of the skill and runs the skill's own suite against each. A mutation is killed when the suite fails (pytest exit code 1); a collection error or timeout is counted as an error, never a kill. The list covers strand guessing (M01, M02), wrong allele orientation (M03, M25), accepted allele mismatch and build or position conflicts (M04 to M06), a confidence interval derived when none is printed (M07, M08), a missing variant imputed as zero (M09), interval combination (M10), LD-proxy rules (M11, M12), skipped quote, value, sign and hash checks (M13 to M17), the significance threshold (M18), the PubMed query cap (M19 to M21), the evidence-gap qualifying rule (M22), the ancestry gate (M23, M24) and the population statistics (M26 to M28). Result: **28 of 28 killed, kill score 1.0** (`skills/glp1-response/mutation/mutation_result_2026-12-05.json`, `summary`; Python 3.12.2, run on 2026-12-05 against HEAD `7c1a00cc` plus the uncommitted changes later committed with it). Reproduce with `uv run python skills/glp1-response/glp1_mutation.py --output <dir>`. How the score was reached: two earlier full runs were discarded because the tool's own tests were not excluded from the mutated suite and killed seven mutations for the wrong reason; one real survivor was then found (M23, the ancestry posterior floor was never tested apart from `confidence == low`), and a test was added for it before the final run (`test_the_posterior_floor_alone_decides_even_when_confidence_is_not_low`, `test_glp1_gate.py`). The score is therefore a measure of a suite that was tuned against this list, not an independent estimate of its fault-detection rate.

# Demo

`uv run python clawbio.py run glp1-response --demo --output <dir>` runs three scenarios (`SKILL.md`, "Demo"). Results from `tables/outcomes.tsv` in each scenario folder *(regenerate)*:

| Scenario | weight | HbA1c | nausea | vomiting |
|---|---|---|---|---|
| `synthetic_all_six` (SYNTHETIC genotype) | REPORT: -0.76 kg (-1.27 to -0.34), CONFLICTING | REPORT: +0.08 (0.04 to 0.12), SINGLE_STUDY | RAW_ONLY (NO_PUBLISHED_CI) | RAW_ONLY (NO_PUBLISHED_CI) |
| `synthetic_missing_rs10305420` (SYNTHETIC) | ABSTAIN (MISSING_VARIANT) | REPORT: +0.08 (0.04 to 0.12) | RAW_ONLY | RAW_ONLY |
| `george_church` (build 36) | ABSTAIN (ANCESTRY_UNKNOWN, MISSING_VARIANT) | NOT_APPLICABLE (DIABETES_STATUS_UNKNOWN) | ABSTAIN | ABSTAIN |

The first scenario's calls are in `synthetic_all_six/tables/variant_calls.tsv` (dosage 1 for five variants, 0 for rs140226575); the demo's ancestry was a stated self-report fallback (`synthetic_all_six/report.md`). The demo genotypes are synthetic, written by hand (`SKILL.md`, frontmatter `demo_data`).

# Limitations

- Six variants only; side-effect odds ratios have no printed per-SNP interval in the text read, so carriers get RAW_ONLY (`SKILL.md`, methodology table).
- The Nature supplementary tables returned HTTP 403 and the full text of Dawed 2023 was not reachable, so only main text and abstract were read (`curation/sources/NOTICE.md`).
- The bundled ancestry panel cannot infer ancestry from a DTC file: the skill states 5 high-Fst markers against 30 required (`SKILL.md`, "Gotchas"), so DTC users depend on self-report.
- The Church file is build 36; positions are unverified and variants match by rsID (`SKILL.md`, "Gotchas").
- No absolute prediction is made, and age, sex, BMI and drug are described by the sources as larger predictors than genotype but are not modelled (`SKILL.md`, "Design choices").
- The 28-mutation list was written by the same authors as the tests, so a score of 1.0 means these 28 faults are caught, not that all faults are. M28 is killed by a pipeline test that crashes on the mutation, not by an assertion about the zero-count rule (`mutation_result_2026-12-05.json`, `first_failing_tests`). The demo-snapshot test runs the unmutated `clawbio` entry point and does not observe a mutation (`scope_note`). Test results are from one machine and date.
- No clinical validation against measured drug response was performed.

# References

Source papers as recorded in `skills/glp1-response/curation/sources/NOTICE.md`: Genetic predictors of GLP1 receptor agonist weight loss and side effects, Nature (2026), doi:10.1038/s41586-026-10330-z, PMC13190316; Dawed AY et al., Lancet Diabetes Endocrinol 2023;11(1):33-41, doi:10.1016/S2213-8587(22)00340-0, PMID 36528349.

*ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
