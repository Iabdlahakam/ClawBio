"""imb_synth.py: the synthetic demo cohort, with a known formula planted in the clamp M value.

Nothing here is real participant data. The cohort is built so that the builder has something checkable to find:

    M = 6.5 + 2.2 ln(HDL_C) - 1.6 ln(I0) - 0.15 BMI + e,      e ~ N(0, 0.6^2)
    (M in mg/kg/min, HDL-C in mg/dL, fasting insulin I0 in uU/mL, BMI in kg/m2)

A population label (pop_A about 70%, pop_B about 30%) tests the equity check. In pop_A the formula holds as written.
In pop_B the insulin term is weaker (-1.0 ln(I0) instead of -1.6) and the outcome is noisier (extra SD 0.8), so a model
fitted on everyone fits pop_B worse. Sex is also in the file, with no planted difference: the check should stay quiet
there. The label is a stand-in for ancestry, ethnicity or country and carries no biological claim.

Waist, triglycerides, glucose, LDL-C, blood pressure, age, sex and the OGTT samples are generated from the same latent
adiposity as the three drivers, so they correlate with M, but M never uses them: they are the distractors. The file is
written the way a study would store it (mmol/L, pmol/L, umol/kg/min, free-text "<0.3", blanks, two entry errors), so
the dictionary and unit conversion are exercised.

Public surface: PLANTED, generate, write_demo_files, compare_recovery
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

DEMO_SEED = 10        # chosen so the symbolic search recovers the planted formula at T3 under the default and the fast
                      # settings. Recovery is seed-sensitive (about half of seeds 1-40 recover it with the two populations
                      # mixed, and fewer than all without them): the search can swap ln(HDL_C) and ln(I0) for a ratio.
POP_B_SHARE = 0.30
POP_B_INSULIN_COEF = -1.0     # replaces the planted -1.6 on ln(I0) in pop_B
POP_B_EXTRA_NOISE_SD = 0.8
PLANTED = {"intercept": 6.5, "noise_sd": 0.6,
           "terms": [{"coef": 2.2, "expr": "ln(HDL_C)"}, {"coef": -1.6, "expr": "ln(I0)"}, {"coef": -0.15, "expr": "BMI"}]}
_INS = 6.945          # pmol/L per uU/mL, the runtime's default
_GLU, _TG, _CHOL, _M = 18.016, 88.57, 38.67, 0.18016


def generate(n: int = 500, seed: int = DEMO_SEED) -> pd.DataFrame:
    """Canonical-unit cohort (mg/dL, uU/mL, mg/kg/min) before it is converted to storage units."""
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 1, n)
    d = pd.DataFrame({"AGE": rng.uniform(25, 65, n).round(0), "SEX": rng.integers(0, 2, n)})
    d["BMI"] = 27 + 4.2 * z + rng.normal(0, 1.8, n)
    d["WAIST"] = 92 + 10 * z + rng.normal(0, 5, n)
    d["SBP"] = 118 + 3 * z + 0.2 * (d.AGE - 45) + rng.normal(0, 10, n)
    d["HDL_C"] = np.exp(np.log(52) - 0.10 * z + rng.normal(0, 0.28, n))
    d["TG"] = np.exp(np.log(115) + 0.30 * z + rng.normal(0, 0.35, n))
    d["LDL_C"] = 115 + 5 * z + rng.normal(0, 25, n)
    d["I0"] = np.exp(np.log(9) + 0.25 * z + rng.normal(0, 0.55, n))
    d["G0"] = (92 + 4 * z + 4 * np.log(d.I0 / 9) + rng.normal(0, 6, n)).clip(65, 140)
    d["G30"] = d.G0 + 45 + 6 * z + rng.normal(0, 15, n)
    d["G60"] = d.G0 + 40 + 8 * z + rng.normal(0, 20, n)
    d["G90"] = d.G0 + 20 + 6 * z + rng.normal(0, 20, n)
    d["G120"] = d.G0 + 12 + 5 * z + rng.normal(0, 18, n)
    for t, shift, zl, sd in ((30, 0.9, 0.1, 0.35), (60, 1.0, 0.2, 0.40), (90, 0.85, 0.2, 0.45), (120, 0.7, 0.25, 0.50)):
        d[f"I{t}"] = d.I0 * np.exp(shift + zl * z + rng.normal(0, sd, n))
    drivers = sum(t["coef"] * np.log(d[t["expr"][3:-1]]) if t["expr"].startswith("ln(") else t["coef"] * d[t["expr"]]
                  for t in PLANTED["terms"])
    d["M"] = PLANTED["intercept"] + drivers + rng.normal(0, PLANTED["noise_sd"], n)
    # population label from its own stream, so every column above is unchanged by it
    prng = np.random.default_rng(seed + 2)
    is_b = prng.random(n) < POP_B_SHARE
    d["POP"] = np.where(is_b, "pop_B", "pop_A")
    planted_ins = next(t["coef"] for t in PLANTED["terms"] if t["expr"] == "ln(I0)")
    d["M"] = d["M"] + np.where(is_b, (POP_B_INSULIN_COEF - planted_ins) * np.log(d.I0) + prng.normal(0, POP_B_EXTRA_NOISE_SD, n), 0.0)
    return d


def write_demo_files(out_dir, n: int = 500, seed: int = DEMO_SEED) -> tuple[Path, Path, Path]:
    """Write demo_clamp.csv, demo_dictionary.csv and demo_planted_truth.json; returns the three paths."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    d = generate(n, seed)
    rng = np.random.default_rng(seed + 1)
    s = pd.DataFrame({
        "participant": [f"S{i + 1:04d}" for i in range(n)],
        "site": rng.choice(["A", "B", "C"], n),                                   # present in the file, not in the dictionary
        "M_umol_kg_min": (d.M / _M).round(2),
        "age_y": d.AGE.astype(int), "population": d.POP, "sex": np.where(d.SEX == 1, "M", "F"),
        "bmi": d.BMI.round(1), "waist_cm": d.WAIST.round(0), "sbp": d.SBP.round(0),
        "glucose_mmol": (d.G0 / _GLU).round(2), "tg_mmol": (d.TG / _TG).round(2),
        "hdl_mmol": (d.HDL_C / _CHOL).round(2), "ldl_mmol": (d.LDL_C / _CHOL).round(2),
        "ins_pmol": (d.I0 * _INS).round(1),
    })
    for t in (30, 60, 90, 120):
        s[f"glu{t}_mmol"] = (d[f"G{t}"] / _GLU).round(2)
        s[f"ins{t}_pmol"] = (d[f"I{t}"] * _INS).round(1)
    s = s.astype({c: object for c in s.columns if c not in ("participant", "site", "sex", "population")})
    for col in ("tg_mmol", "hdl_mmol", "ins_pmol", "glu120_mmol", "ins120_pmol", "ldl_mmol"):   # ~2% blanks, as in a real file
        s.loc[rng.random(n) < 0.02, col] = ""
    s.loc[rng.choice(n, 4, replace=False), "M_umol_kg_min"] = ""                  # no outcome: row is dropped
    s.loc[3, "bmi"] = 2.7                                                         # decimal-point slip
    s.loc[11, "bmi"] = 270.0                                                      # units slip
    s.loc[20, "tg_mmol"] = "<0.3"                                                 # below detection limit, free text
    csv = out / "demo_clamp.csv"
    s.to_csv(csv, index=False)

    def row(col, var, unit, desc=""):
        return (col, var, unit, "", "", "", desc)

    rows = [row("participant", "id", "", "participant code"),
            row("M_umol_kg_min", "m_value", "umol/kg/min", "steady-state clamp M value (synthetic)"),
            row("age_y", "AGE", "years"),
            row("population", "population", "category", "synthetic population label, used only by the equity check"),
            row("sex", "SEX", "category", "F or M"),
            row("bmi", "BMI", "kg/m2"), row("waist_cm", "WAIST", "cm"), row("sbp", "SBP", "mmHg"),
            row("glucose_mmol", "G0", "mmol/L", "fasting plasma glucose"),
            row("tg_mmol", "TG", "mmol/L", "fasting triglycerides"),
            row("hdl_mmol", "HDL_C", "mmol/L"), row("ldl_mmol", "LDL_C", "mmol/L"),
            row("ins_pmol", "I0", "pmol/L", "fasting insulin")]
    for t in (30, 60, 90, 120):
        rows.append(row(f"glu{t}_mmol", f"G{t}", "mmol/L", f"OGTT glucose {t} min"))
        rows.append(row(f"ins{t}_pmol", f"I{t}", "pmol/L", f"OGTT insulin {t} min"))
    dic = out / "demo_dictionary.csv"
    pd.DataFrame(rows, columns=["column", "variable", "unit", "tier", "min", "max", "description"]).to_csv(dic, index=False)

    truth = {"description": "Formula planted in the synthetic clamp M value. Everything else in the file is a distractor.",
             "intercept": PLANTED["intercept"], "terms": PLANTED["terms"], "noise_sd": PLANTED["noise_sd"], "tier": 3,
             "units": {"M": "mg/kg/min", "HDL_C": "mg/dL", "I0": "uU/mL", "BMI": "kg/m2"}, "seed": seed, "n": n,
             "population_effect": {
                 "reference": "pop_A", "differs": "pop_B", "pop_B_share": POP_B_SHARE,
                 "pop_B_insulin_coef": POP_B_INSULIN_COEF, "pop_B_extra_noise_sd": POP_B_EXTRA_NOISE_SD,
                 "description": "The formula above is exact in pop_A. In pop_B the ln(I0) coefficient is weaker and the "
                                "noise is larger. Sex has no planted effect."}}
    tp = out / "demo_planted_truth.json"
    tp.write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")
    return csv, dic, tp


def compare_recovery(truth: dict, model: dict, *, rel_tol: float = 0.2) -> dict:
    """Did the fitted formula recover the planted one? Same set of terms, same form (no log target) and every
    coefficient within rel_tol of the truth. The intercept is reported, not judged: it trades off against the terms."""
    t = {x["expr"]: x["coef"] for x in truth["terms"]}
    m = {x["expr"]: x["coef"] for x in model.get("terms", [])}
    missing, extra = sorted(set(t) - set(m)), sorted(set(m) - set(t))
    same = not missing and not extra
    errs = {e: abs(m[e] - c) / abs(c) for e, c in t.items() if e in m}
    worst = max(errs.values()) if errs else None
    form_ok = model.get("target_transform", "identity") == "identity"
    return {"same_terms": same, "missing_terms": missing, "extra_terms": extra,
            "max_rel_coef_error": worst, "coef_rel_errors": {k: round(v, 4) for k, v in errs.items()},
            "intercept_error": float(model.get("intercept", float("nan")) - truth["intercept"]),
            "recovered": bool(same and form_ok and worst is not None and worst <= rel_tol)}
