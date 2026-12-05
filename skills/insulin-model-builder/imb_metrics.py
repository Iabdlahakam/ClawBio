"""imb_metrics.py: agreement, discrimination, calibration, Bland-Altman, bootstrap and paired comparisons.

Every function refuses NaN, infinity, empty input, a constant variable and too few pairs with ValueError rather than
return a confident-looking number.

References
    DeLong ER, DeLong DM, Clarke-Pearson DL. Biometrics 1988;44:837-845 (paired AUC test).
    Sun X, Xu W. IEEE Signal Process Lett 2014;21:1389-1393 (the fast mid-rank form used here).
    Williams EJ. J R Stat Soc B 1959;21:396-399, and Steiger JH. Psychol Bull 1980;87:245-251 (dependent,
        overlapping correlations: r(M, model) against r(M, index), both measured on the same participants).
    Bland JM, Altman DG. Lancet 1986;1:307-310 (limits of agreement and their confidence intervals).
    Holm S. Scand J Stat 1979;6:65-70 (step-down adjustment).

Public surface:
    pearson, spearman, auc, delong_auc, delong_paired, williams_test, paired_bootstrap_delta,
    bland_altman, calibration, agreement, correlations, auc_bootstrap, bootstrap_draws, holm, ir_labels
"""

from __future__ import annotations

import math

import numpy as np
from scipy import stats

Z975 = 1.959963984540054


def _pair(x, y, what: str = "values", min_n: int = 3) -> tuple[np.ndarray, np.ndarray]:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.shape != y.shape or x.ndim != 1:
        raise ValueError(f"{what}: x and y must be one-dimensional and the same length")
    if len(x) < min_n:
        raise ValueError(f"{what}: need at least {min_n} pairs, got {len(x)}")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError(f"{what}: values must be finite (no NaN or infinity)")
    return x, y


def pearson(x, y) -> float:
    x, y = _pair(x, y, "pearson")
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("pearson: a constant variable has no correlation")
    return float(np.corrcoef(x, y)[0, 1])


def spearman(x, y) -> float:
    x, y = _pair(x, y, "spearman")
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("spearman: a constant variable has no correlation")
    return float(np.corrcoef(stats.rankdata(x), stats.rankdata(y))[0, 1])


def _labels_scores(y, s) -> tuple[np.ndarray, np.ndarray]:
    y, s = np.asarray(y), np.asarray(s, dtype=float)
    if y.shape != s.shape or y.ndim != 1 or len(y) == 0:
        raise ValueError("auc: labels and scores must be non-empty, one-dimensional and the same length")
    if not np.isfinite(s).all():
        raise ValueError("auc: scores must be finite (no NaN or infinity)")
    yb = y.astype(int)
    if not np.isin(yb, (0, 1)).all():
        raise ValueError("auc: labels must be 0 or 1")
    if yb.sum() == 0 or yb.sum() == len(yb):
        raise ValueError("auc: both classes (0 and 1) must be present")
    return yb, s


def auc(y, s) -> float:
    """Area under the ROC curve; `s` higher means more likely y = 1. Ties count one half."""
    y, s = _labels_scores(y, s)
    r = stats.rankdata(s)
    n1 = int(y.sum())
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def _delong(y: np.ndarray, S: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """AUCs (k,) and their covariance matrix (k, k) for k score vectors on the same participants."""
    pos, neg = S[:, y == 1], S[:, y == 0]
    m, n = pos.shape[1], neg.shape[1]
    k = S.shape[0]
    v01 = np.empty((k, m))
    v10 = np.empty((k, n))
    aucs = np.empty(k)
    for i in range(k):
        tx = stats.rankdata(pos[i])
        ty = stats.rankdata(neg[i])
        tz = stats.rankdata(np.concatenate([pos[i], neg[i]]))
        aucs[i] = (tz[:m].sum() / m - (m + 1) / 2) / n
        v01[i] = (tz[:m] - tx) / n
        v10[i] = 1.0 - (tz[m:] - ty) / m
    if m < 2 or n < 2:
        raise ValueError("DeLong: need at least 2 participants in each class")
    cov = np.atleast_2d(np.cov(v01)) / m + np.atleast_2d(np.cov(v10)) / n
    return aucs, cov


def delong_auc(y, s) -> dict:
    y, s = _labels_scores(y, s)
    a, cov = _delong(y, s[None, :])
    se = math.sqrt(max(cov[0, 0], 0.0))
    return {"auc": float(a[0]), "se": se, "ci_low": max(0.0, float(a[0]) - Z975 * se),
            "ci_high": min(1.0, float(a[0]) + Z975 * se)}


def delong_paired(y, s1, s2) -> dict:
    """Two-sided test of AUC1 = AUC2 for two scores on the same participants (DeLong 1988)."""
    y, s1 = _labels_scores(y, s1)
    _, s2 = _labels_scores(y, s2)
    a, cov = _delong(y, np.vstack([s1, s2]))
    delta = float(a[0] - a[1])
    var = float(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])
    if var <= 1e-18:
        return {"auc1": float(a[0]), "auc2": float(a[1]), "delta": delta, "se": 0.0, "z": 0.0 if abs(delta) < 1e-15 else math.inf,
                "p": 1.0 if abs(delta) < 1e-15 else 0.0}
    se = math.sqrt(var)
    z = delta / se
    return {"auc1": float(a[0]), "auc2": float(a[1]), "delta": delta, "se": se, "z": z,
            "p": float(2 * stats.norm.sf(abs(z)))}


def williams_test(m, a, b) -> dict:
    """Williams (1959) t test, as recommended by Steiger (1980), of r(m, a) = r(m, b) for dependent correlations that
    share m and are measured on the same n participants. Two-sided, df = n - 3."""
    m, a = _pair(m, a, "williams", min_n=4)
    _, b = _pair(m, b, "williams", min_n=4)
    n = len(m)
    r12, r13, r23 = pearson(m, a), pearson(m, b), pearson(a, b)
    det = 1 - r12 ** 2 - r13 ** 2 - r23 ** 2 + 2 * r12 * r13 * r23
    rbar = (r12 + r13) / 2
    denom = 2 * (n - 1) / (n - 3) * det + rbar ** 2 * (1 - r23) ** 3
    if denom <= 0:
        raise ValueError("williams: the correlation matrix is degenerate")
    t = (r12 - r13) * math.sqrt((n - 1) * (1 + r23) / denom)
    return {"r1": r12, "r2": r13, "r_between": r23, "delta": r12 - r13, "t": t, "df": n - 3,
            "p": float(2 * stats.t.sf(abs(t), n - 3)), "n": n}


def _row_corr(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    A = A - A.mean(axis=1, keepdims=True)
    B = B - B.mean(axis=1, keepdims=True)
    num = (A * B).sum(axis=1)
    den = np.sqrt((A ** 2).sum(axis=1) * (B ** 2).sum(axis=1))
    with np.errstate(all="ignore"):
        return num / den


def _corr_rows(M: np.ndarray, P: np.ndarray, stat: str) -> np.ndarray:
    if stat == "spearman":
        M = stats.rankdata(M, axis=1)
        P = stats.rankdata(P, axis=1)
    return _row_corr(M, P)


def paired_bootstrap_delta(m, a, b, *, stat: str = "spearman", n_boot: int = 1000, seed: int = 0) -> dict:
    """Participants resampled jointly: delta = stat(m, a) - stat(m, b), percentile 95% CI and a two-sided p."""
    if stat not in ("pearson", "spearman"):
        raise ValueError("stat must be 'pearson' or 'spearman'")
    m, a = _pair(m, a, "paired bootstrap")
    _, b = _pair(m, b, "paired bootstrap")
    f = pearson if stat == "pearson" else spearman
    delta = f(m, a) - f(m, b)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(m), size=(n_boot, len(m)))
    d = _corr_rows(m[idx], a[idx], stat) - _corr_rows(m[idx], b[idx], stat)
    d = d[np.isfinite(d)]
    if len(d) < n_boot // 2:
        raise ValueError("paired bootstrap: too many degenerate resamples")
    lo, hi = np.percentile(d, [2.5, 97.5])
    p = min(1.0, 2 * min(float((d <= 0).mean()), float((d >= 0).mean())))
    return {"delta": float(delta), "ci_low": float(lo), "ci_high": float(hi), "p": float(max(p, 1.0 / (len(d) + 1)))}


def bland_altman(obs, pred) -> dict:
    """Bland-Altman agreement of a prediction with the observed value; difference is pred - obs.

    Limits of agreement are bias +/- 1.96 SD. Their 95% CIs follow Bland and Altman (1986): the variance of the bias is
    SD^2/n and the variance of a limit is SD^2 (1/n + 1.96^2 / (2 (n - 1))), both with t quantiles on n - 1 df.
    `slope` regresses the difference on the mean of the two measurements, so a slope away from 0 is proportional bias.
    """
    obs, pred = _pair(obs, pred, "bland-altman", min_n=2)
    n = len(obs)
    d = pred - obs
    bias = float(d.mean())
    sd = float(d.std(ddof=1))
    t = stats.t.ppf(0.975, n - 1)
    se_bias = sd / math.sqrt(n)
    se_loa = sd * math.sqrt(1 / n + Z975 ** 2 / (2 * (n - 1)))
    lo, hi = bias - Z975 * sd, bias + Z975 * sd
    mean2 = (obs + pred) / 2
    if sd == 0 or np.ptp(mean2) == 0:
        slope, slope_p = 0.0, 1.0
    else:
        lr = stats.linregress(mean2, d)
        slope, slope_p = float(lr.slope), float(lr.pvalue)
    return {"n": n, "bias": bias, "sd": sd, "loa_low": float(lo), "loa_high": float(hi),
            "bias_ci": (bias - t * se_bias, bias + t * se_bias),
            "loa_low_ci": (float(lo - t * se_loa), float(lo + t * se_loa)),
            "loa_high_ci": (float(hi - t * se_loa), float(hi + t * se_loa)),
            "slope": slope, "slope_p": slope_p}


def calibration(obs, pred, n_bins: int = 10) -> dict:
    """Calibration of a continuous prediction: observed = intercept + slope * predicted (slope 1, intercept 0 is
    perfect), calibration-in-the-large (mean observed - mean predicted) and quantile bins of the prediction."""
    obs, pred = _pair(obs, pred, "calibration")
    if np.ptp(pred) == 0:
        raise ValueError("calibration: constant predictions cannot be calibrated")
    lr = stats.linregress(pred, obs)
    k = int(min(n_bins, max(3, len(obs) // 10)))
    edges = np.quantile(pred, np.linspace(0, 1, k + 1))
    which = np.clip(np.searchsorted(edges[1:-1], pred, side="right"), 0, k - 1)
    bins = [{"mean_pred": float(pred[which == i].mean()), "mean_obs": float(obs[which == i].mean()),
             "n": int((which == i).sum())} for i in range(k) if (which == i).any()]
    return {"slope": float(lr.slope), "intercept": float(lr.intercept), "citl": float(obs.mean() - pred.mean()),
            "bins": bins}


def _ci(boot: np.ndarray) -> tuple[float, float]:
    boot = boot[np.isfinite(boot)]
    if len(boot) < 10:
        raise ValueError("bootstrap produced too few valid resamples")
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(lo), float(hi)


def agreement(m, p, *, n_boot: int = 1000, seed: int = 0) -> dict:
    """Pearson, Spearman, RMSE and R^2 (1 - SSE/SST) of prediction p against observed m, each with a percentile
    bootstrap 95% CI. Participants are resampled; the out-of-fold predictions are not refitted."""
    m, p = _pair(m, p, "agreement")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(m), size=(n_boot, len(m)))
    M, P = m[idx], p[idx]
    sse = ((M - P) ** 2).sum(axis=1)
    sst = ((M - M.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    est_sse, est_sst = float(((m - p) ** 2).sum()), float(((m - m.mean()) ** 2).sum())
    out = {}
    for name, est, boot in (
        ("pearson", pearson(m, p), _row_corr(M, P)),
        ("spearman", spearman(m, p), _corr_rows(M, P, "spearman")),
        ("rmse", math.sqrt(est_sse / len(m)), np.sqrt(sse / len(m))),
        ("r2", 1 - est_sse / est_sst, 1 - sse / np.where(sst > 0, sst, np.nan)),
    ):
        lo, hi = _ci(boot)
        out[name] = {"estimate": float(est), "ci_low": lo, "ci_high": hi}
    out["n"] = len(m)
    return out


def correlations(m, x, *, n_boot: int = 1000, seed: int = 0) -> dict:
    """Pearson and Spearman of x against m with percentile bootstrap 95% CIs (for an index, whose unit is not M's)."""
    m, x = _pair(m, x, "correlations")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(m), size=(n_boot, len(m)))
    M, P = m[idx], x[idx]
    out = {}
    for name, est, boot in (("pearson", pearson(m, x), _row_corr(M, P)),
                            ("spearman", spearman(m, x), _corr_rows(M, P, "spearman"))):
        lo, hi = _ci(boot)
        out[name] = {"estimate": float(est), "ci_low": lo, "ci_high": hi}
    out["n"] = len(m)
    return out


def auc_bootstrap(y, s, *, n_boot: int = 1000, seed: int = 0) -> dict:
    """AUC with a percentile bootstrap 95% CI (participants resampled; resamples lacking a class are dropped)."""
    y, s = _labels_scores(y, s)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(y), size=(n_boot, len(y)))
    Y, S = y[idx], s[idx]
    R = stats.rankdata(S, axis=1)
    n1 = Y.sum(axis=1)
    n0 = len(y) - n1
    valid = (n1 > 0) & (n0 > 0)
    with np.errstate(all="ignore"):
        boot = ((R * Y).sum(axis=1) - n1 * (n1 + 1) / 2) / (n1 * n0)
    lo, hi = _ci(boot[valid])
    return {"auc": auc(y, s), "ci_low": lo, "ci_high": hi}


def bootstrap_draws(m, x, labels, *, n_boot: int = 1000, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """The raw bootstrap draws behind correlations() and auc_bootstrap(): Spearman of x with m and the AUC of -x for
    labels (1 = insulin resistant), one value per resample. Same seed, same resamples as those functions. A resample
    that cannot be scored (constant, or one class missing) is NaN, so draws from two groups can be differenced."""
    m, x = _pair(m, x, "bootstrap draws")
    y = np.asarray(labels).astype(int)
    if y.shape != m.shape or not np.isin(y, (0, 1)).all():
        raise ValueError("bootstrap draws: labels must be 0 or 1 and match m")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(m), size=(n_boot, len(m)))
    sp = _corr_rows(m[idx], x[idx], "spearman")
    Y, R = y[idx], stats.rankdata(-x[idx], axis=1)
    n1 = Y.sum(axis=1)
    n0 = len(y) - n1
    with np.errstate(all="ignore"):
        au = ((R * Y).sum(axis=1) - n1 * (n1 + 1) / 2) / (n1 * n0)
    au = np.where((n1 > 0) & (n0 > 0), au, np.nan)
    return sp, au


def holm(pvalues) -> list[float]:
    """Holm step-down adjusted p-values, in the input order."""
    p = [float(v) for v in pvalues]
    k = len(p)
    if k == 0:
        return []
    order = sorted(range(k), key=lambda i: p[i])
    adj = [0.0] * k
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (k - rank) * p[i]))
        adj[i] = running
    return adj


def ir_labels(m, *, cutoff: float | None = None, quantile: float | None = None) -> np.ndarray:
    """1 for clamp-defined insulin resistance (M strictly below the cut-off), else 0. Give a cut-off in the units of m,
    or a quantile of m (a sample-defined rule, reported as such)."""
    m = np.asarray(m, dtype=float)
    if not np.isfinite(m).all():
        raise ValueError("M must be finite")
    if (cutoff is None) == (quantile is None):
        raise ValueError("give exactly one of cutoff or quantile")
    if quantile is not None:
        if not 0 < quantile < 1:
            raise ValueError("quantile must be between 0 and 1")
        cutoff = float(np.quantile(m, quantile))
    return (m < cutoff).astype(int)
