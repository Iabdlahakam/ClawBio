"""Pins the demo's outputs so a change that moves a demo value fails CI."""

import pytest
from inline_snapshot import snapshot

from clawbio.common import demo_runner


@pytest.mark.slow
@pytest.mark.demo_snapshot
def test_demo_output_matches_snapshot(tmp_path):
    outputs = demo_runner.demo_outputs("insulin-model-builder", tmp_path)
    # imb_scoring.py is a byte copy of imb_runtime.py (test_imb_export pins that); snapshotting it would only add churn.
    outputs.pop("exports/imb_scoring.py", None)
    assert outputs == snapshot({'exports/model_T1.json': """\
{
  "schema": "insulin-model-builder/model/1",
  "name": "T1_symbolic",
  "tier": 1,
  "method": "symbolic",
  "outcome": {
    "name": "M",
    "unit": "mg/kg/min",
    "meaning": "predicted steady-state clamp M value"
  },
  "variables": [
    {
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 12.3,
      "train_max": 38.9
    }
  ],
  "intercept": 15.06495695509046,
  "terms": [
    {
      "coef": -0.26841557772535385,
      "expr": "BMI"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 494
  },
  "formula": "15.065 - 0.268416*BMI",
  "created_by": "insulin-model-builder 0.1.0",
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
}
""", 'exports/model_T2.json': """\
{
  "schema": "insulin-model-builder/model/1",
  "name": "T2_symbolic",
  "tier": 2,
  "method": "symbolic",
  "outcome": {
    "name": "M",
    "unit": "mg/kg/min",
    "meaning": "predicted steady-state clamp M value"
  },
  "variables": [
    {
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 12.3,
      "train_max": 38.9
    },
    {
      "name": "G0",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "fasting plasma glucose",
      "plausible_min": 20.0,
      "plausible_max": 600.0,
      "train_min": 67.01952,
      "train_max": 111.87935999999999
    },
    {
      "name": "HDL_C",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "HDL cholesterol",
      "plausible_min": 5.0,
      "plausible_max": 200.0,
      "train_min": 22.0419,
      "train_max": 129.9312
    }
  ],
  "intercept": 4.94552340733969,
  "terms": [
    {
      "coef": 1.9446524911877998,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -0.0019314041165473025,
      "expr": "BMI*G0"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 465
  },
  "formula": "4.94552 + 1.94465*ln(HDL_C) - 0.0019314*BMI*G0",
  "created_by": "insulin-model-builder 0.1.0",
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
}
""", 'exports/model_T3.json': """\
{
  "schema": "insulin-model-builder/model/1",
  "name": "T3_elastic_net",
  "tier": 3,
  "method": "elastic_net",
  "outcome": {
    "name": "M",
    "unit": "mg/kg/min",
    "meaning": "predicted steady-state clamp M value"
  },
  "variables": [
    {
      "name": "AGE",
      "kind": "numeric",
      "canonical_unit": "years",
      "accepted_units": [
        "years"
      ],
      "label": "age",
      "plausible_min": 1.0,
      "plausible_max": 110.0,
      "train_min": 25.0,
      "train_max": 65.0
    },
    {
      "name": "SEX",
      "kind": "categorical",
      "canonical_unit": "category",
      "accepted_units": [
        "category"
      ],
      "label": "sex",
      "levels": {
        "female": 0,
        "male": 1
      }
    },
    {
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 12.3,
      "train_max": 38.9
    },
    {
      "name": "WAIST",
      "kind": "numeric",
      "canonical_unit": "cm",
      "accepted_units": [
        "cm",
        "m",
        "in"
      ],
      "label": "waist circumference",
      "plausible_min": 40.0,
      "plausible_max": 200.0,
      "train_min": 58.0,
      "train_max": 121.0
    },
    {
      "name": "SBP",
      "kind": "numeric",
      "canonical_unit": "mmHg",
      "accepted_units": [
        "mmHg"
      ],
      "label": "systolic blood pressure",
      "plausible_min": 60.0,
      "plausible_max": 260.0,
      "train_min": 82.0,
      "train_max": 148.0
    },
    {
      "name": "G0",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "fasting plasma glucose",
      "plausible_min": 20.0,
      "plausible_max": 600.0,
      "train_min": 67.01952,
      "train_max": 111.87935999999999
    },
    {
      "name": "TG",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "fasting triglycerides",
      "plausible_min": 10.0,
      "plausible_max": 3000.0,
      "train_min": 24.7996,
      "train_max": 402.9934999999999
    },
    {
      "name": "HDL_C",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "HDL cholesterol",
      "plausible_min": 5.0,
      "plausible_max": 200.0,
      "train_min": 22.0419,
      "train_max": 129.9312
    },
    {
      "name": "LDL_C",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "LDL cholesterol",
      "plausible_min": 10.0,
      "plausible_max": 500.0,
      "train_min": 46.7907,
      "train_max": 181.74900000000002
    },
    {
      "name": "I0",
      "kind": "numeric",
      "canonical_unit": "uU/mL",
      "accepted_units": [
        "uU/mL",
        "mU/L",
        "pmol/L",
        "nmol/L"
      ],
      "label": "fasting insulin",
      "plausible_min": 0.5,
      "plausible_max": 500.0,
      "train_min": 1.627069834413247,
      "train_max": 61.43988480921526
    }
  ],
  "intercept": 9.124043714742026,
  "terms": [
    {
      "coef": -0.08115929592133617,
      "expr": "ln(AGE)"
    },
    {
      "coef": -0.15002514255361218,
      "expr": "BMI"
    },
    {
      "coef": -0.002154714269040818,
      "expr": "G0"
    },
    {
      "coef": 2.0346066614141165,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -0.000498334342956764,
      "expr": "I0"
    },
    {
      "coef": -1.630494104820943,
      "expr": "ln(I0)"
    },
    {
      "coef": -0.22287377504849037,
      "expr": "ln(LDL_C)"
    },
    {
      "coef": -0.0033122897586894576,
      "expr": "SBP"
    },
    {
      "coef": 0.006470523032514754,
      "expr": "SEX"
    },
    {
      "coef": -0.09976641071787243,
      "expr": "ln(TG)"
    },
    {
      "coef": 0.0061998481186003535,
      "expr": "WAIST"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 462
  },
  "formula": "9.12404 - 0.0811593*ln(AGE) - 0.150025*BMI - 0.00215471*G0 + 2.03461*ln(HDL_C) - 0.000498334*I0 - 1.63049*ln(I0) - 0.222874*ln(LDL_C) - 0.00331229*SBP + 0.00647052*SEX - 0.0997664*ln(TG) + 0.00619985*WAIST",
  "created_by": "insulin-model-builder 0.1.0",
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
}
""", 'exports/model_T4.json': """\
{
  "schema": "insulin-model-builder/model/1",
  "name": "T4_symbolic",
  "tier": 4,
  "method": "symbolic",
  "outcome": {
    "name": "M",
    "unit": "mg/kg/min",
    "meaning": "predicted steady-state clamp M value"
  },
  "variables": [
    {
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 12.3,
      "train_max": 38.9
    },
    {
      "name": "HDL_C",
      "kind": "numeric",
      "canonical_unit": "mg/dL",
      "accepted_units": [
        "mg/dL",
        "mmol/L"
      ],
      "label": "HDL cholesterol",
      "plausible_min": 5.0,
      "plausible_max": 200.0,
      "train_min": 22.0419,
      "train_max": 129.9312
    },
    {
      "name": "I0",
      "kind": "numeric",
      "canonical_unit": "uU/mL",
      "accepted_units": [
        "uU/mL",
        "mU/L",
        "pmol/L",
        "nmol/L"
      ],
      "label": "fasting insulin",
      "plausible_min": 0.5,
      "plausible_max": 500.0,
      "train_min": 1.627069834413247,
      "train_max": 61.43988480921526
    }
  ],
  "intercept": 7.229086753680528,
  "terms": [
    {
      "coef": -0.15018800136012997,
      "expr": "BMI"
    },
    {
      "coef": 2.056937358817324,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -1.6487631266446312,
      "expr": "ln(I0)"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 452
  },
  "formula": "7.22909 - 0.150188*BMI + 2.05694*ln(HDL_C) - 1.64876*ln(I0)",
  "created_by": "insulin-model-builder 0.1.0",
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
}
""", 'report.md': """\
# Insulin model builder: cost-tiered models of the clamp M value

> **SYNTHETIC DATA.** This run uses a generated cohort in which a formula was planted in M. Every number below describes that cohort and has no clinical meaning. It shows that the pipeline works, not that any model works in people.

**Input file:** `demo_clamp.csv` · **Dictionary:** `demo_dictionary.csv` · **Indices:** `indices_iir_demo.json` (insulin-index-review, insulin-index-review/indices/1)
**Participants with a usable M:** 496 of 500 rows read · **Tiers analysed:** T1, T2, T3, T4 · **Seed:** 0

## Summary

| Tier | n | IR events | Best exportable model | Spearman with M (95% CI) | AUC for IR (95% CI) | RMSE (mg/kg/min) | Boosting ceiling, Spearman |
|---|---|---|---|---|---|---|---|
| T1 anthropometrics | 494 | 124 | symbolic | 0.676 (0.621 to 0.725) | 0.820 (0.777 to 0.856) | 1.232 | 0.650 (0.594 to 0.701) |
| T2 + fasting glucose and lipids | 465 | 116 | symbolic | 0.764 (0.721 to 0.799) | 0.858 (0.821 to 0.891) | 1.060 | 0.722 (0.672 to 0.764) |
| T3 + fasting insulin | 462 | 115 | elastic_net | 0.929 (0.915 to 0.941) | 0.957 (0.938 to 0.972) | 0.611 | 0.918 (0.901 to 0.931) |
| T4 + OGTT | 452 | 114 | symbolic | 0.925 (0.908 to 0.938) | 0.953 (0.932 to 0.970) | 0.633 | 0.912 (0.893 to 0.927) |

- Models: elastic net, symbolic regression and gradient boosting, each in nested cross-validation (5 outer x 5 inner folds). Out-of-fold predictions only.
- Comparators: 8 published indices computed on the same participants; 5 skipped (listed under Skipped indices).
- Clamp-defined insulin resistance: M < 6.722 mg/kg/min (sample 25th percentile of M), 124 of 496 participants.
- Planted formula: the planted formula was recovered at T3, T4 (same terms, worst coefficient error 7%); below T3 it cannot be, because the insulin term is absent.

## Data and cohort

Rows read: 500. Rows without a usable M value (blank, non-numeric or outside its limits): 4. Rows kept: 496. Missing values are not imputed: each tier uses the participants who have every variable up to that tier.

| Tier | Variables | Participants (complete cases) | IR events |
|---|---|---|---|
| T1 anthropometrics | AGE, SEX, BMI, WAIST, SBP | 494 | 124 |
| T2 + fasting glucose and lipids | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C | 465 | 116 |
| T3 + fasting insulin | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C, I0 | 462 | 115 |
| T4 + OGTT | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C, I0, G30, I30, G60, I60, G90, I90, G120, I120 | 452 | 114 |

### Variables as read

| Variable | Tier | Unit (source → analysis) | n | Median (IQR) | Missing | Non-numeric | Out of range |
|---|---|---|---|---|---|---|---|
| M (outcome) |  | umol/kg/min → mg/kg/min | 496 | 7.97 (6.72 to 9.21) |  |  |  |
| AGE | 1 | years | 496 | 44.00 (34.00 to 54.00) | 0 | 0 | 0 |
| SEX | 1 | category | 496 | 1.00 (0.00 to 1.00) | 0 | 0 | 0 |
| BMI | 1 | kg/m2 | 494 | 26.85 (23.50 to 29.27) | 0 | 0 | 2 |
| WAIST | 1 | cm | 496 | 90.50 (83.00 to 98.00) | 0 | 0 | 0 |
| SBP | 1 | mmHg | 496 | 118.00 (110.00 to 125.00) | 0 | 0 | 0 |
| G0 | 2 | mmol/L → mg/dL | 496 | 91.70 (86.30 to 97.47) | 0 | 0 | 0 |
| TG | 2 | mmol/L → mg/dL | 486 | 108.94 (82.37 to 145.92) | 9 | 1 | 0 |
| HDL_C | 2 | mmol/L → mg/dL | 485 | 52.20 (43.70 to 64.58) | 11 | 0 | 0 |
| LDL_C | 2 | mmol/L → mg/dL | 487 | 114.85 (98.80 to 133.60) | 9 | 0 | 0 |
| I0 | 3 | pmol/L → uU/mL | 493 | 8.31 (5.34 to 12.54) | 3 | 0 | 0 |
| G30 | 4 | mmol/L → mg/dL | 496 | 136.38 (122.60 to 148.50) | 0 | 0 | 0 |
| I30 | 4 | pmol/L → uU/mL | 496 | 19.66 (11.86 to 32.25) | 0 | 0 | 0 |
| G60 | 4 | mmol/L → mg/dL | 496 | 130.71 (116.16 to 147.37) | 0 | 0 | 0 |
| I60 | 4 | pmol/L → uU/mL | 496 | 21.82 (12.87 to 39.73) | 0 | 0 | 0 |
| G90 | 4 | mmol/L → mg/dL | 496 | 109.18 (93.32 to 126.47) | 0 | 0 | 0 |
| I90 | 4 | pmol/L → uU/mL | 496 | 17.07 (10.41 to 31.92) | 0 | 0 | 0 |
| G120 | 4 | mmol/L → mg/dL | 491 | 101.79 (88.10 to 116.74) | 5 | 0 | 0 |
| I120 | 4 | pmol/L → uU/mL | 490 | 15.58 (8.38 to 29.52) | 6 | 0 | 0 |

Values outside the plausibility limits are set to missing and counted above. The limits are ClawBio data-sanity bounds (or the dictionary's own `min`/`max`), meant to catch unit slips and typing errors; they are not reference ranges. Insulin in pmol/L is converted at 6.945 pmol/L per µU/mL.

## Outcome

The outcome is the clamp M value in mg/kg/min (stored as umol/kg/min). Insulin resistance for the AUC is defined as **M < 6.722 mg/kg/min** (sample 25th percentile of M): 124 of 496 participants. This cut-off is a sample quantile, so it depends on this cohort; pass `--ir-cutoff` with `--ir-cutoff-unit` to use an absolute value. A model's IR score is the negative of its predicted M; a comparator's is the negative of its oriented value.

## Comparator indices

Formulas, variable units and cost tiers are read from insulin-index-review's `indices.json`. Each index is computed on the participants of the tier cohort where all its variables exist, oriented so higher means more sensitive (sign from its Spearman correlation with M), and compared with the models on exactly those participants.

| Index | Expression | Cost tier | Units assumed (not stated in source) | Notes |
|---|---|---|---|---|
| HOMA-IR | `I0 * G0 / 22.5` | 3 | none |  |
| QUICKI | `1 / (log10(I0) + log10(G0))` | 3 | none |  |
| Matsuda ISI | `10000 / sqrt(G0 * I0 * G_mean * I_mean)` | 4 | none | G_mean is the simple mean of the OGTT samples present (G0, G30, G60, G90, G120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source; I_mean is the simple mean of the OGTT samples present (I0, I30, I60, I90, I120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source |
| SPISE | `600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338)` | 2 | none |  |
| TyG index | `ln(TG * FPG / 2)` | 2 | none |  |
| TyG-BMI | `ln(TG * FPG / 2) * BMI` | 2 | BMI | unit of BMI is not stated in the source; kg/m2 assumed |
| METS-IR | `ln(2 * FPG + TG) * BMI / ln(HDL_C)` | 2 | BMI, FPG, HDL_C, TG | unit of BMI is not stated in the source; kg/m2 assumed; unit of FPG is not stated in the source; mg/dL assumed; unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed |
| TG/HDL-C ratio | `TG / HDL_C` | 2 | HDL_C, TG | unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed |

### Skipped indices

These indices were not computed. A formula that its source does not print is never reconstructed from memory.

| Index | Source status | Reason |
|---|---|---|
| Stumvoll (OGTT) (`stumvoll`) | not_in_source | formula not in source (no retrievable text prints an equation) |
| Gutt ISI(0,120) (`gutt`) | not_in_source | formula not in source (no retrievable text prints an equation) |
| OGIS (`ogis`) | not_in_source | formula not in source (no retrievable text prints an equation) |
| Avignon Sib / Si2h / SiM (`avignon`) | partial | formula partial in source (printed but not computable) |
| PREDIM (`predim`) | not_in_source | formula not in source (no retrievable text prints an equation) |

## Model performance by tier

Out-of-fold predictions from nested cross-validation, with percentile bootstrap 95% CIs (participants resampled, 1000 resamples; models not refitted). AUC is for clamp-defined IR; indices have no M-scale RMSE or R². Every index is shown at every tier, with the cost tier of the variables it needs (T3 = needs fasting insulin, T4 = needs an OGTT). An index that needs a more expensive tier than the model uses information the model does not have, so a model below that tier is not expected to beat it.

### T1 anthropometrics (n = 494, IR events = 124)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| elastic_net | 0.687 (0.637 to 0.732) | 0.676 (0.619 to 0.726) | 0.821 (0.779 to 0.859) | 1.232 (1.154 to 1.304) | 0.472 (0.403 to 0.533) |
| **symbolic** | 0.687 (0.637 to 0.733) | 0.676 (0.621 to 0.725) | 0.820 (0.777 to 0.856) | 1.232 (1.154 to 1.307) | 0.473 (0.402 to 0.534) |
| gradient_boosting | 0.657 (0.608 to 0.706) | 0.650 (0.594 to 0.701) | 0.816 (0.773 to 0.854) | 1.280 (1.202 to 1.357) | 0.430 (0.358 to 0.496) |
| matsuda_isi (n=481, needs T4) | 0.715 (0.671 to 0.758) | 0.787 (0.745 to 0.819) | 0.897 (0.864 to 0.924) |  |  |
| homa_ir (n=491, needs T3) | 0.661 (0.585 to 0.732) | 0.763 (0.720 to 0.799) | 0.892 (0.860 to 0.922) |  |  |
| quicki (n=491, needs T3) | 0.753 (0.718 to 0.789) | 0.763 (0.720 to 0.799) | 0.892 (0.860 to 0.922) |  |  |
| mets_ir (n=473, needs T2) | 0.748 (0.706 to 0.788) | 0.733 (0.686 to 0.776) | 0.833 (0.792 to 0.872) |  |  |
| spise (n=473, needs T2) | 0.681 (0.634 to 0.728) | 0.698 (0.647 to 0.745) | 0.814 (0.771 to 0.853) |  |  |
| tyg_bmi (n=484, needs T2) | 0.690 (0.645 to 0.733) | 0.677 (0.625 to 0.726) | 0.810 (0.767 to 0.846) |  |  |
| tg_hdl_ratio (n=473, needs T2) | 0.528 (0.466 to 0.590) | 0.571 (0.507 to 0.629) | 0.736 (0.686 to 0.784) |  |  |
| tyg (n=484, needs T2) | 0.500 (0.439 to 0.562) | 0.490 (0.423 to 0.559) | 0.704 (0.652 to 0.752) |  |  |

### T2 + fasting glucose and lipids (n = 465, IR events = 116)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| elastic_net | 0.768 (0.727 to 0.802) | 0.761 (0.715 to 0.797) | 0.858 (0.821 to 0.891) | 1.072 (1.005 to 1.138) | 0.589 (0.525 to 0.639) |
| **symbolic** | 0.773 (0.735 to 0.807) | 0.764 (0.721 to 0.799) | 0.858 (0.821 to 0.891) | 1.060 (0.994 to 1.125) | 0.598 (0.534 to 0.648) |
| gradient_boosting | 0.723 (0.679 to 0.762) | 0.722 (0.672 to 0.764) | 0.843 (0.804 to 0.878) | 1.158 (1.086 to 1.230) | 0.520 (0.449 to 0.580) |
| matsuda_isi (n=452, needs T4) | 0.710 (0.660 to 0.755) | 0.777 (0.733 to 0.813) | 0.892 (0.859 to 0.922) |  |  |
| homa_ir (n=462, needs T3) | 0.655 (0.576 to 0.727) | 0.752 (0.706 to 0.789) | 0.887 (0.854 to 0.920) |  |  |
| quicki (n=462, needs T3) | 0.747 (0.708 to 0.783) | 0.752 (0.706 to 0.789) | 0.887 (0.854 to 0.920) |  |  |
| mets_ir (n=465, needs T2) | 0.744 (0.700 to 0.781) | 0.729 (0.678 to 0.769) | 0.833 (0.792 to 0.870) |  |  |
| spise (n=465, needs T2) | 0.672 (0.622 to 0.722) | 0.694 (0.637 to 0.739) | 0.814 (0.770 to 0.854) |  |  |
| tyg_bmi (n=465, needs T2) | 0.679 (0.623 to 0.725) | 0.663 (0.602 to 0.712) | 0.805 (0.760 to 0.846) |  |  |
| tg_hdl_ratio (n=465, needs T2) | 0.528 (0.465 to 0.582) | 0.572 (0.506 to 0.627) | 0.740 (0.694 to 0.784) |  |  |
| tyg (n=465, needs T2) | 0.492 (0.421 to 0.555) | 0.484 (0.406 to 0.551) | 0.703 (0.652 to 0.753) |  |  |

### T3 + fasting insulin (n = 462, IR events = 115)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| **elastic_net** | 0.931 (0.919 to 0.942) | 0.929 (0.915 to 0.941) | 0.957 (0.938 to 0.972) | 0.611 (0.575 to 0.649) | 0.866 (0.843 to 0.886) |
| symbolic | 0.927 (0.914 to 0.938) | 0.928 (0.912 to 0.940) | 0.954 (0.935 to 0.970) | 0.628 (0.589 to 0.667) | 0.858 (0.835 to 0.878) |
| gradient_boosting | 0.912 (0.897 to 0.926) | 0.918 (0.901 to 0.931) | 0.953 (0.933 to 0.971) | 0.687 (0.642 to 0.732) | 0.831 (0.804 to 0.853) |
| matsuda_isi (n=452, needs T4) | 0.710 (0.661 to 0.753) | 0.777 (0.731 to 0.813) | 0.892 (0.858 to 0.925) |  |  |
| homa_ir (n=462, needs T3) | 0.655 (0.582 to 0.732) | 0.752 (0.707 to 0.790) | 0.887 (0.852 to 0.918) |  |  |
| quicki (n=462, needs T3) | 0.747 (0.708 to 0.785) | 0.752 (0.707 to 0.790) | 0.887 (0.852 to 0.918) |  |  |
| mets_ir (n=462, needs T2) | 0.744 (0.702 to 0.780) | 0.728 (0.677 to 0.769) | 0.832 (0.791 to 0.870) |  |  |
| spise (n=462, needs T2) | 0.673 (0.623 to 0.718) | 0.694 (0.639 to 0.742) | 0.814 (0.770 to 0.854) |  |  |
| tyg_bmi (n=462, needs T2) | 0.680 (0.625 to 0.727) | 0.663 (0.601 to 0.717) | 0.804 (0.759 to 0.846) |  |  |
| tg_hdl_ratio (n=462, needs T2) | 0.530 (0.471 to 0.593) | 0.574 (0.509 to 0.633) | 0.740 (0.692 to 0.789) |  |  |
| tyg (n=462, needs T2) | 0.496 (0.429 to 0.562) | 0.489 (0.416 to 0.560) | 0.704 (0.648 to 0.757) |  |  |

### T4 + OGTT (n = 452, IR events = 114)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| elastic_net | 0.927 (0.913 to 0.939) | 0.925 (0.908 to 0.938) | 0.954 (0.933 to 0.971) | 0.630 (0.590 to 0.672) | 0.859 (0.833 to 0.880) |
| **symbolic** | 0.926 (0.913 to 0.938) | 0.925 (0.908 to 0.938) | 0.953 (0.932 to 0.970) | 0.633 (0.592 to 0.676) | 0.857 (0.832 to 0.879) |
| gradient_boosting | 0.909 (0.894 to 0.924) | 0.912 (0.893 to 0.927) | 0.952 (0.931 to 0.968) | 0.700 (0.654 to 0.747) | 0.826 (0.798 to 0.851) |
| matsuda_isi (n=452, needs T4) | 0.710 (0.662 to 0.754) | 0.777 (0.732 to 0.814) | 0.892 (0.860 to 0.923) |  |  |
| homa_ir (n=452, needs T3) | 0.651 (0.576 to 0.727) | 0.748 (0.701 to 0.791) | 0.885 (0.848 to 0.918) |  |  |
| quicki (n=452, needs T3) | 0.745 (0.702 to 0.782) | 0.748 (0.701 to 0.791) | 0.885 (0.848 to 0.918) |  |  |
| mets_ir (n=452, needs T2) | 0.745 (0.701 to 0.783) | 0.729 (0.678 to 0.771) | 0.832 (0.791 to 0.871) |  |  |
| spise (n=452, needs T2) | 0.676 (0.627 to 0.724) | 0.696 (0.640 to 0.743) | 0.813 (0.769 to 0.853) |  |  |
| tyg_bmi (n=452, needs T2) | 0.683 (0.633 to 0.729) | 0.667 (0.609 to 0.720) | 0.804 (0.762 to 0.846) |  |  |
| tg_hdl_ratio (n=452, needs T2) | 0.529 (0.464 to 0.591) | 0.576 (0.507 to 0.634) | 0.739 (0.686 to 0.786) |  |  |
| tyg (n=452, needs T2) | 0.500 (0.434 to 0.564) | 0.493 (0.418 to 0.563) | 0.702 (0.649 to 0.752) |  |  |

![Performance by tier](figures/performance_by_tier.png)

![ROC](figures/roc.png)

## Best model per tier

Chosen among the exportable methods (elastic net, symbolic regression) by out-of-fold RMSE; the closed form wins a tie within 1%. The formula shown is refitted on every participant of the tier and is what the exported scoring function computes. Its performance is the out-of-fold estimate above, not a fit to these same rows.

### T1 anthropometrics

- Method: **symbolic** (symbolic regression (closed form)); lowest out-of-fold RMSE (1.232).
- Formula (variables in the units below): `15.065 - 0.268416*BMI`
- Exported: `exports/model_T1.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `BMI` in kg/m2 (trained on 12.3 to 38.9 kg/m2)

### T2 + fasting glucose and lipids

- Method: **symbolic** (symbolic regression (closed form)); lowest out-of-fold RMSE (1.060).
- Formula (variables in the units below): `4.94552 + 1.94465*ln(HDL_C) - 0.0019314*BMI*G0`
- Exported: `exports/model_T2.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `BMI` in kg/m2 (trained on 12.3 to 38.9 kg/m2); `G0` in mg/dL, mmol/L (trained on 67.02 to 111.9 mg/dL); `HDL_C` in mg/dL, mmol/L (trained on 22.04 to 129.9 mg/dL)

### T3 + fasting insulin

- Method: **elastic_net** (elastic net (sparse linear)); lowest out-of-fold RMSE (0.611).
- Formula (variables in the units below): `9.12404 - 0.0811593*ln(AGE) - 0.150025*BMI - 0.00215471*G0 + 2.03461*ln(HDL_C) - 0.000498334*I0 - 1.63049*ln(I0) - 0.222874*ln(LDL_C) - 0.00331229*SBP + 0.00647052*SEX - 0.0997664*ln(TG) + 0.00619985*WAIST`
- Exported: `exports/model_T3.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `AGE` in years (trained on 25 to 65 years); `SEX` in category; `BMI` in kg/m2 (trained on 12.3 to 38.9 kg/m2); `WAIST` in cm, m, in (trained on 58 to 121 cm); `SBP` in mmHg (trained on 82 to 148 mmHg); `G0` in mg/dL, mmol/L (trained on 67.02 to 111.9 mg/dL); `TG` in mg/dL, mmol/L (trained on 24.8 to 403 mg/dL); `HDL_C` in mg/dL, mmol/L (trained on 22.04 to 129.9 mg/dL); `LDL_C` in mg/dL, mmol/L (trained on 46.79 to 181.7 mg/dL); `I0` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.627 to 61.44 uU/mL)

### T4 + OGTT

- Method: **symbolic** (symbolic regression (closed form)); symbolic RMSE 0.633 is within 1% of elastic_net 0.630; the closed form is preferred.
- Formula (variables in the units below): `7.22909 - 0.150188*BMI + 2.05694*ln(HDL_C) - 1.64876*ln(I0)`
- Exported: `exports/model_T4.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `BMI` in kg/m2 (trained on 12.3 to 38.9 kg/m2); `HDL_C` in mg/dL, mmol/L (trained on 22.04 to 129.9 mg/dL); `I0` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.627 to 61.44 uU/mL)

### Using an exported model

```python
from imb_scoring import load_model   # exports/imb_scoring.py, standard library only
model = load_model("exports/model_T1.json")
m = model.score({
    "BMI": (26.85, "kg/m2"),
})   # predicted M; raises ScoringError for anything missing, unit-less, non-finite or out of range
```

The function demands every value with its unit, refuses missing, non-numeric, non-finite, implausible and out-of-training-range values (`allow_extrapolation=True` lifts only the training-range check), rejects unexpected variable names, and never imputes.

## Paired comparison against each existing index

Same participants for both. **DeLong** compares AUCs for clamp-defined IR; **Williams** compares Pearson correlations with M (dependent, overlapping correlations; Steiger 1980); the Spearman difference uses a paired bootstrap. Holm-adjusted p-values correct across indices within a tier and model only. Positive deltas favour the model. The tier in brackets is the cost tier of the variables the index needs; read a comparison with an index of a higher tier than the model as 'what does the cheaper model give up', not as a defeat of the index.

### T1 anthropometrics: symbolic against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 491 | -0.073 | 0.005 | 0.026 | 0.027 | 0.416 | 1.000 | -0.087 (-0.146 to -0.021) |
| quicki (T3) | 491 | -0.073 | 0.005 | 0.026 | -0.066 | 0.020 | 0.100 | -0.087 (-0.146 to -0.021) |
| matsuda_isi (T4) | 481 | -0.076 | 0.002 | 0.014 | -0.025 | 0.394 | 1.000 | -0.107 (-0.164 to -0.047) |
| spise (T2) | 473 | -0.003 | 0.729 | 0.821 | -0.003 | 0.854 | 1.000 | -0.038 (-0.064 to -0.013) |
| tyg (T2) | 484 | 0.112 | <0.001 | <0.001 | 0.184 | <0.001 | <0.001 | 0.179 (0.112 to 0.245) |
| tyg_bmi (T2) | 484 | 0.005 | 0.411 | 0.821 | -0.006 | 0.396 | 1.000 | -0.007 (-0.026 to 0.009) |
| mets_ir (T2) | 473 | -0.022 | 0.037 | 0.111 | -0.070 | <0.001 | <0.001 | -0.073 (-0.104 to -0.045) |
| tg_hdl_ratio (T2) | 473 | 0.075 | 0.004 | 0.026 | 0.151 | <0.001 | <0.001 | 0.090 (0.023 to 0.156) |

### T2 + fasting glucose and lipids: symbolic against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 462 | -0.030 | 0.236 | 0.472 | 0.118 | <0.001 | <0.001 | 0.013 (-0.040 to 0.065) |
| quicki (T3) | 462 | -0.030 | 0.236 | 0.472 | 0.027 | 0.286 | 0.286 | 0.013 (-0.040 to 0.065) |
| matsuda_isi (T4) | 452 | -0.036 | 0.144 | 0.432 | 0.064 | 0.016 | 0.032 | -0.012 (-0.061 to 0.041) |
| spise (T2) | 465 | 0.044 | <0.001 | 0.002 | 0.101 | <0.001 | <0.001 | 0.071 (0.040 to 0.103) |
| tyg (T2) | 465 | 0.155 | <0.001 | <0.001 | 0.281 | <0.001 | <0.001 | 0.281 (0.214 to 0.350) |
| tyg_bmi (T2) | 465 | 0.053 | <0.001 | 0.001 | 0.094 | <0.001 | <0.001 | 0.102 (0.064 to 0.142) |
| mets_ir (T2) | 465 | 0.025 | 0.003 | 0.011 | 0.030 | <0.001 | 0.002 | 0.036 (0.015 to 0.058) |
| tg_hdl_ratio (T2) | 465 | 0.118 | <0.001 | <0.001 | 0.245 | <0.001 | <0.001 | 0.193 (0.145 to 0.246) |

### T3 + fasting insulin: elastic_net against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 462 | 0.069 | <0.001 | <0.001 | 0.276 | <0.001 | <0.001 | 0.177 (0.144 to 0.215) |
| quicki (T3) | 462 | 0.069 | <0.001 | <0.001 | 0.184 | <0.001 | <0.001 | 0.177 (0.144 to 0.215) |
| matsuda_isi (T4) | 452 | 0.064 | <0.001 | <0.001 | 0.221 | <0.001 | <0.001 | 0.152 (0.120 to 0.188) |
| spise (T2) | 462 | 0.143 | <0.001 | <0.001 | 0.258 | <0.001 | <0.001 | 0.235 (0.189 to 0.286) |
| tyg (T2) | 462 | 0.253 | <0.001 | <0.001 | 0.434 | <0.001 | <0.001 | 0.440 (0.374 to 0.510) |
| tyg_bmi (T2) | 462 | 0.153 | <0.001 | <0.001 | 0.251 | <0.001 | <0.001 | 0.266 (0.215 to 0.324) |
| mets_ir (T2) | 462 | 0.124 | <0.001 | <0.001 | 0.187 | <0.001 | <0.001 | 0.201 (0.162 to 0.247) |
| tg_hdl_ratio (T2) | 462 | 0.216 | <0.001 | <0.001 | 0.401 | <0.001 | <0.001 | 0.355 (0.297 to 0.416) |

### T4 + OGTT: symbolic against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 452 | 0.068 | <0.001 | <0.001 | 0.275 | <0.001 | <0.001 | 0.177 (0.140 to 0.219) |
| quicki (T3) | 452 | 0.068 | <0.001 | <0.001 | 0.181 | <0.001 | <0.001 | 0.177 (0.140 to 0.219) |
| matsuda_isi (T4) | 452 | 0.061 | <0.001 | <0.001 | 0.216 | <0.001 | <0.001 | 0.149 (0.116 to 0.187) |
| spise (T2) | 452 | 0.140 | <0.001 | <0.001 | 0.250 | <0.001 | <0.001 | 0.229 (0.184 to 0.280) |
| tyg (T2) | 452 | 0.250 | <0.001 | <0.001 | 0.426 | <0.001 | <0.001 | 0.432 (0.365 to 0.505) |
| tyg_bmi (T2) | 452 | 0.148 | <0.001 | <0.001 | 0.243 | <0.001 | <0.001 | 0.258 (0.208 to 0.308) |
| mets_ir (T2) | 452 | 0.121 | <0.001 | <0.001 | 0.181 | <0.001 | <0.001 | 0.196 (0.156 to 0.240) |
| tg_hdl_ratio (T2) | 452 | 0.214 | <0.001 | <0.001 | 0.397 | <0.001 | <0.001 | 0.349 (0.294 to 0.411) |

Every model-by-index comparison, including the other two methods, is in `tables/paired_tests.csv`.

## Agreement and calibration

Bland-Altman limits are bias ± 1.96 SD of (predicted − observed) with Bland-Altman (1986) intervals; calibration regresses observed M on the out-of-fold prediction (slope 1 and intercept 0 are perfect).

| Tier | Model | Bias | Bias 95% CI | Limits of agreement | Proportional-bias slope (p) | Calibration slope | Calibration intercept | Calibration-in-the-large |
|---|---|---|---|---|---|---|---|---|
| T1 | elastic_net | -0.005 | -0.114 to 0.104 | -2.422 to 2.412 | -0.454 (p <0.001) | 1.016 | -0.120 | 0.005 |
| T1 | symbolic | -0.000 | -0.109 to 0.109 | -2.417 to 2.416 | -0.427 (p <0.001) | 0.991 | 0.068 | 0.000 |
| T1 | gradient_boosting | -0.012 | -0.126 to 0.101 | -2.524 to 2.499 | -0.418 (p <0.001) | 0.935 | 0.528 | 0.012 |
| T2 | elastic_net | 0.005 | -0.093 to 0.103 | -2.098 to 2.108 | -0.312 (p <0.001) | 1.014 | -0.114 | -0.005 |
| T2 | symbolic | -0.003 | -0.100 to 0.094 | -2.084 to 2.078 | -0.279 (p <0.001) | 0.992 | 0.066 | 0.003 |
| T2 | gradient_boosting | 0.001 | -0.105 to 0.106 | -2.272 to 2.274 | -0.305 (p <0.001) | 0.942 | 0.463 | -0.001 |
| T3 | elastic_net | 0.003 | -0.053 to 0.059 | -1.196 to 1.202 | -0.087 (p <0.001) | 1.012 | -0.100 | -0.003 |
| T3 | symbolic | 0.020 | -0.038 to 0.077 | -1.212 to 1.252 | -0.077 (p <0.001) | 0.998 | -0.002 | -0.020 |
| T3 | gradient_boosting | 0.009 | -0.054 to 0.071 | -1.340 to 1.357 | -0.135 (p <0.001) | 1.038 | -0.312 | -0.009 |
| T4 | elastic_net | -0.006 | -0.064 to 0.053 | -1.242 to 1.231 | -0.108 (p <0.001) | 1.029 | -0.221 | 0.006 |
| T4 | symbolic | 0.001 | -0.058 to 0.059 | -1.241 to 1.243 | -0.076 (p <0.001) | 0.997 | 0.025 | -0.001 |
| T4 | gradient_boosting | -0.009 | -0.074 to 0.056 | -1.382 to 1.364 | -0.137 (p <0.001) | 1.037 | -0.283 | 0.009 |

![Observed against predicted](figures/observed_vs_predicted.png)

![Bland-Altman](figures/bland_altman.png)

![Calibration](figures/calibration.png)

## Planted-formula recovery

The synthetic M was generated as `M = 6.5 + 2.2*ln(HDL_C) - 1.6*ln(I0) - 0.15*BMI + noise` (noise SD 0.6; M in mg/kg/min, HDL-C in mg/dL, insulin in µU/mL, BMI in kg/m²). The symbolic search had no knowledge of it. Recovered means the same set of terms and every coefficient within 20% of the truth; the intercept is reported but not judged because it trades off against the coefficients.

| Tier | Symbolic formula (refit on all participants) | Same terms | Worst relative coefficient error | Recovered |
|---|---|---|---|---|
| T1 anthropometrics | `15.065 - 0.268416*BMI` | no | 0.789 | no |
| T2 + fasting glucose and lipids | `4.94552 + 1.94465*ln(HDL_C) - 0.0019314*BMI*G0` | no | 0.116 | no |
| T3 + fasting insulin | `7.27675 - 0.150297*BMI + 2.0462*ln(HDL_C) - 1.64966*ln(I0)` | yes | 0.070 | **yes** |
| T4 + OGTT | `7.22909 - 0.150188*BMI + 2.05694*ln(HDL_C) - 1.64876*ln(I0)` | yes | 0.065 | **yes** |

Below tier T3 the insulin term does not exist in the data, so the planted formula cannot be recovered there; that is expected.

## How the models were built

- **Nested cross-validation.** Outer 5-fold loop for performance; inside every outer training set an inner 5-fold loop tunes each method. Scaling, term selection, hyperparameters and the number of terms are all chosen on the outer training rows only (a test in this skill's suite poisons the held-out fold and checks the fitted model is unchanged).
- **Elastic net:** x and ln(x) features, standardised inside each training fold, penalty and l1 ratio by inner cross-validation; coefficients are converted back to the raw scale so the printed formula is the model.
- **Symbolic regression:** beam search over a fixed grammar of terms, least-squares coefficients, number of terms (0 to 4) and raw or log target by inner cross-validation with the one-standard-error rule, simpler expression preferred within two residual variances.
- **Gradient boosting:** histogram gradient boosting, depth and learning rate by inner cross-validation. Ceiling only; not exportable.
- **Seed:** 0. Results are deterministic for a fixed seed and input.
- T1: elastic_net: non-zero coefficients per outer fold: [7, 6, 6, 5, 3]; l1 ratios chosen: [0.5, 0.95, 1.0]; symbolic: terms chosen per outer fold: [1, 1, 1, 1, 1]; target: raw; gradient_boosting: max depth chosen: [2]; learning rate chosen: [0.05]
- T2: elastic_net: non-zero coefficients per outer fold: [12, 8, 12, 8, 8]; l1 ratios chosen: [0.2, 0.5, 0.95, 1.0]; symbolic: terms chosen per outer fold: [2, 2, 2, 2, 2]; target: raw; gradient_boosting: max depth chosen: [2, 3]; learning rate chosen: [0.05]
- T3: elastic_net: non-zero coefficients per outer fold: [11, 10, 8, 8, 12]; l1 ratios chosen: [1.0]; symbolic: terms chosen per outer fold: [3, 3, 3, 3, 4]; target: raw; gradient_boosting: max depth chosen: [2]; learning rate chosen: [0.05, 0.1]
- T4: elastic_net: non-zero coefficients per outer fold: [10, 11, 7, 10, 11]; l1 ratios chosen: [1.0]; symbolic: terms chosen per outer fold: [3, 3, 3, 3, 3]; target: raw; gradient_boosting: max depth chosen: [2]; learning rate chosen: [0.05, 0.1]

## Limitations

- Internal validation only: every participant is predicted by a model that never saw them, but the cohort is one dataset. Nothing here shows the models transport to another population; run them on an external clamp cohort.
- The best exportable model per tier is chosen by its out-of-fold RMSE, and that same out-of-fold error is then reported, so the chosen model's performance is slightly optimistic. Gradient boosting is shown only as a ceiling and is never exported.
- Bootstrap 95% CIs resample participants and keep the out-of-fold predictions fixed. They describe evaluation sampling variability, not the variability from refitting the models.
- The symbolic search is a fixed grammar (x, ln x, 1/x, sqrt x, x^2, products, ratios) with at most four terms, and prefers the simpler expression when two fit within about two residual variances. It will not find a form outside that grammar. A log-target formula predicts a median, not a mean.
- Comparator indices have no fitted parameters, but each is oriented (higher = more sensitive) by the sign of its Spearman correlation with M on the same participants. Where a source does not state a unit, the unit assumed is listed in tables/comparators.csv. The OGTT means used by Matsuda are a ClawBio derivation (simple mean of the samples present).
- The Williams test assumes roughly bivariate-normal data and compares Pearson correlations; Spearman differences use a paired bootstrap instead. Holm adjustment runs across indices within one tier and one model, not across tiers, models or test families.
- Complete cases per tier, no imputation: results assume missingness is unrelated to M given the variables. The cohort of each tier differs, so tiers are not compared on identical participants.
- A cut-off for clamp-defined insulin resistance given by the user is taken as given. A sample quantile is data-dependent and is labelled as such. No clinical cut-off is recommended here.
- No subgroup, centre or fairness analysis is run. Performance by sex, age or ancestry is not reported.

## Reporting checklist

`tripod_ai_checklist.md` lists every TRIPOD+AI item with what this run produced and what the authors must supply (15 addressed, 10 partly, 23 for the authors, 4 not applicable).

---

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'result.json': """\
{
  "skill": "insulin-model-builder",
  "version": "0.1.0",
  "completed_at": "<TIMESTAMP>",
  "input_checksum": "sha256:8518b3c13e108062fb4ff5ff50dcaf9bfdf70088783fedf4d0efea02674c2b05",
  "datasets": {
    "cohort": "bundled synthetic cohort"
  },
  "summary": {
    "n_participants": 496,
    "n_rows_read": 500,
    "n_tiers": 4,
    "tiers": [
      "T1",
      "T2",
      "T3",
      "T4"
    ],
    "n_comparators": 8,
    "n_skipped_indices": 5,
    "best_spearman": {
      "T1": 0.676213243962021,
      "T2": 0.7644316601308188,
      "T3": 0.9292721330680841,
      "T4": 0.9251416169969593
    },
    "synthetic": true
  },
  "data": {
    "input_name": "demo_clamp.csv",
    "dictionary_name": "demo_dictionary.csv",
    "indices_name": "indices_iir_demo.json",
    "ir_definition": {
      "cutoff": 6.72222,
      "unit": "mg/kg/min",
      "quantile": 0.25,
      "source": "sample 25th percentile of M",
      "rule": "M < 6.722 mg/kg/min",
      "n_events": 124,
      "n": 496,
      "data_dependent": true
    },
    "best_per_tier": {
      "T1": {
        "method": "symbolic",
        "reason": "lowest out-of-fold RMSE (1.232)",
        "formula": "15.065 - 0.268416*BMI",
        "n": 494,
        "spearman": {
          "estimate": 0.676213243962021,
          "ci_low": 0.6208365849625745,
          "ci_high": 0.7246933835630799
        },
        "pearson": {
          "estimate": 0.6874220679310351,
          "ci_low": 0.6373020885760269,
          "ci_high": 0.7325659927135665
        },
        "rmse": {
          "estimate": 1.2316438362489066,
          "ci_low": 1.1543453635068641,
          "ci_high": 1.3071731133666538
        },
        "r2": {
          "estimate": 0.4725142093715686,
          "ci_low": 0.4015193063145054,
          "ci_high": 0.5343611257188402
        },
        "auc": {
          "auc": 0.82006320836966,
          "ci_low": 0.7773591743382686,
          "ci_high": 0.8564515478792759,
          "delong_ci_low": 0.7793333112520386,
          "delong_ci_high": 0.8607931054872815
        },
        "calibration_slope": 0.9914811408880128,
        "model_file": "exports/model_T1.json",
        "boosting_ceiling_spearman": 0.6498701572636162
      },
      "T2": {
        "method": "symbolic",
        "reason": "lowest out-of-fold RMSE (1.060)",
        "formula": "4.94552 + 1.94465*ln(HDL_C) - 0.0019314*BMI*G0",
        "n": 465,
        "spearman": {
          "estimate": 0.7644316601308188,
          "ci_low": 0.721182639175557,
          "ci_high": 0.7988975659035695
        },
        "pearson": {
          "estimate": 0.7732148742007736,
          "ci_low": 0.7346062104648626,
          "ci_high": 0.8067616779284996
        },
        "rmse": {
          "estimate": 1.0604652313040843,
          "ci_low": 0.994310023314344,
          "ci_high": 1.1248419284986795
        },
        "r2": {
          "estimate": 0.5978201184617381,
          "ci_low": 0.5338426293737037,
          "ci_high": 0.6483877514113024
        },
        "auc": {
          "auc": 0.8577956723643909,
          "ci_low": 0.8209134932104728,
          "ci_high": 0.8907199003936556,
          "delong_ci_low": 0.8221345490519735,
          "delong_ci_high": 0.8934567956768084
        },
        "calibration_slope": 0.9921412648704898,
        "model_file": "exports/model_T2.json",
        "boosting_ceiling_spearman": 0.7223684831625602
      },
      "T3": {
        "method": "elastic_net",
        "reason": "lowest out-of-fold RMSE (0.611)",
        "formula": "9.12404 - 0.0811593*ln(AGE) - 0.150025*BMI - 0.00215471*G0 + 2.03461*ln(HDL_C) - 0.000498334*I0 - 1.63049*ln(I0) - 0.222874*ln(LDL_C) - 0.00331229*SBP + 0.00647052*SEX - 0.0997664*ln(TG) + 0.00619985*WAIST",
        "n": 462,
        "spearman": {
          "estimate": 0.9292721330680841,
          "ci_low": 0.9145657560096748,
          "ci_high": 0.9412993618729304
        },
        "pearson": {
          "estimate": 0.9307485018466825,
          "ci_low": 0.9187215805490317,
          "ci_high": 0.9417594033355362
        },
        "rmse": {
          "estimate": 0.6111261030912595,
          "ci_low": 0.5747106330853599,
          "ci_high": 0.6489635037152003
        },
        "r2": {
          "estimate": 0.8661640149985298,
          "ci_low": 0.8434721577145183,
          "ci_high": 0.8856774118257099
        },
        "auc": {
          "auc": 0.9566219771958401,
          "ci_low": 0.9379014789658819,
          "ci_high": 0.9717646142859306,
          "delong_ci_low": 0.939948632795468,
          "delong_ci_high": 0.9732953215962121
        },
        "calibration_slope": 1.0121612538733649,
        "model_file": "exports/model_T3.json",
        "boosting_ceiling_spearman": 0.9182334361140226
      },
      "T4": {
        "method": "symbolic",
        "reason": "symbolic RMSE 0.633 is within 1% of elastic_net 0.630; the closed form is preferred",
        "formula": "7.22909 - 0.150188*BMI + 2.05694*ln(HDL_C) - 1.64876*ln(I0)",
        "n": 452,
        "spearman": {
          "estimate": 0.9251416169969593,
          "ci_low": 0.9079686598148323,
          "ci_high": 0.9380592138961342
        },
        "pearson": {
          "estimate": 0.9260049877229962,
          "ci_low": 0.9126180408091488,
          "ci_high": 0.9376229742360448
        },
        "rmse": {
          "estimate": 0.6330150185089848,
          "ci_low": 0.5920598394636167,
          "ci_high": 0.6756579161056512
        },
        "r2": {
          "estimate": 0.8574759100230931,
          "ci_low": 0.832125426020222,
          "ci_high": 0.8787351344220734
        },
        "auc": {
          "auc": 0.9527405792587978,
          "ci_low": 0.9318752703861102,
          "ci_high": 0.9698119316626859,
          "delong_ci_low": 0.9348013106930751,
          "delong_ci_high": 0.9706798478245208
        },
        "calibration_slope": 0.9967326443249175,
        "model_file": "exports/model_T4.json",
        "boosting_ceiling_spearman": 0.9119288603957375
      }
    },
    "tiers_skipped": {},
    "skipped_indices": [
      {
        "id": "stumvoll",
        "name": "Stumvoll (OGTT)",
        "status": "not_in_source",
        "reason": "formula not in source (no retrievable text prints an equation)"
      },
      {
        "id": "gutt",
        "name": "Gutt ISI(0,120)",
        "status": "not_in_source",
        "reason": "formula not in source (no retrievable text prints an equation)"
      },
      {
        "id": "ogis",
        "name": "OGIS",
        "status": "not_in_source",
        "reason": "formula not in source (no retrievable text prints an equation)"
      },
      {
        "id": "avignon",
        "name": "Avignon Sib / Si2h / SiM",
        "status": "partial",
        "reason": "formula partial in source (printed but not computable)"
      },
      {
        "id": "predim",
        "name": "PREDIM",
        "status": "not_in_source",
        "reason": "formula not in source (no retrievable text prints an equation)"
      }
    ],
    "computed_indices": [
      {
        "id": "homa_ir",
        "name": "HOMA-IR",
        "tier": 3,
        "expression": "I0 * G0 / 22.5",
        "assumed_units": []
      },
      {
        "id": "quicki",
        "name": "QUICKI",
        "tier": 3,
        "expression": "1 / (log10(I0) + log10(G0))",
        "assumed_units": []
      },
      {
        "id": "matsuda_isi",
        "name": "Matsuda ISI",
        "tier": 4,
        "expression": "10000 / sqrt(G0 * I0 * G_mean * I_mean)",
        "assumed_units": []
      },
      {
        "id": "spise",
        "name": "SPISE",
        "tier": 2,
        "expression": "600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338)",
        "assumed_units": []
      },
      {
        "id": "tyg",
        "name": "TyG index",
        "tier": 2,
        "expression": "ln(TG * FPG / 2)",
        "assumed_units": []
      },
      {
        "id": "tyg_bmi",
        "name": "TyG-BMI",
        "tier": 2,
        "expression": "ln(TG * FPG / 2) * BMI",
        "assumed_units": [
          "BMI"
        ]
      },
      {
        "id": "mets_ir",
        "name": "METS-IR",
        "tier": 2,
        "expression": "ln(2 * FPG + TG) * BMI / ln(HDL_C)",
        "assumed_units": [
          "BMI",
          "FPG",
          "HDL_C",
          "TG"
        ]
      },
      {
        "id": "tg_hdl_ratio",
        "name": "TG/HDL-C ratio",
        "tier": 2,
        "expression": "TG / HDL_C",
        "assumed_units": [
          "HDL_C",
          "TG"
        ]
      }
    ],
    "planted_recovery": {
      "T1": {
        "same_terms": false,
        "missing_terms": [
          "ln(HDL_C)",
          "ln(I0)"
        ],
        "extra_terms": [],
        "max_rel_coef_error": 0.7894371848356924,
        "coef_rel_errors": {
          "BMI": 0.7894
        },
        "intercept_error": 8.56495695509046,
        "recovered": false
      },
      "T2": {
        "same_terms": false,
        "missing_terms": [
          "BMI",
          "ln(I0)"
        ],
        "extra_terms": [
          "BMI*G0"
        ],
        "max_rel_coef_error": 0.11606704946009107,
        "coef_rel_errors": {
          "ln(HDL_C)": 0.1161
        },
        "intercept_error": -1.5544765926603104,
        "recovered": false
      },
      "T3": {
        "same_terms": true,
        "missing_terms": [],
        "extra_terms": [],
        "max_rel_coef_error": 0.06990703170839303,
        "coef_rel_errors": {
          "ln(HDL_C)": 0.0699,
          "ln(I0)": 0.031,
          "BMI": 0.002
        },
        "intercept_error": 0.7767474037999804,
        "recovered": true
      },
      "T4": {
        "same_terms": true,
        "missing_terms": [],
        "extra_terms": [],
        "max_rel_coef_error": 0.06502847326485287,
        "coef_rel_errors": {
          "ln(HDL_C)": 0.065,
          "ln(I0)": 0.0305,
          "BMI": 0.0013
        },
        "intercept_error": 0.7290867536805283,
        "recovered": true
      }
    },
    "synthetic_planted": true,
    "settings": {
      "outer_folds": 5,
      "inner_folds": 5,
      "n_boot": 1000,
      "seed": 0
    },
    "m_unit": "mg/kg/min",
    "data_quality": {
      "n_rows_read": 500,
      "variables": {
        "AGE": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "SEX": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "BMI": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 2,
          "n_valid": 498
        },
        "WAIST": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "SBP": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "G0": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "TG": {
          "n_missing": 9,
          "non_numeric": 1,
          "out_of_range": 0,
          "n_valid": 490
        },
        "HDL_C": {
          "n_missing": 11,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 489
        },
        "LDL_C": {
          "n_missing": 9,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 491
        },
        "I0": {
          "n_missing": 3,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 497
        },
        "G30": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "I30": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "G60": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "I60": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "G90": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "I90": {
          "n_missing": 0,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 500
        },
        "G120": {
          "n_missing": 5,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 495
        },
        "I120": {
          "n_missing": 6,
          "non_numeric": 0,
          "out_of_range": 0,
          "n_valid": 494
        }
      },
      "m": {
        "n_missing": 4,
        "non_numeric": 0,
        "out_of_range": 0
      },
      "n_missing_outcome": 4,
      "n_rows": 496
    },
    "tripod_ai": {
      "addressed": 15,
      "partly": 10,
      "authors_to_complete": 23,
      "not_applicable": 4
    },
    "outputs": [
      "report.md",
      "tripod_ai_checklist.md",
      "tables/",
      "figures/",
      "exports/"
    ]
  }
}\
""", 'tables/comparators.csv': """\
id,name,cost_tier,expression,variables,assumed_units,notes,formula_source,formula_scope,n_computed
homa_ir,HOMA-IR,3,I0 * G0 / 22.5,G0 I0,,,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,493
quicki,QUICKI,3,1 / (log10(I0) + log10(G0)),G0 I0,,,https://pubmed.ncbi.nlm.nih.gov/10902785/,abstract_only,493
matsuda_isi,Matsuda ISI,4,10000 / sqrt(G0 * I0 * G_mean * I_mean),G0 G_mean I0 I_mean,,"G_mean is the simple mean of the OGTT samples present (G0, G30, G60, G90, G120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source; I_mean is the simple mean of the OGTT samples present (I0, I30, I60, I90, I120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source",https://pubmed.ncbi.nlm.nih.gov/10480510/,abstract_only,483
spise,SPISE,2,600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338),BMI HDL_C TG,,,https://pubmed.ncbi.nlm.nih.gov/27471037/,abstract_only,473
tyg,TyG index,2,ln(TG * FPG / 2),FPG TG,,,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,486
tyg_bmi,TyG-BMI,2,ln(TG * FPG / 2) * BMI,BMI FPG TG,BMI,unit of BMI is not stated in the source; kg/m2 assumed,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,484
mets_ir,METS-IR,2,ln(2 * FPG + TG) * BMI / ln(HDL_C),BMI FPG HDL_C TG,BMI FPG HDL_C TG,unit of BMI is not stated in the source; kg/m2 assumed; unit of FPG is not stated in the source; mg/dL assumed; unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed,https://pubmed.ncbi.nlm.nih.gov/29535168/,abstract_only,473
tg_hdl_ratio,TG/HDL-C ratio,2,TG / HDL_C,HDL_C TG,HDL_C TG,unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed,https://pubmed.ncbi.nlm.nih.gov/14623617/,abstract_only,475
""", 'tables/data_quality.csv': """\
variable,tier,source_column,source_unit,canonical_unit,n_valid,n_missing,non_numeric,out_of_range
AGE,1,age_y,years,years,500,0,0,0
SEX,1,sex,category,category,500,0,0,0
BMI,1,bmi,kg/m2,kg/m2,498,0,0,2
WAIST,1,waist_cm,cm,cm,500,0,0,0
SBP,1,sbp,mmHg,mmHg,500,0,0,0
G0,2,glucose_mmol,mmol/L,mg/dL,500,0,0,0
TG,2,tg_mmol,mmol/L,mg/dL,490,9,1,0
HDL_C,2,hdl_mmol,mmol/L,mg/dL,489,11,0,0
LDL_C,2,ldl_mmol,mmol/L,mg/dL,491,9,0,0
I0,3,ins_pmol,pmol/L,uU/mL,497,3,0,0
G30,4,glu30_mmol,mmol/L,mg/dL,500,0,0,0
I30,4,ins30_pmol,pmol/L,uU/mL,500,0,0,0
G60,4,glu60_mmol,mmol/L,mg/dL,500,0,0,0
I60,4,ins60_pmol,pmol/L,uU/mL,500,0,0,0
G90,4,glu90_mmol,mmol/L,mg/dL,500,0,0,0
I90,4,ins90_pmol,pmol/L,uU/mL,500,0,0,0
G120,4,glu120_mmol,mmol/L,mg/dL,495,5,0,0
I120,4,ins120_pmol,pmol/L,uU/mL,494,6,0,0
""", 'tables/models.csv': """\
tier,method,exported,n,intercept,target_transform,n_terms,formula,hyperparameters,oof_rmse
T1,elastic_net,False,494,18.9574,identity,5,18.9574 - 0.23523*BMI - 0.00648631*SBP + 0.0278646*SEX - 0.002044*WAIST - 0.852198*ln(WAIST),"{""alpha"": 0.03499347909592694, ""l1_ratio"": 1.0}",1.23193
T1,symbolic,True,494,15.065,identity,1,15.065 - 0.268416*BMI,"{""max_terms_chosen"": 1, ""target_chosen"": ""raw""}",1.23164
T2,elastic_net,False,465,14.0885,identity,8,14.0885 - 0.153805*BMI - 0.0543701*G0 + 0.00598684*HDL_C + 1.55078*ln(HDL_C) - 0.00263097*LDL_C - 0.582462*ln(SBP) + 0.0625896*SEX - 0.113994*ln(TG),"{""alpha"": 0.026668767780072954, ""l1_ratio"": 1.0}",1.07181
T2,symbolic,True,465,4.94552,identity,2,4.94552 + 1.94465*ln(HDL_C) - 0.0019314*BMI*G0,"{""max_terms_chosen"": 2, ""target_chosen"": ""raw""}",1.06047
T3,elastic_net,True,462,9.12404,identity,11,9.12404 - 0.0811593*ln(AGE) - 0.150025*BMI - 0.00215471*G0 + 2.03461*ln(HDL_C) - 0.000498334*I0 - 1.63049*ln(I0) - 0.222874*ln(LDL_C) - 0.00331229*SBP + 0.00647052*SEX - 0.0997664*ln(TG) + 0.00619985*WAIST,"{""alpha"": 0.004970553780557234, ""l1_ratio"": 1.0}",0.611126
T3,symbolic,False,462,7.27675,identity,3,7.27675 - 0.150297*BMI + 2.0462*ln(HDL_C) - 1.64966*ln(I0),"{""max_terms_chosen"": 3, ""target_chosen"": ""raw""}",0.628403
T4,elastic_net,False,452,8.31129,identity,10,8.31129 - 0.0281206*ln(AGE) - 0.141149*BMI + 1.96605*ln(HDL_C) - 1.4393*ln(I0) - 0.000173053*I30 - 0.138462*ln(I30) - 0.011885*ln(I60) - 0.111659*ln(LDL_C) - 0.00171784*SBP - 0.0246964*ln(TG),"{""alpha"": 0.03237622228531282, ""l1_ratio"": 1.0}",0.630016
T4,symbolic,True,452,7.22909,identity,3,7.22909 - 0.150188*BMI + 2.05694*ln(HDL_C) - 1.64876*ln(I0),"{""max_terms_chosen"": 3, ""target_chosen"": ""raw""}",0.633015
""", 'tables/paired_tests.csv': """\
tier,model,index_id,n_paired,r_model,r_index,delta_pearson,williams_p,auc_model,auc_index,delta_auc,delong_p,delta_spearman,delta_spearman_ci_low,delta_spearman_ci_high,delta_spearman_boot_p,delong_p_holm,williams_p_holm,index_cost_tier
T1,elastic_net,homa_ir,491,0.687206,0.660941,0.0262649,0.41935,0.820498,0.892343,-0.0718452,0.00537032,-0.0875188,-0.145303,-0.0228649,0.006,0.0268516,1,3
T1,elastic_net,quicki,491,0.687206,0.752987,-0.0657814,0.0192921,0.820498,0.892343,-0.0718452,0.00537032,-0.0875188,-0.145303,-0.0228649,0.006,0.0268516,0.0964603,3
T1,elastic_net,matsuda_isi,481,0.69075,0.715285,-0.0245351,0.393022,0.82191,0.897073,-0.0751632,0.00218399,-0.106706,-0.162544,-0.046127,0.000999001,0.015288,1,4
T1,elastic_net,spise,473,0.678818,0.681136,-0.00231782,0.867252,0.812008,0.814228,-0.0022201,0.823718,-0.0380051,-0.0656304,-0.0136079,0.004,0.823718,1,2
T1,elastic_net,tyg,484,0.683462,0.499875,0.183587,1.86984e-10,0.816884,0.703732,0.113153,3.06626e-06,0.178418,0.11306,0.244385,0.000999001,2.45301e-05,1.49588e-09,2
T1,elastic_net,tyg_bmi,484,0.683462,0.690417,-0.00695528,0.364514,0.816884,0.810122,0.00676183,0.327165,-0.00811492,-0.0276544,0.00890986,0.36,0.65433,1,2
T1,elastic_net,mets_ir,473,0.678818,0.748391,-0.0695727,3.34277e-09,0.812008,0.833349,-0.0213416,0.0591325,-0.0727624,-0.104329,-0.0453482,0.000999001,0.177398,2.33994e-08,2
T1,elastic_net,tg_hdl_ratio,473,0.678818,0.527881,0.150937,2.52461e-06,0.812008,0.736333,0.0756744,0.00375354,0.0895294,0.0223603,0.154934,0.006,0.0225212,1.51476e-05,2
T1,symbolic,homa_ir,491,0.687463,0.660941,0.0265217,0.416255,0.819393,0.892343,-0.0729498,0.004846,-0.0873297,-0.146416,-0.0211518,0.006,0.0255992,1,3
T1,symbolic,quicki,491,0.687463,0.752987,-0.0655245,0.0200727,0.819393,0.892343,-0.0729498,0.004846,-0.0873297,-0.146416,-0.0211518,0.006,0.0255992,0.100363,3
T1,symbolic,matsuda_isi,481,0.690656,0.715285,-0.0246291,0.394057,0.820608,0.897073,-0.0764647,0.00195334,-0.106975,-0.16361,-0.0471766,0.000999001,0.0136734,1,4
T1,symbolic,spise,473,0.678495,0.681136,-0.00264057,0.853791,0.810921,0.814228,-0.00330628,0.729184,-0.0379218,-0.0643592,-0.0133771,0.000999001,0.821454,1,2
T1,symbolic,tyg,484,0.684093,0.499875,0.184219,3.70633e-10,0.815598,0.703732,0.111866,5.63769e-06,0.179054,0.112117,0.245284,0.000999001,4.51015e-05,2.96507e-09,2
T1,symbolic,tyg_bmi,484,0.684093,0.690417,-0.00632384,0.396323,0.815598,0.810122,0.00547549,0.410727,-0.00747919,-0.0261493,0.00932331,0.358,0.821454,1,2
T1,symbolic,mets_ir,473,0.678495,0.748391,-0.0698954,1.67911e-09,0.810921,0.833349,-0.0224278,0.0368471,-0.0726792,-0.104067,-0.0451483,0.000999001,0.110541,1.17538e-08,2
T1,symbolic,tg_hdl_ratio,473,0.678495,0.527881,0.150615,3.44209e-06,0.810921,0.736333,0.0745882,0.00426654,0.0896127,0.0230327,0.156106,0.008,0.0255992,2.06525e-05,2
T1,gradient_boosting,homa_ir,491,0.657822,0.660941,-0.00311955,0.926372,0.815825,0.892343,-0.0765178,0.00297543,-0.112807,-0.172037,-0.0447979,0.000999001,0.0178526,0.926372,3
T1,gradient_boosting,quicki,491,0.657822,0.752987,-0.0951658,0.0012683,0.815825,0.892343,-0.0765178,0.00297543,-0.112807,-0.172037,-0.0447979,0.000999001,0.0178526,0.00634152,3
T1,gradient_boosting,matsuda_isi,481,0.661706,0.715285,-0.053579,0.0766591,0.81756,0.897073,-0.0795128,0.00114138,-0.131873,-0.186319,-0.0702215,0.000999001,0.00798968,0.153318,4
T1,gradient_boosting,spise,473,0.646264,0.681136,-0.0348715,0.0503697,0.808128,0.814228,-0.00609931,0.598777,-0.0637097,-0.0960154,-0.032735,0.000999001,1,0.151109,2
T1,gradient_boosting,tyg,484,0.653828,0.499875,0.153953,7.97124e-07,0.812684,0.703732,0.108952,1.06563e-05,0.153369,0.0851257,0.219906,0.000999001,8.52503e-05,5.57987e-06,2
T1,gradient_boosting,tyg_bmi,484,0.653828,0.690417,-0.0365891,0.00348146,0.812684,0.810122,0.0025613,0.775497,-0.0331637,-0.0599045,-0.00801728,0.01,1,0.0139258,2
T1,gradient_boosting,mets_ir,473,0.646264,0.748391,-0.102126,1.29609e-11,0.808128,0.833349,-0.0252208,0.0461491,-0.0984671,-0.133363,-0.066866,0.000999001,0.138447,1.03687e-10,2
T1,gradient_boosting,tg_hdl_ratio,473,0.646264,0.527881,0.118384,0.000568912,0.808128,0.736333,0.0717952,0.00707502,0.0638248,-0.00328403,0.130365,0.066,0.0283001,0.00341347,2
T2,elastic_net,homa_ir,462,0.767951,0.655227,0.112724,0.000205612,0.857386,0.887307,-0.0299211,0.238172,0.00886007,-0.0440022,0.0628736,0.77,0.476343,0.000822449,3
T2,elastic_net,quicki,462,0.767951,0.746568,0.0213828,0.403413,0.857386,0.887307,-0.0299211,0.238172,0.00886007,-0.0440022,0.0628736,0.77,0.476343,0.403413,3
T2,elastic_net,matsuda_isi,452,0.768992,0.709838,0.0591538,0.0276796,0.857106,0.892168,-0.0350618,0.15082,-0.0145727,-0.0652884,0.04174,0.638,0.452461,0.0553592,4
T2,elastic_net,spise,465,0.767651,0.67201,0.0956406,6.21467e-10,0.858265,0.814272,0.0439927,0.0004332,0.0673196,0.0370618,0.0991432,0.000999001,0.002166,3.7288e-09,2
T2,elastic_net,tyg,465,0.767651,0.49186,0.275791,3.10667e-23,0.858265,0.702771,0.155494,1.20659e-10,0.277289,0.212472,0.348151,0.000999001,9.6527e-10,2.48533e-22,2
T2,elastic_net,tyg_bmi,465,0.767651,0.679273,0.088378,1.35144e-08,0.858265,0.80454,0.0537249,0.000240444,0.0982414,0.0617036,0.136926,0.000999001,0.00144266,6.75718e-08,2
T2,elastic_net,mets_ir,465,0.767651,0.743544,0.0241072,0.0104624,0.858265,0.833095,0.0251704,0.00350039,0.0323513,0.01135,0.0541528,0.000999001,0.0140015,0.0313872,2
T2,elastic_net,tg_hdl_ratio,465,0.767651,0.527791,0.23986,4.74646e-21,0.858265,0.740243,0.118022,1.41244e-08,0.189379,0.143201,0.24258,0.000999001,9.88705e-08,3.32252e-20,2
T2,symbolic,homa_ir,462,0.773609,0.655227,0.118382,8.2149e-05,0.857361,0.887307,-0.0299461,0.235789,0.0125208,-0.0404476,0.0651207,0.676,0.471578,0.000328596,3
T2,symbolic,quicki,462,0.773609,0.746568,0.0270407,0.285888,0.857361,0.887307,-0.0299461,0.235789,0.0125208,-0.0404476,0.0651207,0.676,0.471578,0.285888,3
T2,symbolic,matsuda_isi,452,0.774299,0.709838,0.0644616,0.0159196,0.856639,0.892168,-0.0355289,0.143932,-0.0120283,-0.0614578,0.0413875,0.68,0.431796,0.0318392,4
T2,symbolic,spise,465,0.773215,0.67201,0.101205,6.56485e-10,0.857796,0.814272,0.0435234,0.000476922,0.0707307,0.0395784,0.103043,0.000999001,0.00238461,3.93891e-09,2
T2,symbolic,tyg,465,0.773215,0.49186,0.281355,7.6077e-23,0.857796,0.702771,0.155024,5.0044e-10,0.2807,0.213764,0.350045,0.000999001,4.00352e-09,6.08616e-22,2
T2,symbolic,tyg_bmi,465,0.773215,0.679273,0.0939422,9.99023e-10,0.857796,0.80454,0.0532556,0.000217795,0.101653,0.0640751,0.14232,0.000999001,0.00130677,4.99511e-09,2
T2,symbolic,mets_ir,465,0.773215,0.743544,0.0296714,0.00070215,0.857796,0.833095,0.0247011,0.00263272,0.0357624,0.0150233,0.0583111,0.000999001,0.0105309,0.00210645,2
T2,symbolic,tg_hdl_ratio,465,0.773215,0.527791,0.245424,1.30775e-21,0.857796,0.740243,0.117553,5.97224e-08,0.19279,0.145237,0.245542,0.000999001,4.18057e-07,9.15426e-21,2
T2,gradient_boosting,homa_ir,462,0.723054,0.655227,0.0678268,0.0377805,0.842526,0.887307,-0.0447814,0.0865878,-0.0294974,-0.0906445,0.0288611,0.298,0.259763,0.151122,3
T2,gradient_boosting,quicki,462,0.723054,0.746568,-0.0235145,0.399933,0.842526,0.887307,-0.0447814,0.0865878,-0.0294974,-0.0906445,0.0288611,0.298,0.259763,0.799866,3
T2,gradient_boosting,matsuda_isi,452,0.723459,0.709838,0.0136215,0.641171,0.841586,0.892168,-0.0505813,0.0440097,-0.0538514,-0.109864,0.0044068,0.084,0.176039,0.799866,4
T2,gradient_boosting,spise,465,0.722522,0.67201,0.0505117,0.0044519,0.843197,0.814272,0.028925,0.0180175,0.0286675,-0.000225617,0.0604079,0.056,0.0900873,0.0267114,2
T2,gradient_boosting,tyg,465,0.722522,0.49186,0.230662,3.21448e-15,0.843197,0.702771,0.140426,3.54653e-09,0.238637,0.173546,0.30603,0.000999001,2.83722e-08,2.57158e-14,2
T2,gradient_boosting,tyg_bmi,465,0.722522,0.679273,0.0432491,0.0117001,0.843197,0.80454,0.0386572,0.00418284,0.0595893,0.0235462,0.097594,0.000999001,0.025097,0.0585007,2
T2,gradient_boosting,mets_ir,465,0.722522,0.743544,-0.0210217,0.0859862,0.843197,0.833095,0.0101028,0.299136,-0.00630082,-0.0288115,0.0177345,0.608,0.299136,0.257959,2
T2,gradient_boosting,tg_hdl_ratio,465,0.722522,0.527791,0.194731,2.74144e-12,0.843197,0.740243,0.102954,2.52398e-06,0.150727,0.10306,0.207266,0.000999001,1.76679e-05,1.91901e-11,2
T3,elastic_net,homa_ir,462,0.930749,0.655227,0.275522,1.59533e-63,0.956622,0.887307,0.0693146,5.98255e-07,0.177342,0.143988,0.214522,0.000999001,1.79477e-06,9.57199e-63,3
T3,elastic_net,quicki,462,0.930749,0.746568,0.18418,3.42728e-49,0.956622,0.887307,0.0693146,5.98255e-07,0.177342,0.143988,0.214522,0.000999001,1.79477e-06,6.85455e-49,3
T3,elastic_net,matsuda_isi,452,0.9305,0.709838,0.220662,9.61417e-55,0.955803,0.892168,0.0636354,1.52768e-06,0.152252,0.119646,0.188288,0.000999001,1.79477e-06,2.88425e-54,4
T3,elastic_net,spise,462,0.930749,0.673076,0.257673,1.10361e-61,0.956622,0.813582,0.14304,2.62137e-13,0.235259,0.18949,0.286013,0.000999001,1.31069e-12,5.51804e-61,2
T3,elastic_net,tyg,462,0.930749,0.496407,0.434341,2.13402e-79,0.956622,0.703646,0.252976,1.19547e-22,0.439908,0.373761,0.510303,0.000999001,9.56375e-22,1.70722e-78,2
T3,elastic_net,tyg_bmi,462,0.930749,0.680221,0.250528,1.06288e-59,0.956622,0.804035,0.152587,1.18862e-13,0.265824,0.214866,0.323578,0.000999001,7.13174e-13,4.25151e-59,2
T3,elastic_net,mets_ir,462,0.930749,0.743792,0.186956,5.84616e-49,0.956622,0.832327,0.124295,6.3706e-12,0.200834,0.161666,0.246884,0.000999001,2.54824e-11,6.85455e-49,2
T3,elastic_net,tg_hdl_ratio,462,0.930749,0.529687,0.401062,1.05147e-76,0.956622,0.740158,0.216464,3.31788e-20,0.355168,0.297371,0.415966,0.000999001,2.32252e-19,7.3603e-76,2
T3,symbolic,homa_ir,462,0.926626,0.655227,0.271399,2.46865e-61,0.954241,0.887307,0.066934,7.21984e-07,0.175952,0.142453,0.213914,0.000999001,2.16595e-06,1.48119e-60,3
T3,symbolic,quicki,462,0.926626,0.746568,0.180058,8.64707e-47,0.954241,0.887307,0.066934,7.21984e-07,0.175952,0.142453,0.213914,0.000999001,2.16595e-06,1.72941e-46,3
T3,symbolic,matsuda_isi,452,0.926322,0.709838,0.216484,4.79795e-53,0.953415,0.892168,0.0612478,1.60693e-06,0.150695,0.118715,0.187303,0.000999001,2.16595e-06,1.43938e-52,4
T3,symbolic,spise,462,0.926626,0.673076,0.25355,1.19553e-57,0.954241,0.813582,0.140659,6.24979e-13,0.233869,0.187909,0.283886,0.000999001,3.12489e-12,5.97767e-57,2
T3,symbolic,tyg,462,0.926626,0.496407,0.430219,9.5567e-75,0.954241,0.703646,0.250595,3.5549e-22,0.438518,0.371831,0.508674,0.000999001,2.84392e-21,7.64536e-74,2
T3,symbolic,tyg_bmi,462,0.926626,0.680221,0.246405,3.49749e-56,0.954241,0.804035,0.150207,1.7442e-13,0.264434,0.21349,0.320854,0.000999001,1.04652e-12,1.399e-55,2
T3,symbolic,mets_ir,462,0.926626,0.743792,0.182834,1.86732e-44,0.954241,0.832327,0.121915,1.98498e-11,0.199443,0.16031,0.245298,0.000999001,7.93992e-11,1.86732e-44,2
T3,symbolic,tg_hdl_ratio,462,0.926626,0.529687,0.39694,1.74265e-70,0.954241,0.740158,0.214083,3.15067e-19,0.353777,0.295548,0.414993,0.000999001,2.20547e-18,1.21985e-69,2
T3,gradient_boosting,homa_ir,462,0.912074,0.655227,0.256847,2.98134e-46,0.952638,0.887307,0.0653302,7.6428e-06,0.166304,0.132391,0.205303,0.000999001,2.29284e-05,1.7888e-45,3
T3,gradient_boosting,quicki,462,0.912074,0.746568,0.165506,1.44209e-33,0.952638,0.887307,0.0653302,7.6428e-06,0.166304,0.132391,0.205303,0.000999001,2.29284e-05,2.38312e-33,3
T3,gradient_boosting,matsuda_isi,452,0.911753,0.709838,0.201915,5.963e-38,0.951443,0.892168,0.0592754,2.33984e-05,0.140913,0.109263,0.17877,0.000999001,2.33984e-05,1.7889e-37,4
T3,gradient_boosting,spise,462,0.912074,0.673076,0.238998,7.03284e-46,0.952638,0.813582,0.139055,4.50128e-14,0.224221,0.179069,0.272676,0.000999001,2.25064e-13,3.51642e-45,2
T3,gradient_boosting,tyg,462,0.912074,0.496407,0.415667,2.47598e-66,0.952638,0.703646,0.248991,2.54585e-23,0.428869,0.360939,0.497173,0.000999001,2.03668e-22,1.98079e-65,2
T3,gradient_boosting,tyg_bmi,462,0.912074,0.680221,0.231853,1.55105e-45,0.952638,0.804035,0.148603,1.18447e-14,0.254785,0.204738,0.309769,0.000999001,7.10679e-14,6.20421e-45,2
T3,gradient_boosting,mets_ir,462,0.912074,0.743792,0.168281,1.19156e-33,0.952638,0.832327,0.120311,3.14941e-12,0.189795,0.152181,0.234338,0.000999001,1.25976e-11,2.38312e-33,2
T3,gradient_boosting,tg_hdl_ratio,462,0.912074,0.529687,0.382387,6.83635e-61,0.952638,0.740158,0.21248,5.27271e-20,0.344129,0.284775,0.404316,0.000999001,3.6909e-19,4.78544e-60,2
T4,elastic_net,homa_ir,452,0.927093,0.651352,0.27574,1.53756e-60,0.953831,0.884538,0.0692931,7.59288e-07,0.176896,0.14041,0.218815,0.000999001,2.27786e-06,9.22533e-60,3
T4,elastic_net,quicki,452,0.927093,0.744648,0.182445,7.86116e-46,0.953831,0.884538,0.0692931,7.59288e-07,0.176896,0.14041,0.218815,0.000999001,2.27786e-06,1.57223e-45,3
T4,elastic_net,matsuda_isi,452,0.927093,0.709838,0.217255,7.88758e-53,0.953831,0.892168,0.061663,2.30462e-06,0.148757,0.116543,0.187059,0.000999001,2.30462e-06,2.36627e-52,4
T4,elastic_net,spise,452,0.927093,0.675715,0.251378,8.0343e-57,0.953831,0.813168,0.140662,6.70015e-13,0.229634,0.184061,0.279363,0.000999001,3.35007e-12,4.01715e-56,2
T4,elastic_net,tyg,452,0.927093,0.500385,0.426707,1.64275e-74,0.953831,0.702325,0.251505,2.55137e-22,0.43209,0.363849,0.50497,0.000999001,2.0411e-21,1.3142e-73,2
T4,elastic_net,tyg_bmi,452,0.927093,0.683188,0.243905,6.0248e-55,0.953831,0.804448,0.149382,3.03799e-13,0.258281,0.208466,0.30911,0.000999001,1.82279e-12,2.40992e-54,2
T4,elastic_net,mets_ir,452,0.927093,0.744925,0.182168,2.41001e-44,0.953831,0.83201,0.121821,1.94881e-11,0.196401,0.156146,0.240675,0.000999001,7.79524e-11,2.41001e-44,2
T4,elastic_net,tg_hdl_ratio,452,0.927093,0.529088,0.398005,1.15297e-71,0.953831,0.738944,0.214886,1.28482e-19,0.349114,0.29378,0.412866,0.000999001,8.99371e-19,8.07076e-71,2
T4,symbolic,homa_ir,452,0.926005,0.651352,0.274653,4.51821e-59,0.952741,0.884538,0.0682031,1.3128e-06,0.176691,0.1404,0.218931,0.000999001,3.93841e-06,2.71093e-58,3
T4,symbolic,quicki,452,0.926005,0.744648,0.181357,6.90916e-45,0.952741,0.884538,0.0682031,1.3128e-06,0.176691,0.1404,0.218931,0.000999001,3.93841e-06,1.38183e-44,3
T4,symbolic,matsuda_isi,452,0.926005,0.709838,0.216167,2.91824e-52,0.952741,0.892168,0.060573,4.85418e-06,0.148552,0.115928,0.186819,0.000999001,4.85418e-06,8.75472e-52,4
T4,symbolic,spise,452,0.926005,0.675715,0.25029,1.03877e-55,0.952741,0.813168,0.139572,7.64901e-13,0.229429,0.183899,0.279576,0.000999001,3.82451e-12,5.19384e-55,2
T4,symbolic,tyg,452,0.926005,0.500385,0.42562,1.6549e-72,0.952741,0.702325,0.250415,3.73223e-22,0.431885,0.364572,0.505091,0.000999001,2.98578e-21,1.32392e-71,2
T4,symbolic,tyg_bmi,452,0.926005,0.683188,0.242817,9.19516e-54,0.952741,0.804448,0.148292,3.48875e-13,0.258076,0.208425,0.30818,0.000999001,2.09325e-12,3.67806e-53,2
T4,symbolic,mets_ir,452,0.926005,0.744925,0.18108,2.85124e-43,0.952741,0.83201,0.120731,2.50786e-11,0.196195,0.155844,0.239872,0.000999001,1.00314e-10,2.85124e-43,2
T4,symbolic,tg_hdl_ratio,452,0.926005,0.529088,0.396917,3.33014e-70,0.952741,0.738944,0.213796,1.96916e-19,0.348908,0.293701,0.411412,0.000999001,1.37841e-18,2.3311e-69,2
T4,gradient_boosting,homa_ir,452,0.909335,0.651352,0.257983,8.82755e-45,0.951702,0.884538,0.067165,2.45111e-06,0.163478,0.127825,0.203485,0.000999001,7.35332e-06,5.29653e-44,3
T4,gradient_boosting,quicki,452,0.909335,0.744648,0.164688,4.78896e-32,0.951702,0.884538,0.067165,2.45111e-06,0.163478,0.127825,0.203485,0.000999001,7.35332e-06,9.57793e-32,3
T4,gradient_boosting,matsuda_isi,452,0.909335,0.709838,0.199498,3.39097e-38,0.951702,0.892168,0.0595349,4.63986e-06,0.135339,0.103687,0.17019,0.000999001,7.35332e-06,1.01729e-37,4
T4,gradient_boosting,spise,452,0.909335,0.675715,0.23362,1.01349e-41,0.951702,0.813168,0.138534,4.63979e-13,0.216216,0.171388,0.264346,0.000999001,2.31989e-12,5.06743e-41,2
T4,gradient_boosting,tyg,452,0.909335,0.500385,0.40895,1.15997e-62,0.951702,0.702325,0.249377,6.07738e-23,0.418672,0.351221,0.490751,0.000999001,4.86191e-22,9.27978e-62,2
T4,gradient_boosting,tyg_bmi,452,0.909335,0.683188,0.226148,4.91385e-41,0.951702,0.804448,0.147254,1.08731e-13,0.244863,0.196284,0.294477,0.000999001,6.52386e-13,1.96554e-40,2
T4,gradient_boosting,mets_ir,452,0.909335,0.744925,0.164411,3.45218e-30,0.951702,0.83201,0.119693,2.16082e-11,0.182983,0.142445,0.226414,0.000999001,8.64328e-11,3.45218e-30,2
T4,gradient_boosting,tg_hdl_ratio,452,0.909335,0.529088,0.380248,2.49599e-58,0.951702,0.738944,0.212758,1.96307e-19,0.335695,0.279778,0.398161,0.000999001,1.37415e-18,1.74719e-57,2
""", 'tables/performance.csv': """\
tier,subject,kind,n,n_events,pearson,pearson_ci_low,pearson_ci_high,spearman,spearman_ci_low,spearman_ci_high,auc,auc_ci_low,auc_ci_high,auc_delong_ci_low,auc_delong_ci_high,rmse,rmse_ci_low,rmse_ci_high,r2,r2_ci_low,r2_ci_high,orientation,cal_slope,cal_intercept,citl,ba_bias,ba_loa_low,ba_loa_high,ba_slope,best_exportable
T1,elastic_net,model,494,124,0.687305,0.637431,0.732269,0.676216,0.618653,0.7256,0.821447,0.778714,0.859078,0.780483,0.862412,1.23193,1.15358,1.30432,0.472268,0.403101,0.533018,,1.01565,-0.119835,0.00472845,-0.00472845,-2.4217,2.41224,-0.453959,False
T1,symbolic,model,494,124,0.687422,0.637302,0.732566,0.676213,0.620837,0.724693,0.820063,0.777359,0.856452,0.779333,0.860793,1.23164,1.15435,1.30717,0.472514,0.401519,0.534361,,0.991481,0.0679452,0.000119104,-0.000119104,-2.41654,2.41631,-0.426715,True
T1,gradient_boosting,model,494,124,0.657349,0.608031,0.706142,0.64987,0.594138,0.700702,0.816445,0.772705,0.853638,0.775339,0.857551,1.28034,1.2019,1.35668,0.429979,0.35774,0.49582,,0.935196,0.527605,0.0124419,-0.0124419,-2.52429,2.4994,-0.418443,False
T1,homa_ir,index,491,123,0.660941,0.58461,0.731982,0.762967,0.720345,0.799022,0.892343,0.859954,0.921684,0.861421,0.923264,,,,,,,-1,,,,,,,,False
T1,quicki,index,491,123,0.752987,0.717626,0.788722,0.762967,0.720345,0.799022,0.892343,0.859954,0.921684,0.861421,0.923264,,,,,,,1,,,,,,,,False
T1,matsuda_isi,index,481,122,0.715285,0.671311,0.757591,0.78665,0.745381,0.819004,0.897073,0.86407,0.923907,0.866918,0.927228,,,,,,,1,,,,,,,,False
T1,spise,index,473,118,0.681136,0.634418,0.728052,0.698346,0.647438,0.745264,0.814228,0.771161,0.853147,0.773017,0.855438,,,,,,,1,,,,,,,,False
T1,tyg,index,484,121,0.499875,0.439218,0.562369,0.490328,0.423365,0.558664,0.703732,0.65233,0.751579,0.652556,0.754908,,,,,,,-1,,,,,,,,False
T1,tyg_bmi,index,484,121,0.690417,0.645271,0.733346,0.676861,0.624919,0.725553,0.810122,0.76713,0.846247,0.768352,0.851892,,,,,,,-1,,,,,,,,False
T1,mets_ir,index,473,118,0.748391,0.705648,0.788278,0.733103,0.685519,0.775649,0.833349,0.792298,0.871542,0.794894,0.871805,,,,,,,-1,,,,,,,,False
T1,tg_hdl_ratio,index,473,118,0.527881,0.465851,0.590445,0.570811,0.507267,0.62948,0.736333,0.686433,0.784017,0.688181,0.784485,,,,,,,-1,,,,,,,,False
T2,elastic_net,model,465,116,0.767651,0.727154,0.801959,0.761021,0.714892,0.797141,0.858265,0.82054,0.891131,0.822667,0.893863,1.07181,1.00542,1.13753,0.589171,0.525136,0.638613,,1.01367,-0.113668,-0.00510571,0.00510571,-2.09784,2.10805,-0.311752,False
T2,symbolic,model,465,116,0.773215,0.734606,0.806762,0.764432,0.721183,0.798898,0.857796,0.820913,0.89072,0.822135,0.893457,1.06047,0.99431,1.12484,0.59782,0.533843,0.648388,,0.992141,0.0655075,0.00317814,-0.00317814,-2.08388,2.07752,-0.279197,True
T2,gradient_boosting,model,465,116,0.722522,0.679238,0.7624,0.722368,0.672074,0.763623,0.843197,0.804186,0.877605,0.805489,0.880905,1.1585,1.08577,1.23008,0.520024,0.44875,0.58018,,0.94153,0.46338,-0.000574621,0.000574621,-2.27249,2.27364,-0.304775,False
T2,homa_ir,index,462,115,0.655227,0.575646,0.726516,0.75193,0.705826,0.789486,0.887307,0.853854,0.91968,0.854284,0.920331,,,,,,,-1,,,,,,,,False
T2,quicki,index,462,115,0.746568,0.708258,0.78305,0.75193,0.705826,0.789486,0.887307,0.853854,0.91968,0.854284,0.920331,,,,,,,1,,,,,,,,False
T2,matsuda_isi,index,452,114,0.709838,0.659742,0.755282,0.77659,0.733379,0.813298,0.892168,0.858595,0.92235,0.860023,0.924312,,,,,,,1,,,,,,,,False
T2,spise,index,465,116,0.67201,0.621647,0.721732,0.693701,0.637175,0.738584,0.814272,0.769808,0.853911,0.772494,0.856051,,,,,,,1,,,,,,,,False
T2,tyg,index,465,116,0.49186,0.421161,0.554629,0.483731,0.406068,0.551363,0.702771,0.651741,0.752731,0.650361,0.755182,,,,,,,-1,,,,,,,,False
T2,tyg_bmi,index,465,116,0.679273,0.623411,0.725041,0.662779,0.601797,0.711943,0.80454,0.759584,0.846053,0.761084,0.847996,,,,,,,-1,,,,,,,,False
T2,mets_ir,index,465,116,0.743544,0.699737,0.781047,0.728669,0.678078,0.769244,0.833095,0.792153,0.869783,0.794082,0.872108,,,,,,,-1,,,,,,,,False
T2,tg_hdl_ratio,index,465,116,0.527791,0.464807,0.581805,0.571641,0.506329,0.627015,0.740243,0.694059,0.78433,0.692039,0.788447,,,,,,,-1,,,,,,,,False
T3,elastic_net,model,462,115,0.930749,0.918722,0.941759,0.929272,0.914566,0.941299,0.956622,0.937901,0.971765,0.939949,0.973295,0.611126,0.574711,0.648964,0.866164,0.843472,0.885677,,1.01216,-0.0997589,-0.00321224,0.00321224,-1.19585,1.20228,-0.0868054,True
T3,symbolic,model,462,115,0.926626,0.914237,0.937688,0.927882,0.912111,0.94012,0.954241,0.935487,0.969895,0.936781,0.971702,0.628403,0.588595,0.667205,0.85849,0.834902,0.878094,,0.997767,-0.00213577,-0.0199037,0.0199037,-1.21246,1.25227,-0.0767471,False
T3,gradient_boosting,model,462,115,0.912074,0.897329,0.925777,0.918233,0.900692,0.930745,0.952638,0.932504,0.971064,0.933527,0.971748,0.687292,0.641769,0.732351,0.830725,0.803981,0.85267,,1.03824,-0.312268,-0.00850302,0.00850302,-1.33992,1.35693,-0.135301,False
T3,homa_ir,index,462,115,0.655227,0.581746,0.731895,0.75193,0.707238,0.790361,0.887307,0.851694,0.918456,0.854284,0.920331,,,,,,,-1,,,,,,,,False
T3,quicki,index,462,115,0.746568,0.707749,0.78522,0.75193,0.707238,0.790361,0.887307,0.851694,0.918456,0.854284,0.920331,,,,,,,1,,,,,,,,False
T3,matsuda_isi,index,452,114,0.709838,0.661448,0.753359,0.77659,0.731374,0.813098,0.892168,0.858418,0.924585,0.860023,0.924312,,,,,,,1,,,,,,,,False
T3,spise,index,462,115,0.673076,0.623452,0.717866,0.694013,0.638785,0.742183,0.813582,0.770443,0.85446,0.771557,0.855607,,,,,,,1,,,,,,,,False
T3,tyg,index,462,115,0.496407,0.429295,0.562197,0.489364,0.416128,0.560213,0.703646,0.647892,0.756546,0.651009,0.756284,,,,,,,-1,,,,,,,,False
T3,tyg_bmi,index,462,115,0.680221,0.625475,0.726743,0.663448,0.60136,0.717097,0.804035,0.759038,0.845612,0.760381,0.847688,,,,,,,-1,,,,,,,,False
T3,mets_ir,index,462,115,0.743792,0.701642,0.779944,0.728438,0.676712,0.768577,0.832327,0.790795,0.86975,0.793039,0.871614,,,,,,,-1,,,,,,,,False
T3,tg_hdl_ratio,index,462,115,0.529687,0.471277,0.59318,0.574104,0.509234,0.633408,0.740158,0.691604,0.788575,0.691778,0.788538,,,,,,,-1,,,,,,,,False
T4,elastic_net,model,452,114,0.927093,0.913447,0.938558,0.925347,0.908312,0.937554,0.953831,0.932994,0.970741,0.93629,0.971371,0.630016,0.589609,0.672464,0.858823,0.833179,0.879541,,1.02865,-0.221177,0.00556522,-0.00556522,-1.24169,1.23056,-0.107776,False
T4,symbolic,model,452,114,0.926005,0.912618,0.937623,0.925142,0.907969,0.938059,0.952741,0.931875,0.969812,0.934801,0.97068,0.633015,0.59206,0.675658,0.857476,0.832125,0.878735,,0.996733,0.0253131,-0.000563574,0.000563574,-1.2415,1.24262,-0.0763922,True
T4,gradient_boosting,model,452,114,0.909335,0.893752,0.923752,0.911929,0.89259,0.927146,0.951702,0.930798,0.968438,0.933292,0.970113,0.699801,0.653904,0.747267,0.825816,0.797985,0.850588,,1.03689,-0.282921,0.00892143,-0.00892143,-1.38191,1.36407,-0.137279,False
T4,homa_ir,index,452,114,0.651352,0.576047,0.727176,0.748451,0.700542,0.791199,0.884538,0.848289,0.917898,0.850897,0.918178,,,,,,,-1,,,,,,,,False
T4,quicki,index,452,114,0.744648,0.701806,0.781501,0.748451,0.700542,0.791199,0.884538,0.848289,0.917898,0.850897,0.918178,,,,,,,1,,,,,,,,False
T4,matsuda_isi,index,452,114,0.709838,0.661816,0.7544,0.77659,0.732309,0.813733,0.892168,0.85979,0.922652,0.860023,0.924312,,,,,,,1,,,,,,,,False
T4,spise,index,452,114,0.675715,0.627397,0.724498,0.695713,0.639644,0.742671,0.813168,0.769467,0.852926,0.770794,0.855543,,,,,,,1,,,,,,,,False
T4,tyg,index,452,114,0.500385,0.43368,0.563768,0.493257,0.417946,0.5626,0.702325,0.649497,0.751574,0.649346,0.755304,,,,,,,-1,,,,,,,,False
T4,tyg_bmi,index,452,114,0.683188,0.632541,0.729487,0.667066,0.609496,0.719717,0.804448,0.76218,0.845729,0.760499,0.848398,,,,,,,-1,,,,,,,,False
T4,mets_ir,index,452,114,0.744925,0.700692,0.783173,0.728946,0.67783,0.7715,0.83201,0.791075,0.870514,0.792338,0.871682,,,,,,,-1,,,,,,,,False
T4,tg_hdl_ratio,index,452,114,0.529088,0.463826,0.59101,0.576234,0.506533,0.63441,0.738944,0.685839,0.785647,0.690243,0.787646,,,,,,,-1,,,,,,,,False
""", 'tables/skipped_indices.csv': """\
id,name,status,reason
stumvoll,Stumvoll (OGTT),not_in_source,formula not in source (no retrievable text prints an equation)
gutt,"Gutt ISI(0,120)",not_in_source,formula not in source (no retrievable text prints an equation)
ogis,OGIS,not_in_source,formula not in source (no retrievable text prints an equation)
avignon,Avignon Sib / Si2h / SiM,partial,formula partial in source (printed but not computable)
predim,PREDIM,not_in_source,formula not in source (no retrievable text prints an equation)
""", 'tripod_ai_checklist.md': """\
# TRIPOD+AI checklist

> **SYNTHETIC RUN.** Every statement below describes a synthetic cohort with a planted formula. None of it is evidence about real participants.

Item numbers and sections follow Table 2 of Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. BMJ 2024;385:e078378. doi:10.1136/bmj-2023-078378. The requirement column is a short paraphrase written for this skill, not the official wording; quote the article itself in a manuscript. D = development, E = evaluation.

**Status:** 15 addressed, 10 partly, 23 for the authors to complete, 4 not applicable (of 52 items). "Addressed" means this run produced the content, not that the reporting is adequate.

| Item | Section | D/E | What it asks (paraphrase) | Status | Where | Note |
|---|---|---|---|---|---|---|
| 1 | Title | D;E | Say in the title that this develops or evaluates a prediction model, for whom, and of what outcome | authors to complete |  | The report title names the tool, not your study; write the study title yourself. |
| 2 | Abstract | D;E | Provide a structured abstract (see the separate TRIPOD+AI for Abstracts list) | authors to complete |  | The abstract is the authors' to write; report.md Summary gives the numbers. |
| 3a | Background | D;E | Healthcare context, why a model is needed, and the existing models it is compared with | partly | report.md: Comparator indices | 8 published indices are computed as comparators, each with its source link in tables/comparators.csv. The clinical context and rationale are the authors' to write. |
| 3b | Background | D;E | Target population and intended use of the model, and who would use it | authors to complete |  |  |
| 3c | Background | D;E | Known health inequalities between sociodemographic groups | authors to complete |  |  |
| 4 | Objectives | D;E | Study objectives, and whether this is model development, validation or both | partly | report.md: Summary | States development of a model of the clamp M value in cost tiers, with internal validation only. Clinical objectives are the authors' to write. |
| 5a | Data | D;E | Data sources for development and evaluation, why they were used, how representative they are | addressed | report.md: Data and cohort | Synthetic cohort generated by the skill with a planted formula; it represents no real population. |
| 5b | Data | D;E | Dates of data collection (start and end of recruitment) | authors to complete |  |  |
| 6a | Participants | D;E | Study setting, number and location of centres | authors to complete |  |  |
| 6b | Participants | D;E | Eligibility criteria | authors to complete |  |  |
| 6c | Participants | D;E | Treatments received and how they were handled | authors to complete |  |  |
| 7 | Data preparation | D;E | Pre-processing and quality checks, including across sociodemographic groups | partly | report.md: Data and cohort; tables/data_quality.csv | Unit conversion, plausibility limits and per-variable counts of missing, non-numeric and out-of-range values are reported. Checks are not stratified by sociodemographic group. |
| 8a | Outcome | D;E | Outcome definition, how and when it was assessed, why it was chosen, consistency across groups | partly | report.md: Outcome | Outcome is the clamp M value; insulin resistance is defined as M < 6.722 mg/kg/min. How and when the clamp was done, and why this outcome, are the authors' to describe. |
| 8b | Outcome | D;E | Qualifications of outcome assessors when assessment needs judgement | authors to complete |  |  |
| 8c | Outcome | D;E | Any blinding of outcome assessment | authors to complete |  |  |
| 9a | Predictors | D | How the initial predictors were chosen and any pre-selection | addressed | report.md: How the models were built | Every variable in the data dictionary is a candidate, in cost tiers; there is no pre-selection. |
| 9b | Predictors | D;E | Definition of every predictor, and how and when it was measured | partly | report.md: Data and cohort | Variable names, units and cost tiers come from the dictionary. How and when each was measured is the authors' to describe. |
| 9c | Predictors | D;E | Qualifications of predictor assessors when measurement needs judgement | authors to complete |  |  |
| 10 | Sample size | D;E | How the study size was arrived at and why it is enough | partly | report.md: Data and cohort | 496 participants and 124 clamp-defined events are reported per tier. No sample-size calculation was run. |
| 11 | Missing data | D;E | How missing data were handled and why any data were left out | addressed | report.md: Data and cohort | Complete cases per tier, no imputation; counts of rows lost to missing or invalid values are reported. |
| 12a | Analytical methods | D | How the data were used for development and for evaluating performance | addressed | report.md: How the models were built | All participants are used by nested cross-validation (5 outer x 5 inner folds); there is no separate hold-out set. A final model per tier is refitted on every participant for export and is not scored. |
| 12b | Analytical methods | D | How predictors were handled: functional form, rescaling, transformation | addressed | report.md: How the models were built | Elastic net sees x and ln(x) standardised inside each training fold; the symbolic search uses a fixed grammar (x, ln x, 1/x, sqrt x, x^2, products, ratios) and may fit ln(M). |
| 12c | Analytical methods | D | Model type, rationale, all model-building steps, tuning, internal validation method | addressed | report.md: How the models were built | Three methods (elastic_net, symbolic, gradient_boosting); inner cross-validation tunes alpha and l1 ratio, the number of terms and target, and boosting depth and rate; the outer loop gives the performance. |
| 12d | Analytical methods | D;E | How heterogeneity across clusters (centres, countries) was handled and quantified | authors to complete |  | The dictionary has no `group` variable, so clusters were not respected and heterogeneity across centres was not examined. |
| 12e | Analytical methods | D;E | Performance measures and plots used, and how multiple models were compared | addressed | report.md: Model performance by tier | Pearson, Spearman, RMSE, R2, AUC for clamp-defined IR, calibration, Bland-Altman, bootstrap CIs, and paired DeLong and Williams tests against every comparator index. |
| 12f | Analytical methods | E | Any model updating (for example recalibration) after evaluation | not applicable |  | Development run; no model was updated after evaluation. |
| 12g | Analytical methods | E | How predictions were calculated for evaluation (formula, code, object, API) | addressed | exports/ | Predictions come from the exported scoring function, which reproduces the fitted model (checked at export). |
| 13 | Class imbalance | D;E | Class-imbalance methods, why and how, and any recalibration afterwards | not applicable |  | The outcome is continuous. No resampling or weighting for class imbalance was used; the IR classification is a threshold on a predicted M. |
| 14 | Fairness | D;E | Approaches used to address model fairness and why | authors to complete |  | No fairness analysis is run. Performance by sex, ancestry or age group is not computed. |
| 15 | Model output | D | The model's output, and the rationale and source of any classification threshold | addressed | report.md: Outcome | Output is a predicted M (unit stated). IR classification uses M < 6.722 mg/kg/min; a cut-off given by the user is taken as given, a sample quantile is data-dependent and said to be. |
| 16 | Training versus evaluation | D;E | Differences between development and evaluation data | partly | report.md: How the models were built | Internal validation only: development and evaluation data are the same cohort. No external validation. |
| 17 | Ethical approval | D;E | Ethics committee and consent or waiver | authors to complete |  |  |
| 18a | Open science: funding | D;E | Funding source and the funders' role | authors to complete |  |  |
| 18b | Open science: conflicts of interest | D;E | Conflicts of interest and financial disclosures | authors to complete |  |  |
| 18c | Open science: protocol | D;E | Where the protocol can be found, or that none was prepared | authors to complete |  |  |
| 18d | Open science: registration | D;E | Registry and number, or that the study was not registered | authors to complete |  |  |
| 18e | Open science: data sharing | D;E | Availability of the study data | authors to complete |  |  |
| 18f | Open science: code sharing | D;E | Availability of the analytical code | addressed | reproducibility/ | Code is the ClawBio skill; reproducibility/commands.sh replays the run, checksums.sha256 covers every output. Add the repository link when you publish. |
| 19 | Patient and public involvement | D;E | Patient and public involvement, or that there was none | authors to complete |  |  |
| 20a | Participants (results) | D;E | Flow of participants, with and without the outcome | addressed | report.md: Data and cohort | Rows read, rows with a usable M, and the cohort of each tier, with the number of IR events. |
| 20b | Participants (results) | D;E | Participant characteristics overall and by source or setting | addressed | report.md: Data and cohort | Per-variable n, median and IQR; no breakdown by data source. |
| 20c | Participants (results) | E | Distribution of predictors and outcome in evaluation data against development data | not applicable |  | No separate evaluation dataset. |
| 21 | Model development (results) | D;E | Number of participants and outcome events in each analysis | addressed | report.md: Data and cohort; tables/performance.csv | n and number of events per tier; 5 outer x 5 inner folds for tuning and evaluation. |
| 22 | Model specification | D | The full model, so that others can predict in new people and evaluate it | addressed | exports/model_T*.json | Intercept, terms, units, plausible and training ranges, and a standalone scoring function that refuses invalid input. |
| 23a | Model performance | D;E | Performance estimates with confidence intervals, including key subgroups | partly | report.md: Model performance by tier; tables/performance.csv | Estimates with bootstrap 95% CIs (1000 resamples; participants resampled, models not refitted). Overall only; no subgroup performance. |
| 23b | Model performance | D;E | Heterogeneity in performance across clusters, if examined | authors to complete |  | No group variable: not examined. |
| 24 | Model updating (results) | E | Results of any model updating | not applicable |  | No model updating. |
| 25 | Interpretation | D;E | Overall interpretation of the results, including fairness, against previous studies | authors to complete |  | The authors interpret the results; report.md states them and does not interpret clinically. |
| 26 | Limitations | D;E | Limitations (sample, size, overfitting, missing data) and their effect on bias and generalisability | partly | report.md: Limitations | Method limitations of the pipeline are listed. Study-specific limitations (representativeness, bias) are the authors' to add. |
| 27a | Usability | D | How poor-quality or unavailable input data should be assessed and handled in use | addressed | exports/imb_scoring.py | The scoring function raises on a missing, non-numeric, non-finite, unit-less, out-of-range or extrapolated value; there is no imputation. |
| 27b | Usability | D | Whether users must interact with the input data, and what expertise is needed | partly | exports/imb_scoring.py | Users supply every value with its unit in a Python call. Required expertise and workflow are the authors' to specify. |
| 27c | Usability | D;E | Next steps for research, with a view to applicability and generalisability | authors to complete |  |  |

---

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
"""})
