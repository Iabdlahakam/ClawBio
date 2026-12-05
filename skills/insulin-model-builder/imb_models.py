"""imb_models.py: the three method families behind one `fit(X, y, ...)` API.

    elastic_net         sparse linear model on x and ln(x) features; exportable as a printed formula
    symbolic            short closed-form formula (imb_symbolic); exportable
    gradient_boosting   performance ceiling only; not exportable (an ensemble of trees is not a formula)

Every `fit` tunes its hyperparameters by inner cross-validation on the rows it is given and on nothing else, which is
what makes the outer loop of the nested cross-validation honest (imb_cv, and the leakage tests).

Public surface: ElasticNetMethod, GradientBoostingMethod, SymbolicMethod, METHODS, METHOD_LABELS
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import ElasticNetCV
from threadpoolctl import threadpool_limits

_HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(_HERE / f"{name}.py"):
        return cached
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


imb_folds = _sibling("imb_folds")
imb_symbolic = _sibling("imb_symbolic")
SymbolicMethod = imb_symbolic.SymbolicMethod

METHOD_LABELS = {"elastic_net": "elastic net (sparse linear)", "symbolic": "symbolic regression (closed form)",
                 "gradient_boosting": "gradient boosting (ceiling)"}


def _require_finite(X: pd.DataFrame, y) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if not np.isfinite(X.to_numpy(dtype=float)).all() or not np.isfinite(y).all():
        raise ValueError("training data must be finite: remove or impute missing values before fitting")
    return y


def _features(X: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    """x for every column, ln(x) for continuous columns that are positive throughout. Columns are taken in sorted
    order so the fit does not depend on how the caller ordered them."""
    mats, names = [], []
    for c in sorted(X.columns):
        v = X[c].to_numpy(dtype=float)
        if np.std(v) < 1e-12:
            continue
        mats.append(v)
        names.append(c)
        if len(np.unique(v)) > 2 and (v > 0).all():
            mats.append(np.log(v))
            names.append(f"ln({c})")
    return (np.column_stack(mats) if mats else np.empty((len(X), 0))), names


class FittedLinear:
    def __init__(self, intercept: float, terms: list[tuple[float, str]], info: dict):
        self.intercept, self.terms, self.info = intercept, terms, info

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        out = np.full(len(X), self.intercept, dtype=float)
        for c, e in self.terms:
            out = out + c * imb_symbolic.eval_expr(e, X)
        return out

    def describe(self) -> dict:
        body = f"{self.intercept:.6g}" + "".join(f" {'+' if c >= 0 else '-'} {abs(c):.6g}*{e}" for c, e in self.terms)
        return {"method": "elastic_net", "target_transform": "identity", "intercept": float(self.intercept),
                "terms": [{"coef": float(c), "expr": e} for c, e in self.terms], "formula": body, **self.info}


class ElasticNetMethod:
    name = "elastic_net"
    exportable = True
    L1_RATIOS = (0.2, 0.5, 0.8, 0.95, 1.0)

    def fit(self, X: pd.DataFrame, y, *, groups=None, seed: int = 0, inner_folds: int = 3) -> FittedLinear:
        y = _require_finite(X, y)
        F, names = _features(X)
        if F.shape[1] == 0:
            return FittedLinear(float(y.mean()), [], {"alpha": None, "l1_ratio": None, "n_features": 0})
        mu, sd = F.mean(axis=0), F.std(axis=0)
        Z = (F - mu) / sd
        folds = imb_folds.make_folds(len(y), inner_folds, seed, groups)
        enet = ElasticNetCV(l1_ratio=list(self.L1_RATIOS), alphas=60, cv=folds, max_iter=50_000, tol=1e-6,
                            random_state=seed, selection="cyclic").fit(Z, y)
        coef = enet.coef_ / sd
        intercept = float(enet.intercept_ - coef @ mu)
        terms = [(float(c), n) for c, n in zip(coef, names) if abs(c) > 1e-10]
        return FittedLinear(intercept, terms, {"alpha": float(enet.alpha_), "l1_ratio": float(enet.l1_ratio_),
                                               "n_features": len(names), "n_nonzero": len(terms),
                                               "inner_folds": inner_folds})


class FittedBoosting:
    def __init__(self, model, columns: list[str], info: dict):
        self.model, self.columns, self.info = model, columns, info

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict(X[self.columns].to_numpy(dtype=float))

    def describe(self) -> dict:
        return {"method": "gradient_boosting", **self.info}


class GradientBoostingMethod:
    name = "gradient_boosting"
    exportable = False
    GRID = [{"max_depth": d, "learning_rate": lr} for d in (2, 3) for lr in (0.05, 0.1)]

    def _make(self, params: dict, n: int, seed: int):
        return HistGradientBoostingRegressor(max_iter=150, max_depth=params["max_depth"],
                                             learning_rate=params["learning_rate"],
                                             min_samples_leaf=max(5, n // 25), l2_regularization=1.0,
                                             early_stopping=False, random_state=seed)

    def fit(self, X: pd.DataFrame, y, *, groups=None, seed: int = 0, inner_folds: int = 3) -> FittedBoosting:
        y = _require_finite(X, y)
        cols = sorted(X.columns)
        A = X[cols].to_numpy(dtype=float)
        folds = imb_folds.make_folds(len(y), inner_folds, seed, groups)
        scores = []
        with threadpool_limits(limits=1):          # tiny data: one thread is about 3x faster than OpenMP's default
            for params in self.GRID:
                rm = []
                for tr, te in folds:
                    m = self._make(params, len(tr), seed).fit(A[tr], y[tr])
                    rm.append(float(np.sqrt(np.mean((m.predict(A[te]) - y[te]) ** 2))))
                scores.append(float(np.mean(rm)))
            best = self.GRID[int(np.argmin(scores))]
            model = self._make(best, len(y), seed).fit(A, y)
        return FittedBoosting(model, cols, {**best, "max_iter": 150, "inner_folds": inner_folds,
                                            "inner_cv_rmse": [round(s, 6) for s in scores]})


METHODS = {"elastic_net": ElasticNetMethod, "symbolic": SymbolicMethod, "gradient_boosting": GradientBoostingMethod}
