"""imb_indices.py: compute insulin-index-review's published indices on the same participants, as comparators.

Formulas, variable units and cost tiers are read from indices.json (written by insulin-index-review). Nothing here
knows what HOMA-IR or SPISE are: an index with an evaluable expression is computed from the expression, and an index
whose `formula.expression` is null (not in source, partial, unverified) is skipped and listed with the reason.

Public surface: ComparatorResult, load_indices, compute_comparators, orient
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

_HERE = Path(__file__).resolve().parent


def _sibling(name: str):
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(_HERE / f"{name}.py"):
        return cached
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rt = _sibling("imb_runtime")

INDICES_SCHEMA_PREFIX = "insulin-index-review/indices/"
# indices.json symbol -> dataset variable. insulin-index-review writes fasting glucose as G0 or FPG.
SYMBOL_ALIASES = {"FPG": "G0"}
_OGTT_TIMES = (0, 30, 60, 90, 120)
_DERIVED = {"G_mean": "G", "I_mean": "I"}


@dataclass
class ComparatorResult:
    values: pd.DataFrame                              # one column per computed index, same participants as the data
    computed: list[dict] = field(default_factory=list)
    skipped: list[dict] = field(default_factory=list)


def load_indices(path) -> dict:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"indices file not found: {p.name}") from None
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read indices file {p.name}: {exc}") from None
    if not isinstance(data, dict) or not str(data.get("schema", "")).startswith(INDICES_SCHEMA_PREFIX):
        raise ValueError(f"{p.name} is not an insulin-index-review indices.json (schema {data.get('schema') if isinstance(data, dict) else None!r}; "
                         f"expected {INDICES_SCHEMA_PREFIX}*)")
    if not isinstance(data.get("indices"), list):
        raise ValueError(f"{p.name} has no 'indices' list")
    return data


def _available(frame: pd.DataFrame, name: str) -> bool:
    return name in frame.columns and bool(frame[name].notna().any())


def _skip_reason(index: dict) -> str:
    status = index.get("formula", {}).get("status", "unknown")
    if status == "not_in_source":
        return "formula not in source (no retrievable text prints an equation)"
    if status == "partial":
        return "formula partial in source (printed but not computable)"
    if status == "unverified":
        return "formula unverified (its quote did not verify against the source)"
    return f"no evaluable expression (status: {status})"


def _stated_units(index: dict) -> dict[str, str | None]:
    out = {}
    for v in index.get("variables", []):
        u = v.get("unit")
        out[v["symbol"]] = u.get("value") if isinstance(u, dict) and u.get("value") else None
    return out


def _index_tier(index: dict) -> int:
    tiers = [rt.TIER_OF_NAME[v.get("cost_tier")] for v in index.get("variables", []) if v.get("cost_tier") in rt.TIER_OF_NAME]
    return max(tiers) if tiers else 0


def compute_comparators(frame: pd.DataFrame, variables: dict, indices: dict) -> ComparatorResult:
    """Evaluate every index with an expression whose variables the dataset holds; list the rest as skipped."""
    columns, computed, skipped = {}, [], []
    for index in indices["indices"]:
        iid, name = index["id"], index.get("name", index["id"])
        expr = index.get("formula", {}).get("expression")
        status = index.get("formula", {}).get("status", "unknown")
        if not expr:
            skipped.append({"id": iid, "name": name, "status": status, "reason": _skip_reason(index)})
            continue
        try:
            symbols = sorted(rt.expression_names(expr))
        except ValueError as exc:
            skipped.append({"id": iid, "name": name, "status": status, "reason": f"expression not evaluable: {exc}"})
            continue
        stated = _stated_units(index)
        missing, assumed, notes, inputs = [], [], [], {}
        for sym in symbols:
            if sym in _DERIVED:
                kind = _DERIVED[sym]
                pts = [t for t in _OGTT_TIMES if _available(frame, f"{kind}{t}")]
                if 0 not in pts or 120 not in pts or len(pts) < 3:
                    missing.append(f"{sym} (needs OGTT {'glucose' if kind == 'G' else 'insulin'} at 0 and 120 min and at "
                                   f"least one more time point; found {', '.join(f'{kind}{t}' for t in pts) or 'none'})")
                    continue
                cols = [f"{kind}{t}" for t in pts]
                var_for_units = f"{kind}0"
                canon = frame[cols].mean(axis=1, skipna=False)             # a row with a gap in the profile stays NaN
                notes.append(f"{sym} is the simple mean of the OGTT samples present ({', '.join(cols)}); the source "
                             f"formula does not define the averaging, so this is a ClawBio derivation, not in source")
                base_var = var_for_units
            else:
                base_var = SYMBOL_ALIASES.get(sym, sym)
                if base_var not in rt.VARIABLES or not _available(frame, base_var):
                    missing.append(sym if base_var == sym else f"{sym} (fasting glucose, column {base_var})")
                    continue
                canon = frame[base_var]
            target = stated.get(sym)
            if target is None:
                target = rt.VARIABLES[base_var]["canonical_unit"]
                assumed.append(sym)
                notes.append(f"unit of {sym} is not stated in the source; {target} assumed")
            try:
                f = rt.from_canonical(base_var, 1.0, target)
            except ValueError:
                missing.append(f"{sym} (source unit {target!r} cannot be converted)")
                continue
            inputs[sym] = canon * f
        if missing:
            skipped.append({"id": iid, "name": name, "status": status,
                            "reason": "missing variables: " + "; ".join(missing)})
            continue
        df = pd.DataFrame(inputs)
        out = np.full(len(df), np.nan)
        arr = df.to_numpy(dtype=float)
        for i in range(len(df)):
            row = arr[i]
            if not np.isfinite(row).all():
                continue
            try:
                out[i] = rt.safe_eval(expr, dict(zip(df.columns, row)))
            except ValueError:
                pass                                             # undefined for this participant: stays NaN
        columns[iid] = pd.Series(out, index=frame.index)
        computed.append({"id": iid, "name": name, "tier": _index_tier(index), "expression": expr, "variables": symbols,
                         "assumed_units": assumed, "notes": "; ".join(dict.fromkeys(notes)),
                         "formula_status": status, "formula_source": index.get("formula", {}).get("source_url", ""),
                         "formula_scope": index.get("formula", {}).get("scope", ""),
                         "clamp_validated": index.get("clamp_validated")})
    return ComparatorResult(values=pd.DataFrame(columns, index=frame.index), computed=computed, skipped=skipped)


def orient(values: pd.Series, m: pd.Series) -> tuple[pd.Series, int]:
    """Flip an index so that higher always means more insulin-sensitive (rises with M).

    The sign is the sign of the Spearman correlation with M on the participants where both exist. The published
    formulas have no fitted parameters, so this costs one bit; it is reported as `orientation`, not hidden.
    """
    a = pd.concat([pd.Series(values), pd.Series(m)], axis=1).dropna()
    if len(a) < 3 or a.iloc[:, 0].nunique() < 2:
        raise ValueError("an index needs at least 3 participants and some variation to be oriented")
    rho = stats.spearmanr(a.iloc[:, 0], a.iloc[:, 1]).statistic
    if not math.isfinite(rho):
        raise ValueError("index and M have no usable correlation")
    sign = -1 if rho < 0 else 1
    return values * sign, sign
