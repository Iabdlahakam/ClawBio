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
      "train_min": 11.8,
      "train_max": 38.1
    }
  ],
  "intercept": 15.693065563318648,
  "terms": [
    {
      "coef": -0.2827922474021261,
      "expr": "BMI"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 493
  },
  "formula": "15.6931 - 0.282792*BMI",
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
      "train_min": 11.8,
      "train_max": 38.1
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
      "train_min": 70.08224,
      "train_max": 115.84287999999998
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
      "train_min": 23.5887,
      "train_max": 131.09130000000002
    }
  ],
  "intercept": 5.8417482445932905,
  "terms": [
    {
      "coef": 1.788229876009762,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -0.0019346650993442617,
      "expr": "BMI*G0"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 460
  },
  "formula": "5.84175 + 1.78823*ln(HDL_C) - 0.00193467*BMI*G0",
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
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 11.8,
      "train_max": 38.1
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
      "train_min": 70.08224,
      "train_max": 115.84287999999998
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
      "train_min": 34.5423,
      "train_max": 552.6768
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
      "train_min": 23.5887,
      "train_max": 131.09130000000002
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
      "train_min": 1.1807055435565152,
      "train_max": 65.55795536357091
    }
  ],
  "intercept": 7.816761863510866,
  "terms": [
    {
      "coef": -0.09590379542481516,
      "expr": "ln(AGE)"
    },
    {
      "coef": -0.1416614882511743,
      "expr": "BMI"
    },
    {
      "coef": -0.0027113656743188576,
      "expr": "G0"
    },
    {
      "coef": 1.8801137813777176,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -0.001279936197782232,
      "expr": "I0"
    },
    {
      "coef": -1.238166443589277,
      "expr": "ln(I0)"
    },
    {
      "coef": -0.0003514947646934052,
      "expr": "TG"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 450
  },
  "formula": "7.81676 - 0.0959038*ln(AGE) - 0.141661*BMI - 0.00271137*G0 + 1.88011*ln(HDL_C) - 0.00127994*I0 - 1.23817*ln(I0) - 0.000351495*TG",
  "created_by": "insulin-model-builder 0.1.0",
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
}
""", 'exports/model_T4.json': """\
{
  "schema": "insulin-model-builder/model/1",
  "name": "T4_elastic_net",
  "tier": 4,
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
      "name": "BMI",
      "kind": "numeric",
      "canonical_unit": "kg/m2",
      "accepted_units": [
        "kg/m2"
      ],
      "label": "body mass index",
      "plausible_min": 10.0,
      "plausible_max": 80.0,
      "train_min": 11.8,
      "train_max": 38.1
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
      "train_min": 70.98303999999999,
      "train_max": 115.84287999999998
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
      "train_min": 34.5423,
      "train_max": 552.6768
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
      "train_min": 23.5887,
      "train_max": 131.09130000000002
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
      "train_min": 1.1807055435565152,
      "train_max": 65.55795536357091
    },
    {
      "name": "I30",
      "kind": "numeric",
      "canonical_unit": "uU/mL",
      "accepted_units": [
        "uU/mL",
        "mU/L",
        "pmol/L",
        "nmol/L"
      ],
      "label": "OGTT insulin at 30 min",
      "plausible_min": 0.5,
      "plausible_max": 3000.0,
      "train_min": 1.7854571634269258,
      "train_max": 358.776097912167
    },
    {
      "name": "I60",
      "kind": "numeric",
      "canonical_unit": "uU/mL",
      "accepted_units": [
        "uU/mL",
        "mU/L",
        "pmol/L",
        "nmol/L"
      ],
      "label": "OGTT insulin at 60 min",
      "plausible_min": 0.5,
      "plausible_max": 3000.0,
      "train_min": 1.6990640748740102,
      "train_max": 191.95104391648667
    },
    {
      "name": "I90",
      "kind": "numeric",
      "canonical_unit": "uU/mL",
      "accepted_units": [
        "uU/mL",
        "mU/L",
        "pmol/L",
        "nmol/L"
      ],
      "label": "OGTT insulin at 90 min",
      "plausible_min": 0.5,
      "plausible_max": 3000.0,
      "train_min": 1.42548596112311,
      "train_max": 247.21382289416846
    }
  ],
  "intercept": 7.531702481084839,
  "terms": [
    {
      "coef": -0.07486676638602172,
      "expr": "ln(AGE)"
    },
    {
      "coef": -0.13642671271430923,
      "expr": "BMI"
    },
    {
      "coef": -0.0008909651957050889,
      "expr": "G0"
    },
    {
      "coef": 1.8417931918729196,
      "expr": "ln(HDL_C)"
    },
    {
      "coef": -1.0975533550240777,
      "expr": "ln(I0)"
    },
    {
      "coef": -0.0026764920494476907,
      "expr": "I30"
    },
    {
      "coef": -0.0009986909678110067,
      "expr": "ln(I30)"
    },
    {
      "coef": -0.001775307272655562,
      "expr": "I60"
    },
    {
      "coef": -0.003981993321476303,
      "expr": "ln(I60)"
    },
    {
      "coef": -0.0467573475405393,
      "expr": "ln(I90)"
    },
    {
      "coef": -0.00023057483188176933,
      "expr": "TG"
    }
  ],
  "target_transform": "identity",
  "insulin_pmol_per_uU": 6.945,
  "trained_on": {
    "n": 436
  },
  "formula": "7.5317 - 0.0748668*ln(AGE) - 0.136427*BMI - 0.000890965*G0 + 1.84179*ln(HDL_C) - 1.09755*ln(I0) - 0.00267649*I30 - 0.000998691*ln(I30) - 0.00177531*I60 - 0.00398199*ln(I60) - 0.0467573*ln(I90) - 0.000230575*TG",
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
| T1 anthropometrics | 493 | 124 | symbolic | 0.684 (0.634 to 0.729) | 0.836 (0.797 to 0.870) | 1.302 | 0.638 (0.578 to 0.691) |
| T2 + fasting glucose and lipids | 460 | 113 | symbolic | 0.747 (0.700 to 0.786) | 0.872 (0.833 to 0.902) | 1.149 | 0.722 (0.672 to 0.767) |
| T3 + fasting insulin | 450 | 111 | elastic_net | 0.821 (0.779 to 0.854) | 0.916 (0.886 to 0.941) | 0.975 | 0.790 (0.746 to 0.826) |
| T4 + OGTT | 436 | 109 | elastic_net | 0.820 (0.777 to 0.852) | 0.913 (0.884 to 0.940) | 0.976 | 0.799 (0.756 to 0.834) |

- Models: elastic net, symbolic regression and gradient boosting, each in nested cross-validation (5 outer x 5 inner folds). Out-of-fold predictions only.
- Comparators: 8 published indices computed on the same participants; 5 skipped (listed under Skipped indices).
- Clamp-defined insulin resistance: M < 6.969 mg/kg/min (sample 25th percentile of M), 124 of 496 participants.
- Planted formula: the planted formula was recovered at T3, T4 (same terms, worst coefficient error 18%); below T3 it cannot be, because the insulin term is absent.

## Data and cohort

Rows read: 500. Rows without a usable M value (blank, non-numeric or outside its limits): 4. Rows kept: 496. Missing values are not imputed: each tier uses the participants who have every variable up to that tier.

| Tier | Variables | Participants (complete cases) | IR events |
|---|---|---|---|
| T1 anthropometrics | AGE, SEX, BMI, WAIST, SBP | 493 | 124 |
| T2 + fasting glucose and lipids | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C | 460 | 113 |
| T3 + fasting insulin | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C, I0 | 450 | 111 |
| T4 + OGTT | AGE, SEX, BMI, WAIST, SBP, G0, TG, HDL_C, LDL_C, I0, G30, I30, G60, I60, G90, I90, G120, I120 | 436 | 109 |

### Variables as read

| Variable | Tier | Unit (source → analysis) | n | Median (IQR) | Missing | Non-numeric | Out of range |
|---|---|---|---|---|---|---|---|
| M (outcome) |  | umol/kg/min → mg/kg/min | 496 | 8.15 (6.97 to 9.40) |  |  |  |
| AGE | 1 | years | 496 | 44.00 (35.00 to 55.25) | 0 | 0 | 0 |
| SEX | 1 | category | 496 | 1.00 (0.00 to 1.00) | 0 | 0 | 0 |
| BMI | 1 | kg/m2 | 493 | 26.50 (23.70 to 29.80) | 0 | 0 | 3 |
| WAIST | 1 | cm | 496 | 91.00 (84.00 to 98.00) | 0 | 0 | 0 |
| SBP | 1 | mmHg | 496 | 117.00 (109.00 to 125.00) | 0 | 0 | 0 |
| G0 | 2 | mmol/L → mg/dL | 496 | 91.52 (85.40 to 96.93) | 0 | 0 | 0 |
| TG | 2 | mmol/L → mg/dL | 485 | 111.60 (81.48 to 155.00) | 10 | 1 | 0 |
| HDL_C | 2 | mmol/L → mg/dL | 486 | 52.59 (42.92 to 63.42) | 10 | 0 | 0 |
| LDL_C | 2 | mmol/L → mg/dL | 483 | 113.69 (97.84 to 129.74) | 13 | 0 | 0 |
| I0 | 3 | pmol/L → uU/mL | 486 | 8.39 (5.77 to 12.54) | 10 | 0 | 0 |
| G30 | 4 | mmol/L → mg/dL | 496 | 136.74 (122.10 to 150.43) | 0 | 0 | 0 |
| I30 | 4 | pmol/L → uU/mL | 496 | 21.63 (12.32 to 32.93) | 0 | 0 | 0 |
| G60 | 4 | mmol/L → mg/dL | 496 | 130.17 (115.12 to 147.96) | 0 | 0 | 0 |
| I60 | 4 | pmol/L → uU/mL | 496 | 22.27 (13.22 to 36.93) | 0 | 0 | 0 |
| G90 | 4 | mmol/L → mg/dL | 496 | 111.88 (94.58 to 124.94) | 0 | 0 | 0 |
| I90 | 4 | pmol/L → uU/mL | 496 | 19.45 (11.22 to 36.61) | 0 | 0 | 0 |
| G120 | 4 | mmol/L → mg/dL | 486 | 102.69 (88.32 to 118.37) | 10 | 0 | 0 |
| I120 | 4 | pmol/L → uU/mL | 490 | 17.36 (9.33 to 28.28) | 6 | 0 | 0 |

Values outside the plausibility limits are set to missing and counted above. The limits are ClawBio data-sanity bounds (or the dictionary's own `min`/`max`), meant to catch unit slips and typing errors; they are not reference ranges. Insulin in pmol/L is converted at 6.945 pmol/L per µU/mL.

## Outcome

The outcome is the clamp M value in mg/kg/min (stored as umol/kg/min). Insulin resistance for the AUC is defined as **M < 6.969 mg/kg/min** (sample 25th percentile of M): 124 of 496 participants. This cut-off is a sample quantile, so it depends on this cohort; pass `--ir-cutoff` with `--ir-cutoff-unit` to use an absolute value. A model's IR score is the negative of its predicted M; a comparator's is the negative of its oriented value.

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

### T1 anthropometrics (n = 493, IR events = 124)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| elastic_net | 0.691 (0.647 to 0.732) | 0.676 (0.625 to 0.722) | 0.830 (0.791 to 0.866) | 1.312 (1.234 to 1.391) | 0.477 (0.415 to 0.532) |
| **symbolic** | 0.697 (0.653 to 0.738) | 0.684 (0.634 to 0.729) | 0.836 (0.797 to 0.870) | 1.302 (1.225 to 1.381) | 0.485 (0.422 to 0.542) |
| gradient_boosting | 0.665 (0.618 to 0.709) | 0.638 (0.578 to 0.691) | 0.818 (0.777 to 0.855) | 1.358 (1.278 to 1.435) | 0.440 (0.371 to 0.499) |
| mets_ir (n=473, needs T2) | 0.753 (0.711 to 0.789) | 0.739 (0.690 to 0.781) | 0.872 (0.836 to 0.905) |  |  |
| spise (n=473, needs T2) | 0.685 (0.643 to 0.724) | 0.703 (0.647 to 0.750) | 0.852 (0.813 to 0.889) |  |  |
| matsuda_isi (n=467, needs T4) | 0.617 (0.569 to 0.669) | 0.676 (0.617 to 0.726) | 0.839 (0.799 to 0.874) |  |  |
| tyg_bmi (n=482, needs T2) | 0.693 (0.647 to 0.733) | 0.676 (0.620 to 0.722) | 0.832 (0.792 to 0.872) |  |  |
| homa_ir (n=483, needs T3) | 0.593 (0.547 to 0.644) | 0.633 (0.570 to 0.691) | 0.817 (0.774 to 0.854) |  |  |
| quicki (n=483, needs T3) | 0.659 (0.604 to 0.709) | 0.633 (0.570 to 0.691) | 0.817 (0.774 to 0.854) |  |  |
| tg_hdl_ratio (n=473, needs T2) | 0.540 (0.471 to 0.607) | 0.560 (0.490 to 0.627) | 0.783 (0.737 to 0.828) |  |  |
| tyg (n=482, needs T2) | 0.475 (0.404 to 0.541) | 0.466 (0.392 to 0.535) | 0.721 (0.668 to 0.771) |  |  |

### T2 + fasting glucose and lipids (n = 460, IR events = 113)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| elastic_net | 0.764 (0.727 to 0.798) | 0.748 (0.702 to 0.789) | 0.876 (0.837 to 0.905) | 1.152 (1.078 to 1.228) | 0.582 (0.525 to 0.634) |
| **symbolic** | 0.764 (0.727 to 0.800) | 0.747 (0.700 to 0.786) | 0.872 (0.833 to 0.902) | 1.149 (1.079 to 1.222) | 0.584 (0.527 to 0.637) |
| gradient_boosting | 0.735 (0.694 to 0.775) | 0.722 (0.672 to 0.767) | 0.862 (0.824 to 0.893) | 1.208 (1.131 to 1.285) | 0.540 (0.476 to 0.599) |
| mets_ir (n=460, needs T2) | 0.753 (0.711 to 0.790) | 0.736 (0.687 to 0.778) | 0.871 (0.832 to 0.901) |  |  |
| spise (n=460, needs T2) | 0.685 (0.644 to 0.725) | 0.698 (0.642 to 0.746) | 0.848 (0.806 to 0.882) |  |  |
| tyg_bmi (n=460, needs T2) | 0.692 (0.643 to 0.737) | 0.670 (0.611 to 0.721) | 0.830 (0.785 to 0.867) |  |  |
| matsuda_isi (n=436, needs T4) | 0.624 (0.576 to 0.670) | 0.667 (0.603 to 0.723) | 0.831 (0.790 to 0.871) |  |  |
| homa_ir (n=450, needs T3) | 0.592 (0.533 to 0.646) | 0.634 (0.563 to 0.689) | 0.816 (0.770 to 0.857) |  |  |
| quicki (n=450, needs T3) | 0.667 (0.605 to 0.716) | 0.634 (0.563 to 0.689) | 0.816 (0.770 to 0.857) |  |  |
| tg_hdl_ratio (n=460, needs T2) | 0.538 (0.463 to 0.604) | 0.558 (0.483 to 0.621) | 0.780 (0.728 to 0.823) |  |  |
| tyg (n=460, needs T2) | 0.472 (0.392 to 0.539) | 0.461 (0.375 to 0.534) | 0.717 (0.660 to 0.765) |  |  |

### T3 + fasting insulin (n = 450, IR events = 111)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| **elastic_net** | 0.837 (0.805 to 0.865) | 0.821 (0.779 to 0.854) | 0.916 (0.886 to 0.941) | 0.975 (0.903 to 1.048) | 0.701 (0.644 to 0.745) |
| symbolic | 0.830 (0.796 to 0.858) | 0.816 (0.773 to 0.849) | 0.909 (0.878 to 0.934) | 0.997 (0.925 to 1.071) | 0.687 (0.629 to 0.733) |
| gradient_boosting | 0.796 (0.757 to 0.827) | 0.790 (0.746 to 0.826) | 0.900 (0.868 to 0.929) | 1.079 (1.006 to 1.155) | 0.634 (0.566 to 0.683) |
| mets_ir (n=450, needs T2) | 0.751 (0.708 to 0.788) | 0.737 (0.687 to 0.779) | 0.867 (0.827 to 0.901) |  |  |
| spise (n=450, needs T2) | 0.683 (0.640 to 0.721) | 0.697 (0.643 to 0.744) | 0.844 (0.800 to 0.881) |  |  |
| tyg_bmi (n=450, needs T2) | 0.687 (0.638 to 0.730) | 0.668 (0.609 to 0.718) | 0.825 (0.779 to 0.865) |  |  |
| matsuda_isi (n=436, needs T4) | 0.624 (0.575 to 0.673) | 0.667 (0.607 to 0.720) | 0.831 (0.788 to 0.868) |  |  |
| homa_ir (n=450, needs T3) | 0.592 (0.541 to 0.651) | 0.634 (0.567 to 0.691) | 0.816 (0.774 to 0.858) |  |  |
| quicki (n=450, needs T3) | 0.667 (0.609 to 0.720) | 0.634 (0.567 to 0.691) | 0.816 (0.774 to 0.858) |  |  |
| tg_hdl_ratio (n=450, needs T2) | 0.535 (0.466 to 0.598) | 0.559 (0.487 to 0.623) | 0.778 (0.728 to 0.822) |  |  |
| tyg (n=450, needs T2) | 0.467 (0.390 to 0.536) | 0.458 (0.378 to 0.533) | 0.714 (0.660 to 0.766) |  |  |

### T4 + OGTT (n = 436, IR events = 109)

| Subject | Pearson r | Spearman ρ | AUC for IR | RMSE (mg/kg/min) | R² |
|---|---|---|---|---|---|
| **elastic_net** | 0.839 (0.807 to 0.867) | 0.820 (0.777 to 0.852) | 0.913 (0.884 to 0.940) | 0.976 (0.907 to 1.048) | 0.703 (0.649 to 0.748) |
| symbolic | 0.828 (0.792 to 0.858) | 0.810 (0.767 to 0.843) | 0.907 (0.879 to 0.935) | 1.007 (0.932 to 1.085) | 0.684 (0.623 to 0.735) |
| gradient_boosting | 0.811 (0.774 to 0.842) | 0.799 (0.756 to 0.834) | 0.906 (0.877 to 0.934) | 1.050 (0.973 to 1.132) | 0.657 (0.591 to 0.707) |
| mets_ir (n=436, needs T2) | 0.748 (0.704 to 0.787) | 0.733 (0.679 to 0.777) | 0.863 (0.826 to 0.898) |  |  |
| spise (n=436, needs T2) | 0.680 (0.635 to 0.720) | 0.693 (0.629 to 0.742) | 0.840 (0.796 to 0.879) |  |  |
| matsuda_isi (n=436, needs T4) | 0.624 (0.580 to 0.675) | 0.667 (0.601 to 0.721) | 0.831 (0.790 to 0.869) |  |  |
| tyg_bmi (n=436, needs T2) | 0.685 (0.634 to 0.733) | 0.665 (0.599 to 0.717) | 0.822 (0.775 to 0.862) |  |  |
| homa_ir (n=436, needs T3) | 0.592 (0.543 to 0.651) | 0.633 (0.565 to 0.692) | 0.811 (0.767 to 0.853) |  |  |
| quicki (n=436, needs T3) | 0.670 (0.608 to 0.720) | 0.633 (0.565 to 0.692) | 0.811 (0.767 to 0.853) |  |  |
| tg_hdl_ratio (n=436, needs T2) | 0.532 (0.459 to 0.595) | 0.557 (0.479 to 0.615) | 0.775 (0.719 to 0.819) |  |  |
| tyg (n=436, needs T2) | 0.470 (0.380 to 0.539) | 0.461 (0.367 to 0.536) | 0.714 (0.653 to 0.766) |  |  |

![Performance by tier](figures/performance_by_tier.png)

![ROC](figures/roc.png)

## Best model per tier

Chosen among the exportable methods (elastic net, symbolic regression) by out-of-fold RMSE; the closed form wins a tie within 1%. The formula shown is refitted on every participant of the tier and is what the exported scoring function computes. Its performance is the out-of-fold estimate above, not a fit to these same rows.

### T1 anthropometrics

- Method: **symbolic** (symbolic regression (closed form)); lowest out-of-fold RMSE (1.302).
- Formula (variables in the units below): `15.6931 - 0.282792*BMI`
- Exported: `exports/model_T1.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `BMI` in kg/m2 (trained on 11.8 to 38.1 kg/m2)

### T2 + fasting glucose and lipids

- Method: **symbolic** (symbolic regression (closed form)); lowest out-of-fold RMSE (1.149).
- Formula (variables in the units below): `5.84175 + 1.78823*ln(HDL_C) - 0.00193467*BMI*G0`
- Exported: `exports/model_T2.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `BMI` in kg/m2 (trained on 11.8 to 38.1 kg/m2); `G0` in mg/dL, mmol/L (trained on 70.08 to 115.8 mg/dL); `HDL_C` in mg/dL, mmol/L (trained on 23.59 to 131.1 mg/dL)

### T3 + fasting insulin

- Method: **elastic_net** (elastic net (sparse linear)); lowest out-of-fold RMSE (0.975).
- Formula (variables in the units below): `7.81676 - 0.0959038*ln(AGE) - 0.141661*BMI - 0.00271137*G0 + 1.88011*ln(HDL_C) - 0.00127994*I0 - 1.23817*ln(I0) - 0.000351495*TG`
- Exported: `exports/model_T3.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `AGE` in years (trained on 25 to 65 years); `BMI` in kg/m2 (trained on 11.8 to 38.1 kg/m2); `G0` in mg/dL, mmol/L (trained on 70.08 to 115.8 mg/dL); `TG` in mg/dL, mmol/L (trained on 34.54 to 552.7 mg/dL); `HDL_C` in mg/dL, mmol/L (trained on 23.59 to 131.1 mg/dL); `I0` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.181 to 65.56 uU/mL)

### T4 + OGTT

- Method: **elastic_net** (elastic net (sparse linear)); lowest out-of-fold RMSE (0.976).
- Formula (variables in the units below): `7.5317 - 0.0748668*ln(AGE) - 0.136427*BMI - 0.000890965*G0 + 1.84179*ln(HDL_C) - 1.09755*ln(I0) - 0.00267649*I30 - 0.000998691*ln(I30) - 0.00177531*I60 - 0.00398199*ln(I60) - 0.0467573*ln(I90) - 0.000230575*TG`
- Exported: `exports/model_T4.json` (self-check: reproduces the fitted model on 50 rows)
- Inputs: `AGE` in years (trained on 25 to 65 years); `BMI` in kg/m2 (trained on 11.8 to 38.1 kg/m2); `G0` in mg/dL, mmol/L (trained on 70.98 to 115.8 mg/dL); `TG` in mg/dL, mmol/L (trained on 34.54 to 552.7 mg/dL); `HDL_C` in mg/dL, mmol/L (trained on 23.59 to 131.1 mg/dL); `I0` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.181 to 65.56 uU/mL); `I30` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.785 to 358.8 uU/mL); `I60` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.699 to 192 uU/mL); `I90` in uU/mL, mU/L, pmol/L, nmol/L (trained on 1.425 to 247.2 uU/mL)

### Using an exported model

```python
from imb_scoring import load_model   # exports/imb_scoring.py, standard library only
model = load_model("exports/model_T1.json")
m = model.score({
    "BMI": (26.5, "kg/m2"),
})   # predicted M; raises ScoringError for anything missing, unit-less, non-finite or out of range
```

The function demands every value with its unit, refuses missing, non-numeric, non-finite, implausible and out-of-training-range values (`allow_extrapolation=True` lifts only the training-range check), rejects unexpected variable names, and never imputes.

## Paired comparison against each existing index

Same participants for both. **DeLong** compares AUCs for clamp-defined IR; **Williams** compares Pearson correlations with M (dependent, overlapping correlations; Steiger 1980); the Spearman difference uses a paired bootstrap. Holm-adjusted p-values correct across indices within a tier and model only. Positive deltas favour the model. The tier in brackets is the cost tier of the variables the index needs; read a comparison with an index of a higher tier than the model as 'what does the cheaper model give up', not as a defeat of the index.

### T1 anthropometrics: symbolic against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 483 | 0.015 | 0.564 | 1.000 | 0.102 | 0.002 | 0.011 | 0.051 (-0.014 to 0.116) |
| quicki (T3) | 483 | 0.015 | 0.564 | 1.000 | 0.036 | 0.230 | 0.691 | 0.051 (-0.014 to 0.116) |
| matsuda_isi (T4) | 467 | -0.011 | 0.644 | 1.000 | 0.075 | 0.014 | 0.056 | 0.006 (-0.052 to 0.065) |
| spise (T2) | 473 | -0.014 | 0.107 | 0.534 | 0.011 | 0.445 | 0.890 | -0.024 (-0.048 to -0.004) |
| tyg (T2) | 482 | 0.114 | <0.001 | <0.001 | 0.219 | <0.001 | <0.001 | 0.212 (0.146 to 0.276) |
| tyg_bmi (T2) | 482 | 0.003 | 0.663 | 1.000 | 0.001 | 0.932 | 0.932 | 0.002 (-0.015 to 0.019) |
| mets_ir (T2) | 473 | -0.034 | <0.001 | 0.005 | -0.057 | <0.001 | <0.001 | -0.060 (-0.087 to -0.037) |
| tg_hdl_ratio (T2) | 473 | 0.055 | 0.016 | 0.097 | 0.155 | <0.001 | <0.001 | 0.119 (0.057 to 0.182) |

### T2 + fasting glucose and lipids: symbolic against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 450 | 0.054 | 0.033 | 0.163 | 0.170 | <0.001 | <0.001 | 0.113 (0.054 to 0.179) |
| quicki (T3) | 450 | 0.054 | 0.033 | 0.163 | 0.096 | <0.001 | 0.001 | 0.113 (0.054 to 0.179) |
| matsuda_isi (T4) | 436 | 0.036 | 0.132 | 0.264 | 0.136 | <0.001 | <0.001 | 0.077 (0.023 to 0.139) |
| spise (T2) | 460 | 0.024 | 0.036 | 0.163 | 0.079 | <0.001 | <0.001 | 0.048 (0.017 to 0.079) |
| tyg (T2) | 460 | 0.155 | <0.001 | <0.001 | 0.292 | <0.001 | <0.001 | 0.286 (0.216 to 0.354) |
| tyg_bmi (T2) | 460 | 0.043 | 0.001 | 0.009 | 0.073 | <0.001 | <0.001 | 0.077 (0.041 to 0.112) |
| mets_ir (T2) | 460 | 0.002 | 0.804 | 0.804 | 0.011 | 0.163 | 0.163 | 0.010 (-0.011 to 0.031) |
| tg_hdl_ratio (T2) | 460 | 0.092 | <0.001 | <0.001 | 0.226 | <0.001 | <0.001 | 0.188 (0.138 to 0.245) |

### T3 + fasting insulin: elastic_net against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 450 | 0.100 | <0.001 | <0.001 | 0.245 | <0.001 | <0.001 | 0.187 (0.138 to 0.237) |
| quicki (T3) | 450 | 0.100 | <0.001 | <0.001 | 0.171 | <0.001 | <0.001 | 0.187 (0.138 to 0.237) |
| matsuda_isi (T4) | 436 | 0.082 | <0.001 | <0.001 | 0.212 | <0.001 | <0.001 | 0.152 (0.112 to 0.197) |
| spise (T2) | 450 | 0.072 | <0.001 | <0.001 | 0.154 | <0.001 | <0.001 | 0.124 (0.086 to 0.164) |
| tyg (T2) | 450 | 0.202 | <0.001 | <0.001 | 0.370 | <0.001 | <0.001 | 0.363 (0.292 to 0.436) |
| tyg_bmi (T2) | 450 | 0.091 | <0.001 | <0.001 | 0.150 | <0.001 | <0.001 | 0.154 (0.111 to 0.198) |
| mets_ir (T2) | 450 | 0.049 | <0.001 | <0.001 | 0.086 | <0.001 | <0.001 | 0.084 (0.053 to 0.118) |
| tg_hdl_ratio (T2) | 450 | 0.138 | <0.001 | <0.001 | 0.303 | <0.001 | <0.001 | 0.262 (0.201 to 0.324) |

### T4 + OGTT: elastic_net against each index

| Index | n | ΔAUC | DeLong p | Holm p | Δr | Williams p | Holm p | Δρ (95% CI) |
|---|---|---|---|---|---|---|---|---|
| homa_ir (T3) | 436 | 0.102 | <0.001 | <0.001 | 0.247 | <0.001 | <0.001 | 0.186 (0.142 to 0.237) |
| quicki (T3) | 436 | 0.102 | <0.001 | <0.001 | 0.170 | <0.001 | <0.001 | 0.186 (0.142 to 0.237) |
| matsuda_isi (T4) | 436 | 0.082 | <0.001 | <0.001 | 0.215 | <0.001 | <0.001 | 0.152 (0.113 to 0.196) |
| spise (T2) | 436 | 0.073 | <0.001 | <0.001 | 0.160 | <0.001 | <0.001 | 0.126 (0.086 to 0.173) |
| tyg (T2) | 436 | 0.199 | <0.001 | <0.001 | 0.369 | <0.001 | <0.001 | 0.359 (0.290 to 0.445) |
| tyg_bmi (T2) | 436 | 0.091 | <0.001 | <0.001 | 0.154 | <0.001 | <0.001 | 0.155 (0.112 to 0.204) |
| mets_ir (T2) | 436 | 0.050 | <0.001 | <0.001 | 0.091 | <0.001 | <0.001 | 0.087 (0.054 to 0.126) |
| tg_hdl_ratio (T2) | 436 | 0.138 | <0.001 | <0.001 | 0.307 | <0.001 | <0.001 | 0.263 (0.207 to 0.328) |

Every model-by-index comparison, including the other two methods, is in `tables/paired_tests.csv`.

## Agreement and calibration

Bland-Altman limits are bias ± 1.96 SD of (predicted − observed) with Bland-Altman (1986) intervals; calibration regresses observed M on the out-of-fold prediction (slope 1 and intercept 0 are perfect).

| Tier | Model | Bias | Bias 95% CI | Limits of agreement | Proportional-bias slope (p) | Calibration slope | Calibration intercept | Calibration-in-the-large |
|---|---|---|---|---|---|---|---|---|
| T1 | elastic_net | -0.005 | -0.122 to 0.111 | -2.579 to 2.568 | -0.440 (p <0.001) | 1.009 | -0.071 | 0.005 |
| T1 | symbolic | 0.002 | -0.113 to 0.117 | -2.552 to 2.556 | -0.415 (p <0.001) | 0.996 | 0.031 | -0.002 |
| T1 | gradient_boosting | -0.004 | -0.124 to 0.116 | -2.668 to 2.660 | -0.411 (p <0.001) | 0.941 | 0.483 | 0.004 |
| T2 | elastic_net | -0.004 | -0.109 to 0.102 | -2.263 to 2.256 | -0.350 (p <0.001) | 1.043 | -0.351 | 0.004 |
| T2 | symbolic | 0.004 | -0.102 to 0.109 | -2.251 to 2.258 | -0.297 (p <0.001) | 0.996 | 0.031 | -0.004 |
| T2 | gradient_boosting | -0.011 | -0.122 to 0.099 | -2.382 to 2.359 | -0.328 (p <0.001) | 0.980 | 0.174 | 0.011 |
| T3 | elastic_net | -0.006 | -0.096 to 0.085 | -1.920 to 1.908 | -0.225 (p <0.001) | 1.030 | -0.243 | 0.006 |
| T3 | symbolic | -0.053 | -0.145 to 0.040 | -2.006 to 1.901 | -0.217 (p <0.001) | 1.013 | -0.053 | 0.053 |
| T3 | gradient_boosting | -0.020 | -0.120 to 0.081 | -2.135 to 2.096 | -0.238 (p <0.001) | 0.987 | 0.126 | 0.020 |
| T4 | elastic_net | -0.006 | -0.098 to 0.086 | -1.922 to 1.910 | -0.232 (p <0.001) | 1.040 | -0.323 | 0.006 |
| T4 | symbolic | -0.058 | -0.152 to 0.037 | -2.031 to 1.915 | -0.203 (p <0.001) | 0.998 | 0.077 | 0.058 |
| T4 | gradient_boosting | -0.031 | -0.130 to 0.068 | -2.090 to 2.027 | -0.230 (p <0.001) | 1.000 | 0.033 | 0.031 |

![Observed against predicted](figures/observed_vs_predicted.png)

![Bland-Altman](figures/bland_altman.png)

![Calibration](figures/calibration.png)

## Planted-formula recovery

The synthetic M was generated as `M = 6.5 + 2.2*ln(HDL_C) - 1.6*ln(I0) - 0.15*BMI + noise` (noise SD 0.6; M in mg/kg/min, HDL-C in mg/dL, insulin in µU/mL, BMI in kg/m²). The symbolic search had no knowledge of it. Recovered means the same set of terms and every coefficient within 20% of the truth; the intercept is reported but not judged because it trades off against the coefficients.

| Tier | Symbolic formula (refit on all participants) | Same terms | Worst relative coefficient error | Recovered |
|---|---|---|---|---|
| T1 anthropometrics | `15.6931 - 0.282792*BMI` | no | 0.885 | no |
| T2 + fasting glucose and lipids | `5.84175 + 1.78823*ln(HDL_C) - 0.00193467*BMI*G0` | no | 0.187 | no |
| T3 + fasting insulin | `7.06791 - 0.149337*BMI + 1.99304*ln(HDL_C) - 1.31224*ln(I0)` | yes | 0.180 | **yes** |
| T4 + OGTT | `7.08035 - 0.147328*BMI + 1.99089*ln(HDL_C) - 1.34038*ln(I0)` | yes | 0.162 | **yes** |

Below tier T3 the insulin term does not exist in the data, so the planted formula cannot be recovered there; that is expected.

## Equity check

Performance of each tier's best model (out-of-fold predictions) and of every comparator index, by subgroup. Stratifiers: **SEX** (F, M); **population** (pop_A, pop_B). The stratifiers are never model inputs.

Each subgroup is compared with all other participants with a recorded label, on the same score and tier cohort. *Drop* is the others' value minus the subgroup's, with a bootstrap 95% CI on the difference (1000 resamples). **Flagged**: drop of at least 0.1 in Spearman or 0.05 in AUC and its CI wholly above 0. **Watch**: the same drop, CI includes 0 (often a small subgroup). Subgroups under 20 participants are not estimated. Clamp-defined ir uses the cohort-wide rule; it is not re-derived per subgroup.

**Result: 47 flagged and 25 to watch of 144 subgroup rows.**

### Best model by subgroup

| Tier | Model | Subgroup | n | IR events | Spearman ρ (95% CI) | AUC for IR (95% CI) | Spearman drop (95% CI) | Status |
|---|---|---|---|---|---|---|---|---|
| T1 | symbolic | SEX = F | 245 | 66 | 0.65 (0.57 to 0.72) | 0.81 (0.76 to 0.87) | 0.06 (-0.05 to 0.15) | ok |
| T1 | symbolic | SEX = M | 248 | 58 | 0.71 (0.64 to 0.77) | 0.86 (0.81 to 0.91) | -0.06 (-0.15 to 0.04) | ok |
| T1 | symbolic | population = pop_A | 334 | 109 | 0.74 (0.69 to 0.79) | 0.84 (0.80 to 0.88) | -0.12 (-0.23 to -0.01) | **watch** |
| T1 | symbolic | population = pop_B | 159 | 15 | 0.63 (0.51 to 0.72) | 0.93 (0.86 to 0.98) | 0.12 (0.01 to 0.24) | **flagged** |
| T2 | symbolic | SEX = F | 227 | 58 | 0.73 (0.65 to 0.79) | 0.85 (0.79 to 0.90) | 0.02 (-0.07 to 0.11) | ok |
| T2 | symbolic | SEX = M | 233 | 55 | 0.75 (0.68 to 0.80) | 0.89 (0.84 to 0.93) | -0.02 (-0.11 to 0.07) | ok |
| T2 | symbolic | population = pop_A | 311 | 98 | 0.81 (0.76 to 0.85) | 0.88 (0.84 to 0.92) | -0.12 (-0.23 to -0.02) | **flagged** |
| T2 | symbolic | population = pop_B | 149 | 15 | 0.70 (0.58 to 0.78) | 0.96 (0.91 to 0.99) | 0.12 (0.02 to 0.24) | **flagged** |
| T3 | elastic_net | SEX = F | 222 | 56 | 0.81 (0.75 to 0.86) | 0.90 (0.85 to 0.93) | 0.02 (-0.07 to 0.09) | ok |
| T3 | elastic_net | SEX = M | 228 | 55 | 0.83 (0.76 to 0.87) | 0.93 (0.90 to 0.96) | -0.02 (-0.10 to 0.07) | ok |
| T3 | elastic_net | population = pop_A | 302 | 96 | 0.93 (0.90 to 0.95) | 0.95 (0.92 to 0.97) | -0.17 (-0.27 to -0.10) | ok |
| T3 | elastic_net | population = pop_B | 148 | 15 | 0.76 (0.67 to 0.83) | 0.96 (0.89 to 1.00) | 0.17 (0.09 to 0.26) | **flagged** |
| T4 | elastic_net | SEX = F | 217 | 56 | 0.81 (0.75 to 0.86) | 0.89 (0.85 to 0.94) | 0.02 (-0.06 to 0.10) | ok |
| T4 | elastic_net | SEX = M | 219 | 53 | 0.83 (0.76 to 0.87) | 0.93 (0.90 to 0.96) | -0.02 (-0.10 to 0.06) | ok |
| T4 | elastic_net | population = pop_A | 297 | 96 | 0.93 (0.90 to 0.94) | 0.95 (0.92 to 0.97) | -0.17 (-0.27 to -0.09) | ok |
| T4 | elastic_net | population = pop_B | 139 | 13 | 0.76 (0.67 to 0.83) | 0.96 (0.88 to 1.00) | 0.17 (0.09 to 0.27) | **flagged** |

### Comparator indices by subgroup

| Tier | Index | Subgroup | n | Spearman ρ (95% CI) | AUC for IR (95% CI) | Status |
|---|---|---|---|---|---|---|
| T1 | homa_ir | population = pop_B | 158 | 0.54 (0.40 to 0.67) | 0.88 (0.75 to 0.97) | **flagged** |
| T1 | quicki | population = pop_B | 158 | 0.54 (0.40 to 0.67) | 0.88 (0.75 to 0.97) | **flagged** |
| T1 | matsuda_isi | population = pop_B | 149 | 0.57 (0.43 to 0.68) | 0.88 (0.72 to 0.98) | **flagged** |
| T1 | spise | population = pop_A | 322 | 0.78 (0.73 to 0.82) | 0.86 (0.82 to 0.90) | **flagged** |
| T1 | spise | population = pop_B | 151 | 0.63 (0.52 to 0.74) | 0.95 (0.89 to 0.99) | **flagged** |
| T1 | tyg | population = pop_B | 154 | 0.33 (0.17 to 0.46) | 0.76 (0.63 to 0.88) | **flagged** |
| T1 | tyg_bmi | population = pop_A | 328 | 0.74 (0.68 to 0.79) | 0.83 (0.79 to 0.88) | **flagged** |
| T1 | tyg_bmi | population = pop_B | 154 | 0.59 (0.47 to 0.70) | 0.93 (0.86 to 0.98) | **flagged** |
| T1 | mets_ir | population = pop_A | 322 | 0.82 (0.77 to 0.85) | 0.89 (0.85 to 0.92) | **flagged** |
| T1 | mets_ir | population = pop_B | 151 | 0.69 (0.59 to 0.78) | 0.96 (0.92 to 0.99) | **flagged** |
| T1 | tg_hdl_ratio | population = pop_B | 151 | 0.50 (0.36 to 0.61) | 0.86 (0.75 to 0.94) | **flagged** |
| T2 | homa_ir | population = pop_B | 148 | 0.54 (0.39 to 0.67) | 0.88 (0.74 to 0.97) | **flagged** |
| T2 | quicki | population = pop_B | 148 | 0.54 (0.39 to 0.67) | 0.88 (0.74 to 0.97) | **flagged** |
| T2 | matsuda_isi | population = pop_B | 139 | 0.56 (0.42 to 0.68) | 0.88 (0.71 to 0.98) | **flagged** |
| T2 | spise | population = pop_A | 311 | 0.77 (0.72 to 0.82) | 0.85 (0.81 to 0.89) | **flagged** |
| T2 | spise | population = pop_B | 149 | 0.63 (0.51 to 0.72) | 0.95 (0.89 to 0.99) | **flagged** |
| T2 | tyg | population = pop_B | 149 | 0.32 (0.16 to 0.45) | 0.76 (0.64 to 0.89) | **flagged** |
| T2 | tyg_bmi | population = pop_A | 311 | 0.74 (0.67 to 0.79) | 0.83 (0.78 to 0.87) | **flagged** |
| T2 | tyg_bmi | population = pop_B | 149 | 0.58 (0.45 to 0.69) | 0.93 (0.86 to 0.98) | **flagged** |
| T2 | mets_ir | population = pop_A | 311 | 0.81 (0.76 to 0.85) | 0.88 (0.84 to 0.92) | **flagged** |
| T2 | mets_ir | population = pop_B | 149 | 0.69 (0.57 to 0.77) | 0.96 (0.92 to 0.99) | **flagged** |
| T3 | homa_ir | population = pop_B | 148 | 0.54 (0.40 to 0.65) | 0.88 (0.74 to 0.97) | **flagged** |
| T3 | quicki | population = pop_B | 148 | 0.54 (0.40 to 0.65) | 0.88 (0.74 to 0.97) | **flagged** |
| T3 | matsuda_isi | population = pop_B | 139 | 0.56 (0.41 to 0.69) | 0.88 (0.73 to 0.97) | **flagged** |
| T3 | spise | population = pop_A | 302 | 0.77 (0.71 to 0.82) | 0.85 (0.80 to 0.89) | **flagged** |
| T3 | spise | population = pop_B | 148 | 0.64 (0.53 to 0.74) | 0.95 (0.89 to 0.99) | **flagged** |
| T3 | tyg | population = pop_B | 148 | 0.32 (0.17 to 0.46) | 0.76 (0.63 to 0.88) | **flagged** |
| T3 | tyg_bmi | population = pop_A | 302 | 0.73 (0.67 to 0.79) | 0.82 (0.78 to 0.87) | **flagged** |
| T3 | tyg_bmi | population = pop_B | 148 | 0.59 (0.47 to 0.70) | 0.93 (0.85 to 0.98) | **flagged** |
| T3 | mets_ir | population = pop_A | 302 | 0.81 (0.76 to 0.85) | 0.88 (0.84 to 0.92) | **flagged** |
| T3 | mets_ir | population = pop_B | 148 | 0.70 (0.60 to 0.78) | 0.96 (0.92 to 0.99) | **flagged** |
| T3 | tg_hdl_ratio | population = pop_B | 148 | 0.51 (0.38 to 0.62) | 0.86 (0.76 to 0.94) | **flagged** |
| T4 | homa_ir | population = pop_B | 139 | 0.53 (0.39 to 0.67) | 0.87 (0.71 to 0.97) | **flagged** |
| T4 | quicki | population = pop_B | 139 | 0.53 (0.39 to 0.67) | 0.87 (0.71 to 0.97) | **flagged** |
| T4 | matsuda_isi | population = pop_B | 139 | 0.56 (0.41 to 0.68) | 0.88 (0.71 to 0.98) | **flagged** |
| T4 | spise | population = pop_A | 297 | 0.77 (0.71 to 0.82) | 0.85 (0.80 to 0.89) | **flagged** |
| T4 | spise | population = pop_B | 139 | 0.64 (0.52 to 0.74) | 0.97 (0.94 to 0.99) | **flagged** |
| T4 | tyg | population = pop_B | 139 | 0.34 (0.18 to 0.49) | 0.80 (0.66 to 0.92) | **flagged** |
| T4 | tyg_bmi | population = pop_A | 297 | 0.73 (0.67 to 0.78) | 0.82 (0.77 to 0.87) | **flagged** |
| T4 | tyg_bmi | population = pop_B | 139 | 0.60 (0.47 to 0.71) | 0.95 (0.90 to 0.99) | **flagged** |
| T4 | mets_ir | population = pop_A | 297 | 0.81 (0.76 to 0.85) | 0.88 (0.84 to 0.91) | **flagged** |
| T4 | mets_ir | population = pop_B | 139 | 0.70 (0.59 to 0.78) | 0.97 (0.94 to 1.00) | **flagged** |
| T1 | homa_ir | SEX = F | 240 | 0.59 (0.50 to 0.68) | 0.78 (0.71 to 0.83) | **watch** |
| T1 | quicki | SEX = F | 240 | 0.59 (0.50 to 0.68) | 0.78 (0.71 to 0.83) | **watch** |
| T1 | matsuda_isi | SEX = F | 233 | 0.65 (0.55 to 0.72) | 0.81 (0.74 to 0.86) | **watch** |
| T1 | tyg | SEX = F | 237 | 0.41 (0.29 to 0.52) | 0.69 (0.61 to 0.76) | **watch** |
| T1 | tg_hdl_ratio | SEX = F | 234 | 0.52 (0.41 to 0.62) | 0.75 (0.68 to 0.82) | **watch** |
| T1 | tg_hdl_ratio | population = pop_A | 322 | 0.64 (0.57 to 0.71) | 0.80 (0.75 to 0.85) | **watch** |
| T2 | homa_ir | SEX = F | 222 | 0.58 (0.46 to 0.67) | 0.77 (0.70 to 0.83) | **watch** |
| T2 | quicki | SEX = F | 222 | 0.58 (0.46 to 0.67) | 0.77 (0.70 to 0.83) | **watch** |
| T2 | matsuda_isi | SEX = F | 217 | 0.62 (0.53 to 0.71) | 0.79 (0.73 to 0.85) | **watch** |
| T2 | tg_hdl_ratio | SEX = F | 227 | 0.52 (0.41 to 0.61) | 0.75 (0.67 to 0.82) | **watch** |
| T2 | tg_hdl_ratio | population = pop_A | 311 | 0.64 (0.56 to 0.70) | 0.79 (0.74 to 0.84) | **watch** |
| T2 | tg_hdl_ratio | population = pop_B | 149 | 0.50 (0.36 to 0.62) | 0.86 (0.76 to 0.94) | **watch** |
| T3 | homa_ir | SEX = F | 222 | 0.58 (0.47 to 0.67) | 0.77 (0.71 to 0.83) | **watch** |
| T3 | quicki | SEX = F | 222 | 0.58 (0.47 to 0.67) | 0.77 (0.71 to 0.83) | **watch** |
| T3 | matsuda_isi | SEX = F | 217 | 0.62 (0.51 to 0.70) | 0.79 (0.73 to 0.85) | **watch** |
| T3 | tg_hdl_ratio | SEX = F | 222 | 0.52 (0.41 to 0.61) | 0.75 (0.68 to 0.82) | **watch** |
| T3 | tg_hdl_ratio | population = pop_A | 302 | 0.64 (0.56 to 0.71) | 0.79 (0.74 to 0.84) | **watch** |
| T4 | homa_ir | SEX = F | 217 | 0.59 (0.47 to 0.67) | 0.77 (0.71 to 0.83) | **watch** |
| T4 | quicki | SEX = F | 217 | 0.59 (0.47 to 0.67) | 0.77 (0.71 to 0.83) | **watch** |
| T4 | matsuda_isi | SEX = F | 217 | 0.62 (0.52 to 0.70) | 0.79 (0.73 to 0.85) | **watch** |
| T4 | tyg | population = pop_A | 297 | 0.55 (0.46 to 0.63) | 0.73 (0.67 to 0.78) | **watch** |
| T4 | tg_hdl_ratio | SEX = F | 217 | 0.52 (0.40 to 0.62) | 0.75 (0.68 to 0.82) | **watch** |
| T4 | tg_hdl_ratio | population = pop_A | 297 | 0.64 (0.56 to 0.71) | 0.79 (0.74 to 0.84) | **watch** |
| T4 | tg_hdl_ratio | population = pop_B | 139 | 0.51 (0.36 to 0.63) | 0.88 (0.77 to 0.97) | **watch** |

Only indices with a flagged or watch subgroup are listed; every index in every subgroup is in `tables/equity.csv`.

### What was flagged

- T1 model `symbolic`, population = pop_B (n = 159): Spearman 0.63 against 0.74 in the others.
- T1 index `homa_ir`, population = pop_B (n = 158): Spearman 0.54 against 0.73 in the others.
- T1 index `quicki`, population = pop_B (n = 158): Spearman 0.54 against 0.73 in the others.
- T1 index `matsuda_isi`, population = pop_B (n = 149): Spearman 0.57 against 0.77 in the others.
- T1 index `spise`, population = pop_A (n = 322): Spearman 0.78 against 0.63 in the others; AUC 0.86 against 0.95.
- T1 index `spise`, population = pop_B (n = 151): Spearman 0.63 against 0.78 in the others.
- T1 index `tyg`, population = pop_B (n = 154): Spearman 0.33 against 0.56 in the others.
- T1 index `tyg_bmi`, population = pop_A (n = 328): Spearman 0.74 against 0.59 in the others; AUC 0.83 against 0.93.
- T1 index `tyg_bmi`, population = pop_B (n = 154): Spearman 0.59 against 0.74 in the others.
- T1 index `mets_ir`, population = pop_A (n = 322): Spearman 0.82 against 0.69 in the others; AUC 0.89 against 0.96.
- T1 index `mets_ir`, population = pop_B (n = 151): Spearman 0.69 against 0.82 in the others.
- T1 index `tg_hdl_ratio`, population = pop_B (n = 151): Spearman 0.50 against 0.64 in the others.
- ... and 35 more in `tables/equity.csv`.

![Equity check](figures/equity.png)

## How the models were built

- **Nested cross-validation.** Outer 5-fold loop for performance; inside every outer training set an inner 5-fold loop tunes each method. Scaling, term selection, hyperparameters and the number of terms are all chosen on the outer training rows only (a test in this skill's suite poisons the held-out fold and checks the fitted model is unchanged).
- **Elastic net:** x and ln(x) features, standardised inside each training fold, penalty and l1 ratio by inner cross-validation; coefficients are converted back to the raw scale so the printed formula is the model.
- **Symbolic regression:** beam search over a fixed grammar of terms, least-squares coefficients, number of terms (0 to 4) and raw or log target by inner cross-validation with the one-standard-error rule, simpler expression preferred within two residual variances.
- **Gradient boosting:** histogram gradient boosting, depth and learning rate by inner cross-validation. Ceiling only; not exportable.
- **Seed:** 0. Results are deterministic for a fixed seed and input.
- T1: elastic_net: non-zero coefficients per outer fold: [5, 3, 5, 2, 5]; l1 ratios chosen: [0.95, 1.0]; symbolic: terms chosen per outer fold: [1, 1, 1, 1, 1]; target: raw; gradient_boosting: max depth chosen: [2]; learning rate chosen: [0.05]
- T2: elastic_net: non-zero coefficients per outer fold: [7, 6, 6, 4, 15]; l1 ratios chosen: [1.0]; symbolic: terms chosen per outer fold: [2, 2, 2, 2, 2]; target: raw; gradient_boosting: max depth chosen: [2]; learning rate chosen: [0.05]
- T3: elastic_net: non-zero coefficients per outer fold: [9, 8, 5, 12, 5]; l1 ratios chosen: [0.2, 0.95, 1.0]; symbolic: terms chosen per outer fold: [2, 2, 2, 3, 3]; target: log, raw; gradient_boosting: max depth chosen: [2, 3]; learning rate chosen: [0.05]
- T4: elastic_net: non-zero coefficients per outer fold: [12, 12, 9, 8, 8]; l1 ratios chosen: [1.0]; symbolic: terms chosen per outer fold: [2, 3, 2, 2, 2]; target: log, raw; gradient_boosting: max depth chosen: [2, 3]; learning rate chosen: [0.05]

## Limitations

- Internal validation only: every participant is predicted by a model that never saw them, but the cohort is one dataset. Nothing here shows the models transport to another population; run them on an external clamp cohort.
- The best exportable model per tier is chosen by its out-of-fold RMSE, and that same out-of-fold error is then reported, so the chosen model's performance is slightly optimistic. Gradient boosting is shown only as a ceiling and is never exported.
- Bootstrap 95% CIs resample participants and keep the out-of-fold predictions fixed. They describe evaluation sampling variability, not the variability from refitting the models.
- The symbolic search is a fixed grammar (x, ln x, 1/x, sqrt x, x^2, products, ratios) with at most four terms, and prefers the simpler expression when two fit within about two residual variances. It will not find a form outside that grammar. A log-target formula predicts a median, not a mean.
- Comparator indices have no fitted parameters, but each is oriented (higher = more sensitive) by the sign of its Spearman correlation with M on the same participants. Where a source does not state a unit, the unit assumed is listed in tables/comparators.csv. The OGTT means used by Matsuda are a ClawBio derivation (simple mean of the samples present).
- The Williams test assumes roughly bivariate-normal data and compares Pearson correlations; Spearman differences use a paired bootstrap instead. Holm adjustment runs across indices within one tier and one model, not across tiers, models or test families.
- Complete cases per tier, no imputation: results assume missingness is unrelated to M given the variables. The cohort of each tier differs, so tiers are not compared on identical participants.
- A cut-off for clamp-defined insulin resistance given by the user is taken as given. A sample quantile is data-dependent and is labelled as such. No clinical cut-off is recommended here.
- The equity check is descriptive. Subgroups are the dictionary's labels only, each is compared with all other participants on the same score, and the flag thresholds (Spearman 0.10, AUC 0.05, difference CI above 0) are screening defaults, not clinical or regulatory limits. There is no multiplicity correction across the many subgroup rows, so an occasional flag can be chance and a clean result does not show a model is fair. A population label is a stand-in for ancestry, ethnicity or country and says nothing about biology; the clamp-defined IR rule is the cohort-wide one. No subgroup was used to fit or select a model.

## Reporting checklist

`tripod_ai_checklist.md` lists every TRIPOD+AI item with what this run produced and what the authors must supply (15 addressed, 11 partly, 22 for the authors, 4 not applicable).

---

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'tables/comparators.csv': """\
id,name,cost_tier,expression,variables,assumed_units,notes,formula_source,formula_scope,n_computed
homa_ir,HOMA-IR,3,I0 * G0 / 22.5,G0 I0,,,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,486
quicki,QUICKI,3,1 / (log10(I0) + log10(G0)),G0 I0,,,https://pubmed.ncbi.nlm.nih.gov/10902785/,abstract_only,486
matsuda_isi,Matsuda ISI,4,10000 / sqrt(G0 * I0 * G_mean * I_mean),G0 G_mean I0 I_mean,,"G_mean is the simple mean of the OGTT samples present (G0, G30, G60, G90, G120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source; I_mean is the simple mean of the OGTT samples present (I0, I30, I60, I90, I120); the source formula does not define the averaging, so this is a ClawBio derivation, not in source",https://pubmed.ncbi.nlm.nih.gov/10480510/,abstract_only,470
spise,SPISE,2,600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338),BMI HDL_C TG,,,https://pubmed.ncbi.nlm.nih.gov/27471037/,abstract_only,473
tyg,TyG index,2,ln(TG * FPG / 2),FPG TG,,,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,485
tyg_bmi,TyG-BMI,2,ln(TG * FPG / 2) * BMI,BMI FPG TG,BMI,unit of BMI is not stated in the source; kg/m2 assumed,https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/,pmc_fulltext,482
mets_ir,METS-IR,2,ln(2 * FPG + TG) * BMI / ln(HDL_C),BMI FPG HDL_C TG,BMI FPG HDL_C TG,unit of BMI is not stated in the source; kg/m2 assumed; unit of FPG is not stated in the source; mg/dL assumed; unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed,https://pubmed.ncbi.nlm.nih.gov/29535168/,abstract_only,473
tg_hdl_ratio,TG/HDL-C ratio,2,TG / HDL_C,HDL_C TG,HDL_C TG,unit of HDL_C is not stated in the source; mg/dL assumed; unit of TG is not stated in the source; mg/dL assumed,https://pubmed.ncbi.nlm.nih.gov/14623617/,abstract_only,476
""", 'tables/equity.csv': """\
tier,kind,subject,subject_name,stratifier,subgroup,n,n_events,spearman,spearman_ci_low,spearman_ci_high,auc,auc_ci_low,auc_ci_high,note,overall_n,overall_spearman,overall_auc,others_n,others_spearman,others_auc,drop_spearman,drop_auc,drop_spearman_ci_low,drop_spearman_ci_high,drop_auc_ci_low,drop_auc_ci_high,status_spearman,status_auc,status
T1,model,symbolic,symbolic,SEX,F,245,66,0.654148,0.573029,0.721603,0.813907,0.757538,0.86745,,493,0.684377,0.835683,248,0.709926,0.85971,0.0557782,0.0458024,-0.0469718,0.154205,-0.0269228,0.117098,ok,ok,ok
T1,model,symbolic,symbolic,SEX,M,248,58,0.709926,0.64389,0.767509,0.85971,0.811058,0.905845,,493,0.684377,0.835683,245,0.654148,0.813907,-0.0557782,-0.0458024,-0.148856,0.0385245,-0.118243,0.0276299,ok,ok,ok
T1,model,symbolic,symbolic,population,pop_A,334,109,0.743716,0.687897,0.789557,0.840224,0.799304,0.883339,,493,0.684377,0.835683,159,0.625847,0.925,-0.117869,0.0847757,-0.233474,-0.00521548,-0.00029248,0.153483,ok,watch,watch
T1,model,symbolic,symbolic,population,pop_B,159,15,0.625847,0.510016,0.721104,0.925,0.861971,0.977915,,493,0.684377,0.835683,334,0.743716,0.840224,0.117869,-0.0847757,0.00516568,0.239403,-0.155331,-0.00891468,flagged,ok,flagged
T1,index,homa_ir,HOMA-IR,SEX,F,240,64,0.593321,0.495273,0.676002,0.775302,0.711281,0.834445,,483,0.633288,0.816857,243,0.66346,0.855638,0.070139,0.0803366,-0.0492624,0.189793,-0.0029023,0.163313,ok,watch,watch
T1,index,homa_ir,HOMA-IR,SEX,M,243,58,0.66346,0.577608,0.737236,0.855638,0.803714,0.905336,,483,0.633288,0.816857,240,0.593321,0.775302,-0.070139,-0.0803366,-0.187144,0.055532,-0.162557,0.00428789,ok,ok,ok
T1,index,homa_ir,HOMA-IR,population,pop_A,325,107,0.726928,0.671111,0.780353,0.836663,0.791901,0.876948,,483,0.633288,0.816857,158,0.541792,0.881585,-0.185136,0.0449221,-0.332716,-0.0535966,-0.104104,0.144438,ok,ok,ok
T1,index,homa_ir,HOMA-IR,population,pop_B,158,15,0.541792,0.402254,0.665885,0.881585,0.749967,0.969849,,483,0.633288,0.816857,325,0.726928,0.836663,0.185136,-0.0449221,0.0591432,0.328018,-0.154078,0.089003,flagged,ok,flagged
T1,index,quicki,QUICKI,SEX,F,240,64,0.593321,0.495273,0.676002,0.775302,0.711281,0.834445,,483,0.633288,0.816857,243,0.66346,0.855638,0.070139,0.0803366,-0.0492624,0.189793,-0.0029023,0.163313,ok,watch,watch
T1,index,quicki,QUICKI,SEX,M,243,58,0.66346,0.577608,0.737236,0.855638,0.803714,0.905336,,483,0.633288,0.816857,240,0.593321,0.775302,-0.070139,-0.0803366,-0.187144,0.055532,-0.162557,0.00428789,ok,ok,ok
T1,index,quicki,QUICKI,population,pop_A,325,107,0.726928,0.671111,0.780353,0.836663,0.791901,0.876948,,483,0.633288,0.816857,158,0.541792,0.881585,-0.185136,0.0449221,-0.332716,-0.0535966,-0.104104,0.144438,ok,ok,ok
T1,index,quicki,QUICKI,population,pop_B,158,15,0.541792,0.402254,0.665885,0.881585,0.749967,0.969849,,483,0.633288,0.816857,325,0.726928,0.836663,0.185136,-0.0449221,0.0591432,0.328018,-0.154078,0.089003,flagged,ok,flagged
T1,index,matsuda_isi,Matsuda ISI,SEX,F,233,63,0.647637,0.550416,0.724746,0.806629,0.744297,0.861138,,467,0.676421,0.838767,234,0.692744,0.866071,0.0451064,0.0594421,-0.0695307,0.159091,-0.0168949,0.13649,ok,watch,watch
T1,index,matsuda_isi,Matsuda ISI,SEX,M,234,56,0.692744,0.611776,0.765083,0.866071,0.810471,0.913057,,467,0.676421,0.838767,233,0.647637,0.806629,-0.0451064,-0.0594421,-0.161243,0.0764716,-0.132202,0.0193549,ok,ok,ok
T1,index,matsuda_isi,Matsuda ISI,population,pop_A,318,106,0.774534,0.728682,0.816896,0.865433,0.827873,0.902229,,467,0.676421,0.838767,149,0.565662,0.877262,-0.208872,0.0118299,-0.362457,-0.0822669,-0.145209,0.119015,ok,ok,ok
T1,index,matsuda_isi,Matsuda ISI,population,pop_B,149,13,0.565662,0.429373,0.67939,0.877262,0.715183,0.975075,,467,0.676421,0.838767,318,0.774534,0.865433,0.208872,-0.0118299,0.0789987,0.34958,-0.120606,0.151016,flagged,ok,flagged
T1,index,spise,SPISE,SEX,F,234,61,0.667413,0.579172,0.749178,0.829622,0.765156,0.883279,,473,0.702872,0.851826,239,0.725447,0.869481,0.0580341,0.0398595,-0.0475761,0.161915,-0.0369876,0.121192,ok,ok,ok
T1,index,spise,SPISE,SEX,M,239,57,0.725447,0.650659,0.78408,0.869481,0.817785,0.91394,,473,0.702872,0.851826,234,0.667413,0.829622,-0.0580341,-0.0398595,-0.156849,0.0432738,-0.116215,0.0350443,ok,ok,ok
T1,index,spise,SPISE,population,pop_A,322,103,0.778993,0.72943,0.821974,0.859689,0.821028,0.900313,,473,0.702872,0.851826,151,0.634663,0.948039,-0.14433,0.0883504,-0.274175,-0.0372515,0.0138568,0.145831,ok,flagged,flagged
T1,index,spise,SPISE,population,pop_B,151,15,0.634663,0.517842,0.736607,0.948039,0.887251,0.987481,,473,0.702872,0.851826,322,0.778993,0.859689,0.14433,-0.0883504,0.0276847,0.274895,-0.146828,-0.0184921,flagged,ok,flagged
T1,index,tyg,TyG index,SEX,F,237,64,0.406831,0.289119,0.517791,0.69188,0.614746,0.760079,,482,0.466241,0.721141,245,0.506157,0.747188,0.0993262,0.0553075,-0.0542333,0.254565,-0.0441711,0.163343,ok,watch,watch
T1,index,tyg,TyG index,SEX,M,245,58,0.506157,0.402915,0.601172,0.747188,0.67103,0.821133,,482,0.466241,0.721141,237,0.406831,0.69188,-0.0993262,-0.0553075,-0.250706,0.0471796,-0.164792,0.0455763,ok,ok,ok
T1,index,tyg,TyG index,population,pop_A,328,107,0.55571,0.466677,0.633055,0.734681,0.676701,0.789079,,482,0.466241,0.721141,154,0.32554,0.764508,-0.23017,0.0298275,-0.389602,-0.0655374,-0.119419,0.150344,ok,ok,ok
T1,index,tyg,TyG index,population,pop_B,154,15,0.32554,0.170731,0.460642,0.764508,0.632126,0.881641,,482,0.466241,0.721141,328,0.55571,0.734681,0.23017,-0.0298275,0.0633291,0.410001,-0.161772,0.110782,flagged,ok,flagged
T1,index,tyg_bmi,TyG-BMI,SEX,F,237,64,0.638308,0.551105,0.713943,0.808887,0.747237,0.866534,,482,0.676063,0.832195,245,0.706594,0.856629,0.0682853,0.0477419,-0.0396567,0.175066,-0.0293496,0.125393,ok,ok,ok
T1,index,tyg_bmi,TyG-BMI,SEX,M,245,58,0.706594,0.635796,0.766922,0.856629,0.804946,0.908108,,482,0.676063,0.832195,237,0.638308,0.808887,-0.0682853,-0.0477419,-0.179828,0.0325761,-0.129202,0.0251346,ok,ok,ok
T1,index,tyg_bmi,TyG-BMI,population,pop_A,328,107,0.742821,0.683583,0.793353,0.834524,0.789313,0.875291,,482,0.676063,0.832195,154,0.594685,0.930935,-0.148136,0.0964108,-0.281152,-0.0239511,0.0120913,0.166979,ok,flagged,flagged
T1,index,tyg_bmi,TyG-BMI,population,pop_B,154,15,0.594685,0.474608,0.700307,0.930935,0.85653,0.981544,,482,0.676063,0.832195,328,0.742821,0.834524,0.148136,-0.0964108,0.0255131,0.283491,-0.164538,-0.013135,flagged,ok,flagged
T1,index,mets_ir,METS-IR,SEX,F,234,61,0.712129,0.633632,0.780158,0.85028,0.793508,0.902218,,473,0.738711,0.871831,239,0.755855,0.892809,0.0437251,0.0425294,-0.0510632,0.137555,-0.0250831,0.111455,ok,ok,ok
T1,index,mets_ir,METS-IR,SEX,M,239,57,0.755855,0.686926,0.809616,0.892809,0.850543,0.930324,,473,0.738711,0.871831,234,0.712129,0.85028,-0.0437251,-0.0425294,-0.134177,0.0507454,-0.111285,0.0259178,ok,ok,ok
T1,index,mets_ir,METS-IR,population,pop_A,322,103,0.815157,0.770451,0.851046,0.885047,0.850453,0.920443,,473,0.738711,0.871831,151,0.692298,0.961275,-0.122859,0.0762277,-0.232858,-0.0283638,0.0187315,0.121635,ok,flagged,flagged
T1,index,mets_ir,METS-IR,population,pop_B,151,15,0.692298,0.591275,0.775352,0.961275,0.915735,0.992593,,473,0.738711,0.871831,322,0.815157,0.885047,0.122859,-0.0762277,0.0251471,0.23562,-0.12676,-0.0184581,flagged,ok,flagged
T1,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,F,234,61,0.520087,0.406168,0.620542,0.75334,0.682026,0.820167,,473,0.559664,0.782741,239,0.590062,0.812946,0.0699747,0.0596055,-0.0661767,0.214141,-0.030267,0.155732,ok,watch,watch
T1,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,M,239,57,0.590062,0.500215,0.675654,0.812946,0.752225,0.869876,,473,0.559664,0.782741,234,0.520087,0.75334,-0.0699747,-0.0596055,-0.201906,0.054617,-0.147496,0.0276763,ok,ok,ok
T1,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_A,322,103,0.641687,0.571172,0.707436,0.798156,0.747445,0.848452,,473,0.559664,0.782741,151,0.503503,0.859804,-0.138185,0.0616481,-0.285684,-0.00641487,-0.0426714,0.159033,ok,watch,watch
T1,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_B,151,15,0.503503,0.363303,0.609731,0.859804,0.753702,0.943486,,473,0.559664,0.782741,322,0.641687,0.798156,0.138185,-0.0616481,0.00699893,0.297248,-0.159565,0.0582278,flagged,ok,flagged
T2,model,symbolic,symbolic,SEX,F,227,58,0.732164,0.653931,0.794156,0.853091,0.792972,0.902795,,460,0.746541,0.872459,233,0.749669,0.88999,0.0175046,0.0368986,-0.0670392,0.112904,-0.0323199,0.108424,ok,ok,ok
T2,model,symbolic,symbolic,SEX,M,233,55,0.749669,0.680488,0.804338,0.88999,0.838533,0.928229,,460,0.746541,0.872459,227,0.732164,0.853091,-0.0175046,-0.0368986,-0.108919,0.0743854,-0.110967,0.0334975,ok,ok,ok
T2,model,symbolic,symbolic,population,pop_A,311,98,0.814856,0.763783,0.853057,0.882054,0.843727,0.915665,,460,0.746541,0.872459,149,0.698182,0.955224,-0.116674,0.0731697,-0.23311,-0.0152707,0.0117983,0.122657,ok,flagged,flagged
T2,model,symbolic,symbolic,population,pop_B,149,15,0.698182,0.582303,0.783192,0.955224,0.907782,0.988556,,460,0.746541,0.872459,311,0.814856,0.882054,0.116674,-0.0731697,0.0164311,0.239478,-0.123799,-0.0166639,flagged,ok,flagged
T2,index,homa_ir,HOMA-IR,SEX,F,222,56,0.581597,0.46222,0.671816,0.772913,0.703477,0.833269,,450,0.63386,0.816259,228,0.678338,0.856647,0.0967409,0.0837343,-0.0159448,0.225893,-0.000511293,0.173697,ok,watch,watch
T2,index,homa_ir,HOMA-IR,SEX,M,228,55,0.678338,0.591738,0.75225,0.856647,0.804579,0.903047,,450,0.63386,0.816259,222,0.581597,0.772913,-0.0967409,-0.0837343,-0.217725,0.0216823,-0.164326,-0.00385992,ok,ok,ok
T2,index,homa_ir,HOMA-IR,population,pop_A,302,96,0.731535,0.6727,0.782516,0.834294,0.789309,0.87596,,450,0.63386,0.816259,148,0.537836,0.881203,-0.193699,0.0469089,-0.344737,-0.0573821,-0.0912263,0.153358,ok,ok,ok
T2,index,homa_ir,HOMA-IR,population,pop_B,148,15,0.537836,0.388671,0.666065,0.881203,0.736993,0.969492,,450,0.63386,0.816259,302,0.731535,0.834294,0.193699,-0.0469089,0.0529155,0.342489,-0.154937,0.0968976,flagged,ok,flagged
T2,index,quicki,QUICKI,SEX,F,222,56,0.581597,0.46222,0.671816,0.772913,0.703477,0.833269,,450,0.63386,0.816259,228,0.678338,0.856647,0.0967409,0.0837343,-0.0159448,0.225893,-0.000511293,0.173697,ok,watch,watch
T2,index,quicki,QUICKI,SEX,M,228,55,0.678338,0.591738,0.75225,0.856647,0.804579,0.903047,,450,0.63386,0.816259,222,0.581597,0.772913,-0.0967409,-0.0837343,-0.217725,0.0216823,-0.164326,-0.00385992,ok,ok,ok
T2,index,quicki,QUICKI,population,pop_A,302,96,0.731535,0.6727,0.782516,0.834294,0.789309,0.87596,,450,0.63386,0.816259,148,0.537836,0.881203,-0.193699,0.0469089,-0.344737,-0.0573821,-0.0912263,0.153358,ok,ok,ok
T2,index,quicki,QUICKI,population,pop_B,148,15,0.537836,0.388671,0.666065,0.881203,0.736993,0.969492,,450,0.63386,0.816259,302,0.731535,0.834294,0.193699,-0.0469089,0.0529155,0.342489,-0.154937,0.0968976,flagged,ok,flagged
T2,index,matsuda_isi,Matsuda ISI,SEX,F,217,56,0.621864,0.527701,0.710262,0.794476,0.72887,0.853853,,436,0.667177,0.83071,219,0.700749,0.861673,0.0788847,0.0671966,-0.0451627,0.202409,-0.0165234,0.156747,ok,watch,watch
T2,index,matsuda_isi,Matsuda ISI,SEX,M,219,53,0.700749,0.622819,0.772116,0.861673,0.805749,0.912689,,436,0.667177,0.83071,217,0.621864,0.794476,-0.0788847,-0.0671966,-0.19707,0.032476,-0.14703,0.0176084,ok,ok,ok
T2,index,matsuda_isi,Matsuda ISI,population,pop_A,297,96,0.765975,0.70622,0.810883,0.854633,0.810651,0.894544,,436,0.667177,0.83071,139,0.558572,0.877289,-0.207403,0.0226563,-0.365119,-0.0822588,-0.137071,0.140402,ok,ok,ok
T2,index,matsuda_isi,Matsuda ISI,population,pop_B,139,13,0.558572,0.421765,0.682554,0.877289,0.712077,0.975143,,436,0.667177,0.83071,297,0.765975,0.854633,0.207403,-0.0226563,0.0761892,0.356809,-0.131088,0.148116,flagged,ok,flagged
T2,index,spise,SPISE,SEX,F,227,58,0.663703,0.572925,0.735689,0.827688,0.764171,0.883817,,460,0.698132,0.848231,233,0.720122,0.863739,0.0564191,0.0360503,-0.0489165,0.168649,-0.0471039,0.116234,ok,ok,ok
T2,index,spise,SPISE,SEX,M,233,55,0.720122,0.643312,0.780628,0.863739,0.806848,0.909926,,460,0.698132,0.848231,227,0.663703,0.827688,-0.0564191,-0.0360503,-0.161007,0.0440872,-0.118126,0.0408369,ok,ok,ok
T2,index,spise,SPISE,population,pop_A,311,98,0.772477,0.717307,0.818107,0.852783,0.810075,0.894235,,460,0.698132,0.848231,149,0.629296,0.949254,-0.143181,0.0964704,-0.272026,-0.0285065,0.0258517,0.1571,ok,flagged,flagged
T2,index,spise,SPISE,population,pop_B,149,15,0.629296,0.50523,0.72319,0.949254,0.889051,0.989051,,460,0.698132,0.848231,311,0.772477,0.852783,0.143181,-0.0964704,0.0297631,0.278129,-0.159167,-0.022569,flagged,ok,flagged
T2,index,tyg,TyG index,SEX,F,227,58,0.4057,0.269762,0.517194,0.695827,0.610128,0.766623,,460,0.460991,0.717005,233,0.498108,0.734321,0.0924086,0.0384934,-0.0559227,0.254856,-0.0707298,0.146874,ok,ok,ok
T2,index,tyg,TyG index,SEX,M,233,55,0.498108,0.39865,0.589564,0.734321,0.658292,0.806348,,460,0.460991,0.717005,227,0.4057,0.695827,-0.0924086,-0.0384934,-0.245085,0.0454761,-0.146705,0.064507,ok,ok,ok
T2,index,tyg,TyG index,population,pop_A,311,98,0.552009,0.461944,0.634608,0.729616,0.674225,0.786526,,460,0.460991,0.717005,149,0.321698,0.764677,-0.230311,0.0350608,-0.40245,-0.0570477,-0.1061,0.155604,ok,ok,ok
T2,index,tyg,TyG index,population,pop_B,149,15,0.321698,0.155597,0.454742,0.764677,0.640769,0.887058,,460,0.460991,0.717005,311,0.552009,0.729616,0.230311,-0.0350608,0.0714904,0.406869,-0.170178,0.109949,flagged,ok,flagged
T2,index,tyg_bmi,TyG-BMI,SEX,F,227,58,0.636331,0.540139,0.716361,0.813507,0.747801,0.872007,,460,0.669539,0.829614,233,0.696693,0.845761,0.0603619,0.0322535,-0.0443557,0.175237,-0.0508947,0.113052,ok,ok,ok
T2,index,tyg_bmi,TyG-BMI,SEX,M,233,55,0.696693,0.617482,0.758946,0.845761,0.787106,0.893521,,460,0.669539,0.829614,227,0.636331,0.813507,-0.0603619,-0.0322535,-0.171855,0.0457132,-0.117682,0.0486759,ok,ok,ok
T2,index,tyg_bmi,TyG-BMI,population,pop_A,311,98,0.736868,0.674691,0.785815,0.829501,0.784473,0.874673,,460,0.669539,0.829614,149,0.584755,0.931343,-0.152113,0.101842,-0.291526,-0.0299848,0.0196996,0.170982,ok,flagged,flagged
T2,index,tyg_bmi,TyG-BMI,population,pop_B,149,15,0.584755,0.453838,0.687815,0.931343,0.857575,0.983543,,460,0.669539,0.829614,311,0.736868,0.829501,0.152113,-0.101842,0.0246517,0.296961,-0.175756,-0.0117143,flagged,ok,flagged
T2,index,mets_ir,METS-IR,SEX,F,227,58,0.712864,0.629447,0.777516,0.850541,0.793213,0.89863,,460,0.736402,0.870521,233,0.751366,0.88999,0.0385021,0.0394491,-0.0580911,0.138889,-0.0324842,0.111281,ok,ok,ok
T2,index,mets_ir,METS-IR,SEX,M,233,55,0.751366,0.683316,0.807122,0.88999,0.838918,0.930602,,460,0.736402,0.870521,227,0.712864,0.850541,-0.0385021,-0.0394491,-0.135663,0.0555959,-0.115528,0.0320596,ok,ok,ok
T2,index,mets_ir,METS-IR,population,pop_A,311,98,0.812027,0.763225,0.851293,0.881144,0.843045,0.916096,,460,0.736402,0.870521,149,0.687344,0.962189,-0.124683,0.081045,-0.239066,-0.0190868,0.0262419,0.130902,ok,flagged,flagged
T2,index,mets_ir,METS-IR,population,pop_B,149,15,0.687344,0.57299,0.770733,0.962189,0.918213,0.992648,,460,0.736402,0.870521,311,0.812027,0.881144,0.124683,-0.081045,0.0254721,0.245637,-0.133599,-0.023794,flagged,ok,flagged
T2,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,F,227,58,0.520682,0.407116,0.614744,0.751377,0.671627,0.819081,,460,0.558093,0.780419,233,0.586803,0.809959,0.0661216,0.0585819,-0.0629467,0.206082,-0.0383704,0.155085,ok,watch,watch
T2,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,M,233,55,0.586803,0.49891,0.668161,0.809959,0.747376,0.866403,,460,0.558093,0.780419,227,0.520682,0.751377,-0.0661216,-0.0585819,-0.210684,0.0598044,-0.147293,0.0302708,ok,ok,ok
T2,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_A,311,98,0.638615,0.562315,0.700904,0.793523,0.740459,0.841766,,460,0.558093,0.780419,149,0.50372,0.859701,-0.134895,0.0661784,-0.283201,0.00161413,-0.0385778,0.165784,ok,watch,watch
T2,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_B,149,15,0.50372,0.358657,0.621223,0.859701,0.761899,0.94432,,460,0.558093,0.780419,311,0.638615,0.793523,0.134895,-0.0661784,-0.0069939,0.291286,-0.163733,0.0431187,watch,ok,watch
T3,model,elastic_net,elastic_net,SEX,F,222,56,0.808944,0.746481,0.856797,0.895331,0.85209,0.934354,,450,0.821267,0.916288,228,0.825018,0.934524,0.0160741,0.0391931,-0.0675671,0.090469,-0.0125135,0.0909594,ok,ok,ok
T3,model,elastic_net,elastic_net,SEX,M,228,55,0.825018,0.7634,0.871565,0.934524,0.900381,0.963595,,450,0.821267,0.916288,222,0.808944,0.895331,-0.0160741,-0.0391931,-0.0960131,0.0653154,-0.0956514,0.0120914,ok,ok,ok
T3,model,elastic_net,elastic_net,population,pop_A,302,96,0.930084,0.904436,0.947019,0.947714,0.921821,0.96916,,450,0.821267,0.916288,148,0.760571,0.955388,-0.169513,0.00767407,-0.265038,-0.100031,-0.0573497,0.058591,ok,ok,ok
T3,model,elastic_net,elastic_net,population,pop_B,148,15,0.760571,0.674724,0.831735,0.955388,0.88681,0.995653,,450,0.821267,0.916288,302,0.930084,0.947714,0.169513,-0.00767407,0.0934042,0.255825,-0.0583834,0.0632972,flagged,ok,flagged
T3,index,homa_ir,HOMA-IR,SEX,F,222,56,0.581597,0.474987,0.668517,0.772913,0.713551,0.833334,,450,0.63386,0.816259,228,0.678338,0.856647,0.0967409,0.0837343,-0.0365188,0.226248,-0.00178621,0.165588,ok,watch,watch
T3,index,homa_ir,HOMA-IR,SEX,M,228,55,0.678338,0.590375,0.75056,0.856647,0.796824,0.909456,,450,0.63386,0.816259,222,0.581597,0.772913,-0.0967409,-0.0837343,-0.215879,0.0329175,-0.167187,0.0028027,ok,ok,ok
T3,index,homa_ir,HOMA-IR,population,pop_A,302,96,0.731535,0.668788,0.780423,0.834294,0.788204,0.877703,,450,0.63386,0.816259,148,0.537836,0.881203,-0.193699,0.0469089,-0.350672,-0.0459291,-0.0901871,0.152618,ok,ok,ok
T3,index,homa_ir,HOMA-IR,population,pop_B,148,15,0.537836,0.397282,0.654021,0.881203,0.738963,0.968161,,450,0.63386,0.816259,302,0.731535,0.834294,0.193699,-0.0469089,0.0547894,0.340093,-0.150144,0.0955943,flagged,ok,flagged
T3,index,quicki,QUICKI,SEX,F,222,56,0.581597,0.474987,0.668517,0.772913,0.713551,0.833334,,450,0.63386,0.816259,228,0.678338,0.856647,0.0967409,0.0837343,-0.0365188,0.226248,-0.00178621,0.165588,ok,watch,watch
T3,index,quicki,QUICKI,SEX,M,228,55,0.678338,0.590375,0.75056,0.856647,0.796824,0.909456,,450,0.63386,0.816259,222,0.581597,0.772913,-0.0967409,-0.0837343,-0.215879,0.0329175,-0.167187,0.0028027,ok,ok,ok
T3,index,quicki,QUICKI,population,pop_A,302,96,0.731535,0.668788,0.780423,0.834294,0.788204,0.877703,,450,0.63386,0.816259,148,0.537836,0.881203,-0.193699,0.0469089,-0.350672,-0.0459291,-0.0901871,0.152618,ok,ok,ok
T3,index,quicki,QUICKI,population,pop_B,148,15,0.537836,0.397282,0.654021,0.881203,0.738963,0.968161,,450,0.63386,0.816259,302,0.731535,0.834294,0.193699,-0.0469089,0.0547894,0.340093,-0.150144,0.0955943,flagged,ok,flagged
T3,index,matsuda_isi,Matsuda ISI,SEX,F,217,56,0.621864,0.514797,0.704817,0.794476,0.734853,0.851277,,436,0.667177,0.83071,219,0.700749,0.861673,0.0788847,0.0671966,-0.0326884,0.205032,-0.011833,0.144478,ok,watch,watch
T3,index,matsuda_isi,Matsuda ISI,SEX,M,219,53,0.700749,0.60893,0.772463,0.861673,0.801652,0.916567,,436,0.667177,0.83071,217,0.621864,0.794476,-0.0788847,-0.0671966,-0.186921,0.0335389,-0.148256,0.00959981,ok,ok,ok
T3,index,matsuda_isi,Matsuda ISI,population,pop_A,297,96,0.765975,0.711007,0.811915,0.854633,0.809293,0.892349,,436,0.667177,0.83071,139,0.558572,0.877289,-0.207403,0.0226563,-0.354588,-0.0702444,-0.139278,0.136981,ok,ok,ok
T3,index,matsuda_isi,Matsuda ISI,population,pop_B,139,13,0.558572,0.408564,0.686767,0.877289,0.726891,0.974288,,436,0.667177,0.83071,297,0.765975,0.854633,0.207403,-0.0226563,0.0668742,0.362288,-0.13283,0.137844,flagged,ok,flagged
T3,index,spise,SPISE,SEX,F,222,56,0.657977,0.561146,0.7399,0.821106,0.757715,0.881437,,450,0.697112,0.844136,228,0.722399,0.861587,0.0644215,0.0404811,-0.0472581,0.173592,-0.0391031,0.117129,ok,ok,ok
T3,index,spise,SPISE,SEX,M,228,55,0.722399,0.644159,0.784003,0.861587,0.806121,0.909652,,450,0.697112,0.844136,222,0.657977,0.821106,-0.0644215,-0.0404811,-0.165693,0.0454909,-0.126098,0.0394182,ok,ok,ok
T3,index,spise,SPISE,population,pop_A,302,96,0.771518,0.713718,0.819576,0.848655,0.803262,0.890529,,450,0.697112,0.844136,148,0.637467,0.948872,-0.134052,0.100217,-0.265487,-0.0207947,0.0235978,0.16202,ok,flagged,flagged
T3,index,spise,SPISE,population,pop_B,148,15,0.637467,0.527446,0.736453,0.948872,0.888398,0.987752,,450,0.697112,0.844136,302,0.771518,0.848655,0.134052,-0.100217,0.0208897,0.264299,-0.160688,-0.0236081,flagged,ok,flagged
T3,index,tyg,TyG index,SEX,F,222,56,0.400257,0.264092,0.518626,0.693793,0.61826,0.773607,,450,0.458348,0.71425,228,0.499656,0.730321,0.0993989,0.0365275,-0.0594,0.264528,-0.0743124,0.143647,ok,ok,ok
T3,index,tyg,TyG index,SEX,M,228,55,0.499656,0.396335,0.596988,0.730321,0.64926,0.799652,,450,0.458348,0.71425,222,0.400257,0.693793,-0.0993989,-0.0365275,-0.24868,0.0545825,-0.142543,0.0757321,ok,ok,ok
T3,index,tyg,TyG index,population,pop_A,302,96,0.550592,0.458164,0.635676,0.726942,0.664894,0.787536,,450,0.458348,0.71425,148,0.321212,0.764912,-0.229381,0.0379705,-0.402871,-0.0582348,-0.0988312,0.158695,ok,ok,ok
T3,index,tyg,TyG index,population,pop_B,148,15,0.321212,0.170265,0.463626,0.764912,0.630424,0.883858,,450,0.458348,0.71425,302,0.550592,0.726942,0.229381,-0.0379705,0.0519791,0.404139,-0.173365,0.118798,flagged,ok,flagged
T3,index,tyg_bmi,TyG-BMI,SEX,F,222,56,0.628311,0.529494,0.715889,0.806046,0.740165,0.8666,,450,0.667636,0.825135,228,0.698857,0.843615,0.0705459,0.0375697,-0.0415108,0.17789,-0.0456933,0.120398,ok,ok,ok
T3,index,tyg_bmi,TyG-BMI,SEX,M,228,55,0.698857,0.61944,0.762409,0.843615,0.784774,0.897621,,450,0.667636,0.825135,222,0.628311,0.806046,-0.0705459,-0.0375697,-0.17534,0.0434554,-0.1238,0.0482743,ok,ok,ok
T3,index,tyg_bmi,TyG-BMI,population,pop_A,302,96,0.734127,0.67103,0.786257,0.824838,0.775981,0.868566,,450,0.667636,0.825135,148,0.592147,0.930827,-0.14198,0.105989,-0.27815,-0.0174894,0.0138705,0.181104,ok,flagged,flagged
T3,index,tyg_bmi,TyG-BMI,population,pop_B,148,15,0.592147,0.466985,0.697554,0.930827,0.853596,0.982747,,450,0.667636,0.825135,302,0.734127,0.824838,0.14198,-0.105989,0.0198931,0.281149,-0.174942,-0.0134336,flagged,ok,flagged
T3,index,mets_ir,METS-IR,SEX,F,222,56,0.708735,0.628239,0.780588,0.844127,0.785435,0.897725,,450,0.736944,0.86723,228,0.754955,0.888912,0.0462196,0.0447857,-0.0517033,0.141734,-0.0233247,0.11767,ok,ok,ok
T3,index,mets_ir,METS-IR,SEX,M,228,55,0.754955,0.682124,0.81289,0.888912,0.840498,0.928065,,450,0.736944,0.86723,222,0.708735,0.844127,-0.0462196,-0.0447857,-0.138807,0.0518353,-0.123671,0.0262906,ok,ok,ok
T3,index,mets_ir,METS-IR,population,pop_A,302,96,0.813275,0.761423,0.853337,0.878388,0.837834,0.915209,,450,0.736944,0.86723,148,0.698317,0.961905,-0.114958,0.0835168,-0.228233,-0.0201913,0.0245287,0.135241,ok,flagged,flagged
T3,index,mets_ir,METS-IR,population,pop_B,148,15,0.698317,0.602413,0.78163,0.961905,0.917289,0.992048,,450,0.736944,0.86723,302,0.813275,0.878388,0.114958,-0.0835168,0.0133889,0.220413,-0.135356,-0.0240288,flagged,ok,flagged
T3,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,F,222,56,0.518407,0.40553,0.614071,0.748924,0.676357,0.819941,,450,0.559062,0.778044,228,0.591948,0.807304,0.0735415,0.05838,-0.0709737,0.212659,-0.0382415,0.150484,ok,watch,watch
T3,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,M,228,55,0.591948,0.498022,0.679223,0.807304,0.742811,0.867225,,450,0.559062,0.778044,222,0.518407,0.748924,-0.0735415,-0.05838,-0.204493,0.0603133,-0.153383,0.0399217,ok,ok,ok
T3,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_A,302,96,0.644149,0.559195,0.709256,0.793083,0.737139,0.841794,,450,0.559062,0.778044,148,0.508045,0.858647,-0.136103,0.0655641,-0.287494,-0.00316835,-0.0396944,0.166462,ok,watch,watch
T3,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_B,148,15,0.508045,0.382485,0.621016,0.858647,0.75852,0.942502,,450,0.559062,0.778044,302,0.644149,0.793083,0.136103,-0.0655641,0.00068445,0.275343,-0.164977,0.0499189,flagged,ok,flagged
T4,model,elastic_net,elastic_net,SEX,F,217,56,0.807057,0.745615,0.858257,0.892524,0.846799,0.935702,,436,0.819508,0.91297,219,0.825474,0.931916,0.018417,0.0393919,-0.0597639,0.101825,-0.0172316,0.0972957,ok,ok,ok
T4,model,elastic_net,elastic_net,SEX,M,219,53,0.825474,0.763858,0.872059,0.931916,0.895111,0.961885,,436,0.819508,0.91297,217,0.807057,0.892524,-0.018417,-0.0393919,-0.0958086,0.0560251,-0.0949842,0.0167956,ok,ok,ok
T4,model,elastic_net,elastic_net,population,pop_A,297,96,0.927363,0.901571,0.94485,0.945688,0.91982,0.966655,,436,0.819508,0.91297,139,0.757328,0.957875,-0.170035,0.0121872,-0.271768,-0.094554,-0.0701482,0.0600543,ok,ok,ok
T4,model,elastic_net,elastic_net,population,pop_B,139,13,0.757328,0.665116,0.829861,0.957875,0.883586,0.997873,,436,0.819508,0.91297,297,0.927363,0.945688,0.170035,-0.0121872,0.0944653,0.265737,-0.0635831,0.0626725,flagged,ok,flagged
T4,index,homa_ir,HOMA-IR,SEX,F,217,56,0.586787,0.474051,0.674277,0.772626,0.705698,0.831174,,436,0.633323,0.810594,219,0.675183,0.847579,0.0883966,0.0749526,-0.0430812,0.224608,-0.00669228,0.16191,ok,watch,watch
T4,index,homa_ir,HOMA-IR,SEX,M,219,53,0.675183,0.577867,0.751455,0.847579,0.784155,0.900486,,436,0.633323,0.810594,217,0.586787,0.772626,-0.0883966,-0.0749526,-0.224758,0.0322698,-0.162265,0.0111652,ok,ok,ok
T4,index,homa_ir,HOMA-IR,population,pop_A,297,96,0.727661,0.659672,0.779297,0.830431,0.782321,0.871867,,436,0.633323,0.810594,139,0.53236,0.873626,-0.195302,0.0431952,-0.364655,-0.0477337,-0.125903,0.151869,ok,ok,ok
T4,index,homa_ir,HOMA-IR,population,pop_B,139,13,0.53236,0.385084,0.666361,0.873626,0.714513,0.974199,,436,0.633323,0.810594,297,0.727661,0.830431,0.195302,-0.0431952,0.0554616,0.35143,-0.156815,0.125469,flagged,ok,flagged
T4,index,quicki,QUICKI,SEX,F,217,56,0.586787,0.474051,0.674277,0.772626,0.705698,0.831174,,436,0.633323,0.810594,219,0.675183,0.847579,0.0883966,0.0749526,-0.0430812,0.224608,-0.00669228,0.16191,ok,watch,watch
T4,index,quicki,QUICKI,SEX,M,219,53,0.675183,0.577867,0.751455,0.847579,0.784155,0.900486,,436,0.633323,0.810594,217,0.586787,0.772626,-0.0883966,-0.0749526,-0.224758,0.0322698,-0.162265,0.0111652,ok,ok,ok
T4,index,quicki,QUICKI,population,pop_A,297,96,0.727661,0.659672,0.779297,0.830431,0.782321,0.871867,,436,0.633323,0.810594,139,0.53236,0.873626,-0.195302,0.0431952,-0.364655,-0.0477337,-0.125903,0.151869,ok,ok,ok
T4,index,quicki,QUICKI,population,pop_B,139,13,0.53236,0.385084,0.666361,0.873626,0.714513,0.974199,,436,0.633323,0.810594,297,0.727661,0.830431,0.195302,-0.0431952,0.0554616,0.35143,-0.156815,0.125469,flagged,ok,flagged
T4,index,matsuda_isi,Matsuda ISI,SEX,F,217,56,0.621864,0.520693,0.702526,0.794476,0.730564,0.849774,,436,0.667177,0.83071,219,0.700749,0.861673,0.0788847,0.0671966,-0.043595,0.21027,-0.00907011,0.150392,ok,watch,watch
T4,index,matsuda_isi,Matsuda ISI,SEX,M,219,53,0.700749,0.606322,0.774009,0.861673,0.802938,0.913734,,436,0.667177,0.83071,217,0.621864,0.794476,-0.0788847,-0.0671966,-0.207056,0.0330288,-0.145932,0.0121757,ok,ok,ok
T4,index,matsuda_isi,Matsuda ISI,population,pop_A,297,96,0.765975,0.704982,0.81128,0.854633,0.812097,0.891044,,436,0.667177,0.83071,139,0.558572,0.877289,-0.207403,0.0226563,-0.370309,-0.0679419,-0.143099,0.13124,ok,ok,ok
T4,index,matsuda_isi,Matsuda ISI,population,pop_B,139,13,0.558572,0.412562,0.683686,0.877289,0.712592,0.975979,,436,0.667177,0.83071,297,0.765975,0.854633,0.207403,-0.0226563,0.0720652,0.360713,-0.132859,0.146598,flagged,ok,flagged
T4,index,spise,SPISE,SEX,F,217,56,0.656076,0.560231,0.740321,0.818545,0.752968,0.876318,,436,0.693148,0.840361,219,0.717936,0.856899,0.0618602,0.0383545,-0.0520732,0.170943,-0.0401187,0.122325,ok,ok,ok
T4,index,spise,SPISE,SEX,M,219,53,0.717936,0.640423,0.782142,0.856899,0.801047,0.908596,,436,0.693148,0.840361,217,0.656076,0.818545,-0.0618602,-0.0383545,-0.180615,0.0504844,-0.119409,0.0425858,ok,ok,ok
T4,index,spise,SPISE,population,pop_A,297,96,0.771376,0.710494,0.816789,0.847481,0.801863,0.8885,,436,0.693148,0.840361,139,0.638748,0.968254,-0.132629,0.120773,-0.265781,-0.0121946,0.0655641,0.173972,ok,flagged,flagged
T4,index,spise,SPISE,population,pop_B,139,13,0.638748,0.522299,0.737559,0.968254,0.936994,0.993116,,436,0.693148,0.840361,297,0.771376,0.847481,0.132629,-0.120773,0.0166683,0.254232,-0.175093,-0.0696002,flagged,ok,flagged
T4,index,tyg,TyG index,SEX,F,217,56,0.40359,0.274756,0.525552,0.692824,0.613774,0.777635,,436,0.46082,0.713731,219,0.502397,0.730621,0.0988067,0.0377967,-0.0528058,0.267588,-0.0689892,0.144176,ok,ok,ok
T4,index,tyg,TyG index,SEX,M,219,53,0.502397,0.384773,0.603676,0.730621,0.650199,0.805591,,436,0.46082,0.713731,217,0.40359,0.692824,-0.0988067,-0.0377967,-0.255398,0.0670209,-0.143814,0.0705797,ok,ok,ok
T4,index,tyg,TyG index,population,pop_A,297,96,0.550115,0.457855,0.627634,0.726109,0.666777,0.780906,,436,0.46082,0.713731,139,0.339022,0.795482,-0.211093,0.0693733,-0.39059,-0.0505116,-0.082037,0.209097,ok,watch,watch
T4,index,tyg,TyG index,population,pop_B,139,13,0.339022,0.177161,0.485652,0.795482,0.659611,0.91601,,436,0.46082,0.713731,297,0.550115,0.726109,0.211093,-0.0693733,0.0347798,0.394741,-0.211018,0.0763549,flagged,ok,flagged
T4,index,tyg_bmi,TyG-BMI,SEX,F,217,56,0.627233,0.529693,0.718349,0.804126,0.737245,0.866753,,436,0.664547,0.82176,219,0.696136,0.839964,0.0689031,0.0358376,-0.0519314,0.1781,-0.0465175,0.120134,ok,ok,ok
T4,index,tyg_bmi,TyG-BMI,SEX,M,219,53,0.696136,0.614366,0.763169,0.839964,0.782217,0.89483,,436,0.664547,0.82176,217,0.627233,0.804126,-0.0689031,-0.0358376,-0.199488,0.0496904,-0.122336,0.0433567,ok,ok,ok
T4,index,tyg_bmi,TyG-BMI,population,pop_A,297,96,0.734689,0.668543,0.782323,0.824109,0.772106,0.868779,,436,0.664547,0.82176,139,0.596243,0.953602,-0.138445,0.129493,-0.28219,-0.00801475,0.0637461,0.194637,ok,flagged,flagged
T4,index,tyg_bmi,TyG-BMI,population,pop_B,139,13,0.596243,0.47175,0.708727,0.953602,0.903383,0.99149,,436,0.664547,0.82176,297,0.734689,0.824109,0.138445,-0.129493,0.0117102,0.276755,-0.194623,-0.0626238,flagged,ok,flagged
T4,index,mets_ir,METS-IR,SEX,F,217,56,0.707395,0.617561,0.776363,0.841726,0.784365,0.894193,,436,0.732911,0.863115,219,0.749864,0.884178,0.0424692,0.0424524,-0.0541824,0.143427,-0.0270474,0.116258,ok,ok,ok
T4,index,mets_ir,METS-IR,SEX,M,219,53,0.749864,0.683721,0.808541,0.884178,0.832481,0.927456,,436,0.732911,0.863115,217,0.707395,0.841726,-0.0424692,-0.0424524,-0.142884,0.0552099,-0.11851,0.0308068,ok,ok,ok
T4,index,mets_ir,METS-IR,population,pop_A,297,96,0.813025,0.759282,0.851558,0.877073,0.835066,0.912667,,436,0.732911,0.863115,139,0.698846,0.974359,-0.114178,0.097286,-0.233379,-0.0139511,0.0496443,0.145535,ok,flagged,flagged
T4,index,mets_ir,METS-IR,population,pop_B,139,13,0.698846,0.591574,0.782634,0.974359,0.943566,0.995938,,436,0.732911,0.863115,297,0.813025,0.877073,0.114178,-0.097286,0.0197032,0.226136,-0.144933,-0.0493551,flagged,ok,flagged
T4,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,F,217,56,0.518299,0.398007,0.617866,0.746007,0.675317,0.81677,,436,0.556691,0.774823,219,0.588059,0.804672,0.0697603,0.0586644,-0.0618285,0.214629,-0.0374723,0.154243,ok,watch,watch
T4,index,tg_hdl_ratio,TG/HDL-C ratio,SEX,M,219,53,0.588059,0.485022,0.674337,0.804672,0.730485,0.863143,,436,0.556691,0.774823,217,0.518299,0.746007,-0.0697603,-0.0586644,-0.211062,0.0781954,-0.153421,0.0384636,ok,ok,ok
T4,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_A,297,96,0.641469,0.563228,0.707871,0.790578,0.737824,0.841071,,436,0.556691,0.774823,139,0.5063,0.877289,-0.135169,0.086711,-0.294736,-0.00156121,-0.0334042,0.187035,ok,watch,watch
T4,index,tg_hdl_ratio,TG/HDL-C ratio,population,pop_B,139,13,0.5063,0.363808,0.625291,0.877289,0.769016,0.966743,,436,0.556691,0.774823,297,0.641469,0.790578,0.135169,-0.086711,-0.010208,0.289926,-0.190017,0.0298328,watch,ok,watch
""", 'tables/data_quality.csv': """\
variable,tier,source_column,source_unit,canonical_unit,n_valid,n_missing,non_numeric,out_of_range
AGE,1,age_y,years,years,500,0,0,0
SEX,1,sex,category,category,500,0,0,0
BMI,1,bmi,kg/m2,kg/m2,497,0,0,3
WAIST,1,waist_cm,cm,cm,500,0,0,0
SBP,1,sbp,mmHg,mmHg,500,0,0,0
G0,2,glucose_mmol,mmol/L,mg/dL,500,0,0,0
TG,2,tg_mmol,mmol/L,mg/dL,489,10,1,0
HDL_C,2,hdl_mmol,mmol/L,mg/dL,490,10,0,0
LDL_C,2,ldl_mmol,mmol/L,mg/dL,487,13,0,0
I0,3,ins_pmol,pmol/L,uU/mL,490,10,0,0
G30,4,glu30_mmol,mmol/L,mg/dL,500,0,0,0
I30,4,ins30_pmol,pmol/L,uU/mL,500,0,0,0
G60,4,glu60_mmol,mmol/L,mg/dL,500,0,0,0
I60,4,ins60_pmol,pmol/L,uU/mL,500,0,0,0
G90,4,glu90_mmol,mmol/L,mg/dL,500,0,0,0
I90,4,ins90_pmol,pmol/L,uU/mL,500,0,0,0
G120,4,glu120_mmol,mmol/L,mg/dL,490,10,0,0
I120,4,ins120_pmol,pmol/L,uU/mL,494,6,0,0
""", 'tables/models.csv': """\
tier,method,exported,n,intercept,target_transform,n_terms,formula,hyperparameters,oof_rmse
T1,elastic_net,False,493,16.8134,identity,5,16.8134 - 0.171984*ln(AGE) - 0.258066*BMI - 0.00184768*SBP + 0.154989*SEX - 0.0109132*WAIST,"{""alpha"": 0.004542875924115217, ""l1_ratio"": 0.8}",1.31173
T1,symbolic,True,493,15.6931,identity,1,15.6931 - 0.282792*BMI,"{""max_terms_chosen"": 1, ""target_chosen"": ""raw""}",1.30197
T2,elastic_net,False,460,9.88419,identity,4,9.88419 - 0.184104*BMI - 0.0230829*ln(BMI) - 0.0335831*G0 + 1.60133*ln(HDL_C),"{""alpha"": 0.08380403291820682, ""l1_ratio"": 1.0}",1.15171
T2,symbolic,True,460,5.84175,identity,2,5.84175 + 1.78823*ln(HDL_C) - 0.00193467*BMI*G0,"{""max_terms_chosen"": 2, ""target_chosen"": ""raw""}",1.14899
T3,elastic_net,True,450,7.81676,identity,7,7.81676 - 0.0959038*ln(AGE) - 0.141661*BMI - 0.00271137*G0 + 1.88011*ln(HDL_C) - 0.00127994*I0 - 1.23817*ln(I0) - 0.000351495*TG,"{""alpha"": 0.041407633985564234, ""l1_ratio"": 1.0}",0.975421
T3,symbolic,False,450,7.06791,identity,3,7.06791 - 0.149337*BMI + 1.99304*ln(HDL_C) - 1.31224*ln(I0),"{""max_terms_chosen"": 3, ""target_chosen"": ""raw""}",0.996895
T4,elastic_net,True,436,7.5317,identity,11,7.5317 - 0.0748668*ln(AGE) - 0.136427*BMI - 0.000890965*G0 + 1.84179*ln(HDL_C) - 1.09755*ln(I0) - 0.00267649*I30 - 0.000998691*ln(I30) - 0.00177531*I60 - 0.00398199*ln(I60) - 0.0467573*ln(I90) - 0.000230575*TG,"{""alpha"": 0.05239436465685787, ""l1_ratio"": 1.0}",0.97642
T4,symbolic,False,436,7.08035,identity,3,7.08035 - 0.147328*BMI + 1.99089*ln(HDL_C) - 1.34038*ln(I0),"{""max_terms_chosen"": 3, ""target_chosen"": ""raw""}",1.00717
""", 'tables/paired_tests.csv': """\
tier,model,index_id,n_paired,r_model,r_index,delta_pearson,williams_p,auc_model,auc_index,delta_auc,delong_p,delta_spearman,delta_spearman_ci_low,delta_spearman_ci_high,delta_spearman_boot_p,delong_p_holm,williams_p_holm,index_cost_tier
T1,elastic_net,homa_ir,483,0.688855,0.593159,0.0956961,0.00422848,0.826586,0.816857,0.00972935,0.713032,0.0427423,-0.0194127,0.108357,0.198,1,0.0211424,3
T1,elastic_net,quicki,483,0.688855,0.65908,0.0297752,0.3191,0.826586,0.816857,0.00972935,0.713032,0.0427423,-0.0194127,0.108357,0.198,1,0.957299,3
T1,elastic_net,matsuda_isi,467,0.686906,0.617057,0.0698499,0.0235633,0.822213,0.838767,-0.0165532,0.490099,-0.00264314,-0.0599251,0.056736,0.97,1,0.0942533,4
T1,elastic_net,spise,473,0.690143,0.684916,0.0052279,0.710713,0.832144,0.851826,-0.0196825,0.0297316,-0.0323072,-0.0568654,-0.0110543,0.01,0.178389,1,2
T1,elastic_net,tyg,482,0.688094,0.474653,0.213441,1.95316e-12,0.829292,0.721141,0.108151,4.43768e-06,0.203684,0.135734,0.268052,0.000999001,3.55015e-05,1.56253e-11,2
T1,elastic_net,tyg_bmi,482,0.688094,0.692526,-0.00443237,0.567836,0.829292,0.832195,-0.00290301,0.652982,-0.00613842,-0.0239849,0.00977136,0.464,1,1,2
T1,elastic_net,mets_ir,473,0.690143,0.752692,-0.0625483,1.03775e-07,0.832144,0.871831,-0.0396873,0.000194292,-0.0681459,-0.0972961,-0.0441743,0.000999001,0.00136004,7.26425e-07,2
T1,elastic_net,tg_hdl_ratio,473,0.690143,0.540444,0.149699,1.91377e-06,0.832144,0.782741,0.0494032,0.033325,0.110901,0.0488503,0.175025,0.000999001,0.178389,1.14826e-05,2
T1,symbolic,homa_ir,483,0.694713,0.593159,0.101554,0.00229892,0.832047,0.816857,0.01519,0.564123,0.0512072,-0.013865,0.116054,0.11,1,0.0114946,3
T1,symbolic,quicki,483,0.694713,0.65908,0.0356334,0.230358,0.832047,0.816857,0.01519,0.564123,0.0512072,-0.013865,0.116054,0.11,1,0.691074,3
T1,symbolic,matsuda_isi,467,0.692508,0.617057,0.0754519,0.0141186,0.827707,0.838767,-0.0110596,0.643705,0.00560133,-0.0523599,0.0653073,0.838,1,0.0564743,4
T1,symbolic,spise,473,0.695512,0.684916,0.0105962,0.445136,0.837921,0.851826,-0.0139055,0.106886,-0.0241545,-0.0478353,-0.00394841,0.026,0.534431,0.890272,2
T1,symbolic,tyg,482,0.693157,0.474653,0.218504,6.37306e-13,0.834847,0.721141,0.113707,1.23602e-06,0.211852,0.146154,0.276471,0.000999001,9.88819e-06,5.09845e-12,2
T1,symbolic,tyg_bmi,482,0.693157,0.692526,0.000631039,0.932101,0.834847,0.832195,0.00265255,0.662623,0.00202897,-0.0147007,0.0186767,0.81,1,0.932101,2
T1,symbolic,mets_ir,473,0.695512,0.752692,-0.05718,4.59482e-07,0.837921,0.871831,-0.0339102,0.000770859,-0.0599932,-0.0869003,-0.0372377,0.000999001,0.00539601,3.21637e-06,2
T1,symbolic,tg_hdl_ratio,473,0.695512,0.540444,0.155067,6.95843e-07,0.837921,0.782741,0.0551802,0.0161001,0.119054,0.0566069,0.181603,0.000999001,0.0966003,4.17506e-06,2
T1,gradient_boosting,homa_ir,483,0.66431,0.593159,0.0711514,0.0368209,0.815858,0.816857,-0.000999046,0.969939,0.00495521,-0.0598057,0.0755834,0.862,1,0.147284,3
T1,gradient_boosting,quicki,483,0.66431,0.65908,0.00523053,0.865898,0.815858,0.816857,-0.000999046,0.969939,0.00495521,-0.0598057,0.0755834,0.862,1,0.865898,3
T1,gradient_boosting,matsuda_isi,467,0.664009,0.617057,0.0469522,0.143825,0.811262,0.838767,-0.0275041,0.258127,-0.0387259,-0.103415,0.0238216,0.22,0.77438,0.431474,4
T1,gradient_boosting,spise,473,0.662258,0.684916,-0.0226571,0.217388,0.81905,0.851826,-0.0327763,0.00471576,-0.0717665,-0.102937,-0.043874,0.000999001,0.0282946,0.434776,2
T1,gradient_boosting,tyg,482,0.661827,0.474653,0.187174,4.04948e-09,0.817259,0.721141,0.0961179,6.96735e-05,0.165336,0.0950263,0.228301,0.000999001,0.000487714,2.83463e-08,2
T1,gradient_boosting,tyg_bmi,482,0.661827,0.692526,-0.0306987,0.014139,0.817259,0.832195,-0.0149362,0.124449,-0.0444864,-0.0710428,-0.0214953,0.002,0.622245,0.070695,2
T1,gradient_boosting,mets_ir,473,0.662258,0.752692,-0.0904333,1.76664e-09,0.81905,0.871831,-0.0527811,4.04556e-05,-0.107605,-0.142824,-0.0762182,0.000999001,0.000323645,1.41331e-08,2
T1,gradient_boosting,tg_hdl_ratio,473,0.662258,0.540444,0.121814,0.000215837,0.81905,0.782741,0.0363094,0.128179,0.0714418,0.00708152,0.136465,0.032,0.622245,0.00129502,2
T2,elastic_net,homa_ir,450,0.762323,0.592343,0.16998,7.74243e-08,0.87313,0.816259,0.056871,0.0255273,0.113952,0.0529234,0.181923,0.000999001,0.102109,4.64546e-07,3
T2,elastic_net,quicki,450,0.762323,0.666849,0.0954741,0.000679148,0.87313,0.816259,0.056871,0.0255273,0.113952,0.0529234,0.181923,0.000999001,0.102109,0.0013583,3
T2,elastic_net,matsuda_isi,436,0.758955,0.62393,0.135025,5.83415e-06,0.869568,0.83071,0.0388576,0.10733,0.0773416,0.0201049,0.1416,0.008,0.21466,1.75025e-05,4
T2,elastic_net,spise,460,0.763615,0.684864,0.078751,8.35312e-08,0.875596,0.848231,0.0273648,0.00765165,0.0496501,0.0220145,0.0757417,0.000999001,0.0382583,4.64546e-07,2
T2,elastic_net,tyg,460,0.763615,0.472395,0.29122,2.92637e-24,0.875596,0.717005,0.158591,3.85163e-11,0.286791,0.220698,0.352133,0.000999001,3.0813e-10,2.34109e-23,2
T2,elastic_net,tyg_bmi,460,0.763615,0.691623,0.0719917,1.78043e-07,0.875596,0.829614,0.045982,0.000277287,0.078243,0.0467188,0.109717,0.000999001,0.00166372,7.12171e-07,2
T2,elastic_net,mets_ir,460,0.763615,0.753025,0.01059,0.109509,0.875596,0.870521,0.00507511,0.405789,0.0113801,-0.00430978,0.0273345,0.17,0.405789,0.109509,2
T2,elastic_net,tg_hdl_ratio,460,0.763615,0.538294,0.225321,1.40061e-19,0.875596,0.780419,0.0951774,5.18867e-07,0.189689,0.142234,0.244742,0.000999001,3.63207e-06,9.80429e-19,2
T2,symbolic,homa_ir,450,0.762694,0.592343,0.170351,4.29773e-08,0.8701,0.816259,0.0538415,0.0326054,0.112649,0.0544841,0.178657,0.000999001,0.163027,2.57864e-07,3
T2,symbolic,quicki,450,0.762694,0.666849,0.0958456,0.000571405,0.8701,0.816259,0.0538415,0.0326054,0.112649,0.0544841,0.178657,0.000999001,0.163027,0.00114281,3
T2,symbolic,matsuda_isi,436,0.759702,0.62393,0.135772,5.40117e-06,0.866678,0.83071,0.0359678,0.132236,0.0768801,0.0233663,0.13929,0.006,0.264473,1.62035e-05,4
T2,symbolic,spise,460,0.764254,0.684864,0.0793899,1.16816e-06,0.872459,0.848231,0.0242279,0.0356098,0.0484093,0.0165945,0.0791611,0.002,0.163027,4.67263e-06,2
T2,symbolic,tyg,460,0.764254,0.472395,0.291859,5.44767e-24,0.872459,0.717005,0.155454,1.96861e-10,0.28555,0.215648,0.354351,0.000999001,1.57488e-09,4.35813e-23,2
T2,symbolic,tyg_bmi,460,0.764254,0.691623,0.0726306,8.22577e-07,0.872459,0.829614,0.0428451,0.00141731,0.0770022,0.0409445,0.111912,0.000999001,0.00850389,4.11288e-06,2
T2,symbolic,mets_ir,460,0.764254,0.753025,0.0112289,0.162882,0.872459,0.870521,0.00193823,0.804313,0.0101393,-0.011457,0.0306913,0.368,0.804313,0.162882,2
T2,symbolic,tg_hdl_ratio,460,0.764254,0.538294,0.22596,3.8916e-19,0.872459,0.780419,0.0920405,3.64461e-06,0.188448,0.137716,0.245367,0.000999001,2.55123e-05,2.72412e-18,2
T2,gradient_boosting,homa_ir,450,0.734821,0.592343,0.142478,1.3078e-05,0.859975,0.816259,0.0437163,0.0824407,0.0895261,0.0276321,0.157205,0.002,0.412203,7.84682e-05,3
T2,gradient_boosting,quicki,450,0.734821,0.666849,0.0679722,0.0210005,0.859975,0.816259,0.0437163,0.0824407,0.0895261,0.0276321,0.157205,0.002,0.412203,0.042001,3
T2,gradient_boosting,matsuda_isi,436,0.73268,0.62393,0.10875,0.000563299,0.85568,0.83071,0.0249698,0.297365,0.0532971,-0.00452623,0.117502,0.07,0.892096,0.0028165,4
T2,gradient_boosting,spise,460,0.735045,0.684864,0.0501811,0.00455057,0.861569,0.848231,0.0133381,0.305197,0.0238516,-0.00415807,0.0552828,0.098,0.892096,0.0182023,2
T2,gradient_boosting,tyg,460,0.735045,0.472395,0.26265,8.99261e-19,0.861569,0.717005,0.144564,8.41219e-09,0.260992,0.195963,0.329321,0.000999001,6.72975e-08,7.19409e-18,2
T2,gradient_boosting,tyg_bmi,460,0.735045,0.691623,0.0434218,0.00762506,0.861569,0.829614,0.0319553,0.0331239,0.0524444,0.0184987,0.0871193,0.000999001,0.198743,0.0228752,2
T2,gradient_boosting,mets_ir,460,0.735045,0.753025,-0.0179799,0.0884331,0.861569,0.870521,-0.00895157,0.36027,-0.0144184,-0.0362767,0.00852613,0.222,0.892096,0.0884331,2
T2,gradient_boosting,tg_hdl_ratio,460,0.735045,0.538294,0.196751,6.43021e-14,0.861569,0.780419,0.0811507,5.48602e-05,0.16389,0.113834,0.215848,0.000999001,0.000384021,4.50115e-13,2
T3,elastic_net,homa_ir,450,0.837429,0.592343,0.245086,1.93547e-28,0.916288,0.816259,0.100029,1.11738e-08,0.187407,0.137598,0.237392,0.000999001,6.70427e-08,1.16128e-27,3
T3,elastic_net,quicki,450,0.837429,0.666849,0.17058,5.70997e-21,0.916288,0.816259,0.100029,1.11738e-08,0.187407,0.137598,0.237392,0.000999001,6.70427e-08,2.28399e-20,3
T3,elastic_net,matsuda_isi,436,0.836377,0.62393,0.212447,1.01703e-23,0.91269,0.83071,0.0819796,3.40668e-07,0.152125,0.111508,0.197343,0.000999001,1.36133e-06,5.08515e-23,4
T3,elastic_net,spise,450,0.837429,0.683162,0.154266,2.35723e-20,0.916288,0.844136,0.0721518,6.82621e-06,0.124155,0.0860464,0.164164,0.000999001,1.36524e-05,7.07169e-20,2
T3,elastic_net,tyg,450,0.837429,0.467284,0.370144,1.28403e-39,0.916288,0.71425,0.202038,2.43892e-14,0.362919,0.292491,0.435513,0.000999001,1.95113e-13,1.02722e-38,2
T3,elastic_net,tyg_bmi,450,0.837429,0.687496,0.149932,1.59348e-19,0.916288,0.825135,0.0911531,3.40333e-07,0.153631,0.11117,0.198186,0.000999001,1.36133e-06,3.18695e-19,2
T3,elastic_net,mets_ir,450,0.837429,0.751319,0.0861098,7.30469e-12,0.916288,0.86723,0.0490579,0.000213001,0.0843227,0.0530207,0.118041,0.000999001,0.000213001,7.30469e-12,2
T3,elastic_net,tg_hdl_ratio,450,0.837429,0.534888,0.302541,7.50939e-34,0.916288,0.778044,0.138244,3.51634e-10,0.262205,0.200994,0.324335,0.000999001,2.46144e-09,5.25657e-33,2
T3,symbolic,homa_ir,450,0.829656,0.592343,0.237313,3.00049e-26,0.908847,0.816259,0.0925882,1.53496e-07,0.181697,0.133897,0.229349,0.000999001,9.20976e-07,1.8003e-25,3
T3,symbolic,quicki,450,0.829656,0.666849,0.162808,1.48016e-19,0.908847,0.816259,0.0925882,1.53496e-07,0.181697,0.133897,0.229349,0.000999001,9.20976e-07,5.92065e-19,3
T3,symbolic,matsuda_isi,436,0.829816,0.62393,0.205886,2.93869e-22,0.904946,0.83071,0.0742362,5.8574e-06,0.147409,0.107479,0.192625,0.000999001,2.34296e-05,1.46935e-21,4
T3,symbolic,spise,450,0.829656,0.683162,0.146494,3.21138e-14,0.908847,0.844136,0.0647107,0.000289209,0.118445,0.0772917,0.162406,0.000999001,0.000578418,9.63415e-14,2
T3,symbolic,tyg,450,0.829656,0.467284,0.362372,2.89726e-33,0.908847,0.71425,0.194597,2.29411e-12,0.357209,0.286334,0.434585,0.000999001,1.83529e-11,2.31781e-32,2
T3,symbolic,tyg_bmi,450,0.829656,0.687496,0.14216,1.67106e-13,0.908847,0.825135,0.083712,2.61202e-05,0.147921,0.1005,0.196485,0.000999001,7.83605e-05,3.34212e-13,2
T3,symbolic,mets_ir,450,0.829656,0.751319,0.0783373,9.27616e-08,0.908847,0.86723,0.0416168,0.00483434,0.0786128,0.0448298,0.114757,0.000999001,0.00483434,9.27616e-08,2
T3,symbolic,tg_hdl_ratio,450,0.829656,0.534888,0.294768,7.16925e-30,0.908847,0.778044,0.130803,6.91388e-09,0.256495,0.197191,0.319859,0.000999001,4.83971e-08,5.01847e-29,2
T3,gradient_boosting,homa_ir,450,0.796407,0.592343,0.204064,3.95473e-16,0.900024,0.816259,0.0837652,3.66163e-06,0.155879,0.105499,0.207068,0.000999001,2.19698e-05,2.37284e-15,3
T3,gradient_boosting,quicki,450,0.796407,0.666849,0.129558,2.33516e-10,0.900024,0.816259,0.0837652,3.66163e-06,0.155879,0.105499,0.207068,0.000999001,2.19698e-05,9.34063e-10,3
T3,gradient_boosting,matsuda_isi,436,0.796553,0.62393,0.172624,3.01528e-13,0.896333,0.83071,0.065623,8.49944e-05,0.121343,0.0807353,0.167286,0.000999001,0.000265275,1.50764e-12,4
T3,gradient_boosting,spise,450,0.796407,0.683162,0.113244,5.2609e-09,0.900024,0.844136,0.0558877,0.00106339,0.0926264,0.052656,0.135192,0.000999001,0.00212677,1.05218e-08,2
T3,gradient_boosting,tyg,450,0.796407,0.467284,0.329122,2.04822e-28,0.900024,0.71425,0.185774,7.2952e-12,0.331391,0.258971,0.405744,0.000999001,5.83616e-11,1.63858e-27,2
T3,gradient_boosting,tyg_bmi,450,0.796407,0.687496,0.10891,2.86015e-09,0.900024,0.825135,0.074889,6.63188e-05,0.122103,0.0795196,0.168271,0.000999001,0.000265275,8.58046e-09,2
T3,gradient_boosting,mets_ir,450,0.796407,0.751319,0.0450879,0.00190877,0.900024,0.86723,0.0327939,0.0221569,0.0527946,0.0200519,0.0880994,0.002,0.0221569,0.00190877,2
T3,gradient_boosting,tg_hdl_ratio,450,0.796407,0.534888,0.261519,1.56121e-22,0.900024,0.778044,0.12198,7.09224e-08,0.230677,0.168599,0.29181,0.000999001,4.96457e-07,1.09285e-21,2
T4,elastic_net,homa_ir,436,0.839286,0.592052,0.247234,1.16921e-28,0.91297,0.810594,0.102376,2.16581e-08,0.186185,0.141686,0.237088,0.000999001,1.29948e-07,7.01528e-28,3
T4,elastic_net,quicki,436,0.839286,0.669625,0.169661,1.15364e-20,0.91297,0.810594,0.102376,2.16581e-08,0.186185,0.141686,0.237088,0.000999001,1.29948e-07,4.61457e-20,3
T4,elastic_net,matsuda_isi,436,0.839286,0.62393,0.215356,8.13743e-25,0.91297,0.83071,0.0822602,3.99884e-07,0.152332,0.113188,0.196316,0.000999001,1.59954e-06,4.06872e-24,4
T4,elastic_net,spise,436,0.839286,0.679732,0.159554,2.54533e-20,0.91297,0.840361,0.0726089,1.51563e-05,0.12636,0.0860115,0.172622,0.000999001,3.03126e-05,7.636e-20,2
T4,elastic_net,tyg,436,0.839286,0.469808,0.369478,2.67874e-38,0.91297,0.713731,0.19924,2.13864e-13,0.358689,0.290091,0.444716,0.000999001,1.71092e-12,2.14299e-37,2
T4,elastic_net,tyg_bmi,436,0.839286,0.685436,0.15385,1.25171e-19,0.91297,0.82176,0.0912101,1.06406e-06,0.154962,0.112468,0.204283,0.000999001,3.19218e-06,2.50342e-19,2
T4,elastic_net,mets_ir,436,0.839286,0.747844,0.0914412,1.96852e-12,0.91297,0.863115,0.0498555,0.000311059,0.0865974,0.053817,0.125593,0.000999001,0.000311059,1.96852e-12,2
T4,elastic_net,tg_hdl_ratio,436,0.839286,0.532327,0.306959,2.67362e-33,0.91297,0.774823,0.138148,8.51358e-10,0.262817,0.207359,0.327718,0.000999001,5.95951e-09,1.87153e-32,2
T4,symbolic,homa_ir,436,0.827882,0.592052,0.23583,1.51127e-25,0.906938,0.810594,0.0963443,3.4662e-07,0.176984,0.13174,0.224427,0.000999001,2.07972e-06,9.06764e-25,3
T4,symbolic,quicki,436,0.827882,0.669625,0.158257,1.06763e-17,0.906938,0.810594,0.0963443,3.4662e-07,0.176984,0.13174,0.224427,0.000999001,2.07972e-06,4.27051e-17,3
T4,symbolic,matsuda_isi,436,0.827882,0.62393,0.203952,1.20882e-20,0.906938,0.83071,0.0762282,1.20574e-05,0.143131,0.102831,0.18592,0.000999001,4.82297e-05,6.04409e-20,4
T4,symbolic,spise,436,0.827882,0.679732,0.14815,1.28892e-13,0.906938,0.840361,0.0665769,0.000395543,0.117159,0.0685758,0.169324,0.000999001,0.000791085,3.86676e-13,2
T4,symbolic,tyg,436,0.827882,0.469808,0.358075,1.93453e-31,0.906938,0.713731,0.193208,9.33051e-12,0.349488,0.276604,0.437119,0.000999001,7.46441e-11,1.54763e-30,2
T4,symbolic,tyg_bmi,436,0.827882,0.685436,0.142446,1.90953e-12,0.906938,0.82176,0.085178,5.13011e-05,0.145761,0.094433,0.201456,0.000999001,0.000153903,3.81907e-12,2
T4,symbolic,mets_ir,436,0.827882,0.747844,0.0800378,2.21221e-07,0.906938,0.863115,0.0438235,0.00495428,0.0773965,0.0374354,0.120389,0.000999001,0.00495428,2.21221e-07,2
T4,symbolic,tg_hdl_ratio,436,0.827882,0.532327,0.295556,3.23978e-29,0.906938,0.774823,0.132116,7.11475e-09,0.253617,0.194375,0.322956,0.000999001,4.98032e-08,2.26785e-28,2
T4,gradient_boosting,homa_ir,436,0.810852,0.592052,0.2188,4.29664e-19,0.906293,0.810594,0.095699,5.3019e-07,0.165584,0.117862,0.218591,0.000999001,3.18114e-06,2.57798e-18,3
T4,gradient_boosting,quicki,436,0.810852,0.669625,0.141227,2.17348e-12,0.906293,0.810594,0.095699,5.3019e-07,0.165584,0.117862,0.218591,0.000999001,3.18114e-06,8.69392e-12,3
T4,gradient_boosting,matsuda_isi,436,0.810852,0.62393,0.186922,3.30909e-16,0.906293,0.83071,0.0755829,7.76835e-06,0.131731,0.0914547,0.176271,0.000999001,3.10734e-05,1.65455e-15,4
T4,gradient_boosting,spise,436,0.810852,0.679732,0.13112,1.75838e-11,0.906293,0.840361,0.0659316,0.000152452,0.105759,0.0649491,0.153306,0.000999001,0.000304905,5.27513e-11,2
T4,gradient_boosting,tyg,436,0.810852,0.469808,0.341044,1.12606e-30,0.906293,0.713731,0.192562,1.52736e-12,0.338088,0.269317,0.421991,0.000999001,1.22189e-11,9.00851e-30,2
T4,gradient_boosting,tyg_bmi,436,0.810852,0.685436,0.125416,1.89366e-11,0.906293,0.82176,0.0845327,9.78579e-06,0.134361,0.0915023,0.184997,0.000999001,3.10734e-05,5.27513e-11,2
T4,gradient_boosting,mets_ir,436,0.810852,0.747844,0.0630073,2.99635e-05,0.906293,0.863115,0.0431782,0.00319777,0.0659965,0.0306218,0.105034,0.000999001,0.00319777,2.99635e-05,2
T4,gradient_boosting,tg_hdl_ratio,436,0.810852,0.532327,0.278525,4.77942e-25,0.906293,0.774823,0.13147,6.90372e-09,0.242217,0.185826,0.309862,0.000999001,4.8326e-08,3.3456e-24,2
""", 'tables/performance.csv': """\
tier,subject,kind,n,n_events,pearson,pearson_ci_low,pearson_ci_high,spearman,spearman_ci_low,spearman_ci_high,auc,auc_ci_low,auc_ci_high,auc_delong_ci_low,auc_delong_ci_high,rmse,rmse_ci_low,rmse_ci_high,r2,r2_ci_low,r2_ci_high,orientation,cal_slope,cal_intercept,citl,ba_bias,ba_loa_low,ba_loa_high,ba_slope,best_exportable
T1,elastic_net,model,493,124,0.690951,0.647459,0.732354,0.675867,0.624704,0.72161,0.830088,0.791277,0.865539,0.791285,0.868891,1.31173,1.23396,1.39118,0.477364,0.415123,0.532455,,1.00935,-0.0709575,0.00543158,-0.00543158,-2.57897,2.56811,-0.440152,False
T1,symbolic,model,493,124,0.69651,0.652926,0.737723,0.684377,0.633992,0.729494,0.835683,0.796565,0.870474,0.797571,0.873795,1.30197,1.2252,1.38136,0.485117,0.422255,0.542412,,0.995991,0.030721,-0.00205576,0.00205576,-2.55235,2.55646,-0.414876,True
T1,gradient_boosting,model,493,124,0.66468,0.617779,0.709343,0.637504,0.57835,0.690661,0.818297,0.776952,0.855424,0.778464,0.85813,1.35772,1.27825,1.43465,0.440077,0.370712,0.499146,,0.941318,0.483424,0.00406774,-0.00406774,-2.66784,2.65971,-0.411443,False
T1,homa_ir,index,483,122,0.593159,0.547425,0.643532,0.633288,0.570301,0.690696,0.816857,0.77415,0.853608,0.776312,0.857402,,,,,,,-1,,,,,,,,False
T1,quicki,index,483,122,0.65908,0.6036,0.708971,0.633288,0.570301,0.690696,0.816857,0.77415,0.853608,0.776312,0.857402,,,,,,,1,,,,,,,,False
T1,matsuda_isi,index,467,119,0.617057,0.569401,0.668962,0.676421,0.616516,0.725554,0.838767,0.798638,0.873998,0.800906,0.876627,,,,,,,1,,,,,,,,False
T1,spise,index,473,118,0.684916,0.643465,0.724072,0.702872,0.647246,0.75041,0.851826,0.812723,0.889455,0.814777,0.888876,,,,,,,1,,,,,,,,False
T1,tyg,index,482,122,0.474653,0.40353,0.54071,0.466241,0.391915,0.534847,0.721141,0.667964,0.770657,0.669275,0.773006,,,,,,,-1,,,,,,,,False
T1,tyg_bmi,index,482,122,0.692526,0.646918,0.73325,0.676063,0.619915,0.722405,0.832195,0.79162,0.872247,0.792146,0.872244,,,,,,,-1,,,,,,,,False
T1,mets_ir,index,473,118,0.752692,0.711465,0.788546,0.738711,0.689805,0.780995,0.871831,0.836357,0.905041,0.838334,0.905328,,,,,,,-1,,,,,,,,False
T1,tg_hdl_ratio,index,473,118,0.540444,0.471088,0.607416,0.559664,0.489862,0.626654,0.782741,0.73659,0.828268,0.736185,0.829296,,,,,,,-1,,,,,,,,False
T2,elastic_net,model,460,113,0.763615,0.726583,0.798479,0.747782,0.701727,0.78902,0.875596,0.836896,0.905005,0.841971,0.909221,1.15171,1.07784,1.22805,0.582095,0.525212,0.634151,,1.04339,-0.351223,0.00359983,-0.00359983,-2.26336,2.25616,-0.350041,False
T2,symbolic,model,460,113,0.764254,0.7268,0.799742,0.746541,0.700054,0.78587,0.872459,0.832742,0.902304,0.838149,0.906769,1.14899,1.0788,1.22229,0.584069,0.52668,0.636658,,0.995715,0.0312939,-0.00377509,0.00377509,-2.25064,2.25819,-0.297488,True
T2,gradient_boosting,model,460,113,0.735045,0.693926,0.774786,0.721983,0.671755,0.76651,0.861569,0.823973,0.892575,0.826994,0.896145,1.20829,1.13092,1.28509,0.540028,0.475609,0.59906,,0.980145,0.173587,0.0113944,-0.0113944,-2.38207,2.35928,-0.328419,False
T2,homa_ir,index,450,111,0.592343,0.533313,0.64624,0.63386,0.563122,0.689215,0.816259,0.769828,0.857145,0.774739,0.857779,,,,,,,-1,,,,,,,,False
T2,quicki,index,450,111,0.666849,0.604629,0.715943,0.63386,0.563122,0.689215,0.816259,0.769828,0.857145,0.774739,0.857779,,,,,,,1,,,,,,,,False
T2,matsuda_isi,index,436,109,0.62393,0.576411,0.670361,0.667177,0.602862,0.723108,0.83071,0.789819,0.870871,0.790576,0.870844,,,,,,,1,,,,,,,,False
T2,spise,index,460,113,0.684864,0.643747,0.725457,0.698132,0.641715,0.746107,0.848231,0.806173,0.882392,0.809761,0.886702,,,,,,,1,,,,,,,,False
T2,tyg,index,460,113,0.472395,0.392254,0.539091,0.460991,0.374863,0.533907,0.717005,0.660266,0.764925,0.663377,0.770634,,,,,,,-1,,,,,,,,False
T2,tyg_bmi,index,460,113,0.691623,0.642791,0.736631,0.669539,0.611463,0.721204,0.829614,0.785055,0.867037,0.788987,0.870242,,,,,,,-1,,,,,,,,False
T2,mets_ir,index,460,113,0.753025,0.711133,0.790322,0.736402,0.687148,0.778163,0.870521,0.832236,0.900621,0.835982,0.90506,,,,,,,-1,,,,,,,,False
T2,tg_hdl_ratio,index,460,113,0.538294,0.462836,0.603942,0.558093,0.483164,0.620673,0.780419,0.728325,0.823449,0.732784,0.828053,,,,,,,-1,,,,,,,,False
T3,elastic_net,model,450,111,0.837429,0.805058,0.864933,0.821267,0.778967,0.853975,0.916288,0.885828,0.941093,0.890166,0.94241,0.975421,0.903351,1.04805,0.700665,0.644403,0.744885,,1.03043,-0.243259,0.00562662,-0.00562662,-1.91951,1.90826,-0.224731,True
T3,symbolic,model,450,111,0.829656,0.796368,0.857638,0.815557,0.772971,0.848713,0.908847,0.877639,0.934411,0.881715,0.935979,0.996895,0.924512,1.07112,0.68734,0.629162,0.73305,,1.01304,-0.0532739,0.0527466,-0.0527466,-2.00606,1.90057,-0.217368,False
T3,gradient_boosting,model,450,111,0.796407,0.757386,0.82727,0.789739,0.745941,0.825649,0.900024,0.867786,0.929237,0.87064,0.929408,1.07853,1.00647,1.15532,0.634033,0.566211,0.682927,,0.986958,0.125986,0.0195101,-0.0195101,-2.13541,2.09639,-0.23761,False
T3,homa_ir,index,450,111,0.592343,0.540744,0.651148,0.63386,0.567462,0.690581,0.816259,0.774278,0.85795,0.774739,0.857779,,,,,,,-1,,,,,,,,False
T3,quicki,index,450,111,0.666849,0.609035,0.719731,0.63386,0.567462,0.690581,0.816259,0.774278,0.85795,0.774739,0.857779,,,,,,,1,,,,,,,,False
T3,matsuda_isi,index,436,109,0.62393,0.575384,0.673396,0.667177,0.607063,0.720408,0.83071,0.787556,0.867829,0.790576,0.870844,,,,,,,1,,,,,,,,False
T3,spise,index,450,111,0.683162,0.640223,0.720591,0.697112,0.64294,0.743589,0.844136,0.800081,0.881187,0.804893,0.883379,,,,,,,1,,,,,,,,False
T3,tyg,index,450,111,0.467284,0.38986,0.535591,0.458348,0.378262,0.53297,0.71425,0.659939,0.766443,0.659998,0.768502,,,,,,,-1,,,,,,,,False
T3,tyg_bmi,index,450,111,0.687496,0.638242,0.730498,0.667636,0.608849,0.717877,0.825135,0.778826,0.865031,0.78371,0.86656,,,,,,,-1,,,,,,,,False
T3,mets_ir,index,450,111,0.751319,0.707667,0.78786,0.736944,0.687187,0.778761,0.86723,0.826782,0.900693,0.831981,0.902479,,,,,,,-1,,,,,,,,False
T3,tg_hdl_ratio,index,450,111,0.534888,0.465799,0.597655,0.559062,0.487114,0.622667,0.778044,0.727513,0.822078,0.729813,0.826275,,,,,,,-1,,,,,,,,False
T4,elastic_net,model,436,109,0.839286,0.807437,0.867178,0.819508,0.776868,0.852186,0.91297,0.884394,0.939797,0.885636,0.940304,0.97642,0.906741,1.04805,0.703329,0.648672,0.748109,,1.04034,-0.323166,0.00607596,-0.00607596,-1.92199,1.90983,-0.232394,True
T4,symbolic,model,436,109,0.827882,0.792358,0.858234,0.810308,0.767237,0.842718,0.906938,0.878699,0.935071,0.87831,0.935566,1.00717,0.931939,1.08515,0.684349,0.622717,0.734644,,0.99767,0.0766122,0.0577167,-0.0577167,-2.03076,1.91532,-0.203362,False
T4,gradient_boosting,model,436,109,0.810852,0.773542,0.842156,0.798908,0.755757,0.834387,0.906293,0.876843,0.933783,0.878165,0.934421,1.04963,0.972912,1.13243,0.657175,0.590518,0.706537,,0.999795,0.0330116,0.0313471,-0.0313471,-2.09003,2.02733,-0.230241,False
T4,homa_ir,index,436,109,0.592052,0.542863,0.650884,0.633323,0.5649,0.692329,0.810594,0.767434,0.852642,0.767934,0.853254,,,,,,,-1,,,,,,,,False
T4,quicki,index,436,109,0.669625,0.608241,0.720015,0.633323,0.5649,0.692329,0.810594,0.767434,0.852642,0.767934,0.853254,,,,,,,1,,,,,,,,False
T4,matsuda_isi,index,436,109,0.62393,0.579741,0.674612,0.667177,0.600906,0.721334,0.83071,0.790498,0.869108,0.790576,0.870844,,,,,,,1,,,,,,,,False
T4,spise,index,436,109,0.679732,0.635299,0.720452,0.693148,0.628762,0.742137,0.840361,0.796478,0.878694,0.800064,0.880659,,,,,,,1,,,,,,,,False
T4,tyg,index,436,109,0.469808,0.379714,0.539203,0.46082,0.367142,0.536252,0.713731,0.653345,0.765584,0.658719,0.768742,,,,,,,-1,,,,,,,,False
T4,tyg_bmi,index,436,109,0.685436,0.633924,0.732676,0.664547,0.598745,0.716624,0.82176,0.77533,0.861926,0.779293,0.864228,,,,,,,-1,,,,,,,,False
T4,mets_ir,index,436,109,0.747844,0.704256,0.786807,0.732911,0.679236,0.77689,0.863115,0.825963,0.89824,0.826791,0.899439,,,,,,,-1,,,,,,,,False
T4,tg_hdl_ratio,index,436,109,0.532327,0.458932,0.59537,0.556691,0.478926,0.615114,0.774823,0.719489,0.818955,0.725727,0.823918,,,,,,,-1,,,,,,,,False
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

**Status:** 15 addressed, 11 partly, 22 for the authors to complete, 4 not applicable (of 52 items). "Addressed" means this run produced the content, not that the reporting is adequate.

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
| 8a | Outcome | D;E | Outcome definition, how and when it was assessed, why it was chosen, consistency across groups | partly | report.md: Outcome | Outcome is the clamp M value; insulin resistance is defined as M < 6.969 mg/kg/min. How and when the clamp was done, and why this outcome, are the authors' to describe. |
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
| 14 | Fairness | D;E | Approaches used to address model fairness and why | partly | report.md: Equity check; tables/equity.csv | Performance of each tier's best model and of every comparator index is reported by sex and/or population label, with bootstrap CIs and a flag where a subgroup falls materially below the others. This is a descriptive screen: no fairness criterion is set, nothing is re-weighted or mitigated, and the authors must say why these subgroups matter. |
| 15 | Model output | D | The model's output, and the rationale and source of any classification threshold | addressed | report.md: Outcome | Output is a predicted M (unit stated). IR classification uses M < 6.969 mg/kg/min; a cut-off given by the user is taken as given, a sample quantile is data-dependent and said to be. |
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
| 23a | Model performance | D;E | Performance estimates with confidence intervals, including key subgroups | partly | report.md: Model performance by tier; Equity check; tables/performance.csv; tables/equity.csv | Estimates with bootstrap 95% CIs (1000 resamples; participants resampled, models not refitted). Subgroup performance by sex and/or population is in the equity check; other key subgroups (age, centre) are not. |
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
