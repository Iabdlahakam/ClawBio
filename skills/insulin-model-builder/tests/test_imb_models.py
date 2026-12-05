"""Elastic net and gradient boosting: structure, determinism and an exact printed formula."""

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
import numpy as np
import pandas as pd
import pytest


def _xy(n=300, seed=0):
    rng = np.random.default_rng(seed)
    X = pd.DataFrame({"BMI": rng.normal(27, 4, n), "HDL_C": rng.lognormal(3.9, .25, n),
                      "I0": rng.lognormal(2.2, .5, n), "AGE": rng.uniform(25, 65, n), "SBP": rng.normal(122, 12, n),
                      "SEX": rng.integers(0, 2, n).astype(float)})
    y = 1.5 + 2.2 * np.log(X.HDL_C) - 1.6 * np.log(X.I0) - 0.15 * X.BMI + rng.normal(0, .5, n)
    return X, y.to_numpy()


def test_elastic_net_is_sparse_and_finds_the_true_drivers(models):
    X, y = _xy()
    f = models.ElasticNetMethod().fit(X, y, seed=0, inner_folds=4)
    terms = {t["expr"]: t["coef"] for t in f.describe()["terms"]}
    assert terms["ln(I0)"] < -1.0 and terms["ln(HDL_C)"] > 0.5 and terms["BMI"] < -0.05
    assert "SBP" not in terms or abs(terms["SBP"]) < 0.02


def test_elastic_net_printed_formula_reproduces_predict_on_raw_inputs(models, runtime):
    X, y = _xy(n=150)
    f = models.ElasticNetMethod().fit(X, y, seed=0, inner_folds=3)
    d = f.describe()
    pred = f.predict(X)
    for i in (0, 11, 80):
        row = X.iloc[i].to_dict()
        manual = d["intercept"] + sum(t["coef"] * runtime.safe_eval(t["expr"], row) for t in d["terms"])
        assert pred[i] == pytest.approx(manual, rel=1e-8, abs=1e-8)


def test_elastic_net_ignores_order_of_columns(models):
    X, y = _xy(n=200)
    a = models.ElasticNetMethod().fit(X, y, seed=0, inner_folds=3).predict(X)
    b = models.ElasticNetMethod().fit(X[X.columns[::-1]], y, seed=0, inner_folds=3).predict(X[X.columns[::-1]])
    np.testing.assert_allclose(a, b, atol=1e-6)


def test_gradient_boosting_captures_an_interaction_a_linear_model_cannot(models):
    rng = np.random.default_rng(3)
    n = 500
    X = pd.DataFrame({"BMI": rng.normal(27, 4, n), "I0": rng.lognormal(2.2, .5, n), "AGE": rng.uniform(25, 65, n)})
    y = 8 - 0.02 * (X.BMI - 27) ** 2 * np.sign(X.I0 - 9) + rng.normal(0, .3, n)
    tr, te = np.arange(350), np.arange(350, 500)
    gb = models.GradientBoostingMethod().fit(X.iloc[tr], y.to_numpy()[tr], seed=0, inner_folds=3)
    en = models.ElasticNetMethod().fit(X.iloc[tr], y.to_numpy()[tr], seed=0, inner_folds=3)
    rmse = lambda p: float(np.sqrt(np.mean((p - y.to_numpy()[te]) ** 2)))  # noqa: E731
    assert rmse(gb.predict(X.iloc[te])) < 0.8 * rmse(en.predict(X.iloc[te]))


def test_gradient_boosting_is_not_exportable_and_others_are(models):
    assert models.GradientBoostingMethod.exportable is False
    assert models.ElasticNetMethod.exportable and models.SymbolicMethod.exportable


def test_methods_are_deterministic_given_a_seed(models):
    X, y = _xy(n=120)
    for name in ("elastic_net", "gradient_boosting", "symbolic"):
        a = models.METHODS[name]().fit(X, y, seed=4, inner_folds=3).predict(X)
        b = models.METHODS[name]().fit(X, y, seed=4, inner_folds=3).predict(X)
        np.testing.assert_array_equal(a, b)


def test_non_finite_training_data_is_refused(models):
    X, y = _xy(n=60)
    X.iloc[3, 0] = np.nan
    for name in ("elastic_net", "gradient_boosting", "symbolic"):
        with pytest.raises(ValueError, match="finite"):
            models.METHODS[name]().fit(X, y, seed=0, inner_folds=3)
