"""imb_runtime.py: variable catalogue, unit conversion and the validated scoring function.

This file is the single source of truth for units and input validation. It is also copied, byte for byte, into
every export as `imb_scoring.py`, so it imports nothing outside the Python standard library (a test enforces this).

Public surface:
    VARIABLES, DEFAULT_INSULIN_PMOL_PER_UU, MODEL_SCHEMA
    normalise_unit, accepted_units, convert, from_canonical, convert_m, m_unit_known
    encode_sex, safe_eval, expression_names
    ScoringError, ScoringModel, load_model

Conversion constants (not clinical thresholds; each is a molar-mass or unit-definition factor):
    glucose        1 mmol/L = 18.016 mg/dL    (glucose 180.16 g/mol)
    triglycerides  1 mmol/L = 88.57 mg/dL     (conventional triolein-based factor)
    cholesterol    1 mmol/L = 38.67 mg/dL     (cholesterol 386.65 g/mol; used for HDL-C, LDL-C and total)
    insulin        1 uU/mL = 1 mU/L = 6.945 pmol/L by default. Laboratories also use 6.0; pass the factor you use.
    M value        1 umol glucose = 0.18016 mg
Plausibility limits are ClawBio data-sanity bounds meant to catch unit mix-ups and typos, not reference ranges.
A dictionary may replace them per dataset.
"""

from __future__ import annotations

import ast
import json
import math
import numbers
from functools import lru_cache
from pathlib import Path

MODEL_SCHEMA = "insulin-model-builder/model/1"
DEFAULT_INSULIN_PMOL_PER_UU = 6.945
DISCLAIMER = ("ClawBio is a research and educational tool. It is not a medical device and does not provide clinical "
              "diagnoses. Consult a healthcare professional before making any medical decisions.")

TIER_OF_NAME = {"anthropometric": 1, "fasting_routine_lab": 2, "insulin": 3, "ogtt": 4}

_GLUCOSE = {"mg/dl": 1.0, "mmol/l": 18.016}
_TG = {"mg/dl": 1.0, "mmol/l": 88.57}
_CHOL = {"mg/dl": 1.0, "mmol/l": 38.67}
_INSULIN = {"uu/ml": 1.0, "uiu/ml": 1.0, "mu/l": 1.0, "miu/l": 1.0, "pmol/l": "pmol", "nmol/l": "nmol"}
_DISPLAY = {
    "glucose": ["mg/dL", "mmol/L"], "tg": ["mg/dL", "mmol/L"], "chol": ["mg/dL", "mmol/L"],
    "insulin": ["uU/mL", "mU/L", "pmol/L", "nmol/L"],
}


def _numeric(tier, unit, factors, lo, hi, label, display=None):
    return {"kind": "numeric", "tier": tier, "canonical_unit": unit, "units": factors, "min": lo, "max": hi,
            "label": label, "display": display or [unit]}


VARIABLES: dict[str, dict] = {
    "BMI": _numeric(1, "kg/m2", {"kg/m2": 1.0}, 10, 80, "body mass index"),
    "WAIST": _numeric(1, "cm", {"cm": 1.0, "m": 100.0, "in": 2.54}, 40, 200, "waist circumference", ["cm", "m", "in"]),
    "HIP": _numeric(1, "cm", {"cm": 1.0, "m": 100.0, "in": 2.54}, 50, 200, "hip circumference", ["cm", "m", "in"]),
    "WEIGHT": _numeric(1, "kg", {"kg": 1.0, "lb": 0.45359237}, 20, 300, "body weight", ["kg", "lb"]),
    "HEIGHT": _numeric(1, "cm", {"cm": 1.0, "m": 100.0}, 100, 230, "height", ["cm", "m"]),
    "AGE": _numeric(1, "years", {"years": 1.0, "year": 1.0, "y": 1.0, "yr": 1.0}, 1, 110, "age"),
    "SBP": _numeric(1, "mmHg", {"mmhg": 1.0}, 60, 260, "systolic blood pressure"),
    "DBP": _numeric(1, "mmHg", {"mmhg": 1.0}, 30, 160, "diastolic blood pressure"),
    "SEX": {"kind": "categorical", "tier": 1, "canonical_unit": "category", "units": {"category": 1.0},
            "levels": {"female": 0, "male": 1}, "label": "sex", "display": ["category"]},
    "G0": _numeric(2, "mg/dL", _GLUCOSE, 20, 600, "fasting plasma glucose", _DISPLAY["glucose"]),
    "TG": _numeric(2, "mg/dL", _TG, 10, 3000, "fasting triglycerides", _DISPLAY["tg"]),
    "HDL_C": _numeric(2, "mg/dL", _CHOL, 5, 200, "HDL cholesterol", _DISPLAY["chol"]),
    "LDL_C": _numeric(2, "mg/dL", _CHOL, 10, 500, "LDL cholesterol", _DISPLAY["chol"]),
    "TC": _numeric(2, "mg/dL", _CHOL, 50, 800, "total cholesterol", _DISPLAY["chol"]),
    "I0": _numeric(3, "uU/mL", _INSULIN, 0.5, 500, "fasting insulin", _DISPLAY["insulin"]),
}
for _t in (30, 60, 90, 120):
    VARIABLES[f"G{_t}"] = _numeric(4, "mg/dL", _GLUCOSE, 20, 800, f"OGTT glucose at {_t} min", _DISPLAY["glucose"])
    VARIABLES[f"I{_t}"] = _numeric(4, "uU/mL", _INSULIN, 0.5, 3000, f"OGTT insulin at {_t} min", _DISPLAY["insulin"])

# Clamp M value: canonical unit mg/kg/min. Per-FFM and other units are not convertible without body composition,
# so such a dataset keeps its own unit and every cut-off must be given in that unit.
M_CANONICAL_UNIT = "mg/kg/min"
M_UNITS = {"mg/kg/min": 1.0, "umol/kg/min": 0.18016, "mmol/kg/min": 180.16}
M_LIMITS = (0.0, 40.0)

_SEX_WORDS = {"female": 0, "f": 0, "male": 1, "m": 1}


class ScoringError(ValueError):
    """The scoring function refuses its input. It never returns a number it cannot stand behind."""


def normalise_unit(unit) -> str:
    """Lower-case ASCII key for a unit string: mu/micro signs become 'u', spaces and superscripts are removed."""
    if not isinstance(unit, str):
        raise ValueError(f"a unit must be a string, got {unit!r}")
    s = unit.strip().lower()
    for a, b in (("µ", "u"), ("μ", "u"), ("²", "2"), ("·", ""), (" ", ""), ("⁄", "/")):
        s = s.replace(a, b)
    return s


def accepted_units(variable: str) -> list[str]:
    spec = _spec(variable)
    return list(spec["display"])


def _spec(variable: str) -> dict:
    if variable not in VARIABLES:
        raise ValueError(f"unknown variable {variable!r}; known: {', '.join(VARIABLES)}")
    return VARIABLES[variable]


def _check_number(value, what: str) -> float:
    if value is None:
        raise ValueError(f"{what}: missing value")
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(f"{what}: must be a number, got {value!r}")
    v = float(value)
    if not math.isfinite(v):
        raise ValueError(f"{what}: must be finite, got {value!r}")
    return v


def _factor(variable: str, unit, insulin_pmol_per_uU: float) -> float:
    spec = _spec(variable)
    key = normalise_unit(unit) if isinstance(unit, str) else None
    if not key or key not in spec["units"]:
        raise ValueError(f"{variable}: unit {unit!r} is not supported; use one of {', '.join(spec['display'])}")
    f = spec["units"][key]
    if f == "pmol":
        return 1.0 / insulin_pmol_per_uU
    if f == "nmol":
        return 1000.0 / insulin_pmol_per_uU
    return float(f)


def convert(variable: str, value, unit, *, insulin_pmol_per_uU: float = DEFAULT_INSULIN_PMOL_PER_UU) -> float:
    """Value in the variable's canonical unit. Refuses NaN, infinity, booleans, text and unknown units."""
    v = _check_number(value, variable)
    return v * _factor(variable, unit, insulin_pmol_per_uU)


def from_canonical(variable: str, value: float, unit, *, insulin_pmol_per_uU: float = DEFAULT_INSULIN_PMOL_PER_UU) -> float:
    """Inverse of `convert`: a canonical value expressed in `unit`."""
    return float(value) / _factor(variable, unit, insulin_pmol_per_uU)


def m_unit_known(unit) -> bool:
    return isinstance(unit, str) and normalise_unit(unit) in M_UNITS


def convert_m(value, unit) -> float:
    """Clamp M value in mg/kg/min."""
    v = _check_number(value, "M")
    key = normalise_unit(unit) if isinstance(unit, str) else ""
    if key not in M_UNITS:
        raise ValueError(f"M: unit {unit!r} is not convertible; supported: {', '.join(M_UNITS)}")
    return v * M_UNITS[key]


def encode_sex(value) -> int:
    """female=0, male=1 from the words female/male or f/m. Numeric codes are refused: 1/2 and 0/1 are ambiguous."""
    if isinstance(value, str) and value.strip().lower() in _SEX_WORDS:
        return _SEX_WORDS[value.strip().lower()]
    raise ValueError(f"SEX: expected 'female', 'male', 'F' or 'M', got {value!r}")


# ---- arithmetic expressions ---------------------------------------------------------------------------------

_FUNCS = {"ln": math.log, "log": math.log, "log10": math.log10, "sqrt": math.sqrt, "exp": math.exp}
_BINOPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b,
           ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b}


@lru_cache(maxsize=1024)
def _parse(expression: str):
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"not an arithmetic expression: {expression!r}") from exc
    _validate(tree.body)
    return tree.body


def _validate(node) -> None:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return
    if isinstance(node, ast.Name):
        return
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        _validate(node.left)
        _validate(node.right)
        return
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        _validate(node.operand)
        return
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS
            and len(node.args) == 1 and not node.keywords):
        _validate(node.args[0])
        return
    raise ValueError(f"unsupported syntax in expression: {type(node).__name__}")


def expression_names(expression: str) -> set[str]:
    """Variable names an expression uses (function names excluded)."""
    names = set()
    for node in ast.walk(_parse(expression)):
        if isinstance(node, ast.Name) and node.id not in _FUNCS:
            names.add(node.id)
    # a Name that is the func of a Call is a function; the filter above already removes the known ones
    return names


def safe_eval(expression: str, variables: dict[str, float]) -> float:
    """Evaluate numbers, named variables, + - * / ** and ln/log/log10/sqrt/exp. Anything else raises ValueError,
    and so does an input where the expression is undefined (division by zero, log of a non-positive number)."""
    body = _parse(expression)

    def ev(node):
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in variables:
                raise ValueError(f"unknown variable {node.id!r}")
            return float(variables[node.id])
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(b) > 100:
                raise ValueError("exponent too large")
            return _BINOPS[type(node.op)](a, b)
        if isinstance(node, ast.UnaryOp):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        return _FUNCS[node.func.id](ev(node.args[0]))

    try:
        out = ev(body)
    except (ArithmeticError, ValueError) as exc:  # ZeroDivisionError, OverflowError, math domain errors
        raise ValueError(f"expression is undefined for these inputs: {exc}") from exc
    if isinstance(out, complex) or not math.isfinite(out):
        raise ValueError("expression is undefined for these inputs: result is not finite")
    return out


# ---- scoring model ------------------------------------------------------------------------------------------

class ScoringModel:
    """A fitted model as data: intercept + sum(coef * expression), optionally exponentiated.

    `score(record)` takes {variable: (value, unit)} for exactly the variables the model uses and returns the
    predicted clamp M value in the spec's outcome unit. It raises ScoringError for anything it cannot stand behind:
    a missing or unexpected variable, a missing unit, an unsupported unit, text, NaN or infinity, a value outside the
    plausible range, and (unless allow_extrapolation) a value outside the range the model was trained on.
    """

    def __init__(self, spec: dict):
        self.spec = spec
        self._vars = {v["name"]: v for v in spec["variables"]}

    @classmethod
    def from_spec(cls, spec: dict) -> "ScoringModel":
        if not isinstance(spec, dict) or spec.get("schema") != MODEL_SCHEMA:
            raise ValueError(f"unsupported model schema {spec.get('schema') if isinstance(spec, dict) else spec!r}; "
                             f"expected {MODEL_SCHEMA}")
        names = {v["name"] for v in spec["variables"]}
        if spec.get("target_transform", "identity") not in ("identity", "log"):
            raise ValueError("target_transform must be 'identity' or 'log'")
        for t in spec["terms"]:
            if not isinstance(t.get("coef"), numbers.Real) or not math.isfinite(t["coef"]):
                raise ValueError(f"term coefficient must be a finite number: {t!r}")
            for n in expression_names(t["expr"]):
                if n not in names:
                    raise ValueError(f"term {t['expr']!r} uses unknown variable {n!r}")
        if not math.isfinite(spec["intercept"]):
            raise ValueError("intercept must be finite")
        return cls(spec)

    # -- input validation ---------------------------------------------------------------------------------

    def _canonical(self, name: str, entry, allow_extrapolation: bool):
        v = self._vars[name]
        if isinstance(entry, dict):
            if set(entry) - {"value", "unit"}:
                raise ScoringError(f"{name}: expected {{'value', 'unit'}}, got keys {sorted(entry)}")
            entry = (entry.get("value"), entry.get("unit"))
        if not isinstance(entry, (tuple, list)) or len(entry) != 2:
            raise ScoringError(f"{name}: a unit is required; give (value, unit), for example ({v['canonical_unit']!r} units)")
        value, unit = entry
        if not isinstance(unit, str) or not unit.strip():
            raise ScoringError(f"{name}: a unit is required (one of {', '.join(v.get('accepted_units') or [v['canonical_unit']])})")
        if v["kind"] == "categorical":
            if normalise_unit(unit) != "category":
                raise ScoringError(f"{name}: the unit for a category is 'category', got {unit!r}")
            try:
                word = encode_sex(value) if name == "SEX" else None
            except ValueError as exc:
                raise ScoringError(str(exc)) from None
            if word is None:
                key = str(value).strip().lower() if isinstance(value, str) else None
                levels = {k.lower(): c for k, c in v["levels"].items()}
                if key not in levels:
                    raise ScoringError(f"{name}: expected one of {sorted(v['levels'])}, got {value!r}")
                return float(levels[key])
            return float(word)
        if value is None:
            raise ScoringError(f"{name}: missing value")
        if isinstance(value, bool) or not isinstance(value, numbers.Real):
            raise ScoringError(f"{name}: must be a number, got {value!r}")
        if not math.isfinite(float(value)):
            raise ScoringError(f"{name}: must be finite, got {value!r}")
        shown = v.get("accepted_units") or VARIABLES[name]["display"]
        if normalise_unit(unit) not in {normalise_unit(u) for u in shown}:
            raise ScoringError(f"{name}: unit {unit!r} is not accepted; use one of {', '.join(shown)}")
        if name in VARIABLES:
            canon = convert(name, value, unit, insulin_pmol_per_uU=self.spec.get("insulin_pmol_per_uU",
                                                                                  DEFAULT_INSULIN_PMOL_PER_UU))
        else:
            canon = float(value)                      # a dataset-specific variable: no conversion exists
        lo, hi = v.get("plausible_min"), v.get("plausible_max")
        if (lo is not None and canon < lo) or (hi is not None and canon > hi):
            raise ScoringError(f"{name}: {value} {unit} is outside the plausible range "
                               f"[{lo}, {hi}] {v['canonical_unit']}; check units and entry errors")
        tlo, thi = v.get("train_min"), v.get("train_max")
        if not allow_extrapolation and tlo is not None and (canon < tlo or canon > thi):
            raise ScoringError(f"{name}: {value} {unit} is outside the training range [{tlo:.6g}, {thi:.6g}] "
                               f"{v['canonical_unit']}; pass allow_extrapolation=True to score it anyway")
        return canon

    def score(self, record: dict, *, allow_extrapolation: bool = False) -> float:
        if not isinstance(record, dict):
            raise ScoringError("a record must be a dict of {variable: (value, unit)}")
        extra = sorted(set(record) - set(self._vars))
        if extra:
            raise ScoringError(f"unexpected variable(s): {', '.join(map(str, extra))}; this model uses "
                               f"{', '.join(self._vars)}")
        values = {}
        for name in self._vars:
            if name not in record:
                raise ScoringError(f"{name}: missing value (required by this model)")
            values[name] = self._canonical(name, record[name], allow_extrapolation)
        try:
            total = self.spec["intercept"] + sum(t["coef"] * safe_eval(t["expr"], values) for t in self.spec["terms"])
            out = math.exp(total) if self.spec.get("target_transform") == "log" else total
        except (ValueError, OverflowError) as exc:
            raise ScoringError(f"the formula is undefined for this record: {exc}") from None
        if not math.isfinite(out):
            raise ScoringError("the formula gave a non-finite result for this record")
        return float(out)

    def score_many(self, records, *, allow_extrapolation: bool = False) -> list[float]:
        """Score every record or raise: one bad record stops the batch and is named by position."""
        out = []
        for i, rec in enumerate(records):
            try:
                out.append(self.score(rec, allow_extrapolation=allow_extrapolation))
            except ScoringError as exc:
                raise ScoringError(f"record {i}: {exc}") from None
        return out

    def describe(self) -> str:
        t = " + ".join(f"{c['coef']:.6g}*{c['expr']}" for c in self.spec["terms"]) or "0"
        body = f"{self.spec['intercept']:.6g} + {t}"
        return f"exp({body})" if self.spec.get("target_transform") == "log" else body


def load_model(path) -> ScoringModel:
    """Read an exported model.json and return a ready ScoringModel."""
    try:
        spec = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read model file {path}: {exc}") from None
    return ScoringModel.from_spec(spec)
