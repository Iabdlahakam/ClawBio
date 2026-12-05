"""Known-answer and property tests for iir_formulas.

Expected values are worked by hand from the formula as printed in the cited source
and hard-coded here. None is computed with the code under test.

Sources (all fetched 2026-12-05; the fixtures in examples/fixtures hold the text):
  HOMA-IR  Matthews 1985, PMID 3899825 (the original abstract carries no formula). The formula is
           quoted by PMC4773118 (Er 2016, PLoS One): "HOMA-IR = fasting insulin (μU/mL) × FPG
           (mmol/L)/22.5", and by PMID 10375055 (Avignon 1999): "I/(22.5 x e(-lnG))".
  QUICKI   Katz 2000, PMID 10902785: "QUICKI = 1/[log(I(0)) + log(G(0))]".
  Matsuda  Matsuda & DeFronzo 1999, PMID 10480510:
           "10,000/square root of [fasting glucose x fasting insulin] x [mean glucose x mean insulin during OGTT]".
  SPISE    Paulmichl 2016, PMID 27471037: "SPISE = 600 × HDL-C(0.185)/(TG(0.2) × BMI(1.338))" with
           HDL-C and TG in mg/dL and BMI in kg/m2.
  TyG      Guerrero-Romero 2010, PMID 20484475, with the bracket resolved by PMC4773118:
           "TyG index: Ln [TG (mg/dL) × FPG (mg/dL)/2]".
  METS-IR  Bello-Chavolla 2018, PMID 29535168: "Ln((2*G0)+TG0)*BMI)/(Ln(HDL-c))".
"""

import importlib.util
import math
import sys
from pathlib import Path

import pytest
from hypothesis import example, given, settings, strategies as st

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
_spec = importlib.util.spec_from_file_location("iir_formulas", HERE / "iir_formulas.py")
F = importlib.util.module_from_spec(_spec)
sys.modules["iir_formulas"] = F
_spec.loader.exec_module(F)

pos = st.floats(min_value=0.5, max_value=500, allow_nan=False, allow_infinity=False)
bad = st.sampled_from([0.0, -1.0, float("nan"), float("inf"), float("-inf")])


# ------------------------------------------------------------------ known answers
def test_homa_ir_mmol_known_answer():
    # insulin 9 uU/mL x glucose 5 mmol/L / 22.5 = 2.0
    assert F.homa_ir(9.0, 5.0, glucose_unit="mmol/L") == pytest.approx(2.0, abs=1e-12)


def test_homa_ir_mgdl_uses_405():
    # same person: glucose 5 mmol/L = 90.09 mg/dL; 9 x 90 / 405 = 2.0 (PMC10734222: "The constant 405
    # (22.5 if glucose is expressed in mmol/L)")
    assert F.homa_ir(9.0, 90.0, glucose_unit="mg/dL") == pytest.approx(2.0, abs=1e-12)


def test_homa_ir_matches_avignon_printed_form():
    # Avignon 1999: HOMA = I/(22.5 x e^(-lnG)) = I*G/22.5
    i, g = 12.0, 6.3
    assert F.homa_ir(i, g) == pytest.approx(i / (22.5 * math.exp(-math.log(g))))


def test_quicki_known_answer_log10():
    # I0 = 10 uU/mL, G0 = 100 mg/dL: 1/(log10(10) + log10(100)) = 1/(1 + 2) = 1/3
    assert F.quicki(10.0, 100.0) == pytest.approx(1 / 3, abs=1e-12)


def test_matsuda_known_answer():
    # G0 90, I0 12, mean G 140, mean I 60: 10000 / sqrt(90*12*140*60) = 3.32008 (hand: sqrt(9072000)=3012.0)
    assert F.matsuda_isi(90.0, 12.0, 140.0, 60.0) == pytest.approx(3.3200794703733156, rel=1e-9)
    # a case whose root is exact: 10000 / sqrt(100*10*100*10) = 10
    assert F.matsuda_isi(100.0, 10.0, 100.0, 10.0) == pytest.approx(10.0, abs=1e-12)


def test_spise_known_answer():
    # HDL-C 50 mg/dL, TG 100 mg/dL, BMI 25: 600 * 50^0.185 / (100^0.2 * 25^1.338) = 6.63769
    assert F.spise(50.0, 100.0, 25.0) == pytest.approx(6.637690059442601, rel=1e-9)


def test_spise_cutoff_side():
    # Paulmichl 2016: cutoff 6.61 corresponds to M < 4.7 mg/kg/min; the 6.6377 case sits above it.
    assert F.spise(50.0, 100.0, 25.0) > 6.61


def test_tyg_known_answer():
    assert F.tyg(150.0, 100.0) == pytest.approx(8.922658299524402, rel=1e-9)  # ln(150*100/2)


def test_tyg_is_not_ln_tg_times_half_glucose():
    # the abstract's literal text is ambiguous; PMC4773118 puts the product inside the log
    assert F.tyg(150.0, 100.0) != pytest.approx(math.log(150.0) * 100.0 / 2)


def test_tyg_bmi_known_answer():
    assert F.tyg_bmi(150.0, 100.0, 25.0) == pytest.approx(223.06645748811005, rel=1e-9)


def test_mets_ir_known_answer():
    assert F.mets_ir(100.0, 150.0, 25.0, 50.0) == pytest.approx(37.43544673916319, rel=1e-9)


def test_tg_hdl_ratio_known_answer():
    assert F.tg_hdl_ratio(150.0, 50.0) == pytest.approx(3.0)


# ------------------------------------------------------------------ properties
@settings(deadline=None)
@given(i=pos, g=pos, k=st.floats(min_value=1.01, max_value=10))
def test_homa_monotonic_in_each_input(i, g, k):
    assert F.homa_ir(i * k, g) > F.homa_ir(i, g)
    assert F.homa_ir(i, g * k) > F.homa_ir(i, g)


@settings(deadline=None)
@given(i=pos, g=pos, k=st.floats(min_value=1.01, max_value=10))
def test_quicki_falls_as_insulin_or_glucose_rises(i, g, k):
    # QUICKI is positive only while log(I)+log(G) > 0, so keep the product above 1
    i, g = i + 1.0, g + 1.0
    assert F.quicki(i * k, g) < F.quicki(i, g)
    assert F.quicki(i, g * k) < F.quicki(i, g)


@settings(deadline=None)
@given(h=pos, t=pos, b=pos, k=st.floats(min_value=1.01, max_value=10))
def test_spise_direction(h, t, b, k):
    assert F.spise(h * k, t, b) > F.spise(h, t, b)  # more HDL-C, more sensitive
    assert F.spise(h, t * k, b) < F.spise(h, t, b)  # more TG, less
    assert F.spise(h, t, b * k) < F.spise(h, t, b)  # more BMI, less


@settings(deadline=None)
@given(a=pos, b=pos, c=pos, d=pos, k=st.floats(min_value=1.01, max_value=10))
def test_matsuda_falls_as_any_concentration_rises(a, b, c, d, k):
    base = F.matsuda_isi(a, b, c, d)
    assert F.matsuda_isi(a * k, b, c, d) < base
    assert F.matsuda_isi(a, b * k, c, d) < base
    assert F.matsuda_isi(a, b, c * k, d) < base
    assert F.matsuda_isi(a, b, c, d * k) < base


@settings(deadline=None)
@given(x=bad)
@pytest.mark.parametrize("fn,args", [
    ("homa_ir", (9.0, 5.0)), ("quicki", (10.0, 100.0)), ("matsuda_isi", (90.0, 12.0, 140.0, 60.0)),
    ("spise", (50.0, 100.0, 25.0)), ("tyg", (150.0, 100.0)), ("tyg_bmi", (150.0, 100.0, 25.0)),
    ("mets_ir", (100.0, 150.0, 25.0, 50.0)), ("tg_hdl_ratio", (150.0, 50.0)),
])
def test_bad_input_never_gives_a_number(fn, args, x):
    # NaN, infinity, zero and negatives must raise rather than return a confident-looking value
    for pos_i in range(len(args)):
        mutated = list(args)
        mutated[pos_i] = x
        with pytest.raises(ValueError):
            getattr(F, fn)(*mutated)


def _agree(expr_id, variables, fn, *args):
    """The expression string and the function must give the same number, or both refuse the input."""
    try:
        want = fn(*args)
    except ValueError:
        with pytest.raises(ValueError):
            F.safe_eval(F.EXPRESSIONS[expr_id], variables)
        return
    assert F.safe_eval(F.EXPRESSIONS[expr_id], variables) == pytest.approx(want, rel=1e-12)


@settings(deadline=None)
@example(h=1.0, t=1.0, b=1.0)  # found by Hypothesis: log10(1) + log10(1) = 0, so QUICKI is undefined
@given(h=pos, t=pos, b=pos)
def test_expression_strings_agree_with_functions(h, t, b):
    """indices.json ships expression strings; they must evaluate to the same numbers as the functions."""
    _agree("spise", {"HDL_C": h, "TG": t, "BMI": b}, F.spise, h, t, b)
    _agree("tyg", {"TG": t, "FPG": h}, F.tyg, t, h)
    _agree("tyg_bmi", {"TG": t, "FPG": h, "BMI": b}, F.tyg_bmi, t, h, b)
    _agree("mets_ir", {"FPG": h, "TG": t, "BMI": b, "HDL_C": h + 1}, F.mets_ir, h, t, b, h + 1)
    _agree("quicki", {"I0": t, "G0": h}, F.quicki, t, h)
    _agree("matsuda_isi", {"G0": h, "I0": t, "G_mean": b, "I_mean": h}, F.matsuda_isi, h, t, b, h)
    _agree("homa_ir_mmol", {"I0": t, "G0": h}, F.homa_ir, t, h)
    _agree("tg_hdl_ratio", {"TG": t, "HDL_C": h}, F.tg_hdl_ratio, t, h)


def test_safe_eval_reports_undefined_inputs_as_value_error():
    with pytest.raises(ValueError):
        F.safe_eval(F.EXPRESSIONS["quicki"], {"I0": 1.0, "G0": 1.0})
    with pytest.raises(ValueError):
        F.safe_eval("ln(x)", {"x": -1.0})


# ------------------------------------------------------------------ safe evaluator
@pytest.mark.parametrize("bad_expr", [
    "__import__('os').system('echo hi')", "open('x')", "().__class__", "a.b", "lambda: 1", "[1,2]", "a if b else c",
    "exec('1')", "x; y",
])
def test_safe_eval_rejects_anything_but_arithmetic(bad_expr):
    with pytest.raises(ValueError):
        F.safe_eval(bad_expr, {"a": 1.0, "b": 2.0, "c": 3.0, "x": 1.0, "y": 2.0})


def test_safe_eval_unknown_variable_raises():
    with pytest.raises(ValueError):
        F.safe_eval("a + b", {"a": 1.0})
