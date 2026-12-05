"""imb_folds.py: deterministic, optionally grouped K-fold splits shared by the outer and inner loops.

Public surface: make_folds
"""

from __future__ import annotations

import numpy as np


def make_folds(n: int, k: int, seed: int, groups=None) -> list[tuple[np.ndarray, np.ndarray]]:
    """K (train, test) index pairs that partition range(n). With `groups`, a group is never split across folds."""
    if k < 2:
        raise ValueError("need at least 2 folds")
    if n < 2 * k:
        raise ValueError(f"need at least {2 * k} rows for {k}-fold cross-validation, got {n}")
    rng = np.random.default_rng(seed)
    if groups is None:
        order = rng.permutation(n)
        tests = [np.sort(a) for a in np.array_split(order, k)]
    else:
        groups = np.asarray(groups)
        if len(groups) != n:
            raise ValueError("groups must have one entry per row")
        uniq = np.unique(groups)
        if len(uniq) < k:
            raise ValueError(f"only {len(uniq)} groups for {k} folds: reduce the folds or ungroup the data")
        members = {g: np.flatnonzero(groups == g) for g in uniq}
        order = list(rng.permutation(len(uniq)))
        order.sort(key=lambda i: -len(members[uniq[i]]))            # stable: big groups first, ties in shuffled order
        bins: list[list[int]] = [[] for _ in range(k)]
        sizes = [0] * k
        for i in order:
            f = int(np.argmin(sizes))
            bins[f].extend(members[uniq[i]].tolist())
            sizes[f] += len(members[uniq[i]])
        tests = [np.sort(np.array(b, dtype=int)) for b in bins]
    all_idx = np.arange(n)
    return [(np.setdiff1d(all_idx, t, assume_unique=True), t) for t in tests]
