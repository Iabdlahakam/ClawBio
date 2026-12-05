"""imb_data.py: read an individual-level clamp CSV plus a data dictionary into canonical units.

Nothing here is specific to one study. The dictionary maps each CSV column to a variable name and states its unit;
a dataset such as RISC is dropped in by writing that dictionary, not by editing code.

Dictionary columns (CSV): column, variable, unit, and optionally tier, min, max, description.
    variable   one of the catalogue names in imb_runtime.VARIABLES (BMI, G0, TG, I0, G120, ...), or
               id (participant id), m_value (clamp M, exactly one), group (cluster/family id for grouped folds),
               population (also written ancestry, ethnicity or country: a label used only for the equity check, never
               a model input; at most one),
               or any other name: a dataset-specific candidate, which then needs `tier` (1-4) and is not converted.
    unit       the unit the column is stored in; converted to the catalogue's canonical unit on load.
    tier       1 anthropometric, 2 fasting glucose and lipids, 3 fasting insulin, 4 OGTT (or T1..T4 / names).
    min, max   plausibility limits in the column's own unit, replacing the catalogue defaults.

Public surface: Dataset, load_dictionary, load_dataset, available_tiers, tier_cohort, TIER_NAMES
"""

from __future__ import annotations

import importlib.util
import math
import sys
from dataclasses import dataclass, field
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

TIER_NAMES = {1: "T1 anthropometrics", 2: "T2 + fasting glucose and lipids", 3: "T3 + fasting insulin", 4: "T4 + OGTT"}
_SPECIAL = {"id", "m_value", "group", "population"}
_POPULATION_ALIASES = {"population", "ancestry", "ethnicity", "country"}
_MISSING_TOKENS = {"", "na", "nan", "null", "none", "."}
_TIER_WORDS = {"anthropometric": 1, "anthropometrics": 1, "fasting_routine_lab": 2, "fasting": 2, "lab": 2,
               "insulin": 3, "ogtt": 4}


@dataclass
class Dataset:
    frame: pd.DataFrame                      # index = participant id; columns: M and every variable, canonical units
    variables: dict[str, dict]               # name -> meta (tier, kind, canonical_unit, source_column, ...)
    m_source_unit: str
    m_unit: str                              # unit of the M column in `frame` (mg/kg/min unless not convertible)
    quality: dict
    groups: pd.Series | None = None
    population: pd.Series | None = None      # label per participant (NaN = not recorded); equity check only, never a feature
    rows: pd.Series | None = None            # 1-based position of each kept row in the input file
    source_name: str = ""
    notes: list[str] = field(default_factory=list)


def _clean(cell) -> str:
    return str(cell).strip()


def _parse_tier(text: str, variable: str) -> int:
    t = text.strip().lower()
    if t.startswith("t") and t[1:].isdigit():
        t = t[1:]
    if t.isdigit() and 1 <= int(t) <= 4:
        return int(t)
    if t in _TIER_WORDS:
        return _TIER_WORDS[t]
    raise ValueError(f"dictionary: tier {text!r} for {variable} is not 1-4 (anthropometric, fasting lab, insulin, OGTT)")


def _canonical_variable_name(raw: str) -> str:
    v = raw.strip()
    if v.lower() in _POPULATION_ALIASES:
        return "population"
    if v.lower() in _SPECIAL:
        return v.lower()
    if v.upper() in rt.VARIABLES:
        return v.upper()
    return v


def load_dictionary(path) -> list[dict]:
    """Read and validate the dictionary; returns one dict per row with normalised fields."""
    try:
        d = pd.read_csv(path, dtype=str, keep_default_na=False)
    except (OSError, pd.errors.ParserError, UnicodeError) as exc:
        raise ValueError(f"cannot read the data dictionary {Path(path).name}: {exc}") from None
    d.columns = [c.strip().lower() for c in d.columns]
    for need in ("column", "variable", "unit"):
        if need not in d.columns:
            raise ValueError(f"dictionary needs the columns column, variable, unit; missing {need!r}")
    rows, seen_cols, seen_vars = [], set(), set()
    for _, r in d.iterrows():
        col, var = _clean(r["column"]), _canonical_variable_name(_clean(r["variable"]))
        if not col and not var:
            continue
        if not col or not var:
            raise ValueError(f"dictionary row with column={col!r}, variable={var!r}: both are required")
        if col in seen_cols:
            raise ValueError(f"dictionary: column {col!r} is mapped twice")
        if var in seen_vars:
            raise ValueError(f"dictionary: variable {var!r} is mapped more than once (twice or more)")
        seen_cols.add(col)
        seen_vars.add(var)
        row = {"column": col, "variable": var, "unit": _clean(r["unit"]),
               "tier": _clean(r["tier"]) if "tier" in d.columns else "",
               "min": _clean(r["min"]) if "min" in d.columns else "",
               "max": _clean(r["max"]) if "max" in d.columns else "",
               "description": _clean(r["description"]) if "description" in d.columns else ""}
        rows.append(row)
    if sum(1 for r in rows if r["variable"] == "m_value") != 1:
        raise ValueError("dictionary must map exactly one column to m_value (the clamp M value)")
    return rows


def _limit(text: str, what: str):
    if text == "":
        return None
    try:
        v = float(text)
    except ValueError:
        raise ValueError(f"dictionary: {what} limit {text!r} is not a number") from None
    if not math.isfinite(v):
        raise ValueError(f"dictionary: {what} limit {text!r} is not finite")
    return v


def _numeric_column(series: pd.Series) -> tuple[pd.Series, int, int]:
    """(values, n_missing, n_non_numeric). Blank and NA-like cells are missing; any other unparseable text is counted."""
    s = series.astype(str).str.strip()
    missing = s.str.lower().isin(_MISSING_TOKENS)
    num = pd.to_numeric(s.where(~missing), errors="coerce")
    non_numeric = (~missing) & num.isna()
    inf = np.isinf(num.to_numpy(dtype=float, na_value=np.nan))
    num = num.where(~inf)
    non_numeric = non_numeric | pd.Series(inf, index=s.index)
    return num.astype(float), int(missing.sum()), int(non_numeric.sum())


def load_dataset(csv_path, dictionary_path, *, insulin_pmol_per_uU: float = rt.DEFAULT_INSULIN_PMOL_PER_UU) -> Dataset:
    csv_path = Path(csv_path)
    rows = load_dictionary(dictionary_path)
    try:
        raw = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    except (OSError, pd.errors.ParserError, UnicodeError) as exc:
        raise ValueError(f"cannot read the data file {csv_path.name}: {exc}") from None
    raw.columns = [c.strip() for c in raw.columns]
    for r in rows:
        if r["column"] not in raw.columns:
            raise ValueError(f"dictionary column {r['column']!r} is not in the data file {csv_path.name}")

    n_rows = len(raw)
    id_row = next((r for r in rows if r["variable"] == "id"), None)
    if id_row:
        ids = raw[id_row["column"]].astype(str).str.strip()
        if (ids == "").any():
            raise ValueError("participant id column has blank cells")
        dup = ids[ids.duplicated()]
        if len(dup):
            raise ValueError(f"duplicate participant id {dup.iloc[0]!r} ({len(dup)} duplicated rows)")
    else:
        ids = pd.Series([str(i + 1) for i in range(n_rows)])
    ids.index = range(n_rows)

    quality: dict = {"n_rows_read": n_rows, "variables": {}}
    variables: dict[str, dict] = {}
    cols: dict[str, pd.Series] = {}
    groups = population = None
    m_source_unit, m_unit, m_series = "", rt.M_CANONICAL_UNIT, None

    for r in rows:
        var, col, unit = r["variable"], r["column"], r["unit"]
        if var == "id":
            continue
        if var == "group":
            groups = raw[col].astype(str).str.strip()
            groups.index = range(n_rows)
            continue
        if var == "population":
            lab = raw[col].astype(str).str.strip()
            population = lab.where(~lab.str.lower().isin(_MISSING_TOKENS))
            population.index = range(n_rows)
            continue
        lo_in, hi_in = _limit(r["min"], f"{var} min"), _limit(r["max"], f"{var} max")
        if var == "m_value":
            if not unit:
                raise ValueError("dictionary: the m_value row needs a unit (for example mg/kg/min)")
            vals, n_miss, n_bad = _numeric_column(raw[col])
            if rt.m_unit_known(unit):
                factor, m_unit = rt.M_UNITS[rt.normalise_unit(unit)], rt.M_CANONICAL_UNIT
                lo, hi = (rt.M_LIMITS[0], rt.M_LIMITS[1]) if lo_in is None and hi_in is None else (
                    None if lo_in is None else lo_in * factor, None if hi_in is None else hi_in * factor)
            else:
                factor, m_unit = 1.0, unit
                lo, hi = lo_in, hi_in
            vals = vals * factor
            oor = pd.Series(False, index=vals.index)
            if lo is not None:
                oor |= vals < lo
            if hi is not None:
                oor |= vals > hi
            quality["m"] = {"n_missing": n_miss, "non_numeric": n_bad, "out_of_range": int(oor.sum())}
            m_series = vals.where(~oor)
            m_source_unit = unit
            continue

        known = var in rt.VARIABLES
        if known:
            spec = rt.VARIABLES[var]
            if r["tier"] and _parse_tier(r["tier"], var) != spec["tier"]:
                raise ValueError(f"dictionary: {var} is a tier-{spec['tier']} variable; tier {r['tier']!r} contradicts it")
            tier, kind = spec["tier"], spec["kind"]
            if not unit:
                raise ValueError(f"dictionary: {var} needs a unit ({', '.join(rt.accepted_units(var))})")
            if kind == "numeric":
                try:
                    rt.convert(var, 1.0, unit, insulin_pmol_per_uU=insulin_pmol_per_uU)
                except ValueError as exc:
                    raise ValueError(f"dictionary: {exc}") from None
        else:
            if not r["tier"]:
                raise ValueError(f"dictionary: {var!r} is not a catalogue variable; give it a tier (1-4)")
            tier, kind = _parse_tier(r["tier"], var), "numeric"
            if not unit:
                raise ValueError(f"dictionary: {var} needs a unit (free text; it is not converted)")

        if kind == "categorical":
            s = raw[col].astype(str).str.strip()
            missing = s.str.lower().isin(_MISSING_TOKENS)
            enc = []
            for v, miss in zip(s, missing):
                if miss:
                    enc.append(np.nan)
                else:
                    try:
                        enc.append(float(rt.encode_sex(v)))
                    except ValueError as exc:
                        raise ValueError(f"{exc} (column {col!r}; female=0, male=1)") from None
            vals = pd.Series(enc, index=range(n_rows), dtype=float)
            n_miss, n_bad, n_oor = int(missing.sum()), 0, 0
            lo = hi = None
            canonical_unit = "category"
        else:
            vals, n_miss, n_bad = _numeric_column(raw[col])
            if known:
                f = rt.convert(var, 1.0, unit, insulin_pmol_per_uU=insulin_pmol_per_uU)
                vals = vals * f
                canonical_unit = rt.VARIABLES[var]["canonical_unit"]
                lo = rt.VARIABLES[var]["min"] if lo_in is None else lo_in * f
                hi = rt.VARIABLES[var]["max"] if hi_in is None else hi_in * f
            else:
                canonical_unit, lo, hi = unit, lo_in, hi_in
            oor = pd.Series(False, index=vals.index)
            if lo is not None:
                oor |= vals < lo
            if hi is not None:
                oor |= vals > hi
            n_oor = int(oor.sum())
            vals = vals.where(~oor)
        cols[var] = vals
        variables[var] = {"tier": tier, "kind": kind, "canonical_unit": canonical_unit, "source_column": col,
                          "source_unit": unit, "plausible_min": lo, "plausible_max": hi, "custom": not known}
        quality["variables"][var] = {"n_missing": n_miss, "non_numeric": n_bad, "out_of_range": n_oor,
                                     "n_valid": int(vals.notna().sum())}

    if m_series is None:  # load_dictionary guarantees one m_value row; kept as a guard
        raise ValueError("dictionary must map exactly one column to m_value")
    frame = pd.DataFrame({"M": m_series, **cols})
    frame.index = ids.to_numpy()
    if groups is not None:
        groups.index = frame.index
    if population is not None:
        population.index = frame.index
    rows_all = pd.Series(np.arange(1, n_rows + 1), index=frame.index)
    keep = frame["M"].notna()
    quality["n_missing_outcome"] = int((~keep).sum())
    frame = frame[keep]
    rows_kept = rows_all[keep]
    if groups is not None:
        groups = groups[keep]
    if population is not None:
        population = population[keep]
    quality["n_rows"] = len(frame)
    if len(frame) == 0:
        raise ValueError("no row has a usable M value")
    order = sorted(variables, key=lambda v: (variables[v]["tier"], list(variables).index(v)))
    frame = frame[["M"] + order]
    variables = {v: variables[v] for v in order}
    return Dataset(frame=frame, variables=variables, m_source_unit=m_source_unit, m_unit=m_unit, quality=quality,
                   groups=groups, population=population, rows=rows_kept, source_name=csv_path.name)


def available_tiers(ds: Dataset) -> dict[int, list[str]]:
    """Cumulative variable lists for every tier that contributes at least one variable of its own."""
    out: dict[int, list[str]] = {}
    for t in (1, 2, 3, 4):
        own = [v for v, m in ds.variables.items() if m["tier"] == t and ds.quality["variables"][v]["n_valid"] > 0]
        if own:
            out[t] = [v for v, m in ds.variables.items() if m["tier"] <= t and ds.quality["variables"][v]["n_valid"] > 0]
    return out


def tier_cohort(ds: Dataset, tier: int):
    """(X, y, groups) for the complete cases of every variable up to `tier`."""
    names = available_tiers(ds).get(tier)
    if names is None:
        raise ValueError(f"tier {tier} has no variables of its own in this dataset")
    X = ds.frame[names].dropna()
    y = ds.frame.loc[X.index, "M"]
    g = ds.groups.loc[X.index].to_numpy() if ds.groups is not None else None
    return X, y, g
