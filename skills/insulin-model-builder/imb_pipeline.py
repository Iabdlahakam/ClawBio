"""imb_pipeline.py: run every tier, method and comparator and collect the numbers. Writes no files.

For each cost tier with variables in the dictionary:
    1. complete-case cohort of every variable up to the tier (imb_data.tier_cohort)
    2. nested cross-validation of elastic net, symbolic regression and gradient boosting (imb_cv)
    3. agreement, discrimination for clamp-defined IR, calibration and Bland-Altman of the out-of-fold predictions
    4. every published index with an evaluable formula, computed on the same participants and oriented so that higher
       means more sensitive
    5. paired comparison of each method with each index: DeLong (AUC), Williams (Pearson) and a paired bootstrap
       (Spearman), with Holm adjustment across indices
    6. a final refit of the exportable methods on the whole cohort, and the best exportable one chosen by out-of-fold RMSE

Public surface: run_analysis, AnalysisResult, TierResult, choose_best, ir_definition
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
imb_data = _sibling("imb_data")
imb_indices = _sibling("imb_indices")
imb_models = _sibling("imb_models")
imb_cv = _sibling("imb_cv")
imb_metrics = _sibling("imb_metrics")
imb_synth = _sibling("imb_synth")

MIN_ROWS = 30
MIN_PER_CLASS = 5
METHOD_ORDER = ("elastic_net", "symbolic", "gradient_boosting")
EXPORTABLE = ("elastic_net", "symbolic")
PARSIMONY_RMSE = 1.01      # the symbolic formula is preferred while its RMSE is within 1% of the best exportable model
NAN = float("nan")


@dataclass
class TierResult:
    tier: int
    X: pd.DataFrame
    y: pd.Series
    labels: np.ndarray
    groups: np.ndarray | None
    methods: dict = field(default_factory=dict)        # name -> dict(oof, fold_of, descriptions, agreement, auc, ...)
    indices: dict = field(default_factory=dict)        # id -> dict(sign, n, agreement, auc, valid(bool mask), score)
    index_notes: dict = field(default_factory=dict)    # id -> why it could not be evaluated in this cohort
    paired: list = field(default_factory=list)
    final: dict = field(default_factory=dict)          # name -> (fitted, description)
    best: str | None = None
    best_reason: str = ""
    recovery: dict | None = None


@dataclass
class AnalysisResult:
    tiers: dict
    tiers_skipped: dict
    comparators: object
    ir: dict
    settings: dict
    planted_truth: dict | None


def ir_definition(m: pd.Series, unit: str, *, cutoff: float | None, quantile: float | None) -> dict:
    """The clamp-defined insulin resistance rule in the analysis unit."""
    if (cutoff is None) == (quantile is None):
        raise ValueError("give exactly one of cutoff or quantile")
    if cutoff is not None:
        value, source = float(cutoff), "user-specified cut-off"
    else:
        value, source = float(np.quantile(m.to_numpy(dtype=float), quantile)), f"sample {quantile * 100:g}th percentile of M"
    labels = (m.to_numpy(dtype=float) < value).astype(int)
    return {"cutoff": value, "unit": unit, "quantile": quantile, "source": source, "rule": f"M < {value:.4g} {unit}",
            "n_events": int(labels.sum()), "n": int(len(labels)),
            "data_dependent": quantile is not None}


def choose_best(methods: dict) -> tuple[str, str]:
    """Best exportable method by out-of-fold RMSE; the symbolic formula wins a near tie (within PARSIMONY_RMSE)."""
    rmse = {k: methods[k]["agreement"]["rmse"]["estimate"] for k in EXPORTABLE if k in methods}
    lowest = min(rmse, key=rmse.get)
    if "symbolic" in rmse and rmse["symbolic"] <= PARSIMONY_RMSE * rmse[lowest]:
        if lowest != "symbolic":
            return "symbolic", (f"symbolic RMSE {rmse['symbolic']:.3f} is within 1% of {lowest} {rmse[lowest]:.3f}; "
                                f"the closed form is preferred")
        return "symbolic", f"lowest out-of-fold RMSE ({rmse['symbolic']:.3f})"
    return lowest, f"lowest out-of-fold RMSE ({rmse[lowest]:.3f})"


def _class_ok(labels: np.ndarray) -> bool:
    return labels.sum() >= MIN_PER_CLASS and (len(labels) - labels.sum()) >= MIN_PER_CLASS


def _auc_block(labels: np.ndarray, score: np.ndarray, n_boot: int, seed: int) -> dict | None:
    if not _class_ok(labels):
        return None
    b = imb_metrics.auc_bootstrap(labels, score, n_boot=n_boot, seed=seed)
    d = imb_metrics.delong_auc(labels, score)
    return {"auc": b["auc"], "ci_low": b["ci_low"], "ci_high": b["ci_high"],
            "delong_ci_low": d["ci_low"], "delong_ci_high": d["ci_high"]}


def _skip_reason(tier: int, ds, tiers_all: dict, X: pd.DataFrame | None, labels: np.ndarray | None) -> str | None:
    if X is not None and len(X) < MIN_ROWS:
        return f"only {len(X)} participants have every variable up to this tier (minimum {MIN_ROWS})"
    if labels is not None and not _class_ok(labels):
        return (f"fewer than {MIN_PER_CLASS} participants in one class of the IR rule "
                f"({int(labels.sum())} insulin resistant of {len(labels)})")
    return None


_TIER_MISSING = {1: "no anthropometric variables in the dictionary",
                 2: "no fasting glucose or lipid variables in the dictionary",
                 3: "no fasting insulin variable in the dictionary",
                 4: "no OGTT variables in the dictionary"}


def run_analysis(ds, indices: dict, *, ir_cutoff: float | None, ir_quantile: float | None, outer_folds: int = 5,
                 inner_folds: int = 3, n_boot: int = 1000, seed: int = 0, planted_truth: dict | None = None,
                 progress=None) -> AnalysisResult:
    say = progress or (lambda msg: None)
    ir = ir_definition(ds.frame["M"], ds.m_unit, cutoff=ir_cutoff, quantile=ir_quantile)
    available = imb_data.available_tiers(ds)
    comp = imb_indices.compute_comparators(ds.frame, ds.variables, indices)
    tiers, skipped = {}, {}
    for t in (1, 2, 3, 4):
        if t not in available:
            skipped[f"T{t}"] = _TIER_MISSING[t]
            continue
        X, y, g = imb_data.tier_cohort(ds, t)
        labels = (y.to_numpy(dtype=float) < ir["cutoff"]).astype(int)
        why = _skip_reason(t, ds, available, X, None)
        if why is None and not _class_ok(labels):
            why = _skip_reason(t, ds, available, None, labels)
        if why:
            skipped[f"T{t}"] = why
            continue
        tr = TierResult(tier=t, X=X, y=y, labels=labels, groups=g)
        yv = y.to_numpy(dtype=float)
        tier_seed = seed + 7919 * t
        for name in METHOD_ORDER:
            say(f"[T{t}] {name}: nested cross-validation on {len(X)} participants ({len(X.columns)} variables)")
            res = imb_cv.nested_cv(imb_models.METHODS[name](), X, yv, groups=g, outer_folds=outer_folds,
                                   inner_folds=inner_folds, seed=tier_seed)
            oof = res.oof
            tr.methods[name] = {
                "oof": oof, "fold_of": res.fold_of, "descriptions": res.fold_descriptions,
                "agreement": imb_metrics.agreement(yv, oof, n_boot=n_boot, seed=tier_seed),
                "auc": _auc_block(labels, -oof, n_boot, tier_seed),
                "calibration": imb_metrics.calibration(yv, oof),
                "bland_altman": imb_metrics.bland_altman(yv, oof),
            }
        # comparators on the same participants
        for cid in comp.values.columns:
            v = comp.values[cid].loc[X.index]
            ok = np.isfinite(v.to_numpy(dtype=float))
            if ok.sum() < MIN_ROWS:
                tr.index_notes[cid] = f"computable for only {int(ok.sum())} of {len(X)} participants"
                continue
            try:
                oriented, sign = imb_indices.orient(v[ok], y[ok])
                lab = labels[ok]
                corr = imb_metrics.correlations(yv[ok], oriented.to_numpy(), n_boot=n_boot, seed=tier_seed)
            except ValueError as exc:
                tr.index_notes[cid] = str(exc)
                continue
            tr.indices[cid] = {"sign": sign, "n": int(ok.sum()), "valid": ok, "score": oriented.to_numpy(),
                               "agreement": corr, "auc": _auc_block(lab, -oriented.to_numpy(), n_boot, tier_seed)}
        # paired comparisons, Holm within (tier, method)
        for name in METHOD_ORDER:
            rows = []
            oof = tr.methods[name]["oof"]
            for cid, ix in tr.indices.items():
                ok = ix["valid"]
                m_r, a_r, b_r, lab_r = yv[ok], oof[ok], ix["score"], labels[ok]
                row = {"tier": f"T{t}", "model": name, "index_id": cid, "n_paired": int(ok.sum()),
                       "r_model": NAN, "r_index": NAN, "delta_pearson": NAN, "williams_p": NAN,
                       "auc_model": NAN, "auc_index": NAN, "delta_auc": NAN, "delong_p": NAN,
                       "delta_spearman": NAN, "delta_spearman_ci_low": NAN, "delta_spearman_ci_high": NAN,
                       "delta_spearman_boot_p": NAN}
                w = imb_metrics.williams_test(m_r, a_r, b_r)
                row.update(r_model=w["r1"], r_index=w["r2"], delta_pearson=w["delta"], williams_p=w["p"])
                b = imb_metrics.paired_bootstrap_delta(m_r, a_r, b_r, stat="spearman", n_boot=n_boot, seed=tier_seed)
                row.update(delta_spearman=b["delta"], delta_spearman_ci_low=b["ci_low"],
                           delta_spearman_ci_high=b["ci_high"], delta_spearman_boot_p=b["p"])
                if _class_ok(lab_r):
                    d = imb_metrics.delong_paired(lab_r, -a_r, -b_r)
                    row.update(auc_model=d["auc1"], auc_index=d["auc2"], delta_auc=d["delta"], delong_p=d["p"])
                rows.append(row)
            for key, out_key in (("delong_p", "delong_p_holm"), ("williams_p", "williams_p_holm")):
                ps = [r[key] for r in rows]
                finite = [i for i, p in enumerate(ps) if math.isfinite(p)]
                adj = imb_metrics.holm([ps[i] for i in finite])
                for r in rows:
                    r[out_key] = NAN
                for i, a in zip(finite, adj):
                    rows[i][out_key] = a
            tr.paired.extend(rows)
        # final refits for export, best exportable by out-of-fold RMSE
        for name in EXPORTABLE:
            fitted = imb_models.METHODS[name]().fit(X, yv, groups=g, seed=tier_seed + 31, inner_folds=inner_folds)
            tr.final[name] = (fitted, fitted.describe())
        tr.best, tr.best_reason = choose_best(tr.methods)
        if planted_truth is not None:
            tr.recovery = imb_synth.compare_recovery(planted_truth, tr.final["symbolic"][1])
        tiers[t] = tr
    if not tiers:
        raise ValueError("no tier could be analysed: " + "; ".join(f"{k}: {v}" for k, v in skipped.items()))
    return AnalysisResult(tiers=tiers, tiers_skipped=skipped, comparators=comp, ir=ir,
                          settings={"outer_folds": outer_folds, "inner_folds": inner_folds, "n_boot": n_boot, "seed": seed},
                          planted_truth=planted_truth)
