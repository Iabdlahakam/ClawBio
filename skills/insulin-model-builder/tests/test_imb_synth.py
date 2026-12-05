"""The synthetic demo dataset: deterministic, mixed units, a known planted formula."""

import importlib.util
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def load(name):
    path = SKILL_DIR / f"{name}.py"
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(path):
        return cached
    sys.path.insert(0, str(SKILL_DIR.parent.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
import json
import math

import numpy as np
import pandas as pd
import pytest


def test_generation_is_deterministic(synth, tmp_path):
    a = synth.write_demo_files(tmp_path / "a", n=120, seed=3)
    b = synth.write_demo_files(tmp_path / "b", n=120, seed=3)
    assert a[0].read_bytes() == b[0].read_bytes() and a[1].read_bytes() == b[1].read_bytes()
    c = synth.write_demo_files(tmp_path / "c", n=120, seed=4)
    assert a[0].read_bytes() != c[0].read_bytes()


def test_dataset_uses_non_canonical_units_and_loads_through_the_dictionary(synth, data_mod, demo_files):
    csv, dic, truth_path = demo_files
    raw = pd.read_csv(csv)
    d = pd.read_csv(dic).fillna("")
    units = dict(zip(d["variable"], d["unit"]))
    assert units["G0"] == "mmol/L" and units["I0"] == "pmol/L" and units["m_value"] == "umol/kg/min"
    ds = data_mod.load_dataset(csv, dic)
    assert 440 <= len(ds.frame) <= 500
    assert ds.frame["I0"].median() == pytest.approx(9.0, rel=0.25)       # pmol/L converted back to uU/mL
    assert ds.quality["variables"]["BMI"]["out_of_range"] >= 1           # planted entry errors are caught
    assert raw.isna().sum().sum() > 0


def test_planted_truth_is_the_formula_that_made_the_outcome(synth, data_mod, runtime, demo_files):
    csv, dic, truth_path = demo_files
    truth = json.loads(truth_path.read_text())
    ds = data_mod.load_dataset(csv, dic)
    f = ds.frame.dropna(subset=["BMI", "HDL_C", "I0", "M"])
    pred = truth["intercept"] + sum(t["coef"] * np.array([runtime.safe_eval(t["expr"], r) for r in f[["BMI", "HDL_C", "I0"]].to_dict("records")]) for t in truth["terms"])
    resid = f["M"].to_numpy() - pred
    assert abs(resid.mean()) < 0.15 and resid.std() == pytest.approx(truth["noise_sd"], rel=0.2)
    assert truth["tier"] == 3 and {t["expr"] for t in truth["terms"]} == {"ln(HDL_C)", "ln(I0)", "BMI"}
    assert truth["units"]["M"] == "mg/kg/min"


def test_distractors_are_correlated_with_the_drivers_but_do_not_enter_the_formula(synth, data_mod, demo_files):
    csv, dic, _ = demo_files
    ds = data_mod.load_dataset(csv, dic)
    f = ds.frame
    assert {"WAIST", "SBP", "AGE", "SEX", "LDL_C", "G0", "TG", "I60", "I120", "G120"} <= set(f.columns)
    assert abs(np.corrcoef(np.log(f.dropna(subset=["I0", "I120"]).I0), np.log(f.dropna(subset=["I0", "I120"]).I120))[0, 1]) > 0.5
    assert abs(f[["WAIST", "BMI"]].corr().iloc[0, 1]) > 0.6


def test_recovery_checker(synth):
    truth = {"intercept": 1.5, "terms": [{"coef": 2.2, "expr": "ln(HDL_C)"}, {"coef": -1.6, "expr": "ln(I0)"},
                                          {"coef": -0.15, "expr": "BMI"}]}
    good = {"intercept": 1.0, "terms": [{"coef": 2.4, "expr": "ln(HDL_C)"}, {"coef": -1.5, "expr": "ln(I0)"},
                                         {"coef": -0.14, "expr": "BMI"}]}
    r = synth.compare_recovery(truth, good)
    assert r["same_terms"] and r["recovered"] and r["max_rel_coef_error"] == pytest.approx(0.0909, abs=1e-3)
    bad = {"intercept": 1.0, "terms": good["terms"][:2]}
    r2 = synth.compare_recovery(truth, bad)
    assert not r2["recovered"] and r2["missing_terms"] == ["BMI"]
    wrong_coef = {"intercept": 1.5, "terms": [dict(t, coef=t["coef"] * 1.6) for t in truth["terms"]]}
    assert not synth.compare_recovery(truth, wrong_coef)["recovered"]
