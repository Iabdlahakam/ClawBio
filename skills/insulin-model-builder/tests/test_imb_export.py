"""Exported scoring function: reproduces the model, validates inputs and units, refuses bad ones."""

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
import importlib.util
import json
import math

import numpy as np
import pandas as pd
import pytest


def _fit(models, n=250, seed=0):
    rng = np.random.default_rng(seed)
    X = pd.DataFrame({"BMI": rng.normal(27, 4, n).clip(18, 45), "HDL_C": rng.lognormal(3.9, .25, n),
                      "I0": rng.lognormal(2.2, .5, n), "SEX": rng.integers(0, 2, n).astype(float)},
                     index=[f"p{i}" for i in range(n)])
    y = 1.5 + 2.2 * np.log(X.HDL_C) - 1.6 * np.log(X.I0) - 0.15 * X.BMI + rng.normal(0, .5, n)
    return X, y.to_numpy()


def _meta(X):
    return {c: {"tier": {"BMI": 1, "SEX": 1, "HDL_C": 2, "I0": 3}[c], "custom": False} for c in X.columns}


def _standalone(path):
    spec = importlib.util.spec_from_file_location("exported_scoring_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("method_name", ["elastic_net", "symbolic"])
def test_exported_model_reproduces_the_fitted_model(models, export_mod, tmp_path, method_name):
    X, y = _fit(models)
    fitted = models.METHODS[method_name]().fit(X, y, seed=0, inner_folds=3)
    out = export_mod.export_model(fitted, tier=3, method=method_name, X=X, variables_meta=_meta(X), out_dir=tmp_path,
                                  outcome_unit="mg/kg/min", insulin_pmol_per_uU=6.945)
    assert (tmp_path / "imb_scoring.py").exists() and out["model_json"].exists()
    mod = _standalone(tmp_path / "imb_scoring.py")
    model = mod.load_model(out["model_json"])
    pred = fitted.predict(X)
    for i in (0, 5, 77, 200):
        r = X.iloc[i]
        rec = {"BMI": (float(r.BMI), "kg/m2"), "HDL_C": (float(r.HDL_C) / 38.67, "mmol/L"),
               "I0": (float(r.I0) * 6.945, "pmol/L"), "SEX": ("male" if r.SEX else "female", "category")}
        rec = {k: v for k, v in rec.items() if k in {x["name"] for x in model.spec["variables"]}}
        assert model.score(rec) == pytest.approx(pred[i], rel=1e-6)


def test_exported_spec_documents_ranges_units_and_provenance(models, export_mod, tmp_path):
    X, y = _fit(models)
    fitted = models.SymbolicMethod().fit(X, y, seed=0, inner_folds=3)
    out = export_mod.export_model(fitted, tier=3, method="symbolic", X=X, variables_meta=_meta(X), out_dir=tmp_path,
                                  outcome_unit="mg/kg/min", insulin_pmol_per_uU=6.945)
    spec = json.loads(out["model_json"].read_text())
    assert spec["schema"] == "insulin-model-builder/model/1" and spec["tier"] == 3
    assert spec["outcome"]["unit"] == "mg/kg/min" and "research" in spec["disclaimer"].lower()
    names = {v["name"] for v in spec["variables"]}
    used = set()
    for t in spec["terms"]:
        used |= {w for w in __import__("re").findall(r"[A-Za-z_][A-Za-z_0-9]*", t["expr"]) if w not in ("ln", "log", "log10", "sqrt", "exp")}
    assert names == used                                   # only variables the formula uses are demanded
    v = {x["name"]: x for x in spec["variables"]}
    assert v["BMI"]["train_min"] == pytest.approx(X.BMI.min()) and v["BMI"]["train_max"] == pytest.approx(X.BMI.max())
    assert "mmol/L" in v["HDL_C"]["accepted_units"] and spec["insulin_pmol_per_uU"] == 6.945


def test_exported_model_refuses_what_it_should(models, export_mod, tmp_path):
    X, y = _fit(models)
    fitted = models.SymbolicMethod().fit(X, y, seed=0, inner_folds=3)
    out = export_mod.export_model(fitted, tier=3, method="symbolic", X=X, variables_meta=_meta(X), out_dir=tmp_path,
                                  outcome_unit="mg/kg/min", insulin_pmol_per_uU=6.945)
    mod = _standalone(tmp_path / "imb_scoring.py")
    model = mod.load_model(out["model_json"])
    ok = {"BMI": (27.0, "kg/m2"), "HDL_C": (50.0, "mg/dL"), "I0": (9.0, "uU/mL"), "SEX": ("F", "category")}
    ok = {k: v for k, v in ok.items() if k in {x["name"] for x in model.spec["variables"]}}
    assert math.isfinite(model.score(ok))
    for k in ok:
        bad = {j: v for j, v in ok.items() if j != k}
        with pytest.raises(mod.ScoringError):
            model.score(bad)                                # missing
        if k != "SEX":
            with pytest.raises(mod.ScoringError):
                model.score({**ok, k: (float("nan"), ok[k][1])})
            with pytest.raises(mod.ScoringError):
                model.score({**ok, k: (ok[k][0], "furlongs")})
            with pytest.raises(mod.ScoringError):
                model.score({**ok, k: (-5.0, ok[k][1])})
            with pytest.raises(mod.ScoringError):
                model.score({**ok, k: (ok[k][0] * 1000, ok[k][1])})


def test_scoring_file_is_a_byte_copy_of_the_runtime_and_has_no_clawbio_import(runtime, models, export_mod, tmp_path):
    X, y = _fit(models, n=100)
    fitted = models.ElasticNetMethod().fit(X, y, seed=0, inner_folds=3)
    export_mod.export_model(fitted, tier=3, method="elastic_net", X=X, variables_meta=_meta(X), out_dir=tmp_path,
                            outcome_unit="mg/kg/min", insulin_pmol_per_uU=6.945)
    from pathlib import Path
    assert (tmp_path / "imb_scoring.py").read_bytes() == Path(runtime.__file__).read_bytes()
    assert "clawbio" not in (tmp_path / "imb_scoring.py").read_text().replace("ClawBio", "")


def test_gradient_boosting_cannot_be_exported(models, export_mod, tmp_path):
    X, y = _fit(models, n=100)
    fitted = models.GradientBoostingMethod().fit(X, y, seed=0, inner_folds=3)
    with pytest.raises(ValueError, match="export"):
        export_mod.export_model(fitted, tier=3, method="gradient_boosting", X=X, variables_meta=_meta(X), out_dir=tmp_path,
                                outcome_unit="mg/kg/min", insulin_pmol_per_uU=6.945)
