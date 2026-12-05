"""Reading an individual-level CSV and a data dictionary: units, validity, tiers, cohorts."""

import math
from pathlib import Path

import pandas as pd
import pytest


def _write(tmp_path, rows, dictionary):
    csv = tmp_path / "d.csv"
    pd.DataFrame(rows).to_csv(csv, index=False)
    dic = tmp_path / "dict.csv"
    pd.DataFrame(dictionary).to_csv(dic, index=False)
    return csv, dic


DICT = [
    {"column": "pid", "variable": "id", "unit": ""},
    {"column": "Mval", "variable": "m_value", "unit": "umol/kg/min"},
    {"column": "bmi", "variable": "BMI", "unit": "kg/m2"},
    {"column": "gluc", "variable": "G0", "unit": "mmol/L"},
    {"column": "ins", "variable": "I0", "unit": "pmol/L"},
    {"column": "sex", "variable": "SEX", "unit": "category"},
]


def _rows(n=6):
    return [{"pid": f"p{i}", "Mval": 40.0 + i, "bmi": 22.0 + i, "gluc": 5.0 + 0.1 * i, "ins": 60.0 + 5 * i,
             "sex": "F" if i % 2 else "male"} for i in range(n)]


def test_units_converted_to_canonical(tmp_path, data_mod):
    csv, dic = _write(tmp_path, _rows(), DICT)
    ds = data_mod.load_dataset(csv, dic)
    assert ds.m_source_unit == "umol/kg/min"
    assert ds.frame["M"].iloc[0] == pytest.approx(40.0 * 0.18016)
    assert ds.frame["G0"].iloc[0] == pytest.approx(5.0 * 18.016)
    assert ds.frame["I0"].iloc[0] == pytest.approx(60.0 / 6.945)
    assert list(ds.frame["SEX"].iloc[:2]) == [1.0, 0.0]          # male=1, female=0
    assert list(ds.frame.index[:2]) == ["p0", "p1"]
    assert ds.variables["G0"]["source_column"] == "gluc" and ds.variables["G0"]["source_unit"] == "mmol/L"


def test_insulin_conversion_constant_is_configurable(tmp_path, data_mod):
    csv, dic = _write(tmp_path, _rows(), DICT)
    ds = data_mod.load_dataset(csv, dic, insulin_pmol_per_uU=6.0)
    assert ds.frame["I0"].iloc[0] == pytest.approx(10.0)


def test_non_numeric_and_out_of_range_become_missing_and_are_counted(tmp_path, data_mod):
    rows = _rows()
    rows[1]["bmi"] = "n/a"
    rows[2]["bmi"] = 0.0           # below the plausibility floor
    rows[3]["gluc"] = 500.0        # 500 mmol/L = 9008 mg/dL
    csv, dic = _write(tmp_path, rows, DICT)
    ds = data_mod.load_dataset(csv, dic)
    assert math.isnan(ds.frame["BMI"].iloc[1]) and math.isnan(ds.frame["BMI"].iloc[2])
    assert math.isnan(ds.frame["G0"].iloc[3])
    q = ds.quality
    assert q["variables"]["BMI"]["non_numeric"] == 1 and q["variables"]["BMI"]["out_of_range"] == 1
    assert q["variables"]["G0"]["out_of_range"] == 1


def test_dictionary_limits_override_the_defaults(tmp_path, data_mod):
    d = [dict(r) for r in DICT]
    d[2].update(min=23.0, max=26.0)
    d_df = pd.DataFrame(d).fillna("")
    csv, _ = _write(tmp_path, _rows(), DICT)
    dic = tmp_path / "dict2.csv"
    d_df.to_csv(dic, index=False)
    ds = data_mod.load_dataset(csv, dic)
    assert ds.frame["BMI"].notna().sum() == 4          # 23, 24, 25, 26 survive
    assert ds.variables["BMI"]["plausible_max"] == 26.0


def test_rows_without_outcome_are_dropped_and_duplicates_refused(tmp_path, data_mod):
    rows = _rows()
    rows[0]["Mval"] = ""
    csv, dic = _write(tmp_path, rows, DICT)
    ds = data_mod.load_dataset(csv, dic)
    assert len(ds.frame) == 5 and ds.quality["n_rows_read"] == 6 and ds.quality["n_missing_outcome"] == 1
    rows = _rows()
    rows[1]["pid"] = "p0"
    csv, dic = _write(tmp_path, rows, DICT)
    with pytest.raises(ValueError, match="duplicate"):
        data_mod.load_dataset(csv, dic)


@pytest.mark.parametrize("edit,match", [
    (lambda d: d.pop(1), "m_value"),                                         # no outcome row
    (lambda d: d.append({"column": "nope", "variable": "TG", "unit": "mg/dL"}), "not in the data"),
    (lambda d: d.append({"column": "bmi", "variable": "WAIST", "unit": "cm"}), "twice"),
    (lambda d: d[2].update(variable="BMI2"), "tier"),                        # unknown variable, no tier
    (lambda d: d[3].update(unit="furlongs"), "unit"),
    (lambda d: d[3].update(unit=""), "unit"),
    (lambda d: d.append({"column": "ins", "variable": "I0", "unit": "pmol/L"}), "twice|more than once"),
])
def test_dictionary_errors_are_loud(tmp_path, data_mod, edit, match):
    d = [dict(r) for r in DICT]
    edit(d)
    csv, dic = _write(tmp_path, _rows(), d)
    with pytest.raises(ValueError, match=match):
        data_mod.load_dataset(csv, dic)


def test_unknown_variable_with_a_tier_is_kept_without_conversion(tmp_path, data_mod):
    rows = [dict(r, adipo=1.0 + i) for i, r in enumerate(_rows())]
    d = DICT + [{"column": "adipo", "variable": "ADIPONECTIN", "unit": "ug/mL", "tier": "3"}]
    csv, dic = _write(tmp_path, rows, d)
    ds = data_mod.load_dataset(csv, dic)
    assert ds.variables["ADIPONECTIN"]["tier"] == 3 and ds.variables["ADIPONECTIN"]["custom"] is True
    assert ds.frame["ADIPONECTIN"].iloc[2] == 3.0


def test_sex_must_be_unambiguous(tmp_path, data_mod):
    rows = _rows()
    rows[0]["sex"] = 1
    csv, dic = _write(tmp_path, rows, DICT)
    with pytest.raises(ValueError, match="SEX"):
        data_mod.load_dataset(csv, dic)


def test_tiers_are_cumulative_and_cohort_is_complete_cases(tmp_path, data_mod):
    rows = _rows(8)
    rows[2]["ins"] = ""
    rows[5]["bmi"] = ""
    csv, dic = _write(tmp_path, rows, DICT)
    ds = data_mod.load_dataset(csv, dic)
    tiers = data_mod.available_tiers(ds)
    assert tiers == {1: ["BMI", "SEX"], 2: ["BMI", "SEX", "G0"], 3: ["BMI", "SEX", "G0", "I0"]}
    X1, y1, g1 = data_mod.tier_cohort(ds, 1)
    X3, y3, _ = data_mod.tier_cohort(ds, 3)
    assert len(X1) == 7 and len(X3) == 6 and list(X3.columns) == tiers[3]
    assert set(X3.index) <= set(X1.index) and g1 is None
    assert y3.index.equals(X3.index)


def test_group_column_is_carried(tmp_path, data_mod):
    rows = [dict(r, fam=f"f{i // 2}") for i, r in enumerate(_rows())]
    csv, dic = _write(tmp_path, rows, DICT + [{"column": "fam", "variable": "group", "unit": ""}])
    ds = data_mod.load_dataset(csv, dic)
    X, y, g = data_mod.tier_cohort(ds, 1)
    assert list(g[:4]) == ["f0", "f0", "f1", "f1"]


def test_ids_default_to_row_numbers_and_input_is_not_modified(tmp_path, data_mod):
    d = [r for r in DICT if r["variable"] != "id"]
    rows = [{k: v for k, v in r.items() if k != "pid"} for r in _rows()]
    csv, dic = _write(tmp_path, rows, d)
    before = Path(csv).read_bytes()
    ds = data_mod.load_dataset(csv, dic)
    assert list(ds.frame.index[:3]) == ["1", "2", "3"] or list(ds.frame.index[:3]) == ["0", "1", "2"]
    assert Path(csv).read_bytes() == before


# ---- population (equity stratifier) ------------------------------------------------------------------------------

def _pop_rows(n=6):
    return [dict(r, ancestry=("pop_A" if i < 4 else "pop_B") if i != 5 else "") for i, r in enumerate(_rows(n))]


@pytest.mark.parametrize("alias", ["population", "ancestry", "Ethnicity", "COUNTRY"])
def test_population_column_is_kept_as_a_label_and_never_becomes_a_feature(tmp_path, data_mod, alias):
    csv, dic = _write(tmp_path, _pop_rows(), DICT + [{"column": "ancestry", "variable": alias, "unit": "category"}])
    ds = data_mod.load_dataset(csv, dic)
    assert list(ds.population.iloc[:4]) == ["pop_A"] * 4 and list(ds.population.index) == list(ds.frame.index)
    assert pd.isna(ds.population.iloc[5])                              # a blank label is "not recorded", not a group
    assert "population" not in ds.variables and "ancestry" not in ds.frame.columns
    assert all(c in ds.variables or c == "M" for c in ds.frame.columns)


def test_no_population_column_means_no_population(tmp_path, data_mod):
    csv, dic = _write(tmp_path, _rows(), DICT)
    assert data_mod.load_dataset(csv, dic).population is None


def test_two_population_columns_are_refused(tmp_path, data_mod):
    rows = [dict(r, country="x") for r in _pop_rows()]
    csv, dic = _write(tmp_path, rows, DICT + [{"column": "ancestry", "variable": "ancestry", "unit": "category"},
                                              {"column": "country", "variable": "country", "unit": "category"}])
    with pytest.raises(ValueError, match="more than once"):
        data_mod.load_dataset(csv, dic)


def test_population_label_rows_follow_the_kept_participants(tmp_path, data_mod):
    rows = _pop_rows()
    rows[1]["Mval"] = ""                                               # no outcome: participant dropped
    csv, dic = _write(tmp_path, rows, DICT + [{"column": "ancestry", "variable": "population", "unit": "category"}])
    ds = data_mod.load_dataset(csv, dic)
    assert "p1" not in ds.population.index and len(ds.population) == len(ds.frame) == 5
