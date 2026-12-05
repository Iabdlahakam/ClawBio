"""Equity check: model and comparator performance by sex and population, with bootstrap CIs and drop flags."""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
INDICES_FIXTURE = SKILL_DIR / "examples" / "indices_iir_demo.json"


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


@pytest.fixture(scope="session")
def equity(runtime, metrics):
    return load("imb_equity")


# ---- the flag rule, known answers --------------------------------------------------------------------------------
# Rule (documented in SKILL.md): a subgroup is compared with all other participants on the same score. drop = others
# minus subgroup, with a bootstrap 95% CI on that difference (both groups resampled independently). A drop of Spearman
# >= 0.10 or of AUC >= 0.05 is material. It is "flagged" when the drop is material and the CI of the drop lies wholly
# above 0, "watch" when it is material but the CI includes 0 (a small or noisy subgroup), otherwise "ok".

def test_classify_known_answers(equity):
    c = equity.classify
    assert c(drop=0.16, drop_ci_low=0.05, threshold=0.10) == "flagged"
    assert c(drop=0.12, drop_ci_low=-0.03, threshold=0.10) == "watch"        # material, but the CI includes no difference
    assert c(drop=0.05, drop_ci_low=0.01, threshold=0.10) == "ok"            # a CI above 0 alone is not material
    assert c(drop=-0.10, drop_ci_low=-0.20, threshold=0.10) == "ok"          # better than the others is never a flag
    assert c(drop=0.10, drop_ci_low=0.001, threshold=0.10) == "flagged"      # exactly at the threshold counts


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), None])
def test_classify_never_flags_or_clears_a_missing_number(equity, bad):
    assert equity.classify(drop=bad, drop_ci_low=0.1, threshold=0.1) == "not_estimated"
    assert equity.classify(drop=0.3, drop_ci_low=bad, threshold=0.1) == "not_estimated"


@settings(deadline=None, max_examples=200)
@given(drop=st.floats(-1, 1), lo=st.floats(-1, 1), thr=st.floats(0.01, 0.5), more=st.floats(0, 0.5))
@example(drop=0.1, lo=0.0, thr=0.1, more=0.0)
def test_classify_is_monotone_more_evidence_of_a_drop_never_clears_a_flag(equity, drop, lo, thr, more):
    rank = {"ok": 0, "watch": 1, "flagged": 2}
    a = equity.classify(drop=drop, drop_ci_low=min(lo, drop), threshold=thr)
    b = equity.classify(drop=drop + more, drop_ci_low=min(lo, drop) + more, threshold=thr)
    assert rank[b] >= rank[a]


def test_subgroup_stats_matches_a_hand_computation(equity, metrics):
    rng = np.random.default_rng(3)
    m = rng.normal(size=80)
    s = m + rng.normal(scale=0.5, size=80)
    labels = (m < np.quantile(m, 0.3)).astype(int)
    r = equity.subgroup_stats(m, s, labels, n_boot=200, seed=1)
    assert r["n"] == 80 and r["n_events"] == int(labels.sum())
    assert r["spearman"] == pytest.approx(metrics.spearman(m, s))
    assert r["auc"] == pytest.approx(metrics.auc(labels, -s))
    assert r["spearman_ci_low"] <= r["spearman"] <= r["spearman_ci_high"]
    assert "_draws" not in r
    assert r["auc_ci_low"] <= r["auc"] <= r["auc_ci_high"]


def test_draws_are_available_on_request_for_the_difference_ci(equity):
    rng = np.random.default_rng(1)
    m = rng.normal(size=50)
    r = equity.subgroup_stats(m, m + rng.normal(size=50), (m < 0).astype(int), n_boot=100, seed=0, keep_draws=True)
    sp, au = r["_draws"]
    assert sp.shape == au.shape == (100,)


def test_small_subgroups_and_one_class_subgroups_are_not_estimated(equity):
    rng = np.random.default_rng(0)
    m, s = rng.normal(size=12), rng.normal(size=12)
    r = equity.subgroup_stats(m, s, (m < 0).astype(int), n_boot=100, seed=0, min_n=20)
    assert math.isnan(r["spearman"]) and math.isnan(r["auc"]) and r["note"].startswith("fewer than 20")
    m, s = rng.normal(size=60), rng.normal(size=60)
    r = equity.subgroup_stats(m, s, np.zeros(60, dtype=int), n_boot=100, seed=0)
    assert math.isfinite(r["spearman"]) and math.isnan(r["auc"]) and "class" in r["note"]


def test_subgroup_stats_refuses_non_finite_input(equity):
    with pytest.raises(ValueError):
        equity.subgroup_stats(np.array([1.0, 2, 3, np.nan] * 10), np.arange(40.0), np.zeros(40, dtype=int), n_boot=50, seed=0)


@settings(deadline=None, max_examples=25)
@given(st.randoms(use_true_random=False))
def test_subgroup_stats_does_not_depend_on_row_order(equity, rnd):
    rng = np.random.default_rng(rnd.randint(0, 10**6))
    m = rng.normal(size=60)
    s = m + rng.normal(size=60)
    lab = (m < 0).astype(int)
    perm = rng.permutation(60)
    a = equity.subgroup_stats(m, s, lab, n_boot=100, seed=2)
    b = equity.subgroup_stats(m[perm], s[perm], lab[perm], n_boot=100, seed=2)
    assert a["spearman"] == pytest.approx(b["spearman"]) and a["auc"] == pytest.approx(b["auc"])


# ---- end to end on the demo ---------------------------------------------------------------------------------------

@pytest.fixture(scope="session")
def demo_equity(tmp_path_factory, synth, data_mod):
    pipeline = load("imb_pipeline")
    indices = load("imb_indices")
    eq = load("imb_equity")
    d = tmp_path_factory.mktemp("eq")
    csv, dic, truth = synth.write_demo_files(d, n=500, seed=10)
    ds = data_mod.load_dataset(csv, dic)
    an = pipeline.run_analysis(ds, indices.load_indices(INDICES_FIXTURE), ir_cutoff=None, ir_quantile=0.25,
                               outer_folds=3, inner_folds=3, n_boot=200, seed=1, planted_truth=json.loads(truth.read_text()))
    return ds, an, eq.equity_check(ds, an, n_boot=300, seed=1)



@pytest.mark.slow
def test_equity_covers_sex_and_population_for_every_tier_model_and_index(demo_equity):
    ds, an, res = demo_equity
    df = pd.DataFrame(res["rows"])
    assert set(df.stratifier) == {"SEX", "population"}
    assert set(df[df.stratifier == "SEX"].subgroup) == {"F", "M"}
    assert set(df[df.stratifier == "population"].subgroup) == {"pop_A", "pop_B"}
    for t, tr in an.tiers.items():
        sub = df[df.tier == f"T{t}"]
        assert set(sub[sub.kind == "model"].subject) == {tr.best}
        assert set(sub[sub.kind == "index"].subject) == set(tr.indices)
    sizes = df[(df.tier == "T3") & (df.subject == an.tiers[3].best) & (df.stratifier == "population")].set_index("subgroup").n
    assert sizes.sum() <= len(an.tiers[3].X) and sizes.min() > 50


@pytest.mark.slow
def test_the_planted_population_gap_is_flagged_and_sex_is_not(demo_equity):
    ds, an, res = demo_equity
    df = pd.DataFrame(res["rows"])
    best = an.tiers[3].best
    row = df[(df.tier == "T3") & (df.subject == best) & (df.subgroup == "pop_B")].iloc[0]
    ref = df[(df.tier == "T3") & (df.subject == best) & (df.subgroup == "pop_A")].iloc[0]
    assert row.spearman < ref.spearman - 0.10 and row.status in ("flagged", "watch")
    assert any(f["subgroup"] == "pop_B" and f["kind"] == "model" for f in res["flags"])
    assert row.drop_spearman_ci_low > 0 and ref.drop_spearman < 0           # pop_A does better than its others
    assert not [f for f in res["flags"] if f["stratifier"] == "SEX" and f["kind"] == "model"]


@pytest.mark.slow
def test_others_reference_is_the_complement_and_pooled_is_kept_for_context(demo_equity):
    ds, an, res = demo_equity
    for t, tr in an.tiers.items():
        r = next(x for x in res["rows"] if x["tier"] == f"T{t}" and x["kind"] == "model")
        assert r["overall_spearman"] == pytest.approx(tr.methods[tr.best]["agreement"]["spearman"]["estimate"], abs=1e-9)
    t3 = pd.DataFrame(res["rows"])
    t3 = t3[(t3.tier == "T3") & (t3.kind == "model") & (t3.stratifier == "population")].set_index("subgroup")
    assert t3.loc["pop_B", "others_spearman"] == pytest.approx(t3.loc["pop_A", "spearman"])    # two groups: each is the other's rest
    assert t3.loc["pop_B", "others_n"] == t3.loc["pop_A", "n"]


@pytest.mark.slow
def test_no_stratifier_means_no_equity_check(demo_equity, data_mod, tmp_path):
    ds, an, _ = demo_equity
    ds2 = data_mod.Dataset(frame=ds.frame.drop(columns=["SEX"]), variables={k: v for k, v in ds.variables.items() if k != "SEX"},
                           m_source_unit=ds.m_source_unit, m_unit=ds.m_unit, quality=ds.quality, groups=None, rows=ds.rows,
                           population=None)
    assert load("imb_equity").equity_check(ds2, an, n_boot=100, seed=1) is None


@pytest.mark.slow
def test_report_result_and_tables_carry_the_equity_check(tmp_path):
    mod = load("insulin_model_builder")
    out = tmp_path / "o"
    mod.main(["--demo", "--output", str(out), "--outer-folds", "3", "--inner-folds", "3", "--bootstrap", "200", "--seed", "1"])
    text = (out / "report.md").read_text()
    assert "## Equity check" in text and "pop_B" in text and "flagged" in text
    assert (out / "tables" / "equity.csv").is_file()
    r = json.loads((out / "result.json").read_text())
    assert r["data"]["equity"]["flags"] and r["summary"]["n_equity_flags"] == len(r["data"]["equity"]["flags"])
    assert "No fairness analysis is run" not in (out / "tripod_ai_checklist.md").read_text()
