"""Comparator indices read from insulin-index-review's indices.json and computed on the same participants."""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FIXTURE = Path(__file__).resolve().parent.parent / "examples" / "indices_iir_demo.json"


def _frame(n=5, **cols):
    base = {"M": np.linspace(4, 12, n), "BMI": np.linspace(20, 35, n), "G0": np.full(n, 90.0),
            "I0": np.full(n, 10.0), "TG": np.full(n, 120.0), "HDL_C": np.full(n, 50.0)}
    base.update({k: np.asarray(v, float) for k, v in cols.items()})
    return pd.DataFrame(base, index=[f"p{i}" for i in range(n)])


def _vars(frame, **tiers):
    return {c: {"tier": t} for c, t in {"BMI": 1, "G0": 2, "I0": 3, "TG": 2, "HDL_C": 2}.items() if c in frame}


def test_loads_the_shipped_indices_file(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    assert {i["id"] for i in d["indices"]} >= {"homa_ir", "quicki", "spise", "gutt", "predim"}


def test_rejects_other_files(indices_mod, tmp_path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps({"schema": "something/1", "indices": []}))
    with pytest.raises(ValueError, match="schema"):
        indices_mod.load_indices(p)
    p.write_text("not json")
    with pytest.raises(ValueError):
        indices_mod.load_indices(p)
    with pytest.raises(ValueError, match="not found|No such"):
        indices_mod.load_indices(tmp_path / "missing.json")


def test_known_answers_on_the_same_participants(indices_mod):
    """Hand-worked from the formulas quoted in indices.json.
    HOMA-IR = I0 x G0 / 22.5 with G0 in mmol/L: G 90.144 mg/dL = 5.003 mmol/L -> 10 x 5.003 / 22.5 = 2.2236.
    QUICKI = 1 / (log10(10) + log10(90)) = 0.338496.  TG/HDL = 120/50 = 2.4 (ratio, unit-free here).
    SPISE = 600 x 50^0.185 / (120^0.2 x BMI^1.338) at BMI 25 -> 600 x 2.0620 / (2.6055 x 74.2) = 6.399 (approx)."""
    d = indices_mod.load_indices(FIXTURE)
    f = _frame(G0=np.full(5, 5.003 * 18.016))
    f["BMI"] = 25.0
    res = indices_mod.compute_comparators(f, _vars(f), d)
    assert list(res.values.index) == list(f.index)
    assert res.values["homa_ir"].iloc[0] == pytest.approx(2.2236, abs=2e-3)
    assert res.values["quicki"].iloc[0] == pytest.approx(1 / (1 + math.log10(5.003 * 18.016)), rel=1e-9)
    assert res.values["tg_hdl_ratio"].iloc[0] == pytest.approx(2.4)
    expect_spise = 600 * 50 ** 0.185 / (120 ** 0.2 * 25 ** 1.338)
    assert res.values["spise"].iloc[0] == pytest.approx(expect_spise, rel=1e-9)
    assert res.values["tyg"].iloc[0] == pytest.approx(math.log(120 * 5.003 * 18.016 / 2), rel=1e-9)


def test_matsuda_known_answer_and_derived_means(indices_mod):
    """Constant G = 90 mg/dL and I = 10 uU/mL at every OGTT time: 10000 / sqrt(90 x 10 x 90 x 10) = 11.111."""
    d = indices_mod.load_indices(FIXTURE)
    n = 4
    f = _frame(n)
    for t in (30, 60, 90, 120):
        f[f"G{t}"] = 90.0
        f[f"I{t}"] = 10.0
    v = _vars(f)
    v.update({c: {"tier": 4} for c in f if c[0] in "GI" and c[1:].isdigit() and c not in ("G0", "I0")})
    res = indices_mod.compute_comparators(f, v, d)
    assert res.values["matsuda_isi"].iloc[0] == pytest.approx(10000 / 900)
    row = [c for c in res.computed if c["id"] == "matsuda_isi"][0]
    assert "mean" in row["notes"].lower()


def test_matsuda_needs_a_baseline_a_two_hour_value_and_three_points(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame()
    f["G120"] = 100.0
    f["I120"] = 30.0           # only two timepoints (0 and 120)
    res = indices_mod.compute_comparators(f, _vars(f), d)
    assert "matsuda_isi" not in res.values
    assert any(s["id"] == "matsuda_isi" and "missing" in s["reason"] for s in res.skipped)


def test_formulas_not_in_source_are_skipped_and_listed(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame()
    res = indices_mod.compute_comparators(f, _vars(f), d)
    skipped = {s["id"]: s for s in res.skipped}
    for iid in ("stumvoll", "gutt", "ogis", "predim"):
        assert skipped[iid]["status"] == "not_in_source"
        assert "not in source" in skipped[iid]["reason"]
        assert iid not in res.values
    assert skipped["avignon"]["status"] == "partial" and "avignon" not in res.values
    # nothing that is skipped also appears as computed
    assert not ({s["id"] for s in res.skipped} & {c["id"] for c in res.computed})


def test_index_with_unavailable_variables_is_skipped_with_the_names(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame().drop(columns=["I0"])
    res = indices_mod.compute_comparators(f, _vars(f), d)
    s = {x["id"]: x for x in res.skipped}
    assert "I0" in s["homa_ir"]["reason"] and "missing" in s["homa_ir"]["reason"]
    assert "spise" in res.values


def test_units_not_stated_in_source_are_assumed_and_flagged(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame()
    res = indices_mod.compute_comparators(f, _vars(f), d)
    by = {c["id"]: c for c in res.computed}
    assert by["mets_ir"]["assumed_units"], "METS-IR prints no units in its source"
    assert by["homa_ir"]["assumed_units"] == []
    assert by["tg_hdl_ratio"]["tier"] == 2 and by["homa_ir"]["tier"] == 3 and by["spise"]["tier"] == 2


def test_invalid_rows_give_nan_not_a_confident_number(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame()
    f.loc["p1", "TG"] = np.nan
    f.loc["p2", "HDL_C"] = 1.0                 # ln(HDL_C [mg/dL]) = 0 -> METS-IR undefined
    res = indices_mod.compute_comparators(f, _vars(f), d)
    assert math.isnan(res.values["tyg"].loc["p1"])
    assert math.isnan(res.values["mets_ir"].loc["p2"])
    assert not math.isnan(res.values["tyg"].loc["p0"])


def test_alias_fpg_is_the_fasting_glucose_column(indices_mod):
    d = indices_mod.load_indices(FIXTURE)
    f = _frame()
    res = indices_mod.compute_comparators(f, _vars(f), d)
    assert "tyg" in res.values and "mets_ir" in res.values


def test_orientation_makes_higher_mean_more_sensitive(indices_mod):
    rng = np.random.default_rng(0)
    m = rng.normal(8, 2, 300)
    s = pd.Series(-m + rng.normal(0, .5, 300))            # an index that rises as M falls
    o, sign = indices_mod.orient(s, pd.Series(m))
    assert sign == -1 and np.corrcoef(o, m)[0, 1] > 0
    o2, sign2 = indices_mod.orient(-s, pd.Series(m))
    assert sign2 == 1
