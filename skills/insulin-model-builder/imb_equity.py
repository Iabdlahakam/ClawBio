"""imb_equity.py: performance of each tier's best model and of every comparator index by subgroup.

Subgroups come from the dictionary: SEX (female or male) and a population label (`population`, or its aliases
ancestry, ethnicity, country). The label is a stratifier only; it is never a model input. For each tier, the best
exportable model (out-of-fold predictions) and each published index computed on the same participants are scored in each
subgroup: n, events, Spearman with M and AUC for clamp-defined insulin resistance, each with a percentile bootstrap
95% CI. The insulin-resistance rule is the one used for the whole cohort; it is not re-derived per subgroup.

Flag rule. A subgroup is compared with all other participants who have a recorded label for that stratifier, on the
same score and the same tier cohort (the pooled estimate is reported alongside for context). The drop is the others'
estimate minus the subgroup's, with a percentile bootstrap 95% CI on that difference (the two groups are resampled
independently). A drop of Spearman of at least DROP_SPEARMAN, or of AUC of at least DROP_AUC, is material. The subgroup
is `flagged` when the drop is material and its CI lies wholly above 0, `watch` when the drop is material but the CI
includes 0 (a small or noisy subgroup), otherwise `ok`. A CI on the difference, not on the subgroup alone, keeps
sampling noise in the comparison group from producing flags. A subgroup under `min_n` participants, or with fewer than 5 in a class (AUC only), is
`not_estimated`. The reference is the other participants rather than the pooled cohort because the pooled estimate
contains the subgroup and so dilutes the gap. Thresholds are screening defaults, not clinical limits, and the check is descriptive: a
subgroup can differ by chance, by case mix or by measurement, and a clean result does not show the model is fair.

Public surface: classify, subgroup_stats, equity_check, DROP_SPEARMAN, DROP_AUC, MIN_N
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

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


imb_metrics = _sibling("imb_metrics")

DROP_SPEARMAN = 0.10
DROP_AUC = 0.05
MIN_N = 20
MIN_PER_CLASS = 5
NAN = float("nan")
_EPS = 1e-9
_SEX_LABEL = {0.0: "F", 1.0: "M"}
_RANK = {"ok": 0, "watch": 1, "flagged": 2}


def _finite(x) -> bool:
    return x is not None and isinstance(x, (int, float, np.floating)) and math.isfinite(float(x))


def classify(*, drop, drop_ci_low, threshold: float) -> str:
    """`flagged`, `watch`, `ok` or `not_estimated` for one metric of one subgroup. `drop` is the others' estimate minus
    the subgroup's; `drop_ci_low` is the lower end of its bootstrap 95% CI."""
    if not (_finite(drop) and _finite(drop_ci_low)):
        return "not_estimated"
    if drop < threshold - _EPS:
        return "ok"
    return "flagged" if drop_ci_low > 0 else "watch"


def subgroup_stats(m, s, labels, *, n_boot: int = 1000, seed: int = 0, min_n: int = MIN_N,
                   keep_draws: bool = False) -> dict:
    """n, events, Spearman and AUC (IR = 1, `s` oriented so that higher means more sensitive) with bootstrap CIs.

    Raises ValueError on NaN or infinity. Too few participants, a constant variable or a missing class give NaN for the
    affected metric and say why in `note`. `keep_draws` adds `_draws`, the bootstrap draws (Spearman, AUC)."""
    m, s, lab = np.asarray(m, dtype=float), np.asarray(s, dtype=float), np.asarray(labels).astype(int)
    if not (m.shape == s.shape == lab.shape and m.ndim == 1):
        raise ValueError("equity: m, s and labels must be one-dimensional and the same length")
    if not (np.isfinite(m).all() and np.isfinite(s).all()):
        raise ValueError("equity: values must be finite (no NaN or infinity)")
    out = {"n": int(len(m)), "n_events": int(lab.sum()), "spearman": NAN, "spearman_ci_low": NAN,
           "spearman_ci_high": NAN, "auc": NAN, "auc_ci_low": NAN, "auc_ci_high": NAN, "note": ""}
    if len(m) < min_n:
        out["note"] = f"fewer than {min_n} participants"
        return out
    notes = []
    if keep_draws:
        out["_draws"] = imb_metrics.bootstrap_draws(m, s, lab, n_boot=n_boot, seed=seed)
    if np.ptp(m) == 0 or np.ptp(s) == 0:
        notes.append("constant M or score: no correlation")
    else:
        c = imb_metrics.correlations(m, s, n_boot=n_boot, seed=seed)["spearman"]
        out.update(spearman=c["estimate"], spearman_ci_low=c["ci_low"], spearman_ci_high=c["ci_high"])
    if lab.sum() < MIN_PER_CLASS or len(lab) - lab.sum() < MIN_PER_CLASS:
        notes.append(f"fewer than {MIN_PER_CLASS} participants in one class of the IR rule: no AUC")
    else:
        a = imb_metrics.auc_bootstrap(lab, -s, n_boot=n_boot, seed=seed)
        out.update(auc=a["auc"], auc_ci_low=a["ci_low"], auc_ci_high=a["ci_high"])
    out["note"] = "; ".join(notes)
    return out


def _stratifiers(ds) -> dict:
    """name -> Series of labels (NaN = not recorded) indexed like ds.frame."""
    out = {}
    if "SEX" in ds.frame.columns:
        out["SEX"] = ds.frame["SEX"].map(_SEX_LABEL)
    if getattr(ds, "population", None) is not None:
        out["population"] = ds.population.reindex(ds.frame.index)
    return out


def _diff_ci(others: np.ndarray, sub: np.ndarray) -> tuple[float, float]:
    d = others - sub
    d = d[np.isfinite(d)]
    if len(d) < 10:
        return NAN, NAN
    lo, hi = np.percentile(d, [2.5, 97.5])
    return float(lo), float(hi)


def _status(row: dict) -> str:
    sp = classify(drop=row["drop_spearman"], drop_ci_low=row["drop_spearman_ci_low"], threshold=DROP_SPEARMAN)
    au = classify(drop=row["drop_auc"], drop_ci_low=row["drop_auc_ci_low"], threshold=DROP_AUC)
    row["status_spearman"], row["status_auc"] = sp, au
    known = [x for x in (sp, au) if x != "not_estimated"]
    return max(known, key=_RANK.get) if known else "not_estimated"


def equity_check(ds, analysis, *, n_boot: int = 1000, seed: int = 0, min_n: int = MIN_N) -> dict | None:
    """The equity check for every tier of `analysis`; None when the dictionary has neither SEX nor a population."""
    strat = _stratifiers(ds)
    if not strat:
        return None
    names = {c["id"]: c["name"] for c in analysis.comparators.computed}
    rows = []
    for t, tr in analysis.tiers.items():
        yv = tr.y.to_numpy(dtype=float)
        subjects = [("model", tr.best, tr.best, tr.methods[tr.best]["oof"], np.ones(len(tr.X), dtype=bool)),
                    *[("index", cid, names.get(cid, cid), ix["score"], ix["valid"]) for cid, ix in tr.indices.items()]]
        for kind, subject, label, score, ok in subjects:
            m, lab = yv[ok], tr.labels[ok]
            idx = tr.X.index[ok]
            tseed = seed + 7919 * t
            overall = subgroup_stats(m, score, lab, n_boot=n_boot, seed=tseed, min_n=min_n)
            for sname, labels in strat.items():
                lv = labels.reindex(idx)
                recorded = lv.notna().to_numpy()
                for level in sorted(lv.dropna().unique()):
                    sel = (lv == level).to_numpy()
                    oth = recorded & ~sel
                    st = subgroup_stats(m[sel], score[sel], lab[sel], n_boot=n_boot, seed=tseed, min_n=min_n, keep_draws=True)
                    rest = subgroup_stats(m[oth], score[oth], lab[oth], n_boot=n_boot, seed=tseed + 1, min_n=min_n,
                                          keep_draws=True)
                    (st_sp, st_au), (rs_sp, rs_au) = st.pop("_draws", (None, None)), rest.pop("_draws", (None, None))
                    sp_lo, sp_hi = _diff_ci(rs_sp, st_sp) if st_sp is not None else (NAN, NAN)
                    au_lo, au_hi = _diff_ci(rs_au, st_au) if st_au is not None else (NAN, NAN)
                    row = {"tier": f"T{t}", "kind": kind, "subject": subject, "subject_name": label, "stratifier": sname,
                           "subgroup": str(level), **st, "overall_n": overall["n"],
                           "overall_spearman": overall["spearman"], "overall_auc": overall["auc"],
                           "others_n": rest["n"], "others_spearman": rest["spearman"], "others_auc": rest["auc"],
                           "drop_spearman": rest["spearman"] - st["spearman"],
                           "drop_auc": rest["auc"] - st["auc"],
                           "drop_spearman_ci_low": sp_lo if _finite(st["spearman"]) and _finite(rest["spearman"]) else NAN,
                           "drop_spearman_ci_high": sp_hi if _finite(st["spearman"]) and _finite(rest["spearman"]) else NAN,
                           "drop_auc_ci_low": au_lo if _finite(st["auc"]) and _finite(rest["auc"]) else NAN,
                           "drop_auc_ci_high": au_hi if _finite(st["auc"]) and _finite(rest["auc"]) else NAN}
                    row["status"] = _status(row)
                    rows.append(row)
    summary_strat = []
    for sname, labels in strat.items():
        summary_strat.append({"name": sname, "levels": sorted(map(str, labels.dropna().unique())),
                              "n_unrecorded": int(labels.isna().sum())})
    flags = [r for r in rows if r["status"] == "flagged"]
    watch = [r for r in rows if r["status"] == "watch"]
    return {"stratifiers": summary_strat, "rows": rows, "flags": flags, "watch": watch, "min_n": min_n,
            "drop_spearman": DROP_SPEARMAN, "drop_auc": DROP_AUC, "n_boot": n_boot,
            "reference": "all other participants with a recorded label, on the same score and tier cohort",
            "ir_rule_note": "clamp-defined IR uses the cohort-wide rule; it is not re-derived per subgroup"}
