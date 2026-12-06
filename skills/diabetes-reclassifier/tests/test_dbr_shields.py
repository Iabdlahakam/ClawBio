"""Shields 2012 MODY calculator as PUBLISHED EVIDENCE only: coefficients, cut-offs, thresholds, limitation. No probability is computed.

Known-answer values come from the paper itself (Diabetologia 2012;55:1265-72, doi:10.1007/s00125-011-2418-8, Tables 1 and 2),
read from the open-access PDF on 2026-12-06; they are typed here, not taken from the code under test.
"""

import json
import re

import pytest
from hypothesis import given, settings, strategies as st

from dbr_testkit import load


@pytest.fixture(scope="module")
def shields():
    return load("dbr_shields")


@pytest.fixture(scope="module")
def v(shields):
    return shields.load_verified()


def test_nothing_is_withheld(v):
    assert v["withheld"] == []


def test_table1_known_answers(shields, v):
    t = shields.table1(v)
    # Table 1, T2D vs MODY model: age at diagnosis beta -0.32 (OR 0.73); parent diabetic 1.74 (OR 5.74); insulin or OHA treated -1.0 (OR 0.37)
    t2d = {r["label"]: r for r in t["t2d_vs_mody"]}
    assert (t2d["Age at diagnosis (years)"]["beta"], t2d["Age at diagnosis (years)"]["or"]) == (-0.32, 0.73)
    assert (t2d["Parent diabetic"]["beta"], t2d["Parent diabetic"]["or"]) == (1.74, 5.74)
    assert t2d["Insulin or OHA treated"]["beta"] == -1.0 and len(t["t2d_vs_mody"]) == 7
    # T1D vs MODY: parent diabetic 3.14 (OR 23.11); HbA1c (%) -0.66 (OR 0.52); age at diagnosis 0.10 (OR 1.11)
    t1d = {r["label"]: r for r in t["t1d_vs_mody"]}
    assert (t1d["Parent diabetic"]["beta"], t1d["Parent diabetic"]["or"]) == (3.14, 23.11)
    assert t1d["HbA1c (%)"]["beta"] == -0.66 and t1d["Age at diagnosis (years)"]["beta"] == 0.10 and len(t["t1d_vs_mody"]) == 5


def test_beta_matches_log_of_or_within_rounding(shields, v):
    import math
    for rows in shields.table1(v).values():
        for r in rows:
            assert abs(math.log(r["or"]) - r["beta"]) < 0.06, r["label"]


def test_table2_known_answers(shields, v):
    t = shields.table2(v)
    assert t["cutoffs"] == [10, 20, 30, 40, 50, 60, 70, 80, 90]
    # Table 2, T2D vs MODY at 30%: sens/spec 97/86, LR+ 6.7, PPV 24.4. T1D vs MODY at 40%: 87/88, LR+ 7.3, PPV 4.9 (the printed cut-off maximising both)
    a = t["t2d_vs_mody"][30]
    assert (a["sensitivity"], a["specificity"], a["lr_plus"], a["ppv"]) == (97, 86, 6.7, 24.4)
    b = t["t1d_vs_mody"][40]
    assert (b["sensitivity"], b["specificity"], b["lr_plus"], b["ppv"]) == (87, 88, 7.3, 4.9)
    assert t["t1d_vs_mody"][90]["specificity"] == 99.6


@settings(deadline=None)
@given(st.sampled_from([10, 20, 30, 40, 50, 60, 70, 80, 90]), st.sampled_from(["t2d_vs_mody", "t1d_vs_mody"]))
def test_table2_is_monotone_in_the_cutoff(shields, v, cut, model):
    rows = shields.table2(v)[model]
    nxt = cut + 10
    if nxt in rows:
        assert rows[nxt]["sensitivity"] <= rows[cut]["sensitivity"] and rows[nxt]["specificity"] >= rows[cut]["specificity"]
        assert rows[nxt]["lr_plus"] >= rows[cut]["lr_plus"] and rows[nxt]["ppv"] >= rows[cut]["ppv"]


def test_thresholds_and_limitation_are_the_papers(shields, v):
    th = shields.thresholds(v)
    assert th == {"non_insulin_treated_pct": 25, "insulin_treated_pct": 10, "quote": th["quote"]}
    assert ">25%" in th["quote"] and ">10%" in th["quote"]
    lim = shields.limitation(v)
    assert "solely white Europeans" in lim["quote"] and "could vary considerably" in lim["quote"]


def test_intercept_is_not_printed_and_probability_refuses(shields, v):
    st_ = shields.status(v)
    assert st_["computable"] is False and st_["intercept_printed"] is False
    assert "cannot be computed exactly" in st_["statement"] and "no intercept is derived" in st_["statement"]
    with pytest.raises(shields.NotComputable):
        shields.probability(v, model="t2d_vs_mody", age_at_diagnosis=20, bmi=22, hba1c_pct=6.0, parent=True, age=24, treated=False, sex="female")


def test_excerpt_contains_no_intercept_word():
    from pathlib import Path
    t = (Path(__file__).resolve().parent.parent / "curation" / "sources" / "shields2012_excerpt.txt").read_text(encoding="utf-8")
    body = "\n".join(ln for ln in t.splitlines() if not ln.startswith("# ")).lower()
    assert "intercept" not in body and "constant" not in body


def test_a_tampered_excerpt_is_refused(shields, tmp_path):
    import shutil
    src = shields.SOURCES
    bad = tmp_path / "shields2012_excerpt.txt"
    shutil.copy(src, bad)
    bad.write_text(bad.read_text(encoding="utf-8").replace("−0.32", "−0.33"), encoding="utf-8")
    with pytest.raises(shields.dbr_sources.SourceIntegrityError):
        shields.dbr_sources.load_source_texts(shields.dbr_sources.load_curation(shields.CURATION), tmp_path)
