"""Symbolic regression over a small grammar: planted formulas must come back out."""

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
from hypothesis import given, settings, strategies as st


def _data(n=400, seed=0):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        "BMI": rng.normal(27, 4.5, n).clip(16, 55),
        "HDL_C": rng.lognormal(np.log(52), 0.25, n),
        "TG": rng.lognormal(np.log(115), 0.45, n),
        "I0": rng.lognormal(np.log(9), 0.5, n),
        "G0": rng.normal(92, 9, n).clip(60, 140),
        "AGE": rng.uniform(25, 65, n),
        "SBP": rng.normal(122, 12, n),
        "SEX": rng.integers(0, 2, n).astype(float),
    })
    return d, rng


def test_recovers_a_planted_sum_of_log_and_linear_terms(symbolic):
    X, rng = _data()
    y = 1.5 + 2.2 * np.log(X.HDL_C) - 1.6 * np.log(X.I0) - 0.15 * X.BMI + rng.normal(0, 0.5, len(X))
    m = symbolic.SymbolicRegressor(max_terms=3).fit(X, y.to_numpy())
    exprs = {e for _, e in m.terms_}
    assert exprs == {"ln(HDL_C)", "ln(I0)", "BMI"}, exprs
    coef = {e: c for c, e in m.terms_}
    assert coef["ln(HDL_C)"] == pytest.approx(2.2, rel=0.2)
    assert coef["ln(I0)"] == pytest.approx(-1.6, rel=0.2)
    assert coef["BMI"] == pytest.approx(-0.15, rel=0.2)


def test_recovers_a_planted_ratio(symbolic):
    X, rng = _data(seed=1)
    y = 3.0 + 40.0 * X.HDL_C / X.TG + rng.normal(0, 0.3, len(X))
    m = symbolic.SymbolicRegressor(max_terms=1).fit(X, y.to_numpy())
    assert [e for _, e in m.terms_] == ["HDL_C/TG"]
    assert m.terms_[0][0] == pytest.approx(40.0, rel=0.05) and m.intercept_ == pytest.approx(3.0, abs=0.3)


def test_recovers_a_planted_power_law_in_log_target_mode(symbolic):
    """The SPISE-shaped structure y = 600 HDL^0.185 / (TG^0.2 BMI^1.338) is a straight line in log space."""
    X, rng = _data(seed=2)
    y = 600 * X.HDL_C ** 0.185 / (X.TG ** 0.2 * X.BMI ** 1.338) * np.exp(rng.normal(0, 0.03, len(X)))
    m = symbolic.SymbolicRegressor(max_terms=3, target="log").fit(X, y.to_numpy())
    coef = {e: c for c, e in m.terms_}
    assert set(coef) == {"ln(HDL_C)", "ln(TG)", "ln(BMI)"}
    assert coef["ln(HDL_C)"] == pytest.approx(0.185, abs=0.03)
    assert coef["ln(TG)"] == pytest.approx(-0.2, abs=0.03)
    assert coef["ln(BMI)"] == pytest.approx(-1.338, abs=0.05)
    assert np.exp(m.intercept_) == pytest.approx(600, rel=0.25)


def test_predict_equals_evaluating_the_printed_expression(symbolic, runtime):
    X, rng = _data(n=120, seed=3)
    y = 5 - 0.1 * X.BMI + 3 * X.HDL_C / X.TG + rng.normal(0, .2, len(X))
    m = symbolic.SymbolicRegressor(max_terms=3).fit(X, y.to_numpy())
    pred = m.predict(X)
    for i in (0, 7, 50):
        row = X.iloc[i].to_dict()
        manual = m.intercept_ + sum(c * runtime.safe_eval(e, row) for c, e in m.terms_)
        assert pred[i] == pytest.approx(manual, rel=1e-9)


def test_pure_noise_selects_no_more_than_one_term_via_inner_cv(symbolic):
    X, rng = _data(seed=4)
    y = rng.normal(8, 2.5, len(X))
    fitted = symbolic.SymbolicMethod().fit(X, y, seed=0, inner_folds=4)
    assert len(fitted.describe()["terms"]) <= 1


def test_inner_cv_finds_the_right_size(symbolic):
    X, rng = _data(seed=5)
    y = 1.5 + 2.2 * np.log(X.HDL_C) - 1.6 * np.log(X.I0) - 0.15 * X.BMI + rng.normal(0, 0.5, len(X))
    fitted = symbolic.SymbolicMethod().fit(X, y.to_numpy(), seed=0, inner_folds=4)
    assert {t["expr"] for t in fitted.describe()["terms"]} == {"ln(HDL_C)", "ln(I0)", "BMI"}


def test_constant_and_duplicate_columns_do_not_break_the_search(symbolic):
    X, rng = _data(n=100, seed=6)
    X["CONST"] = 5.0
    X["BMI2"] = X["BMI"]
    y = 0.3 * X.BMI + rng.normal(0, .2, 100)
    m = symbolic.SymbolicRegressor(max_terms=2).fit(X, y.to_numpy())
    assert np.isfinite(m.predict(X)).all()
    assert all("CONST" not in e for _, e in m.terms_)


@settings(deadline=None, max_examples=25)
@given(st.integers(0, 10_000))
def test_term_selection_does_not_depend_on_row_order(seed):
    sy = load("imb_symbolic")
    X, rng = _data(n=80, seed=seed % 50)
    y = (0.4 * X.BMI + 2 * np.log(X.I0) + rng.normal(0, .3, 80)).to_numpy()
    lib, names = sy.build_library(X)
    a = sy.select_terms(lib, y, 2)
    perm = np.random.default_rng(seed).permutation(80)
    b = sy.select_terms(lib[perm], y[perm], 2)
    assert sorted(names[i] for i in a) == sorted(names[i] for i in b)


def test_nonpositive_inputs_never_enter_log_or_inverse_terms(symbolic):
    X, _ = _data(n=60)
    X.loc[X.index[3], "G0"] = 0.0
    lib, names = symbolic.build_library(X)
    assert not any(n in ("ln(G0)", "1/G0") for n in names)
    assert np.isfinite(lib).all()
