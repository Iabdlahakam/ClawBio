"""imb_cv.py: nested cross-validation.

The outer loop only ever hands `fit` its training rows; the inner loop (hyperparameter and model-size selection, term
selection, scaling) lives inside `fit` and sees those same rows and nothing else. Out-of-fold predictions are
assembled across outer folds, so every participant is predicted by a model that never saw them.

Public surface: make_folds, nested_cv, NestedResult
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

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
make_folds = imb_folds.make_folds


@dataclass
class NestedResult:
    oof: np.ndarray                                   # out-of-fold prediction for every row, in input order
    fold_of: np.ndarray                               # outer fold each row was predicted in
    fold_descriptions: list[dict] = field(default_factory=list)
    train_idx: list[np.ndarray] = field(default_factory=list)


def nested_cv(method, X: pd.DataFrame, y, *, groups=None, outer_folds: int = 5, inner_folds: int = 3,
              seed: int = 0) -> NestedResult:
    """Outer K-fold. For each fold: fit on the training rows (tuning inside), predict the held-out rows."""
    y = np.asarray(y, dtype=float)
    if len(X) != len(y):
        raise ValueError("X and y must have the same number of rows")
    folds = make_folds(len(y), outer_folds, seed, groups)
    oof = np.full(len(y), np.nan)
    fold_of = np.full(len(y), -1, dtype=int)
    descriptions, trains = [], []
    for k, (tr, te) in enumerate(folds):
        g_tr = None if groups is None else np.asarray(groups)[tr]
        fitted = method.fit(X.iloc[tr], y[tr], groups=g_tr, seed=seed + 1000 * (k + 1), inner_folds=inner_folds)
        oof[te] = fitted.predict(X.iloc[te])
        fold_of[te] = k
        descriptions.append(fitted.describe())
        trains.append(tr)
    if not np.isfinite(oof).all():
        raise ValueError("a model returned a non-finite out-of-fold prediction")
    return NestedResult(oof=oof, fold_of=fold_of, fold_descriptions=descriptions, train_idx=trains)
