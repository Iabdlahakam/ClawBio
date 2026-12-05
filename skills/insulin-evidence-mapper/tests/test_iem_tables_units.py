"""A column that matches a variable name but holds no value with a recognised unit is not a measurement of it.

Known answer: the first 12 rows (all 77 columns, real values) of clamp_plasma_data_for_mendeley.csv from
https://data.mendeley.com/datasets/9z7ncwvxnz (CC BY 4.0, file served 2026-12-05). Its only header that matches a
variable is "Glucose (179.0 / 89.0)": an LC-MS transition label (m/z 179 to 89), and the deposit's description says
the plasma metabolite concentrations were log(1+x) transformed. The values (0.73, 0.65, ...) are relative
abundances with no unit, so this column is not fasting plasma glucose and the table holds none of the variables an
index-versus-clamp analysis needs.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
REAL = Path(__file__).parent / "fixtures" / "real"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


T = _load("iem_tables")
I = _load("iem_inspect")
R = _load("iem_repos")

EXCERPT = (REAL / "mendeley_9z7ncwvxnz_clamp_plasma_excerpt.csv").read_bytes()
NEED = ("fasting_glucose", "fasting_insulin", "clamp_outcome")


def excerpt_table():
    (t,) = T.read_tables("clamp_plasma_data_for_mendeley.csv", EXCERPT)
    return t


def test_metabolite_named_glucose_without_a_unit_is_not_individual_level_clinical_data():
    t = excerpt_table()
    assert len(t["header"]) == 77 and len(t["rows"]) == 12
    res = T.analyse_table(t, NEED, 3)
    col = res["columns"]["fasting_glucose"]
    assert col["column"] == "Glucose (179.0 / 89.0)" and col["n_usable"] == 0 and col["unit"] is None
    assert res["individual_level"] == "no" and res["status"] == "no_usable_values"
    assert res["complete_participants"] == 0
    assert "unit" in res["reason"].lower() and "Glucose (179.0 / 89.0)" in res["reason"]


def test_the_base_assessment_agrees():
    base = T.analyse_table(excerpt_table(), (), 3)
    assert base["individual_level"] == "no" and base["status"] == "no_usable_values"


def test_same_column_with_a_unit_in_its_header_is_still_individual_level():
    csv = "id,Glucose (mg/dl)\nA,90\nB,101\nC,95\nD,88\n".encode()
    (t,) = T.read_tables("g.csv", csv)
    res = T.analyse_table(t, ("fasting_glucose",), 3)
    assert res["individual_level"] == "yes" and res["columns"]["fasting_glucose"]["n_usable"] == 4


@settings(deadline=None, max_examples=60)
@given(st.lists(st.floats(0.01, 500, allow_nan=False), min_size=3, max_size=25))
def test_unitless_glucose_values_are_never_individual_level(values):
    body = "".join(f"P{i},{v}\n" for i, v in enumerate(values))
    (t,) = T.read_tables("g.csv", ("id,Glucose\n" + body).encode())
    res = T.analyse_table(t, ("fasting_glucose",), 3)
    assert res["individual_level"] != "yes" and res["complete_participants"] == 0


def test_a_column_with_no_usable_values_is_reported_missing_by_the_inspector():
    rec = {"repository": "Mendeley Data", "accession": "mendeley:9z7ncwvxnz", "title": "t", "url": "u",
           "license": R.classify_license("CC BY 4.0 http://creativecommons.org/licenses/by/4.0"), "access": "open",
           "description": "", "files": [{"name": "clamp_plasma.csv", "size": 1, "ext": "csv", "url": "https://x.org/a.csv", "md5": ""}]}
    indices = {}
    sys.path.insert(0, str(SKILL_DIR))
    ix = _load("iem_indices")
    indices, _ = ix.default_indices()
    (out,) = I.inspect_records([rec], lambda url, n: EXCERPT, ["homa-ir-vs-clamp"], indices, 3)
    res = out["by_analysis"]["homa-ir-vs-clamp"]
    assert "fasting_glucose" in res["missing_columns"]  # present by name, but nothing usable in it
    assert res["status"] == "no_usable_values" and res["complete_participants"] == 0
    assert out["individual_level"] == "no"
