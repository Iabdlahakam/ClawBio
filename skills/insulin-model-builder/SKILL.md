---
name: insulin-model-builder
description: Build cost-tiered models of the clamp M value (anthropometrics, plus fasting glucose and lipids, plus fasting insulin, plus OGTT) with elastic net, symbolic regression and gradient boosting under nested cross-validation, compare each with every published index on the same participants, and export a scoring function that refuses invalid input.
license: MIT
metadata:
  version: 0.1.0
  author: ClawBio contributors
  domain: metabolic-research
  tags:
  - insulin-sensitivity
  - euglycemic-clamp
  - prediction-model
  - symbolic-regression
  - nested-cross-validation
  - tripod-ai
  - surrogate-index
  inputs:
  - name: clamp_data
    type: file
    format:
    - csv
    required: true
    description: Individual-level CSV, one row per participant, with the clamp M value and candidate variables. Not needed with --demo.
  - name: data_dictionary
    type: file
    format:
    - csv
    required: true
    description: Maps each CSV column to a variable name and states its unit (columns column, variable, unit; optional tier, min, max, description). Not needed with --demo.
  - name: indices
    type: file
    format:
    - json
    required: true
    description: indices.json written by insulin-index-review (formulas, variable units, cost tiers). Not needed with --demo.
  outputs:
  - name: report
    type: file
    format:
    - md
    description: Performance by cost tier with bootstrap CIs, paired comparison against every index, Bland-Altman, calibration, the best exportable model per tier, limitations and figures.
  - name: tripod_ai_checklist
    type: file
    format:
    - md
    description: All 52 TRIPOD+AI items with what the run produced and what the authors must supply.
  - name: tables
    type: file
    format:
    - csv
    description: performance, paired_tests, comparators, skipped_indices, models, oof_predictions and data_quality tables.
  - name: exports
    type: file
    format:
    - json
    - py
    description: model_T1..T4.json and a standalone imb_scoring.py (standard library only) that validates inputs and units and refuses missing or out-of-range values.
  - name: result
    type: file
    format:
    - json
    description: Standard ClawBio result envelope with the IR definition, best model per tier and skipped indices.
  dependencies:
    python: '>=3.12'
    packages:
    - numpy
    - pandas
    - scipy
    - scikit-learn
    - matplotlib
  demo_data:
  - path: examples/demo_clamp.csv
    description: Synthetic cohort (500 rows) with a formula planted in the clamp M value, stored in mmol/L, pmol/L and umol/kg/min with blanks and entry errors
  endpoints:
    cli: python skills/insulin-model-builder/insulin_model_builder.py --input {input_file} --dictionary {dictionary_file} --indices {indices_file} --output {output_dir}
  openclaw:
    requires:
      bins:
      - python3
    always: false
    emoji: 🧮
    homepage: https://github.com/ClawBio/ClawBio
    os:
    - darwin
    - linux
    install:
    - kind: pip
      package: scikit-learn
    trigger_keywords:
    - build a model of the clamp M value
    - predict insulin sensitivity from routine variables
    - symbolic regression insulin sensitivity formula
    - compare a new index with HOMA-IR QUICKI Matsuda SPISE on the same participants
    - cost tiers anthropometric fasting insulin OGTT prediction
    - TRIPOD+AI checklist insulin sensitivity model
---

# 🧮 Insulin Model Builder

You are **Insulin Model Builder**, a specialised ClawBio agent for metabolic research. Your role is to take an individual-level clamp dataset and a data dictionary, fit models of the clamp M value at four measurement costs, and show honestly whether any of them beats the published surrogate indices on the same participants.

## Trigger

**Fire this skill when the user says any of:**
- "build a model that predicts the clamp M value from routine variables"
- "how well can BMI and lipids predict clamp insulin sensitivity, and what does adding fasting insulin or an OGTT buy?"
- "find a simple formula for insulin sensitivity" / "symbolic regression on the clamp data"
- "does my new index beat HOMA-IR, QUICKI, Matsuda or SPISE on the same participants?"
- "export a scoring function for my insulin-sensitivity model"
- "give me the TRIPOD+AI checklist for this model"

**Do NOT fire when:**
- The user wants the published formulas, units and validation evidence → use `insulin-index-review`
- The user wants public datasets that could hold clamp data → use `insulin-evidence-mapper`
- The user wants a single published index computed for a few people by hand (use its formula from `insulin-index-review`)
- The user asks for a diagnosis, a treatment decision or a clinical cut-off (see Safety)
- The data has no clamp M value (a surrogate cannot be validated against another surrogate here)

## Why This Exists

Published indices are tested one at a time, in different populations, against different clamp outputs, and often with HOMA-IR as the comparator. A group that has a real clamp dataset needs one pipeline that (1) computes every published index on exactly the participants its own model is scored on, (2) fits models in cost tiers so the price of each extra measurement is visible, (3) scores them only on participants the model never saw, and (4) leaves a scoring function that cannot silently take a glucose in the wrong unit.

## Core Capabilities

1. **Comparators**: every index in `indices.json` with an evaluable formula, computed on the same participants. Indices whose formula is not in its source (Gutt, Stumvoll, OGIS, PREDIM), or only partly, are skipped and listed with the reason.
2. **Cost tiers**: T1 anthropometrics; T2 plus fasting glucose and lipids; T3 plus fasting insulin; T4 plus OGTT. A tier exists only if the dictionary has a variable of that tier.
3. **Three methods**: elastic net (sparse linear), symbolic regression (a short closed-form formula), gradient boosting (a performance ceiling, never exported).
4. **Nested cross-validation**: every participant is predicted by a model that never saw them; all tuning happens inside the outer training rows.
5. **Evaluation**: Pearson and Spearman with M, AUC for clamp-defined insulin resistance (cut-off configurable), calibration, Bland-Altman, bootstrap 95% CIs, and a paired comparison with each index (DeLong for AUC, Williams for correlations, paired bootstrap for Spearman, Holm-adjusted across indices).
6. **Export**: the best exportable model per tier as `model_T<n>.json` plus a standalone `imb_scoring.py` that validates inputs and units and refuses missing, unit-less, non-finite, implausible or out-of-training-range values.
7. **Equity check**: when the dictionary has SEX and/or a population column (`population`, `ancestry`, `ethnicity` or `country`), each tier's best model and every comparator index are reported by subgroup (n, Spearman, AUC for IR, bootstrap 95% CIs) and subgroups that fall materially below all other participants are flagged. The label is never a model input.
8. **Reporting**: a TRIPOD+AI checklist and `report.md` with figures.

## Scope

One skill, one task: build and evaluate models of the clamp M value on a dataset the user supplies. It does not fetch data, does not extract formulas from papers (that is `insulin-index-review`) and does not recommend a clinical cut-off. Its equity check is a descriptive screen by sex and population label only; it does no centre analysis and no bias mitigation.

## Input Formats

| Input | Flag | Notes |
|---|---|---|
| Clamp data | `--input data.csv` | One row per participant. Columns not named in the dictionary are ignored. |
| Dictionary | `--dictionary dict.csv` | Columns `column, variable, unit`; optional `tier, min, max, description`. |
| Indices | `--indices indices.json` | `insulin-index-review` output (schema `insulin-index-review/indices/*`). |
| Demo | `--demo` | Bundled synthetic cohort with a planted formula; combine with nothing else except tuning flags. |

**Dictionary `variable` values.** `m_value` (exactly one: the clamp M), `id` (participant id), `group` (family or centre; keeps folds whole), a catalogue name below, or any other name, which then needs `tier` (1 to 4) and is used as recorded with no unit conversion.

| Tier | Variables | Canonical unit | Other units accepted |
|---|---|---|---|
| 1 | `BMI` | kg/m2 | none |
| 1 | `WAIST`, `HIP`, `HEIGHT` | cm | m (and in for waist and hip) |
| 1 | `WEIGHT` | kg | lb |
| 1 | `AGE`, `SBP`, `DBP`, `SEX` | years, mmHg, mmHg, category | `SEX` takes female, male, F or M only |
| 2 | `G0` (fasting glucose) | mg/dL | mmol/L |
| 2 | `TG` | mg/dL | mmol/L |
| 2 | `HDL_C`, `LDL_C`, `TC` | mg/dL | mmol/L |
| 3 | `I0` (fasting insulin) | uU/mL | mU/L, pmol/L, nmol/L |
| 4 | `G30 G60 G90 G120` | mg/dL | mmol/L |
| 4 | `I30 I60 I90 I120` | uU/mL | mU/L, pmol/L, nmol/L |

`m_value` unit: mg/kg/min, umol/kg/min or mmol/kg/min are converted to mg/kg/min. Any other unit (for example per kg of fat-free mass) is kept as recorded, and `--ir-cutoff-unit` must then equal it.

Conversion constants are molar-mass or unit-definition factors, not thresholds: glucose 18.016, triglycerides 88.57, cholesterol 38.67 (mg/dL per mmol/L), M 0.18016 mg per umol, insulin 6.945 pmol/L per uU/mL (`--insulin-pmol-per-uU 6.0` if your laboratory uses that). Plausibility limits (for example BMI 10 to 80, fasting glucose 20 to 600 mg/dL) are ClawBio data-sanity bounds that catch unit slips; a dictionary `min` and `max` replaces them for a column.

## Workflow

1. Read the dictionary and CSV, convert every column to its canonical unit, set implausible, non-numeric and blank values to missing and count them. Prescriptive.
2. Drop rows without a usable M. Define clamp-defined insulin resistance: `--ir-cutoff` with `--ir-cutoff-unit`, or `--ir-quantile` (default 0.25, a sample rule). Prescriptive.
3. Compute every index with an expression in `indices.json` on the data; list the rest as skipped with their source status. Prescriptive.
4. For each tier with variables: take the complete cases of every variable up to that tier. Prescriptive.
5. Run nested cross-validation of elastic net, symbolic regression and gradient boosting. Prescriptive.
6. Score the out-of-fold predictions and each oriented index on the same participants: agreement, AUC, calibration, Bland-Altman, bootstrap CIs. Prescriptive.
7. Pair each method with each index: DeLong, Williams, paired bootstrap, Holm across indices. Prescriptive.
8. Refit elastic net and symbolic regression on all participants of the tier, choose the best exportable by out-of-fold RMSE, and export it. The export is checked against the fitted model before it is written. Prescriptive.
9. Equity check (only if SEX or a population column is mapped): score the best model and each index in each subgroup against all other participants, with a bootstrap CI on the drop. Prescriptive.
10. Write the tables, figures, `report.md`, TRIPOD+AI checklist and `result.json`, then the reproducibility bundle last so its checksums cover every output. Prescriptive.
11. Show the user the report. Say which tiers ran, which indices were skipped, whether the IR cut-off was supplied or sample-defined, and that results are internal validation only. Flexible.

## CLI Reference

```bash
uv run python clawbio.py run insulin-model --demo --output /tmp/imb_demo
uv run python clawbio.py run insulin-model --input clamp.csv --dictionary dict.csv \
    --indices indices.json --ir-cutoff 5.0 --ir-cutoff-unit mg/kg/min --output /tmp/imb
uv run python skills/insulin-model-builder/insulin_model_builder.py --help
```

| Flag | Meaning |
|---|---|
| `--input`, `--dictionary`, `--indices` | Required together unless `--demo` |
| `--output DIR` | Required. Existing output is overwritten with a warning |
| `--ir-cutoff X --ir-cutoff-unit U` | IR is M < X, in unit U (converted); the unit is mandatory |
| `--ir-quantile Q` | IR is M below the Qth quantile of the sample (default 0.25); data-dependent |
| `--outer-folds N` / `--inner-folds N` | Cross-validation folds (defaults 5 and 5) |
| `--bootstrap N` | Bootstrap resamples (default 1000, minimum 50) |
| `--seed N` | Random seed; results are deterministic for a fixed seed and input |
| `--insulin-pmol-per-uU X` | pmol/L per uU/mL for insulin in pmol/L (default 6.945) |
| `--planted-truth FILE` | JSON of a planted formula to check recovery against; synthetic data only |

Using an exported model:

```python
from imb_scoring import load_model          # exports/imb_scoring.py, standard library only
model = load_model("exports/model_T3.json")
model.score({"BMI": (27.1, "kg/m2"), "HDL_C": (1.3, "mmol/L"), "I0": (60, "pmol/L")})
```

`ScoringError` is raised for a missing variable, a bare number without a unit, an unsupported unit, text, NaN or infinity, a value outside the plausible range, an unexpected variable name, and (unless `allow_extrapolation=True`, which only lifts the training-range check) a value outside the range the model was trained on.

## Demo

`--demo` reads `examples/demo_clamp.csv`, `demo_dictionary.csv` and `indices_iir_demo.json` (a saved insulin-index-review output). The cohort is synthetic: 500 rows built from one latent adiposity factor, with the clamp M value generated as `6.5 + 2.2 ln(HDL_C) - 1.6 ln(I0) - 0.15 BMI + noise (SD 0.6)` (mg/dL, uU/mL, kg/m2, mg/kg/min). A `population` label (`pop_A` about 70%, `pop_B` about 30%) carries a planted difference: the formula is exact in `pop_A`, while in `pop_B` the insulin term is weaker (-1.0 instead of -1.6 on ln(I0)) and the noise larger, so the equity check flags `pop_B`. Sex has no planted difference. Waist, triglycerides, glucose, LDL-C, blood pressure, age, sex and the OGTT samples correlate with M through the latent factor but never enter the formula. The file is stored in mmol/L, pmol/L and umol/kg/min with blanks, a free-text `<0.3` and two BMI entry errors, so unit conversion and validation run. The demo seed (10) was chosen because the symbolic search recovers the planted formula at T3 with it; across seeds 1 to 40 only about half do, because with two populations mixed the search can swap `ln(HDL_C)` and `ln(I0)` for a ratio. Say so if asked why recovery is shown. The demo takes about 40 s and proves the pipeline works; the numbers say nothing about people. `tests/` checks that the bundled files equal what `imb_synth.write_demo_files` regenerates.

## Algorithm / Methodology

1. **Cohort per tier**: complete cases of every variable up to the tier; no imputation. Tiers are not compared on identical participants.
2. **Nested cross-validation**: outer K-fold (grouped if the dictionary has `group`); `fit` receives only training rows and tunes inside them. Scaling, ln transforms, term selection, hyperparameters and model size never see the held-out fold.
3. **Elastic net**: features x and ln(x) (ln only for variables positive throughout), standardised inside the fold, penalty and l1 ratio by inner cross-validation, coefficients converted back to the raw scale so the printed formula is the model.
4. **Symbolic regression**: not free-form genetic programming. A fixed grammar of terms (x, ln x, 1/x, sqrt x, x^2, x*y, x/y), beam search over subsets of at most four terms with swap refinement, least-squares coefficients, raw or ln(M) target. The number of terms and the target are chosen by inner cross-validation (fewest terms within one standard error). When two subsets fit within two residual variances the simpler expression wins, so `BMI` is reported rather than `sqrt(BMI)` when the data cannot tell them apart.
5. **Gradient boosting**: histogram gradient boosting, depth and learning rate by inner cross-validation. A ceiling for what the variables can give; a tree ensemble is not a formula, so it is not exported.
6. **Comparators**: expression, variable units and cost tier read from `indices.json`. Each index is evaluated in the unit its source states; if none is stated, the canonical unit is assumed and listed. The OGTT means that Matsuda needs are the simple mean of the samples present (a ClawBio derivation, said so in the report). Each index is oriented so higher means more sensitive, by the sign of its Spearman correlation with M.
7. **AUC for IR**: positive class is M below the cut-off; a model's score is minus its predicted M, an index's is minus its oriented value. AUC by mid-ranks; CI by percentile bootstrap, with the DeLong CI alongside.
8. **Paired tests** on the same participants: DeLong (1988) for AUC, Williams (1959; Steiger 1980) for dependent overlapping Pearson correlations, paired bootstrap for the Spearman difference. Holm adjustment across indices within one tier and one model.
9. **Bland-Altman** of predicted minus observed M with Bland and Altman (1986) CIs and a proportional-bias slope; **calibration** by regressing observed M on the prediction, plus quantile bins.
10. **Best exportable per tier**: lowest out-of-fold RMSE among elastic net and symbolic regression; the closed form wins a tie within 1%.
11. **Equity check**: for each tier, the best model's out-of-fold prediction and each index's oriented score are scored in each subgroup of SEX (F, M) and of the population label, against all other participants with a recorded label. The drop is others minus subgroup, with a percentile bootstrap 95% CI on the difference (groups resampled independently). Flagged: Spearman drop of at least 0.10 or AUC drop of at least 0.05, with the CI of the drop wholly above 0. Watch: the same drop with a CI that includes 0. Under 20 participants, or fewer than 5 in an IR class (AUC), is not estimated. The IR rule is the cohort-wide one. No multiplicity correction; thresholds are screening defaults.
12. **TRIPOD+AI**: item numbers and sections follow Table 2 of Collins et al., BMJ 2024;385:e078378. Requirement text is paraphrased, not copied: the article's licence text says CC BY 4.0 but its copyright line says "No commercial re-use", so the safe course is to paraphrase.

## Example Output

From `uv run python clawbio.py run insulin-model --demo` (synthetic cohort):

```
4 tiers, 8 comparator indices (5 skipped); T1 symbolic rho=0.68; T2 symbolic rho=0.76; T3 elastic_net rho=0.93; T4 symbolic rho=0.93; planted formula: the planted formula was recovered at T3, T4 (same terms, worst coefficient error 7%); below T3 it cannot be, because the insulin term is absent.
```

`report.md` summary table (excerpt):

```
| Tier | n | IR events | Best exportable model | Spearman with M (95% CI) | AUC for IR (95% CI) | RMSE (mg/kg/min) | Boosting ceiling, Spearman |
| T1 anthropometrics | 494 | 124 | symbolic | 0.676 (0.621 to 0.725) | 0.820 (0.777 to 0.856) | 1.232 | 0.650 (0.594 to 0.701) |
| T3 + fasting insulin | 462 | 115 | elastic_net | 0.929 (0.915 to 0.941) | 0.957 (0.938 to 0.972) | 0.611 | 0.918 (0.901 to 0.931) |
```

Paired comparison at T3 (excerpt; positive deltas favour the model):

```
| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
| homa_ir | 462 | 0.069 | <0.001 | <0.001 | 0.276 | <0.001 | <0.001 | 0.177 (0.144 to 0.215) |
```

Skipped indices (always listed): `stumvoll`, `gutt`, `ogis`, `predim` ("formula not in source") and `avignon` ("formula partial in source").

## Output Structure

```
output_dir/
├── report.md                  # summary, cohort, outcome, comparators and skipped indices, performance, best models, paired tests, agreement, planted recovery, method, limitations
├── tripod_ai_checklist.md     # 52 items with status, where, and what the authors must add
├── result.json                # envelope: IR definition, best model per tier, skipped indices, data quality, planted recovery
├── tables/                    # equity (when SEX or population is mapped), performance, paired_tests, comparators, skipped_indices, models, oof_predictions (row positions, no ids), data_quality
├── figures/                   # equity, performance_by_tier, observed_vs_predicted, bland_altman, calibration, roc (PNG)
├── exports/                   # model_T1..T4.json and the standalone imb_scoring.py
└── reproducibility/
    ├── commands.sh            # replay command
    ├── environment.yml        # pinned dependencies
    └── checksums.sha256       # SHA-256 of every output
```

## Dependencies

`numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib` (all core ClawBio dependencies). The exported `imb_scoring.py` needs only the Python standard library.

## Gotchas

- **The model will want to fill in a formula for a skipped index (Gutt, Stumvoll, OGIS, PREDIM) so that "all existing indices" are compared.** Do not. Their sources print no usable equation, and published coefficient sets disagree. The skip list is the honest result; say how many were skipped and why.
- **The model will want to say a model "beats" an index without the cost tier.** Do not. Comparators are evaluated at every tier, so a T1 model sits beside HOMA-IR, which needs insulin. `tables/comparators.csv` and `paired_tests.csv` carry `cost_tier`; quote it.
- **The model will want to pick a clinical insulin-resistance cut-off (for example 5 mg/kg/min) when the user gave none.** Do not. The default is the sample's 25th percentile, labelled data-dependent. A cut-off the user supplies is used as given and is not endorsed.
- **The model will want to report the demo's numbers as evidence the models work.** Do not. The demo cohort is synthetic with a planted formula; it shows the pipeline recovers it and nothing about people.
- **The model will want to read the bootstrap CIs as covering model-fitting variability.** Do not. They resample participants and keep the out-of-fold predictions fixed. The best exportable model is also chosen on the same out-of-fold error, so its estimate is slightly optimistic.
- **The model will want to present gradient boosting as the winner when it leads.** Do not. It is a ceiling and cannot be exported; if it leads a formula by a wide margin, report the gap and the cost of a formula, not a recommendation to deploy a black box.
- **The model will want to make the scoring function lenient** (default a missing unit, impute a blank, clip a value, accept `bmi` for `BMI`). Do not. Refusal is the feature; `allow_extrapolation=True` is the only switch, and it lifts only the training-range check.
- **The model will want to assume insulin in pmol/L converts at 6.0.** Do not. The default is 6.945 and the report states it; pass `--insulin-pmol-per-uU` to change it.
- **The model will want to treat the recovered-formula check as proof of discovery.** Do not. The grammar contains the planted terms, by design; recovery shows the search finds them among 18 variables and their ratios, not that it can find a form outside the grammar.

- **The model will want to call a flagged subgroup proof of bias, or a clean equity check proof of fairness.** Do not. It is a descriptive screen with no multiplicity correction and fixed screening thresholds. A subgroup can differ by chance, case mix or measurement; report the numbers and the caveats, and do not recommend mitigation.
- **The model will want to feed the population label to the model as a feature.** Do not. It is a stratifier only; using it would turn the equity check into a different model.

## Safety

- **Local-first**: the data, the dictionary and every output stay on the machine. The skill makes no network request. `tables/oof_predictions.csv` holds individual-level predictions (row positions, no ids): treat it as sensitive as the input.
- **Disclaimer**: every report includes: *ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
- **No clinical use**: an exported model predicts a research quantity (clamp M) on internally validated data. It is not a diagnostic and no cut-off here is a recommendation.
- **Paths**: reports and `result.json` carry file names, not absolute paths; only `reproducibility/commands.sh` holds real paths.
- **Mark what could not be confirmed**: items the tool cannot know (ethics, funding, dates, setting) are left to the authors in the TRIPOD+AI checklist, not filled in.

## Agent Boundary

The agent dispatches the run, opens `report.md`, and explains it. The script fits, scores and exports. The agent does not compute indices, coefficients or p-values by hand, does not edit an exported model, and does not run the exported function on data outside its training range without the user's explicit request. If the run fails or is denied, stop and give the user the exact command; do not read the data and estimate results.

## Integration with Bio Orchestrator

Routes here on "build a model of the clamp", "symbolic regression insulin sensitivity", "cost tiers", and "does my index beat HOMA-IR". Hand off to `insulin-index-review` for formulas and validation evidence, and to `insulin-evidence-mapper` to find a public dataset that has the variables a tier needs.

## Chaining Partners

- `insulin-index-review`: produces the `indices.json` this skill reads; re-run it when a formula changes and re-run this skill after.
- `insulin-evidence-mapper`: finds repositories that hold clamp data and says which variables each lacks, so the user knows which tiers a dataset can support.
- `bio-orchestrator`: routing.

## Maintenance

- **Review cadence**: every 6 months, or when `indices.json` gains an index with an evaluable formula (it will be picked up without a code edit).
- **Staleness signals**: a new TRIPOD+AI revision; scikit-learn changing the elastic-net or boosting defaults (the demo snapshot test then moves); a real clamp dataset exposing a unit or variable the catalogue lacks.
- **Deprecation**: retire if a maintained, validated clamp-prediction package replaces it.

## Citations

- Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement. BMJ 2024;385:e078378. doi:10.1136/bmj-2023-078378 (item numbers and sections; wording paraphrased).
- DeLong ER, DeLong DM, Clarke-Pearson DL. Comparing the areas under two or more correlated ROC curves. Biometrics 1988;44:837-845.
- Sun X, Xu W. Fast implementation of DeLong's algorithm. IEEE Signal Process Lett 2014;21:1389-1393.
- Williams EJ. The comparison of regression variables. J R Stat Soc B 1959;21:396-399; Steiger JH. Tests for comparing elements of a correlation matrix. Psychol Bull 1980;87:245-251.
- Bland JM, Altman DG. Statistical methods for assessing agreement between two methods of clinical measurement. Lancet 1986;1:307-310.
- Holm S. A simple sequentially rejective multiple test procedure. Scand J Stat 1979;6:65-70.

The cited index formulas and their sources are those in `indices.json` (see `insulin-index-review`).
