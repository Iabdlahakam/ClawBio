"""Metrics: agreement, discrimination, calibration, Bland-Altman, bootstrap and paired tests.

External truths used here: scikit-learn's roc_auc_score for the AUC, hand-worked Bland-Altman and Holm examples,
and Monte-Carlo size/power checks for the paired tests (DeLong et al. 1988; Williams 1959 / Steiger 1980)."""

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
import math

import numpy as np
import pytest
from hypothesis import given, settings, strategies as st
from sklearn.metrics import roc_auc_score


def _scores(n=200, seed=0, signal=1.0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.35).astype(int)
    s = signal * y + rng.normal(0, 1, n)
    return y, s


def test_auc_matches_scikit_learn_including_ties(metrics):
    for seed in range(5):
        y, s = _scores(seed=seed)
        assert metrics.auc(y, s) == pytest.approx(roc_auc_score(y, s), abs=1e-12)
    y = np.array([0, 0, 1, 1, 1, 0])
    s = np.array([1, 1, 1, 2, 2, 0])
    assert metrics.auc(y, s) == pytest.approx(roc_auc_score(y, s))


def test_auc_refuses_degenerate_input(metrics):
    with pytest.raises(ValueError, match="both"):
        metrics.auc(np.ones(5, int), np.arange(5.0))
    with pytest.raises(ValueError, match="finite"):
        metrics.auc(np.array([0, 1, 0, 1]), np.array([1, 2, np.nan, 3]))
    with pytest.raises(ValueError):
        metrics.auc(np.array([]), np.array([]))


@settings(deadline=None, max_examples=60)
@given(st.lists(st.floats(-50, 50, allow_nan=False).map(lambda v: round(v, 3)), min_size=8, max_size=60), st.integers(0, 2**31))
def test_auc_properties(vals, seed):
    m = load("imb_metrics")
    s = np.array(vals)
    y = (np.random.default_rng(seed).random(len(s)) < 0.5).astype(int)
    if y.sum() in (0, len(y)):
        y[0], y[1] = 0, 1
    a = m.auc(y, s)
    assert 0.0 <= a <= 1.0
    assert m.auc(y, -s) == pytest.approx(1 - a)
    assert m.auc(y, 3 * s + 100) == pytest.approx(a)                 # any increasing transform
    assert m.auc(y, np.exp(s / 25)) == pytest.approx(a)


def test_delong_se_agrees_with_a_bootstrap(metrics):
    y, s = _scores(n=400, seed=1, signal=1.2)
    res = metrics.delong_auc(y, s)
    rng = np.random.default_rng(0)
    boots = []
    for _ in range(1500):
        i = rng.integers(0, len(y), len(y))
        boots.append(roc_auc_score(y[i], s[i]))
    assert res["se"] == pytest.approx(np.std(boots, ddof=1), rel=0.15)
    assert res["ci_low"] < res["auc"] < res["ci_high"]


def test_paired_delong_identical_scores_give_no_difference(metrics):
    y, s = _scores()
    r = metrics.delong_paired(y, s, s.copy())
    assert r["delta"] == 0 and r["p"] == pytest.approx(1.0)


def test_paired_delong_is_antisymmetric_and_detects_a_real_gap(metrics):
    rng = np.random.default_rng(2)
    n = 500
    y = (rng.random(n) < 0.4).astype(int)
    good = 1.5 * y + rng.normal(0, 1, n)
    bad = 0.3 * y + rng.normal(0, 1, n)
    a = metrics.delong_paired(y, good, bad)
    b = metrics.delong_paired(y, bad, good)
    assert a["delta"] == pytest.approx(-b["delta"]) and a["p"] == pytest.approx(b["p"])
    assert a["delta"] > 0.1 and a["p"] < 1e-4


def test_paired_delong_has_the_right_size_under_the_null(metrics):
    rng = np.random.default_rng(3)
    rej = 0
    sims = 400
    for _ in range(sims):
        n = 120
        y = (rng.random(n) < 0.4).astype(int)
        shared = rng.normal(0, 1, n)
        a = y + shared + rng.normal(0, 1, n)          # same signal, correlated noise
        b = y + shared + rng.normal(0, 1, n)
        rej += metrics.delong_paired(y, a, b)["p"] < 0.05
    assert 0.02 <= rej / sims <= 0.09


def test_williams_test_size_and_power(metrics):
    rng = np.random.default_rng(4)
    rej = 0
    sims = 400
    for _ in range(sims):
        n = 100
        m = rng.normal(0, 1, n)
        z = rng.normal(0, 1, n)
        a = 0.6 * m + 0.4 * z + rng.normal(0, 0.6, n)       # equal true correlation with m, correlated with each other
        b = 0.6 * m + 0.4 * z + rng.normal(0, 0.6, n)
        rej += metrics.williams_test(m, a, b)["p"] < 0.05
    assert 0.02 <= rej / sims <= 0.09
    m = rng.normal(0, 1, 300)
    strong = m + rng.normal(0, 0.5, 300)
    weak = 0.3 * m + rng.normal(0, 1, 300)
    r = metrics.williams_test(m, strong, weak)
    assert r["r1"] > r["r2"] and r["delta"] > 0.3 and r["p"] < 1e-6
    r2 = metrics.williams_test(m, weak, strong)
    assert r2["delta"] == pytest.approx(-r["delta"]) and r2["p"] == pytest.approx(r["p"])


def test_williams_matches_a_paired_bootstrap_on_the_same_data(metrics):
    rng = np.random.default_rng(5)
    n = 250
    m = rng.normal(0, 1, n)
    a = 0.7 * m + rng.normal(0, 1, n)
    b = 0.5 * m + 0.4 * a + rng.normal(0, 1, n)
    w = metrics.williams_test(m, a, b)
    boot = metrics.paired_bootstrap_delta(m, a, b, stat="pearson", n_boot=2000, seed=1)
    assert boot["ci_low"] < w["delta"] < boot["ci_high"]
    assert (boot["p"] < 0.05) == (w["p"] < 0.05) or abs(boot["p"] - w["p"]) < 0.06


def test_bland_altman_known_answer(metrics):
    """obs = 0,0,0,0; pred = +1,-1,+1,-1: bias 0, SD sqrt(4/3) = 1.1547, limits +-1.96 x 1.1547 = +-2.2632."""
    ba = metrics.bland_altman(np.zeros(4), np.array([1.0, -1, 1, -1]))
    assert ba["bias"] == 0 and ba["sd"] == pytest.approx(math.sqrt(4 / 3))
    assert ba["loa_high"] == pytest.approx(2.26323, abs=1e-4) and ba["loa_low"] == pytest.approx(-2.26323, abs=1e-4)
    ba2 = metrics.bland_altman(np.array([1.0, 2, 3, 4]), np.array([2.0, 3, 4, 5]))
    assert ba2["bias"] == 1.0 and ba2["sd"] == 0.0 and ba2["loa_low"] == ba2["loa_high"] == 1.0


def test_bland_altman_interval_widths_and_proportional_bias(metrics):
    rng = np.random.default_rng(6)
    obs = rng.normal(8, 2, 400)
    pred = 0.5 * obs + 4 + rng.normal(0, 0.5, 400)            # shrinks towards the mean: proportional bias
    ba = metrics.bland_altman(obs, pred)
    assert ba["bias_ci"][0] < ba["bias"] < ba["bias_ci"][1]
    assert ba["loa_low_ci"][0] < ba["loa_low"] < ba["loa_low_ci"][1]
    assert ba["slope"] < -0.3 and ba["slope_p"] < 1e-6


def test_calibration_known_answers(metrics):
    obs = np.linspace(2, 14, 50)
    c = metrics.calibration(obs, obs)
    assert c["slope"] == pytest.approx(1.0) and c["intercept"] == pytest.approx(0.0, abs=1e-9)
    c2 = metrics.calibration(obs, 2 * obs)               # predictions twice too spread
    assert c2["slope"] == pytest.approx(0.5) and c2["citl"] == pytest.approx(-np.mean(obs))
    assert len(c2["bins"]) >= 3 and all(set(b) >= {"mean_pred", "mean_obs", "n"} for b in c2["bins"])


def test_agreement_statistics_and_bootstrap_ci(metrics):
    rng = np.random.default_rng(7)
    m = rng.normal(8, 2, 500)
    p = m + rng.normal(0, 1.5, 500)
    r = metrics.agreement(m, p, n_boot=800, seed=0)
    true_r = 2 / math.sqrt(4 + 2.25)
    assert r["pearson"]["ci_low"] < true_r < r["pearson"]["ci_high"]
    assert r["spearman"]["ci_low"] < r["spearman"]["estimate"] < r["spearman"]["ci_high"]
    assert r["rmse"]["estimate"] == pytest.approx(np.sqrt(np.mean((p - m) ** 2)))
    assert r["r2"]["estimate"] == pytest.approx(1 - np.sum((m - p) ** 2) / np.sum((m - m.mean()) ** 2))
    r_small = metrics.agreement(m[:60], p[:60], n_boot=800, seed=0)
    assert (r_small["pearson"]["ci_high"] - r_small["pearson"]["ci_low"]) > (r["pearson"]["ci_high"] - r["pearson"]["ci_low"])


@settings(deadline=None, max_examples=40)
@given(st.integers(0, 2**31))
def test_spearman_is_invariant_to_monotone_transforms(seed):
    mt = load("imb_metrics")
    rng = np.random.default_rng(seed)
    m = rng.normal(0, 1, 40)
    p = m + rng.normal(0, 1, 40)
    a = mt.spearman(m, p)
    assert mt.spearman(m, np.exp(p)) == pytest.approx(a)
    assert mt.spearman(np.exp(m), 5 * p - 3) == pytest.approx(a)


def test_non_finite_and_tiny_inputs_never_give_a_number(metrics):
    for fn in (metrics.pearson, metrics.spearman):
        with pytest.raises(ValueError):
            fn(np.array([1.0, 2, np.nan]), np.array([1.0, 2, 3]))
        with pytest.raises(ValueError):
            fn(np.array([1.0, 2]), np.array([1.0, 2]))               # fewer than 3 pairs
        with pytest.raises(ValueError, match="constant"):
            fn(np.ones(5), np.arange(5.0))
    with pytest.raises(ValueError):
        metrics.bland_altman(np.array([1.0]), np.array([1.0]))
    with pytest.raises(ValueError):
        metrics.williams_test(np.arange(3.0), np.arange(3.0), np.arange(3.0))


def test_holm_known_answer(metrics):
    """Holm 1979: p = (0.01, 0.04, 0.03) -> sorted 0.01x3 = 0.03, 0.03x2 = 0.06, 0.04x1 -> max(0.06) = 0.06."""
    assert metrics.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert metrics.holm([0.5]) == [0.5]
    assert metrics.holm([0.4, 0.9]) == pytest.approx([0.8, 0.9])
    assert metrics.holm([]) == []


def test_orientation_free_cutoff_labels(metrics):
    m = np.array([3.0, 5.0, 5.0, 7.0, 9.0])
    lab = metrics.ir_labels(m, cutoff=5.0)
    assert list(lab) == [1, 0, 0, 0, 0]                     # IR is M strictly below the cutoff
    q = metrics.ir_labels(np.arange(1.0, 101.0), quantile=0.25)
    assert q.sum() == 25


def test_correlations_match_agreement_and_have_cis(metrics):
    rng = np.random.default_rng(8)
    m = rng.normal(8, 2, 300)
    x = 3 - 0.5 * m + rng.normal(0, 1, 300)
    c = metrics.correlations(m, x, n_boot=500, seed=1)
    a = metrics.agreement(m, x, n_boot=500, seed=1)
    assert c["pearson"]["estimate"] == pytest.approx(a["pearson"]["estimate"]) and c["pearson"]["estimate"] < -0.5
    assert c["spearman"]["ci_low"] < c["spearman"]["estimate"] < c["spearman"]["ci_high"] and c["n"] == 300


def test_bootstrap_draws_reproduce_the_published_cis(metrics):
    """The raw draws behind correlations() and auc_bootstrap(): same seed, same resamples, same percentile CIs."""
    import numpy as np
    rng = np.random.default_rng(5)
    m = rng.normal(size=90)
    x = m + rng.normal(size=90)
    lab = (m < np.quantile(m, 0.3)).astype(int)
    sp, au = metrics.bootstrap_draws(m, x, lab, n_boot=300, seed=4)
    c = metrics.correlations(m, x, n_boot=300, seed=4)["spearman"]
    a = metrics.auc_bootstrap(lab, -x, n_boot=300, seed=4)
    lo, hi = np.percentile(sp[np.isfinite(sp)], [2.5, 97.5])
    assert (lo, hi) == pytest.approx((c["ci_low"], c["ci_high"]))
    lo, hi = np.percentile(au[np.isfinite(au)], [2.5, 97.5])
    assert (lo, hi) == pytest.approx((a["ci_low"], a["ci_high"]))
    assert sp.shape == au.shape == (300,)


def test_bootstrap_draws_refuse_non_finite_input(metrics):
    import numpy as np
    with pytest.raises(ValueError):
        metrics.bootstrap_draws(np.array([1.0, 2, np.nan, 4]), np.arange(4.0), np.array([0, 1, 0, 1]), n_boot=50, seed=0)
