"""Units, validation and the standalone scoring runtime."""

import math

import pytest
from hypothesis import given, settings, strategies as st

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


def _spec(runtime, **over):
    spec = {
        "schema": "insulin-model-builder/model/1", "name": "T2_test", "tier": 2, "method": "elastic_net",
        "outcome": {"name": "M", "unit": "mg/kg/min"},
        "variables": [
            {"name": "BMI", "kind": "numeric", "canonical_unit": "kg/m2", "plausible_min": 10, "plausible_max": 80,
             "train_min": 18, "train_max": 45},
            {"name": "TG", "kind": "numeric", "canonical_unit": "mg/dL", "plausible_min": 10, "plausible_max": 3000,
             "train_min": 40, "train_max": 400},
            {"name": "SEX", "kind": "categorical", "canonical_unit": "category", "levels": {"female": 0, "male": 1}},
        ],
        "intercept": 10.0,
        "terms": [{"coef": -0.2, "expr": "BMI"}, {"coef": -1.5, "expr": "ln(TG)"}, {"coef": 0.5, "expr": "SEX"}],
        "target_transform": "identity", "insulin_pmol_per_uU": 6.945,
    }
    spec.update(over)
    return spec


# ---- unit conversion: known answers from molar masses -------------------------------------------------------

def test_glucose_mmol_to_mg_dl_known_answer(runtime):
    """Glucose 180.16 g/mol, so 1 mmol/L = 18.016 mg/dL: 5.5 mmol/L = 99.088 mg/dL."""
    assert runtime.convert("G0", 5.5, "mmol/L") == pytest.approx(99.088, rel=1e-6)


def test_triglyceride_and_cholesterol_known_answers(runtime):
    """Triolein-based factor 88.57 mg/dL per mmol/L; cholesterol 386.65 g/mol gives 38.67."""
    assert runtime.convert("TG", 1.7, "mmol/L") == pytest.approx(150.569, rel=1e-6)
    assert runtime.convert("HDL_C", 1.0, "mmol/L") == pytest.approx(38.67, rel=1e-6)


def test_insulin_pmol_and_equivalent_units(runtime):
    assert runtime.convert("I0", 69.45, "pmol/L") == pytest.approx(10.0, rel=1e-6)
    assert runtime.convert("I0", 69.45, "pmol/L", insulin_pmol_per_uU=6.0) == pytest.approx(11.575, rel=1e-6)
    for u in ("μU/mL", "µU/mL", "uU/mL", "mIU/L", "mU/L", "uIU/mL"):
        assert runtime.convert("I0", 10, u) == pytest.approx(10.0)


def test_m_value_umol_to_mg(runtime):
    """1 umol glucose = 0.18016 mg: 55.51 umol/kg/min is 10.0 mg/kg/min."""
    assert runtime.convert_m(55.51, "umol/kg/min") == pytest.approx(10.0, abs=1e-3)
    assert runtime.convert_m(55.51, "µmol/kg/min") == pytest.approx(10.0, abs=1e-3)
    assert runtime.convert_m(7.0, "mg/kg/min") == 7.0


def test_unknown_unit_and_bad_values_refused(runtime):
    with pytest.raises(ValueError, match="unit"):
        runtime.convert("G0", 5.0, "furlongs")
    for bad in (float("nan"), float("inf"), None, "x", True):
        with pytest.raises(ValueError):
            runtime.convert("G0", bad, "mg/dL")
    with pytest.raises(ValueError, match="variable"):
        runtime.convert("NOPE", 1.0, "mg/dL")


@given(st.sampled_from(["G0", "TG", "HDL_C", "I0", "G120", "I120"]), st.floats(0.01, 5000, allow_nan=False))
def test_conversion_round_trips_for_every_unit(variable, value):
    rt = load("imb_runtime")
    for unit in rt.accepted_units(variable):
        canon = rt.convert(variable, value, unit)
        assert rt.from_canonical(variable, canon, unit) == pytest.approx(value, rel=1e-9)


def test_catalog_tiers(runtime):
    t = {v: s["tier"] for v, s in runtime.VARIABLES.items()}
    assert t["BMI"] == 1 and t["WAIST"] == 1 and t["SEX"] == 1
    assert t["G0"] == 2 and t["TG"] == 2 and t["HDL_C"] == 2
    assert t["I0"] == 3
    assert t["G120"] == 4 and t["I60"] == 4


# ---- safe_eval ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("bad", ["__import__('os').system('x')", "BMI.real", "[1][0]", "lambda: 1", "BMI if 1 else 2",
                                 "open('f')", "BMI ** 'a'"])
def test_safe_eval_rejects_non_arithmetic(runtime, bad):
    with pytest.raises(ValueError):
        runtime.safe_eval(bad, {"BMI": 25.0})


def test_safe_eval_values_and_domain_errors(runtime):
    assert runtime.safe_eval("ln(TG) * 2 + BMI / 5 ** 2", {"TG": math.e, "BMI": 50}) == pytest.approx(4.0)
    assert runtime.safe_eval("sqrt(4) + exp(0) + log10(100)", {}) == pytest.approx(5.0)
    with pytest.raises(ValueError):
        runtime.safe_eval("ln(x)", {"x": -1.0})
    with pytest.raises(ValueError):
        runtime.safe_eval("1 / x", {"x": 0.0})


# ---- scoring model ------------------------------------------------------------------------------------------

REC = {"BMI": (27.0, "kg/m2"), "TG": (150.0, "mg/dL"), "SEX": ("female", "category")}


def test_score_matches_hand_calculation(runtime):
    m = runtime.ScoringModel.from_spec(_spec(runtime))
    expect = 10.0 - 0.2 * 27 - 1.5 * math.log(150.0) + 0.5 * 0
    assert m.score(REC) == pytest.approx(expect)
    assert m.score({**REC, "SEX": ("M", "category")}) == pytest.approx(expect + 0.5)


def test_units_are_converted_before_scoring(runtime):
    m = runtime.ScoringModel.from_spec(_spec(runtime))
    tg_mmol = 150.0 / 88.57
    assert m.score({**REC, "TG": (tg_mmol, "mmol/L")}) == pytest.approx(m.score(REC), rel=1e-9)
    assert m.score({**REC, "BMI": {"value": 27.0, "unit": "kg/m2"}}) == pytest.approx(m.score(REC))


@pytest.mark.parametrize("mutate,match", [
    (lambda r: r.pop("TG"), "missing"),
    (lambda r: r.update(TG=(None, "mg/dL")), "missing|number"),
    (lambda r: r.update(TG=(float("nan"), "mg/dL")), "finite|missing"),
    (lambda r: r.update(TG=(float("inf"), "mg/dL")), "finite"),
    (lambda r: r.update(TG=("150", "mg/dL")), "number"),
    (lambda r: r.update(TG=(True, "mg/dL")), "number"),
    (lambda r: r.update(TG=150.0), "unit"),                       # bare number: no unit, refuse
    (lambda r: r.update(TG=(150.0, "")), "unit"),
    (lambda r: r.update(TG=(150.0, "furlongs")), "unit"),
    (lambda r: r.update(TG=(5000.0, "mg/dL")), "plausible"),
    (lambda r: r.update(TG=(0.0, "mg/dL")), "plausible"),
    (lambda r: r.update(BMI=(90.0, "kg/m2")), "plausible"),
    (lambda r: r.update(BMI=(15.0, "kg/m2")), "training range"),  # plausible but outside what the model saw
    (lambda r: r.update(SEX=("unknown", "category")), "SEX"),
    (lambda r: r.update(SEX=(1, "category")), "SEX"),
    (lambda r: r.update(bmi=(27.0, "kg/m2")), "unexpected"),
])
def test_scoring_refuses_bad_input(runtime, mutate, match):
    m = runtime.ScoringModel.from_spec(_spec(runtime))
    rec = dict(REC)
    mutate(rec)
    with pytest.raises(runtime.ScoringError, match=match):
        m.score(rec)


def test_extrapolation_requires_explicit_flag(runtime):
    m = runtime.ScoringModel.from_spec(_spec(runtime))
    rec = {**REC, "BMI": (15.0, "kg/m2")}
    assert math.isfinite(m.score(rec, allow_extrapolation=True))
    with pytest.raises(runtime.ScoringError):
        m.score({**REC, "BMI": (90.0, "kg/m2")}, allow_extrapolation=True)  # plausible limit is never waived


def test_log_target_and_score_many_reports_the_bad_row(runtime):
    m = runtime.ScoringModel.from_spec(_spec(runtime, target_transform="log", intercept=1.0,
                                             terms=[{"coef": -0.01, "expr": "BMI"}]))
    assert m.score(REC) == pytest.approx(math.exp(1.0 - 0.27))
    with pytest.raises(runtime.ScoringError, match="record 1"):
        m.score_many([REC, {**REC, "BMI": (float("nan"), "kg/m2")}])


def test_from_spec_rejects_unknown_schema_and_unsafe_terms(runtime):
    with pytest.raises(ValueError, match="schema"):
        runtime.ScoringModel.from_spec(_spec(runtime, schema="other/1"))
    with pytest.raises(ValueError):
        runtime.ScoringModel.from_spec(_spec(runtime, terms=[{"coef": 1.0, "expr": "__import__('os')"}]))
    with pytest.raises(ValueError, match="unknown variable"):
        runtime.ScoringModel.from_spec(_spec(runtime, terms=[{"coef": 1.0, "expr": "ln(WAIST)"}]))


def test_runtime_is_standalone(runtime):
    """The exported scoring module must import nothing outside the standard library."""
    import ast
    from pathlib import Path
    src = Path(runtime.__file__).read_text(encoding="utf-8")
    roots = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import):
            roots |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            roots.add((node.module or "").split(".")[0])
    import sys
    assert roots <= set(sys.stdlib_module_names) | {"__future__"}, roots
