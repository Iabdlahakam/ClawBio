"""Nested cross-validation: the test fold never reaches training, preprocessing or tuning."""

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


def _xy(n=150, seed=0):
    rng = np.random.default_rng(seed)
    X = pd.DataFrame({"BMI": rng.normal(27, 4, n), "HDL_C": rng.lognormal(3.9, .25, n),
                      "I0": rng.lognormal(2.2, .5, n), "AGE": rng.uniform(25, 65, n)},
                     index=[f"p{i}" for i in range(n)])
    y = pd.Series(1.5 + 2.2 * np.log(X.HDL_C) - 1.6 * np.log(X.I0) - 0.15 * X.BMI + rng.normal(0, .5, n), index=X.index)
    return X, y


def test_folds_partition_rows_and_keep_groups_whole(cv):
    folds = cv.make_folds(103, 5, seed=1)
    test_all = np.concatenate([t for _, t in folds])
    assert sorted(test_all) == list(range(103))
    for tr, te in folds:
        assert not set(tr) & set(te) and len(tr) + len(te) == 103
    groups = np.repeat(np.arange(30), 4)[:103]
    for tr, te in cv.make_folds(103, 5, seed=1, groups=groups):
        assert not set(groups[tr]) & set(groups[te])


def test_folds_are_deterministic_given_the_seed(cv):
    a = cv.make_folds(60, 4, seed=3)
    b = cv.make_folds(60, 4, seed=3)
    c = cv.make_folds(60, 4, seed=4)
    assert all((x[1] == y[1]).all() for x, y in zip(a, b))
    assert any(not (x[1] == y[1]).all() for x, y in zip(a, c))


class _Spy:
    """A method that records exactly which rows reach fit() and predict()."""
    name = "spy"
    exportable = False

    def __init__(self):
        self.fit_rows, self.predict_rows = [], []

    def fit(self, X, y, *, groups=None, seed=0, inner_folds=3):
        self.fit_rows.append(set(X.index))
        outer = self
        mean = float(np.mean(y))

        class F:
            def predict(self, Xn):
                outer.predict_rows.append(set(Xn.index))
                return np.full(len(Xn), mean)

            def describe(self):
                return {"mean": mean}
        return F()


def test_test_rows_are_never_passed_to_fit(cv):
    X, y = _xy()
    spy = _Spy()
    res = cv.nested_cv(spy, X, y, outer_folds=5, inner_folds=3, seed=0)
    assert len(spy.fit_rows) == 5
    for fit_rows, pred_rows in zip(spy.fit_rows, spy.predict_rows):
        assert not fit_rows & pred_rows
        assert len(fit_rows) + len(pred_rows) == len(X)
    assert set().union(*spy.predict_rows) == set(X.index)
    assert len(res.oof) == len(X) and np.isfinite(res.oof).all()
    # each prediction is the mean of ITS training fold, so it differs between folds and never equals the grand mean
    assert len(set(np.round(res.oof, 9))) == 5


@pytest.mark.parametrize("method_name", ["elastic_net", "symbolic", "gradient_boosting"])
def test_changing_test_fold_data_cannot_change_that_folds_model(cv, models, method_name):
    """Poison X and y of one outer test fold. Every fitted model, hyperparameter choice and training-row set of
    that fold must be bit-identical, because preprocessing, tuning and selection only ever see training rows."""
    X, y = _xy()
    method = models.METHODS[method_name]()
    base = cv.nested_cv(method, X, y, outer_folds=4, inner_folds=3, seed=11)
    folds = cv.make_folds(len(X), 4, seed=11)
    k = 2
    te = folds[k][1]
    Xp, yp = X.copy(), y.copy()
    Xp.iloc[te, :] = Xp.iloc[te, :] * 1000.0 + 77.0
    yp.iloc[te] = 1e6
    pois = cv.nested_cv(models.METHODS[method_name](), Xp, yp, outer_folds=4, inner_folds=3, seed=11)
    assert base.fold_descriptions[k] == pois.fold_descriptions[k]
    assert (base.train_idx[k] == pois.train_idx[k]).all()
    # sanity: the other folds trained on the poisoned rows, so the poison is visible there
    assert any(base.fold_descriptions[j] != pois.fold_descriptions[j] for j in range(4) if j != k)


def test_poisoning_test_outcomes_leaves_that_folds_predictions_unchanged(cv, models):
    X, y = _xy()
    base = cv.nested_cv(models.METHODS["elastic_net"](), X, y, outer_folds=4, inner_folds=3, seed=5)
    te = cv.make_folds(len(X), 4, seed=5)[1][1]
    yp = y.copy()
    yp.iloc[te] = -999.0
    pois = cv.nested_cv(models.METHODS["elastic_net"](), X, yp, outer_folds=4, inner_folds=3, seed=5)
    np.testing.assert_array_equal(base.oof[te], pois.oof[te])


def test_nested_cv_is_reproducible(cv, models):
    X, y = _xy(n=90)
    a = cv.nested_cv(models.METHODS["symbolic"](), X, y, outer_folds=3, inner_folds=3, seed=2)
    b = cv.nested_cv(models.METHODS["symbolic"](), X, y, outer_folds=3, inner_folds=3, seed=2)
    np.testing.assert_array_equal(a.oof, b.oof)


def test_outer_predictions_beat_the_training_mean_on_a_learnable_target(cv, models):
    X, y = _xy()
    for name in ("elastic_net", "symbolic", "gradient_boosting"):
        res = cv.nested_cv(models.METHODS[name](), X, y, outer_folds=4, inner_folds=3, seed=0)
        r2 = 1 - np.sum((y.to_numpy() - res.oof) ** 2) / np.sum((y.to_numpy() - y.mean()) ** 2)
        assert r2 > 0.5, (name, r2)


def test_too_few_rows_is_refused(cv, models):
    X, y = _xy(n=8)
    with pytest.raises(ValueError, match="rows"):
        cv.nested_cv(models.METHODS["elastic_net"](), X, y, outer_folds=5, inner_folds=3, seed=0)
