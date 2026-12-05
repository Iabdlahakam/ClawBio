"""imb_export.py: write a fitted formula as a reusable, self-validating scoring function.

Two files are written to `out_dir`:
    model_T<tier>.json   the formula as data: variables with accepted units, plausible and training ranges, terms
    imb_scoring.py       a byte copy of imb_runtime.py (standard library only): load_model(path).score(record)

Only formula models can be exported. A boosted ensemble is a performance ceiling, not a scoring function.

Public surface: export_model, build_spec
"""

from __future__ import annotations

import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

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
EXPORTABLE = ("elastic_net", "symbolic")


def build_spec(description: dict, *, tier: int, method: str, X: pd.DataFrame, variables_meta: dict, outcome_unit: str,
               insulin_pmol_per_uU: float, created_by: str | None = None) -> dict:
    if method not in EXPORTABLE or "terms" not in description:
        raise ValueError(f"{method} cannot be exported: only closed-form formula models (elastic_net, symbolic) are "
                         f"exportable; gradient boosting is a performance ceiling")
    used = []
    for t in description["terms"]:
        for n in sorted(rt.expression_names(t["expr"])):
            if n not in used:
                used.append(n)
    ordered = [c for c in X.columns if c in used]
    variables = []
    for name in ordered:
        meta = variables_meta.get(name, {})
        col = X[name].to_numpy(dtype=float)
        if name in rt.VARIABLES:
            cat = rt.VARIABLES[name]
            entry = {"name": name, "kind": cat["kind"], "canonical_unit": cat["canonical_unit"],
                     "accepted_units": list(cat["display"]), "label": cat["label"]}
            if cat["kind"] == "categorical":
                entry["levels"] = dict(cat["levels"])
            else:
                lo = meta.get("plausible_min")
                hi = meta.get("plausible_max")
                entry["plausible_min"] = float(cat["min"] if lo is None else lo)
                entry["plausible_max"] = float(cat["max"] if hi is None else hi)
        else:
            unit = meta.get("canonical_unit", "as-recorded")
            entry = {"name": name, "kind": "numeric", "canonical_unit": unit, "accepted_units": [unit], "label": name}
            for k_in, k_out in (("plausible_min", "plausible_min"), ("plausible_max", "plausible_max")):
                if meta.get(k_in) is not None:
                    entry[k_out] = float(meta[k_in])
        if entry["kind"] == "numeric":
            entry["train_min"], entry["train_max"] = float(col.min()), float(col.max())
        variables.append(entry)
    return {"schema": rt.MODEL_SCHEMA, "name": f"T{tier}_{method}", "tier": tier, "method": method,
            "outcome": {"name": "M", "unit": outcome_unit, "meaning": "predicted steady-state clamp M value"},
            "variables": variables, "intercept": float(description["intercept"]),
            "terms": [{"coef": float(t["coef"]), "expr": t["expr"]} for t in description["terms"]],
            "target_transform": description.get("target_transform", "identity"),
            "insulin_pmol_per_uU": float(insulin_pmol_per_uU), "trained_on": {"n": int(len(X))},
            "formula": description.get("formula", ""), "created_by": created_by or "insulin-model-builder",
            "disclaimer": rt.DISCLAIMER}


def _record(row: pd.Series, spec: dict) -> dict:
    rec = {}
    for v in spec["variables"]:
        val = float(row[v["name"]])
        if v["kind"] == "categorical":
            inv = {c: k for k, c in v["levels"].items()}
            rec[v["name"]] = (inv[int(round(val))], "category")
        else:
            rec[v["name"]] = (val, v["canonical_unit"])
    return rec


def export_model(fitted, *, tier: int, method: str, X: pd.DataFrame, variables_meta: dict, out_dir, outcome_unit: str,
                 insulin_pmol_per_uU: float, created_by: str | None = None) -> dict:
    spec = build_spec(fitted.describe(), tier=tier, method=method, X=X, variables_meta=variables_meta,
                      outcome_unit=outcome_unit, insulin_pmol_per_uU=insulin_pmol_per_uU, created_by=created_by)
    model = rt.ScoringModel.from_spec(spec)
    # self-check: the exported function must reproduce the fitted model on training rows, in canonical units
    sample = X.iloc[np.linspace(0, len(X) - 1, num=min(len(X), 50)).astype(int)]
    want = fitted.predict(sample)
    got = np.array(model.score_many([_record(r, spec) for _, r in sample.iterrows()]))
    if not np.allclose(got, want, rtol=1e-6, atol=1e-8):
        raise RuntimeError(f"export self-check failed for tier {tier} {method}: the scoring function does not "
                           f"reproduce the fitted model (max difference {np.max(np.abs(got - want)):.3g})")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    model_json = out / f"model_T{tier}.json"
    model_json.write_text(json.dumps(spec, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    scoring_py = out / "imb_scoring.py"
    shutil.copyfile(_HERE / "imb_runtime.py", scoring_py)
    return {"model_json": model_json, "scoring_py": scoring_py, "spec": spec, "self_check_rows": len(sample)}
