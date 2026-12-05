"""imb_report.py: tables, figures and report.md for one analysis. Pure presentation: no statistics are computed here
beyond summaries of numbers the pipeline already produced.

Public surface: write_tables, write_figures, write_report, performance_rows, cohort_summary
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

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
imb_models = _sibling("imb_models")
imb_pipeline = _sibling("imb_pipeline")

DISCLAIMER = rt.DISCLAIMER
LABELS = imb_models.METHOD_LABELS
NAN = float("nan")
# Okabe-Ito colour-blind-safe palette
COLOR = {"elastic_net": "#0072B2", "symbolic": "#D55E00", "gradient_boosting": "#009E73", "index": "#8c8c8c"}
LIMITS = [
    "Internal validation only: every participant is predicted by a model that never saw them, but the cohort is one "
    "dataset. Nothing here shows the models transport to another population; run them on an external clamp cohort.",
    "The best exportable model per tier is chosen by its out-of-fold RMSE, and that same out-of-fold error is then "
    "reported, so the chosen model's performance is slightly optimistic. Gradient boosting is shown only as a ceiling "
    "and is never exported.",
    "Bootstrap 95% CIs resample participants and keep the out-of-fold predictions fixed. They describe evaluation "
    "sampling variability, not the variability from refitting the models.",
    "The symbolic search is a fixed grammar (x, ln x, 1/x, sqrt x, x^2, products, ratios) with at most four terms, and "
    "prefers the simpler expression when two fit within about two residual variances. It will not find a form outside "
    "that grammar. A log-target formula predicts a median, not a mean.",
    "Comparator indices have no fitted parameters, but each is oriented (higher = more sensitive) by the sign of its "
    "Spearman correlation with M on the same participants. Where a source does not state a unit, the unit assumed is "
    "listed in tables/comparators.csv. The OGTT means used by Matsuda are a ClawBio derivation (simple mean of the "
    "samples present).",
    "The Williams test assumes roughly bivariate-normal data and compares Pearson correlations; Spearman differences "
    "use a paired bootstrap instead. Holm adjustment runs across indices within one tier and one model, not across "
    "tiers, models or test families.",
    "Complete cases per tier, no imputation: results assume missingness is unrelated to M given the variables. "
    "The cohort of each tier differs, so tiers are not compared on identical participants.",
    "A cut-off for clamp-defined insulin resistance given by the user is taken as given. A sample quantile is "
    "data-dependent and is labelled as such. No clinical cut-off is recommended here.",
    "No subgroup, centre or fairness analysis is run. Performance by sex, age or ancestry is not reported.",
]
LIMIT_EQUITY = (
    "The equity check is descriptive. Subgroups are the dictionary's labels only, each is compared with all other "
    "participants on the same score, and the flag thresholds (Spearman 0.10, AUC 0.05, difference CI above 0) are "
    "screening defaults, not clinical or regulatory limits. There is no multiplicity correction across the many "
    "subgroup rows, so an occasional flag can be chance and a clean result does not show a model is fair. A "
    "population label is a stand-in for ancestry, ethnicity or country and says nothing about biology; the "
    "clamp-defined IR rule is the cohort-wide one. No subgroup was used to fit or select a model.")


def _f(x, nd: int = 3) -> str:
    return "n/a" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{nd}f}"


def _ci(d: dict | None, nd: int = 3) -> str:
    if not d:
        return "n/a"
    lo = d.get("ci_low")
    hi = d.get("ci_high")
    est = d.get("estimate", d.get("auc"))
    return f"{_f(est, nd)} ({_f(lo, nd)} to {_f(hi, nd)})"


def _p(p) -> str:
    if p is None or (isinstance(p, float) and not math.isfinite(p)):
        return "n/a"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def _md_table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


# ---- tables ---------------------------------------------------------------------------------------------------------

def performance_rows(analysis) -> list[dict]:
    rows = []
    for t, tr in analysis.tiers.items():
        for name, m in tr.methods.items():
            a, au, cal, ba = m["agreement"], m["auc"] or {}, m["calibration"], m["bland_altman"]
            rows.append({
                "tier": f"T{t}", "subject": name, "kind": "model", "n": a["n"], "n_events": int(tr.labels.sum()),
                "pearson": a["pearson"]["estimate"], "pearson_ci_low": a["pearson"]["ci_low"], "pearson_ci_high": a["pearson"]["ci_high"],
                "spearman": a["spearman"]["estimate"], "spearman_ci_low": a["spearman"]["ci_low"], "spearman_ci_high": a["spearman"]["ci_high"],
                "auc": au.get("auc", NAN), "auc_ci_low": au.get("ci_low", NAN), "auc_ci_high": au.get("ci_high", NAN),
                "auc_delong_ci_low": au.get("delong_ci_low", NAN), "auc_delong_ci_high": au.get("delong_ci_high", NAN),
                "rmse": a["rmse"]["estimate"], "rmse_ci_low": a["rmse"]["ci_low"], "rmse_ci_high": a["rmse"]["ci_high"],
                "r2": a["r2"]["estimate"], "r2_ci_low": a["r2"]["ci_low"], "r2_ci_high": a["r2"]["ci_high"],
                "orientation": "", "cal_slope": cal["slope"], "cal_intercept": cal["intercept"], "citl": cal["citl"],
                "ba_bias": ba["bias"], "ba_loa_low": ba["loa_low"], "ba_loa_high": ba["loa_high"], "ba_slope": ba["slope"],
                "best_exportable": name == tr.best})
        for cid, ix in tr.indices.items():
            c, au = ix["agreement"], ix["auc"] or {}
            rows.append({
                "tier": f"T{t}", "subject": cid, "kind": "index", "n": ix["n"], "n_events": int(tr.labels[ix["valid"]].sum()),
                "pearson": c["pearson"]["estimate"], "pearson_ci_low": c["pearson"]["ci_low"], "pearson_ci_high": c["pearson"]["ci_high"],
                "spearman": c["spearman"]["estimate"], "spearman_ci_low": c["spearman"]["ci_low"], "spearman_ci_high": c["spearman"]["ci_high"],
                "auc": au.get("auc", NAN), "auc_ci_low": au.get("ci_low", NAN), "auc_ci_high": au.get("ci_high", NAN),
                "auc_delong_ci_low": au.get("delong_ci_low", NAN), "auc_delong_ci_high": au.get("delong_ci_high", NAN),
                "rmse": NAN, "rmse_ci_low": NAN, "rmse_ci_high": NAN, "r2": NAN, "r2_ci_low": NAN, "r2_ci_high": NAN,
                "orientation": ix["sign"], "cal_slope": NAN, "cal_intercept": NAN, "citl": NAN,
                "ba_bias": NAN, "ba_loa_low": NAN, "ba_loa_high": NAN, "ba_slope": NAN, "best_exportable": False})
    return rows


def cohort_summary(ds) -> list[dict]:
    rows = [{"variable": "M", "tier": "", "unit": ds.m_unit, "n": int(ds.frame["M"].notna().sum()),
             "median": float(ds.frame["M"].median()), "q1": float(ds.frame["M"].quantile(.25)),
             "q3": float(ds.frame["M"].quantile(.75))}]
    for v, meta in ds.variables.items():
        s = ds.frame[v].dropna()
        rows.append({"variable": v, "tier": meta["tier"], "unit": meta["canonical_unit"], "n": int(len(s)),
                     "median": float(s.median()) if len(s) else NAN, "q1": float(s.quantile(.25)) if len(s) else NAN,
                     "q3": float(s.quantile(.75)) if len(s) else NAN})
    return rows


def write_tables(out: Path, ds, analysis, exports: dict) -> dict[str, Path]:
    d = out / "tables"
    d.mkdir(parents=True, exist_ok=True)
    paths = {}

    def save(name, rows, columns=None):
        df = pd.DataFrame(rows, columns=columns)
        p = d / name
        df.to_csv(p, index=False, float_format="%.6g")
        paths[name] = p

    save("performance.csv", performance_rows(analysis))
    paired = []
    cost = {c["id"]: c["tier"] for c in analysis.comparators.computed}
    for tr in analysis.tiers.values():
        for r in tr.paired:
            paired.append({**r, "index_cost_tier": cost.get(r["index_id"], "")})
    save("paired_tests.csv", paired)
    save("comparators.csv", [{
        "id": c["id"], "name": c["name"], "cost_tier": c["tier"], "expression": c["expression"],
        "variables": " ".join(c["variables"]), "assumed_units": " ".join(c["assumed_units"]), "notes": c["notes"],
        "formula_source": c["formula_source"], "formula_scope": c["formula_scope"],
        "n_computed": int(analysis.comparators.values[c["id"]].notna().sum())} for c in analysis.comparators.computed],
        columns=["id", "name", "cost_tier", "expression", "variables", "assumed_units", "notes", "formula_source",
                 "formula_scope", "n_computed"])
    save("skipped_indices.csv", analysis.comparators.skipped, columns=["id", "name", "status", "reason"])
    mrows = []
    for t, tr in analysis.tiers.items():
        for name in imb_pipeline.EXPORTABLE:
            fitted, desc = tr.final[name]
            hp = {k: desc[k] for k in ("alpha", "l1_ratio", "max_terms_chosen", "target_chosen") if k in desc}
            mrows.append({"tier": f"T{t}", "method": name, "exported": name == tr.best, "n": len(tr.X),
                          "intercept": desc["intercept"], "target_transform": desc["target_transform"],
                          "n_terms": len(desc["terms"]), "formula": desc["formula"],
                          "hyperparameters": json.dumps(hp), "oof_rmse": tr.methods[name]["agreement"]["rmse"]["estimate"]})
    save("models.csv", mrows)
    orows = []
    for t, tr in analysis.tiers.items():
        rows_pos = ds.rows.loc[tr.X.index].to_numpy() if ds.rows is not None else np.arange(1, len(tr.X) + 1)
        for i in range(len(tr.X)):
            orows.append({"tier": f"T{t}", "row": int(rows_pos[i]), "fold": int(tr.methods["symbolic"]["fold_of"][i]),
                          "m_observed": float(tr.y.iloc[i]), "ir_label": int(tr.labels[i]),
                          **{k: float(tr.methods[k]["oof"][i]) for k in imb_pipeline.METHOD_ORDER}})
    save("oof_predictions.csv", orows)
    qrows = []
    for v, meta in ds.variables.items():
        q = ds.quality["variables"][v]
        qrows.append({"variable": v, "tier": meta["tier"], "source_column": meta["source_column"],
                      "source_unit": meta["source_unit"], "canonical_unit": meta["canonical_unit"], "n_valid": q["n_valid"],
                      "n_missing": q["n_missing"], "non_numeric": q["non_numeric"], "out_of_range": q["out_of_range"]})
    save("data_quality.csv", qrows)
    return paths


# ---- figures --------------------------------------------------------------------------------------------------------

def _grid(n: int, w: float = 4.2, h: float = 4.0):
    cols = min(n, 4)
    fig, axes = plt.subplots(1, cols, figsize=(w * cols, h), squeeze=False)
    return fig, axes[0]


def write_figures(out: Path, ds, analysis) -> list[Path]:
    d = out / "figures"
    d.mkdir(parents=True, exist_ok=True)
    made = []
    perf = pd.DataFrame(performance_rows(analysis))
    tiers = list(analysis.tiers)

    fig, axes = _grid(len(tiers), w=4.6, h=4.6)
    for ax, t in zip(axes, tiers):
        sub = perf[perf.tier == f"T{t}"].sort_values("spearman")
        for i, (_, r) in enumerate(sub.iterrows()):
            c = COLOR.get(r.subject, COLOR["index"])
            ax.errorbar(r.spearman, i, xerr=[[r.spearman - r.spearman_ci_low], [r.spearman_ci_high - r.spearman]],
                        fmt="o" if r.kind == "model" else "s", color=c, ms=6 if r.kind == "model" else 4, lw=1.2, capsize=2)
        ax.set_yticks(range(len(sub)))
        ax.set_yticklabels(sub.subject, fontsize=8)
        ax.set_title(imb_data.TIER_NAMES[t], fontsize=9)
        ax.set_xlabel("Spearman with clamp M (95% bootstrap CI)", fontsize=8)
        ax.grid(axis="x", alpha=.3)
    fig.suptitle("Out-of-fold agreement with clamp M by cost tier: models (colour) and published indices (grey)", fontsize=10)
    fig.tight_layout()
    p = d / "performance_by_tier.png"
    fig.savefig(p, dpi=130)
    plt.close(fig)
    made.append(p)

    def per_tier(fn, name, title):
        fig, axes = _grid(len(tiers))
        for ax, t in zip(axes, tiers):
            tr = analysis.tiers[t]
            fn(ax, tr)
            ax.set_title(f"{imb_data.TIER_NAMES[t]}\n{tr.best}", fontsize=9)
        fig.suptitle(title, fontsize=10)
        fig.tight_layout()
        p = d / name
        fig.savefig(p, dpi=130)
        plt.close(fig)
        made.append(p)

    unit = ds.m_unit

    def ovp(ax, tr):
        y, o = tr.y.to_numpy(), tr.methods[tr.best]["oof"]
        lo, hi = min(y.min(), o.min()), max(y.max(), o.max())
        ax.scatter(y, o, s=8, alpha=.5, color=COLOR[tr.best])
        ax.plot([lo, hi], [lo, hi], color="k", lw=.8, ls="--")
        ax.set_xlabel(f"observed M ({unit})", fontsize=8)
        ax.set_ylabel("out-of-fold prediction", fontsize=8)

    per_tier(ovp, "observed_vs_predicted.png", "Best exportable model per tier: observed against out-of-fold predicted M")

    def ba(ax, tr):
        y, o = tr.y.to_numpy(), tr.methods[tr.best]["oof"]
        b = tr.methods[tr.best]["bland_altman"]
        ax.scatter((y + o) / 2, o - y, s=8, alpha=.5, color=COLOR[tr.best])
        for v, ls in ((b["bias"], "-"), (b["loa_low"], "--"), (b["loa_high"], "--")):
            ax.axhline(v, color="k", lw=.9, ls=ls)
        ax.set_xlabel(f"mean of observed and predicted M ({unit})", fontsize=8)
        ax.set_ylabel("predicted - observed", fontsize=8)
        ax.text(.02, .96, f"bias {b['bias']:.2f}\nLoA {b['loa_low']:.2f} to {b['loa_high']:.2f}", transform=ax.transAxes,
                va="top", fontsize=8)

    per_tier(ba, "bland_altman.png", "Bland-Altman agreement of the best exportable model per tier (limits = bias +/- 1.96 SD)")

    def cal(ax, tr):
        c = tr.methods[tr.best]["calibration"]
        xs = [b["mean_pred"] for b in c["bins"]]
        ys = [b["mean_obs"] for b in c["bins"]]
        lo, hi = min(xs + ys), max(xs + ys)
        ax.plot([lo, hi], [lo, hi], color="k", lw=.8, ls="--")
        ax.plot(xs, ys, "o-", color=COLOR[tr.best])
        ax.set_xlabel("mean out-of-fold prediction (bin)", fontsize=8)
        ax.set_ylabel("mean observed M (bin)", fontsize=8)
        ax.text(.02, .96, f"slope {c['slope']:.2f}\nintercept {c['intercept']:.2f}", transform=ax.transAxes, va="top", fontsize=8)

    per_tier(cal, "calibration.png", "Calibration of the best exportable model per tier (observed M against prediction, by quantile bin)")

    def roc(ax, tr):
        from sklearn.metrics import roc_curve
        lab = tr.labels
        fpr, tpr, _ = roc_curve(lab, -tr.methods[tr.best]["oof"])
        au = tr.methods[tr.best]["auc"]
        ax.plot(fpr, tpr, color=COLOR[tr.best], lw=2, label=f"{tr.best}" + (f" AUC {au['auc']:.2f}" if au else ""))
        ranked = sorted((c for c, ix in tr.indices.items() if ix["auc"]), key=lambda c: -tr.indices[c]["auc"]["auc"])[:2]
        for c in ranked:
            ix = tr.indices[c]
            f2, t2, _ = roc_curve(tr.labels[ix["valid"]], -ix["score"])
            ax.plot(f2, t2, color=COLOR["index"], lw=1, ls="-" if c == ranked[0] else ":", label=f"{c} AUC {ix['auc']['auc']:.2f}")
        ax.plot([0, 1], [0, 1], color="k", lw=.6, ls="--")
        ax.set_xlabel("1 - specificity", fontsize=8)
        ax.set_ylabel("sensitivity", fontsize=8)
        ax.legend(fontsize=7, loc="lower right")

    per_tier(roc, "roc.png", f"ROC for clamp-defined insulin resistance ({analysis.ir['rule']}): best model and the two best indices")
    return made


# ---- report ---------------------------------------------------------------------------------------------------------

def _hyper_summary(tr, name: str) -> str:
    ds_ = tr.methods[name]["descriptions"]
    if name == "symbolic":
        ks = [d["max_terms_chosen"] for d in ds_]
        tg = sorted({d["target_chosen"] for d in ds_})
        return f"terms chosen per outer fold: {ks}; target: {', '.join(tg)}"
    if name == "elastic_net":
        nz = [d.get("n_nonzero") for d in ds_]
        l1 = sorted({d.get("l1_ratio") for d in ds_ if d.get("l1_ratio") is not None})
        return f"non-zero coefficients per outer fold: {nz}; l1 ratios chosen: {l1}"
    depth = sorted({d["max_depth"] for d in ds_})
    lr = sorted({d["learning_rate"] for d in ds_})
    return f"max depth chosen: {depth}; learning rate chosen: {lr}"


def _sg(r: dict) -> str:
    return f"{_f(r['spearman'], 2)} ({_f(r['spearman_ci_low'], 2)} to {_f(r['spearman_ci_high'], 2)})" if math.isfinite(r["spearman"]) else "n/a"


def _sa(r: dict) -> str:
    return f"{_f(r['auc'], 2)} ({_f(r['auc_ci_low'], 2)} to {_f(r['auc_ci_high'], 2)})" if math.isfinite(r["auc"]) else "n/a"


def equity_section(eq: dict, ds) -> list[str]:
    """Markdown for the equity check: one table per tier for the best model, then every flag, then the full-table pointer."""
    L = ["## Equity check", "",
         "Performance of each tier's best model (out-of-fold predictions) and of every comparator index, by subgroup. "
         "Stratifiers: " + "; ".join(
             f"**{x['name']}** ({', '.join(x['levels'])}" + (f"; {x['n_unrecorded']} unrecorded, left out" if x["n_unrecorded"] else "") + ")"
             for x in eq["stratifiers"]) + ". The stratifiers are never model inputs.", "",
         f"Each subgroup is compared with {eq['reference']}. *Drop* is the others' value minus the subgroup's, with a "
         f"bootstrap 95% CI on the difference ({eq['n_boot']} resamples). **Flagged**: drop of at least "
         f"{eq['drop_spearman']:g} in Spearman or {eq['drop_auc']:g} in AUC and its CI wholly above 0. **Watch**: the same "
         f"drop, CI includes 0 (often a small subgroup). Subgroups under {eq['min_n']} participants are not estimated. "
         f"{eq['ir_rule_note'].capitalize()}.", ""]
    n_flag, n_watch = len(eq["flags"]), len(eq["watch"])
    L += [f"**Result: {n_flag} flagged and {n_watch} to watch of {len(eq['rows'])} subgroup rows.**", ""]
    tiers = list(dict.fromkeys(r["tier"] for r in eq["rows"]))
    L += ["### Best model by subgroup", ""]
    rows = []
    for r in eq["rows"]:
        if r["kind"] != "model":
            continue
        rows.append([r["tier"], r["subject"], f"{r['stratifier']} = {r['subgroup']}", r["n"], r["n_events"], _sg(r), _sa(r),
                     f"{_f(r['drop_spearman'], 2)} ({_f(r['drop_spearman_ci_low'], 2)} to {_f(r['drop_spearman_ci_high'], 2)})"
                     if math.isfinite(r["drop_spearman"]) else "n/a",
                     f"**{r['status']}**" if r["status"] in ("flagged", "watch") else r["status"].replace("_", " ")])
    L += _md_table(["Tier", "Model", "Subgroup", "n", "IR events", "Spearman ρ (95% CI)", "AUC for IR (95% CI)",
                    "Spearman drop (95% CI)", "Status"], rows) + [""]
    L += ["### Comparator indices by subgroup", ""]
    flagged_idx = [r for r in eq["flags"] + eq["watch"] if r["kind"] == "index"]
    if flagged_idx:
        L += _md_table(["Tier", "Index", "Subgroup", "n", "Spearman ρ (95% CI)", "AUC for IR (95% CI)", "Status"],
                       [[r["tier"], r["subject"], f"{r['stratifier']} = {r['subgroup']}", r["n"], _sg(r), _sa(r), f"**{r['status']}**"]
                        for r in flagged_idx]) + [""]
        L += ["Only indices with a flagged or watch subgroup are listed; every index in every subgroup is in `tables/equity.csv`.", ""]
    else:
        L += ["No comparator index is flagged in any subgroup. Every row is in `tables/equity.csv`.", ""]
    if eq["flags"]:
        L += ["### What was flagged", ""]
        for r in eq["flags"][:12]:
            what = f"Spearman {_f(r['spearman'], 2)} against {_f(r['others_spearman'], 2)} in the others"
            if r["status_auc"] == "flagged":
                what += f"; AUC {_f(r['auc'], 2)} against {_f(r['others_auc'], 2)}"
            L += [f"- {r['tier']} {r['kind']} `{r['subject']}`, {r['stratifier']} = {r['subgroup']} (n = {r['n']}): {what}."]
        if len(eq["flags"]) > 12:
            L += [f"- ... and {len(eq['flags']) - 12} more in `tables/equity.csv`."]
        L += [""]
    L += ["![Equity check](figures/equity.png)", ""]
    return L


def write_equity_table(out: Path, equity: dict) -> Path:
    d = out / "tables"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "equity.csv"
    pd.DataFrame(equity["rows"]).to_csv(p, index=False, float_format="%.6g")
    return p


def write_equity_figure(out: Path, equity: dict) -> Path:
    """Best model's Spearman by subgroup per tier, flagged subgroups in red, the others' value as a grey tick."""
    d = out / "figures"
    d.mkdir(parents=True, exist_ok=True)
    rows = [r for r in equity["rows"] if r["kind"] == "model"]
    tiers = list(dict.fromkeys(r["tier"] for r in rows))
    fig, axes = _grid(len(tiers), w=4.6, h=3.6)
    for ax, t in zip(axes, tiers):
        sub = [r for r in rows if r["tier"] == t]
        for i, r in enumerate(sub):
            if not math.isfinite(r["spearman"]):
                continue
            col = {"flagged": "#D55E00", "watch": "#E69F00"}.get(r["status"], "#0072B2")
            ax.errorbar(r["spearman"], i, xerr=[[r["spearman"] - r["spearman_ci_low"]], [r["spearman_ci_high"] - r["spearman"]]],
                        fmt="o", color=col, lw=1.4, capsize=2, ms=6)
            if math.isfinite(r["others_spearman"]):
                ax.plot([r["others_spearman"]], [i], marker="|", color="#8c8c8c", ms=14, mew=2)
        ax.set_yticks(range(len(sub)))
        ax.set_yticklabels([f"{r['stratifier']}={r['subgroup']} (n={r['n']})" for r in sub], fontsize=7.5)
        ax.invert_yaxis()
        ax.set_title(f"{t}: {sub[0]['subject']}", fontsize=9)
        ax.set_xlabel("Spearman with clamp M (95% CI)", fontsize=8)
        ax.grid(axis="x", alpha=.3)
    fig.suptitle("Equity check: best model by subgroup (red = flagged, amber = watch, grey tick = all other participants)", fontsize=9.5)
    fig.tight_layout()
    p = d / "equity.png"
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def write_report(out: Path, ctx: dict) -> Path:
    ds, an = ctx["ds"], ctx["analysis"]
    ir = an.ir
    exports = ctx["exports"]
    L = ["# Insulin model builder: cost-tiered models of the clamp M value", ""]
    if ctx["synthetic"]:
        L += ["> **SYNTHETIC DATA.** This run uses a generated cohort in which a formula was planted in M. Every number "
              "below describes that cohort and has no clinical meaning. It shows that the pipeline works, not that any "
              "model works in people.", ""]
    L += [f"**Input file:** `{ctx['input_name']}` · **Dictionary:** `{ctx['dictionary_name']}` · "
          f"**Indices:** `{ctx['indices_name']}` (insulin-index-review, {ctx['indices_schema']})",
          f"**Participants with a usable M:** {len(ds.frame)} of {ds.quality['n_rows_read']} rows read · "
          f"**Tiers analysed:** {', '.join(f'T{t}' for t in an.tiers)} · **Seed:** {an.settings['seed']}", ""]

    # summary
    L += ["## Summary", ""]
    rows = []
    for t, tr in an.tiers.items():
        b = tr.methods[tr.best]
        g = tr.methods["gradient_boosting"]
        rows.append([imb_data.TIER_NAMES[t], len(tr.X), int(tr.labels.sum()), tr.best, _ci(b["agreement"]["spearman"]),
                     _ci(b["auc"]) if b["auc"] else "n/a", _f(b["agreement"]["rmse"]["estimate"]),
                     _ci(g["agreement"]["spearman"])])
    L += _md_table(["Tier", "n", "IR events", "Best exportable model", "Spearman with M (95% CI)",
                    "AUC for IR (95% CI)", f"RMSE ({ds.m_unit})", "Boosting ceiling, Spearman"], rows) + [""]
    L += [f"- Models: elastic net, symbolic regression and gradient boosting, each in nested cross-validation "
          f"({an.settings['outer_folds']} outer x {an.settings['inner_folds']} inner folds). Out-of-fold predictions only.",
          f"- Comparators: {len(an.comparators.computed)} published indices computed on the same participants; "
          f"{len(an.comparators.skipped)} skipped (listed under Skipped indices).",
          f"- Clamp-defined insulin resistance: {ir['rule']} ({ir['source']}), {ir['n_events']} of {ir['n']} participants."]
    if an.tiers_skipped:
        L += [f"- Tiers not analysed: " + "; ".join(f"{k}: {v}" for k, v in an.tiers_skipped.items()) + "."]
    if ctx.get("recovery_summary"):
        L += [f"- Planted formula: {ctx['recovery_summary']}"]
    L += [""]

    # data and cohort
    q = ds.quality
    L += ["## Data and cohort", "", f"Rows read: {q['n_rows_read']}. Rows without a usable M value (blank, non-numeric or outside "
          f"its limits): {q['n_missing_outcome']}. Rows kept: {q['n_rows']}. Missing values are not imputed: each tier uses "
          "the participants who have every variable up to that tier.", ""]
    L += _md_table(["Tier", "Variables", "Participants (complete cases)", "IR events"],
                   [[imb_data.TIER_NAMES[t], ", ".join(tr.X.columns), len(tr.X), int(tr.labels.sum())]
                    for t, tr in an.tiers.items()]) + [""]
    L += ["### Variables as read", ""]
    cs = {r["variable"]: r for r in cohort_summary(ds)}
    vr = [["M (outcome)", "", ds.m_source_unit + (f" → {ds.m_unit}" if ds.m_source_unit != ds.m_unit else ""),
           cs["M"]["n"], f"{_f(cs['M']['median'], 2)} ({_f(cs['M']['q1'], 2)} to {_f(cs['M']['q3'], 2)})", "", "", ""]]
    for v, meta in ds.variables.items():
        c, qq = cs[v], q["variables"][v]
        conv = meta["source_unit"] if meta["source_unit"] == meta["canonical_unit"] else f"{meta['source_unit']} → {meta['canonical_unit']}"
        vr.append([v, meta["tier"], conv, c["n"], f"{_f(c['median'], 2)} ({_f(c['q1'], 2)} to {_f(c['q3'], 2)})",
                   qq["n_missing"], qq["non_numeric"], qq["out_of_range"]])
    L += _md_table(["Variable", "Tier", "Unit (source → analysis)", "n", "Median (IQR)", "Missing", "Non-numeric",
                    "Out of range"], vr) + [""]
    L += ["Values outside the plausibility limits are set to missing and counted above. The limits are ClawBio data-sanity "
          "bounds (or the dictionary's own `min`/`max`), meant to catch unit slips and typing errors; they are not "
          "reference ranges. Insulin in pmol/L is converted at "
          f"{ctx['insulin_pmol_per_uU']} pmol/L per µU/mL.", ""]

    # outcome
    L += ["## Outcome", "", f"The outcome is the clamp M value in {ds.m_unit} (stored as {ds.m_source_unit}). "
          f"Insulin resistance for the AUC is defined as **{ir['rule']}** ({ir['source']}): {ir['n_events']} of {ir['n']} "
          "participants. " + ("This cut-off is a sample quantile, so it depends on this cohort; pass `--ir-cutoff` with "
                              "`--ir-cutoff-unit` to use an absolute value." if ir["data_dependent"] else
                              "The cut-off was supplied by the user and is used as given; it is not a clinical threshold.") +
          " A model's IR score is the negative of its predicted M; a comparator's is the negative of its oriented value.", ""]

    # comparators
    L += ["## Comparator indices", "",
          "Formulas, variable units and cost tiers are read from insulin-index-review's `indices.json`. Each index is "
          "computed on the participants of the tier cohort where all its variables exist, oriented so higher means more "
          "sensitive (sign from its Spearman correlation with M), and compared with the models on exactly those "
          "participants.", ""]
    cr = []
    for c in an.comparators.computed:
        cr.append([c["name"], f"`{c['expression']}`", c["tier"], ", ".join(c["assumed_units"]) or "none",
                   c["notes"] or ""])
    L += _md_table(["Index", "Expression", "Cost tier", "Units assumed (not stated in source)", "Notes"], cr) + [""]
    L += ["### Skipped indices", ""]
    if an.comparators.skipped:
        L += ["These indices were not computed. A formula that its source does not print is never reconstructed from memory.", ""]
        L += _md_table(["Index", "Source status", "Reason"],
                       [[f"{s['name']} (`{s['id']}`)", s["status"], s["reason"]] for s in an.comparators.skipped]) + [""]
    else:
        L += ["None.", ""]

    # performance
    cost = {c["id"]: c["tier"] for c in an.comparators.computed}
    L += ["## Model performance by tier", "",
          "Out-of-fold predictions from nested cross-validation, with percentile bootstrap 95% CIs (participants "
          f"resampled, {an.settings['n_boot']} resamples; models not refitted). AUC is for clamp-defined IR; indices "
          "have no M-scale RMSE or R². Every index is shown at every tier, with the cost tier of the variables it needs "
          "(T3 = needs fasting insulin, T4 = needs an OGTT). An index that needs a more expensive tier than the model "
          "uses information the model does not have, so a model below that tier is not expected to beat it.", ""]
    for t, tr in an.tiers.items():
        L += [f"### {imb_data.TIER_NAMES[t]} (n = {len(tr.X)}, IR events = {int(tr.labels.sum())})", ""]
        pr = []
        for name, m in tr.methods.items():
            a = m["agreement"]
            pr.append([f"**{name}**" if name == tr.best else name, _ci(a["pearson"]), _ci(a["spearman"]),
                       _ci(m["auc"]) if m["auc"] else "n/a", _ci(a["rmse"]), _ci(a["r2"])])
        for cid, ix in sorted(tr.indices.items(), key=lambda kv: -kv[1]["agreement"]["spearman"]["estimate"]):
            pr.append([f"{cid} (n={ix['n']}, needs T{cost.get(cid, '?')})", _ci(ix["agreement"]["pearson"]), _ci(ix["agreement"]["spearman"]),
                       _ci(ix["auc"]) if ix["auc"] else "n/a", "", ""])
        L += _md_table(["Subject", "Pearson r", "Spearman ρ", "AUC for IR", f"RMSE ({ds.m_unit})", "R²"], pr) + [""]
        if tr.index_notes:
            L += ["Not evaluable in this cohort: " + "; ".join(f"{k} ({v})" for k, v in tr.index_notes.items()) + ".", ""]
    L += ["![Performance by tier](figures/performance_by_tier.png)", "", "![ROC](figures/roc.png)", ""]

    # best models
    L += ["## Best model per tier", "",
          "Chosen among the exportable methods (elastic net, symbolic regression) by out-of-fold RMSE; the closed form wins "
          "a tie within 1%. The formula shown is refitted on every participant of the tier and is what the exported scoring "
          "function computes. Its performance is the out-of-fold estimate above, not a fit to these same rows.", ""]
    for t, tr in an.tiers.items():
        fitted, desc = tr.final[tr.best]
        ex = exports[t]
        L += [f"### {imb_data.TIER_NAMES[t]}", "", f"- Method: **{tr.best}** ({LABELS[tr.best]}); {tr.best_reason}.",
              f"- Formula (variables in the units below): `{desc['formula']}`",
              f"- Exported: `exports/{ex['model_json'].name}` (self-check: reproduces the fitted model on "
              f"{ex['self_check_rows']} rows)"]
        spec = ex["spec"]
        L += ["- Inputs: " + "; ".join(f"`{v['name']}` in {', '.join(v['accepted_units'])}"
                                       + (f" (trained on {v['train_min']:.4g} to {v['train_max']:.4g} {v['canonical_unit']})"
                                          if v["kind"] == "numeric" else "") for v in spec["variables"]), ""]
    first = next(iter(an.tiers))
    spec = exports[first]["spec"]
    sample = []
    for v in spec["variables"]:
        if v["kind"] == "categorical":
            sample.append(f'    "{v["name"]}": ("female", "category"),')
        else:
            med = float(an.tiers[first].X[v["name"]].median())
            sample.append(f'    "{v["name"]}": ({med:.4g}, "{v["canonical_unit"]}"),')
    L += ["### Using an exported model", "", "```python", "from imb_scoring import load_model   # exports/imb_scoring.py, standard library only",
          f'model = load_model("exports/{exports[first]["model_json"].name}")', "m = model.score({"] + sample + [
              "})   # predicted M; raises ScoringError for anything missing, unit-less, non-finite or out of range", "```", "",
          "The function demands every value with its unit, refuses missing, non-numeric, non-finite, implausible and "
          "out-of-training-range values (`allow_extrapolation=True` lifts only the training-range check), rejects unexpected "
          "variable names, and never imputes.", ""]

    # paired
    L += ["## Paired comparison against each existing index", "",
          "Same participants for both. **DeLong** compares AUCs for clamp-defined IR; **Williams** compares Pearson "
          "correlations with M (dependent, overlapping correlations; Steiger 1980); the Spearman difference uses a paired "
          "bootstrap. Holm-adjusted p-values correct across indices within a tier and model only. Positive deltas favour "
          "the model. The tier in brackets is the cost tier of the variables the index needs; read a comparison with an "
          "index of a higher tier than the model as 'what does the cheaper model give up', not as a defeat of the index.", ""]
    for t, tr in an.tiers.items():
        pr = []
        for r in tr.paired:
            if r["model"] != tr.best:
                continue
            pr.append([f"{r['index_id']} (T{cost.get(r['index_id'], '?')})", r["n_paired"], f"{_f(r['delta_auc'])}", _p(r["delong_p"]), _p(r["delong_p_holm"]),
                       f"{_f(r['delta_pearson'])}", _p(r["williams_p"]), _p(r["williams_p_holm"]),
                       f"{_f(r['delta_spearman'])} ({_f(r['delta_spearman_ci_low'])} to {_f(r['delta_spearman_ci_high'])})"])
        L += [f"### {imb_data.TIER_NAMES[t]}: {tr.best} against each index", ""]
        L += _md_table(["Index", "n", "ΔAUC", "DeLong p", "Holm p", "Δr", "Williams p", "Holm p", "Δρ (95% CI)"], pr) + [""]
    L += ["Every model-by-index comparison, including the other two methods, is in `tables/paired_tests.csv`.", ""]

    # BA + calibration
    L += ["## Agreement and calibration", "",
          "Bland-Altman limits are bias ± 1.96 SD of (predicted − observed) with Bland-Altman (1986) intervals; calibration "
          "regresses observed M on the out-of-fold prediction (slope 1 and intercept 0 are perfect).", ""]
    br = []
    for t, tr in an.tiers.items():
        for name in tr.methods:
            b, c = tr.methods[name]["bland_altman"], tr.methods[name]["calibration"]
            br.append([imb_data.TIER_NAMES[t].split(" ")[0], name, _f(b["bias"]),
                       f"{_f(b['bias_ci'][0])} to {_f(b['bias_ci'][1])}", f"{_f(b['loa_low'])} to {_f(b['loa_high'])}",
                       f"{_f(b['slope'])} (p {_p(b['slope_p'])})", _f(c["slope"]), _f(c["intercept"]), _f(c["citl"])])
    L += _md_table(["Tier", "Model", "Bias", "Bias 95% CI", "Limits of agreement", "Proportional-bias slope (p)",
                    "Calibration slope", "Calibration intercept", "Calibration-in-the-large"], br) + [""]
    L += ["![Observed against predicted](figures/observed_vs_predicted.png)", "", "![Bland-Altman](figures/bland_altman.png)", "",
          "![Calibration](figures/calibration.png)", ""]

    # planted
    if an.planted_truth is not None:
        pt = an.planted_truth
        truth = f"{pt['intercept']:g} " + " ".join(f"{'+' if t['coef'] >= 0 else '-'} {abs(t['coef']):g}*{t['expr']}" for t in pt["terms"])
        L += ["## Planted-formula recovery", "",
              f"The synthetic M was generated as `M = {truth} + noise` (noise SD {pt['noise_sd']}; M in mg/kg/min, HDL-C in "
              "mg/dL, insulin in µU/mL, BMI in kg/m²). The symbolic search had no knowledge of it. Recovered means the same "
              "set of terms and every coefficient within 20% of the truth; the intercept is reported but not judged because "
              "it trades off against the coefficients.", ""]
        rr = []
        for t, tr in an.tiers.items():
            r = tr.recovery
            rr.append([imb_data.TIER_NAMES[t], f"`{tr.final['symbolic'][1]['formula']}`", "yes" if r["same_terms"] else "no",
                       _f(r["max_rel_coef_error"]) if r["max_rel_coef_error"] is not None else "n/a",
                       "**yes**" if r["recovered"] else "no"])
        L += _md_table(["Tier", "Symbolic formula (refit on all participants)", "Same terms", "Worst relative coefficient error",
                        "Recovered"], rr) + [""]
        L += ["Below tier T3 the insulin term does not exist in the data, so the planted formula cannot be recovered there; "
              "that is expected.", ""]

    if ctx.get("equity"):
        L += equity_section(ctx["equity"], ds)

    # how built
    s = an.settings
    L += ["## How the models were built", "",
          f"- **Nested cross-validation.** Outer {s['outer_folds']}-fold loop for performance; inside every outer training "
          f"set an inner {s['inner_folds']}-fold loop tunes each method. Scaling, term selection, hyperparameters and "
          "the number of terms are all chosen on the outer training rows only (a test in this skill's suite poisons the "
          "held-out fold and checks the fitted model is unchanged)." +
          (" Folds keep every `group` together." if ctx["has_groups"] else ""),
          "- **Elastic net:** x and ln(x) features, standardised inside each training fold, penalty and l1 ratio by inner "
          "cross-validation; coefficients are converted back to the raw scale so the printed formula is the model.",
          "- **Symbolic regression:** beam search over a fixed grammar of terms, least-squares coefficients, number of terms "
          "(0 to 4) and raw or log target by inner cross-validation with the one-standard-error rule, simpler expression "
          "preferred within two residual variances.",
          "- **Gradient boosting:** histogram gradient boosting, depth and learning rate by inner cross-validation. Ceiling "
          "only; not exportable.",
          f"- **Seed:** {s['seed']}. Results are deterministic for a fixed seed and input."]
    for t, tr in an.tiers.items():
        L += [f"- T{t}: " + "; ".join(f"{n}: {_hyper_summary(tr, n)}" for n in tr.methods)]
    L += [""]

    limits = LIMITS[:-1] + [LIMIT_EQUITY] if ctx.get("equity") else LIMITS
    L += ["## Limitations", ""] + [f"- {x}" for x in limits] + [""]
    L += ["## Reporting checklist", "",
          "`tripod_ai_checklist.md` lists every TRIPOD+AI item with what this run produced and what the authors must "
          f"supply ({ctx['tripod_counts']}).", ""]
    L += ["---", "", DISCLAIMER, ""]
    path = out / "report.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path
