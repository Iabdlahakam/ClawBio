"""iir_formulas.py: calculators and machine-readable expressions for the insulin-index-review skill.

Only formulas that a source in `data/curated_extractions.json` quotes verbatim appear here. Gutt, Stumvoll,
OGIS and Avignon are deliberately absent: their abstracts do not print a usable formula and their full texts
could not be retrieved, so no formula is written down for them (see SKILL.md, Gotchas).

Every calculator rejects NaN, infinity, zero and negative input with ValueError rather than return a
confident-looking number.

Public surface:
    homa_ir, quicki, matsuda_isi, spise, tyg, tyg_bmi, mets_ir, tg_hdl_ratio
    EXPRESSIONS  -> {index_id: arithmetic expression string over named variables}
    safe_eval(expression, variables)
"""

from __future__ import annotations

import ast
import math

_FUNCS = {"ln": math.log, "log": math.log, "log10": math.log10, "sqrt": math.sqrt, "exp": math.exp}


def _positive(**values: float) -> None:
    for name, v in values.items():
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) or v <= 0:
            raise ValueError(f"{name} must be a finite number greater than 0, got {v!r}")


def homa_ir(insulin_uU_ml: float, glucose: float, glucose_unit: str = "mmol/L") -> float:
    """HOMA-IR = insulin (uU/mL) x glucose / 22.5 (mmol/L) or / 405 (mg/dL)."""
    _positive(insulin=insulin_uU_ml, glucose=glucose)
    if glucose_unit == "mmol/L":
        return insulin_uU_ml * glucose / 22.5
    if glucose_unit == "mg/dL":
        return insulin_uU_ml * glucose / 405.0
    raise ValueError(f"glucose_unit must be 'mmol/L' or 'mg/dL', got {glucose_unit!r}")


def quicki(insulin_uU_ml: float, glucose_mg_dl: float) -> float:
    """QUICKI = 1 / (log10(fasting insulin, uU/mL) + log10(fasting glucose, mg/dL))."""
    _positive(insulin=insulin_uU_ml, glucose=glucose_mg_dl)
    denom = math.log10(insulin_uU_ml) + math.log10(glucose_mg_dl)
    if denom == 0:
        raise ValueError("QUICKI is undefined when log10(I0) + log10(G0) = 0")
    return 1.0 / denom


def matsuda_isi(g0: float, i0: float, g_mean: float, i_mean: float) -> float:
    """Matsuda ISI = 10000 / sqrt(G0 x I0 x mean G x mean I) over the OGTT (mg/dL, uU/mL)."""
    _positive(g0=g0, i0=i0, g_mean=g_mean, i_mean=i_mean)
    return 10000.0 / math.sqrt(g0 * i0 * g_mean * i_mean)


def spise(hdl_c_mg_dl: float, tg_mg_dl: float, bmi_kg_m2: float) -> float:
    """SPISE = 600 x HDL-C^0.185 / (TG^0.2 x BMI^1.338); HDL-C and TG in mg/dL, BMI in kg/m2."""
    _positive(hdl_c=hdl_c_mg_dl, tg=tg_mg_dl, bmi=bmi_kg_m2)
    return 600.0 * hdl_c_mg_dl ** 0.185 / (tg_mg_dl ** 0.2 * bmi_kg_m2 ** 1.338)


def tyg(tg_mg_dl: float, glucose_mg_dl: float) -> float:
    """TyG = ln(TG (mg/dL) x fasting glucose (mg/dL) / 2)."""
    _positive(tg=tg_mg_dl, glucose=glucose_mg_dl)
    return math.log(tg_mg_dl * glucose_mg_dl / 2.0)


def tyg_bmi(tg_mg_dl: float, glucose_mg_dl: float, bmi_kg_m2: float) -> float:
    """TyG-BMI = TyG x BMI."""
    _positive(bmi=bmi_kg_m2)
    return tyg(tg_mg_dl, glucose_mg_dl) * bmi_kg_m2


def mets_ir(glucose_mg_dl: float, tg_mg_dl: float, bmi_kg_m2: float, hdl_c_mg_dl: float) -> float:
    """METS-IR = ln(2 x G0 + TG0) x BMI / ln(HDL-C).

    The source abstract states no units. Glucose and TG are added inside the log, so they must share one unit,
    and the paper's cut-points are only meaningful in the unit the authors used (not stated in the abstract).
    """
    _positive(glucose=glucose_mg_dl, tg=tg_mg_dl, bmi=bmi_kg_m2, hdl_c=hdl_c_mg_dl)
    denom = math.log(hdl_c_mg_dl)
    if denom == 0:
        raise ValueError("METS-IR is undefined when HDL-C = 1 mg/dL (ln = 0)")
    return math.log(2.0 * glucose_mg_dl + tg_mg_dl) * bmi_kg_m2 / denom


def tg_hdl_ratio(tg: float, hdl_c: float) -> float:
    """TG / HDL-C, both in the same unit."""
    _positive(tg=tg, hdl_c=hdl_c)
    return tg / hdl_c


# Normalised transcriptions of the quoted formulas, in a form any consumer can evaluate with safe_eval().
EXPRESSIONS: dict[str, str] = {
    "homa_ir_mmol": "I0 * G0 / 22.5",
    "homa_ir_mgdl": "I0 * G0 / 405",
    "quicki": "1 / (log10(I0) + log10(G0))",
    "matsuda_isi": "10000 / sqrt(G0 * I0 * G_mean * I_mean)",
    "spise": "600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338)",
    "tyg": "ln(TG * FPG / 2)",
    "tyg_bmi": "ln(TG * FPG / 2) * BMI",
    "mets_ir": "ln(2 * FPG + TG) * BMI / ln(HDL_C)",
    "tg_hdl_ratio": "TG / HDL_C",
}

_BINOPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
           ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b}


def safe_eval(expression: str, variables: dict[str, float]) -> float:
    """Evaluate an arithmetic expression: numbers, named variables, + - * / **, and ln/log/log10/sqrt/exp.

    Anything else (attributes, subscripts, lambdas, other calls, statements) raises ValueError, and so do inputs
    where the expression is undefined (division by zero, log of a non-positive number).
    """
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"not an arithmetic expression: {expression!r}") from exc

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in variables:
                raise ValueError(f"unknown variable {node.id!r}")
            return float(variables[node.id])
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            return _BINOPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
                and len(node.args) == 1 and not node.keywords):
            return _FUNCS[node.func.id](ev(node.args[0]))
        raise ValueError(f"unsupported syntax in expression: {type(node).__name__}")

    try:
        return ev(tree)
    except ArithmeticError as exc:  # ZeroDivisionError, OverflowError: one exception type for every consumer
        raise ValueError(f"expression is undefined for these inputs: {exc}") from exc
