"""ipl_report.py: read the three steps' outputs and write one self-contained, presentation-ready HTML report.

Everything shown comes from a step's own files (result.json, tables/, indices.json); nothing is re-computed here except
sentences that quote those numbers. Sections, in order: problem, workflow, results, recovery, equity, skipped, limits.
The page loads nothing from the network and holds no script.

Public surface: load_steps, key_findings, build_html
"""

from __future__ import annotations

import base64
import html
import json
import math
from pathlib import Path

import pandas as pd

from clawbio.common.report import DISCLAIMER

_STEPS = {"iir": "1-insulin-index-review", "iem": "2-insulin-evidence-mapper", "imb": "3-insulin-model-builder"}
SYNTH = ("SYNTHETIC DATA. Every number on this page comes from a generated cohort in which a formula was planted in the "
         "clamp M value, or from synthetic fixtures. It shows that the pipeline works. It says nothing about people.")


def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _f(x, nd: int = 2) -> str:
    return f"{x:.{nd}f}" if _num(x) else "n/a"


def _e(x) -> str:
    return html.escape(str(x), quote=True)


def _b64(path: Path) -> str | None:
    return base64.b64encode(path.read_bytes()).decode("ascii") if path.is_file() else None


def _records(path: Path) -> list[dict]:
    return pd.read_csv(path).to_dict("records") if path.is_file() else []


def load_steps(out: Path, step_results: list | None = None) -> dict:
    out = Path(out)
    d = {k: out / "steps" / v for k, v in _STEPS.items()}
    res = {k: json.loads((p / "result.json").read_text(encoding="utf-8")) for k, p in d.items()}
    ib = d["imb"]
    perf = _records(ib / "tables" / "performance.csv")
    comp = _records(ib / "tables" / "comparators.csv")
    models = _records(ib / "tables" / "models.csv")
    data = res["imb"]["data"]
    eq = data.get("equity")
    if eq is not None:
        eq = {**eq, "rows": _records(ib / "tables" / "equity.csv")}
    truth_file = Path(__file__).resolve().parent.parent / "insulin-model-builder" / "examples" / "demo_planted_truth.json"
    return {
        "synthetic": True,
        "steps": [{"name": r.name, "seconds": r.seconds} for r in (step_results or [])],
        "iir": {"n_indices": res["iir"]["summary"]["n_indices"], "n_omics": res["iir"]["summary"]["n_omics"],
                "n_values": res["iir"]["summary"]["n_values"], "unverified_quotes": res["iir"]["summary"]["unverified_quotes"],
                "formula_status": res["iir"]["summary"]["formula_status"]},
        "iem": {k: res["iem"]["summary"].get(k) for k in ("verdict_counts", "n_papers", "n_datasets", "analyses", "synthetic_demo")},
        "imb": {"n_participants": res["imb"]["summary"]["n_participants"], "ir_rule": data["ir_definition"]["rule"],
                "m_unit": data["m_unit"], "best_per_tier": data["best_per_tier"], "performance": perf,
                "comparator_tiers": {c["id"]: int(c["cost_tier"]) for c in comp},
                "skipped_indices": data["skipped_indices"], "tiers_skipped": data.get("tiers_skipped", {}),
                "recovery": data.get("planted_recovery"), "planted": json.loads(truth_file.read_text(encoding="utf-8")),
                "recovered_formula": {m["tier"]: m["formula"] for m in models if m["method"] == "symbolic"},
                "equity": eq, "settings": data["settings"]},
        "figures": {"performance_by_tier": _b64(ib / "figures" / "performance_by_tier.png"),
                    "equity": _b64(ib / "figures" / "equity.png")},
    }


def _tier_no(t: str) -> int:
    return int(str(t).lstrip("T"))


def _best_index(imb: dict, tier: str, *, affordable: bool):
    """Best published index by Spearman at `tier`; with `affordable`, only indices needing no costlier tier."""
    rows = [r for r in imb["performance"] if r["tier"] == tier and r["kind"] == "index" and _num(r["spearman"])
            and (not affordable or imb["comparator_tiers"].get(r["subject"], 99) <= _tier_no(tier))]
    return max(rows, key=lambda r: r["spearman"]) if rows else None


def key_findings(ctx: dict) -> list[str]:
    imb = ctx["imb"]
    bt = imb["best_per_tier"]
    out = []
    tiers = sorted(bt, key=_tier_no)
    out.append("Best model, Spearman with the clamp M value, by cost tier: " +
               ", ".join(f"{t} {_f(bt[t]['spearman']['estimate'])}" for t in tiers) + ".")
    for t in reversed(tiers):
        ix = _best_index(imb, t, affordable=True)
        if ix:
            out.append(f"At {t} the best published index that needs no costlier measurement is {ix['subject']} "
                       f"(Spearman {_f(ix['spearman'])}, needs T{imb['comparator_tiers'].get(ix['subject'], '?')}) "
                       f"against {_f(bt[t]['spearman']['estimate'])} for the model.")
            break
    rec = imb.get("recovery") or {}
    ok = [t for t, r in rec.items() if r.get("recovered")]
    if rec:
        worst = max((rec[t]["max_rel_coef_error"] for t in ok), default=None)
        out.append(("The planted formula was recovered at " + ", ".join(ok) +
                    (f" (worst coefficient error {worst * 100:.0f}%)." if worst is not None else ".")) if ok
                   else "The planted formula was not recovered at any tier.")
    eq = imb.get("equity")
    if eq is not None:
        fl = [r for r in eq["flags"] if r["kind"] == "model"]
        if fl:
            r0 = fl[0]
            out.append(f"Equity check: {len(eq['flags'])} subgroup rows flagged, including the best model at {r0['tier']} in "
                       f"{r0['stratifier']} = {r0['subgroup']} (Spearman {_f(r0['spearman'])} against "
                       f"{_f(r0['others_spearman'])} in all other participants).")
        else:
            out.append("Equity check: no subgroup was flagged for a best model.")
    return out


def _table(head: list[str], rows: list[list], cls: str = "") -> str:
    th = "".join(f"<th>{_e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c if isinstance(c, _Raw) else _e(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


class _Raw(str):
    """Markup already escaped by the caller."""


def _ci(est, lo, hi) -> str:
    return f"{_f(est)} ({_f(lo)} to {_f(hi)})" if _num(est) else "n/a"


def _fig(b64: str | None, alt: str) -> str:
    return f'<img alt="{_e(alt)}" src="data:image/png;base64,{b64}">' if b64 else ""


def _badge(status: str) -> _Raw:
    return _Raw(f'<span class="b b-{_e(status)}">{_e(status.replace("_", " "))}</span>')


def _workflow_svg(ctx: dict) -> str:
    secs = {s["name"]: s["seconds"] for s in ctx.get("steps", [])}
    boxes = [("1", "insulin-index-review", "Formulas, units, cost tiers", "indices.json"),
             ("2", "insulin-evidence-mapper", "Where clamp data live; verdict per analysis", "evidence map"),
             ("3", "insulin-model-builder", "Tiered models, indices, equity check", "models, report")]
    parts = ['<svg viewBox="0 0 960 190" role="img" aria-label="Workflow: index review, evidence mapper, model builder" '
             'xmlns="http://www.w3.org/2000/svg">',
             '<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#4a5568"/></marker></defs>']
    for i, (n, name, what, art) in enumerate(boxes):
        x = 10 + i * 330
        t = f"{secs[name]:.0f} s" if name in secs else ""
        parts += [f'<rect x="{x}" y="20" width="290" height="110" rx="12" fill="#f4f7fb" stroke="#2b6cb0" stroke-width="2"/>',
                  f'<text x="{x + 16}" y="52" font-size="15" font-weight="700" fill="#1a365d">{n}. {_e(name)}</text>',
                  f'<text x="{x + 16}" y="80" font-size="13" fill="#2d3748">{_e(what)}</text>',
                  f'<text x="{x + 16}" y="108" font-size="12" fill="#718096">output: {_e(art)}{" · " + t if t else ""}</text>']
        if i < 2:
            parts.append(f'<line x1="{x + 292}" y1="75" x2="{x + 326}" y2="75" stroke="#4a5568" stroke-width="2.5" marker-end="url(#ah)"/>')
    parts += ['<text x="10" y="165" font-size="12" fill="#4a5568">indices.json from step 1 feeds steps 2 and 3. Step 3 reads the bundled synthetic cohort; '
              'step 2 runs on its own synthetic fixture and does not supply that cohort.</text></svg>']
    return "".join(parts)


CSS = """
:root{--ink:#1a202c;--mut:#4a5568;--line:#e2e8f0;--blue:#2b6cb0;--red:#c53030;--amber:#b7791f;--bg:#f7fafc}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:1040px;margin:0 auto;padding:24px 20px 60px}
header h1{font-size:2rem;margin:.2em 0}header p{color:var(--mut);margin:.2em 0}
.synthetic-banner{background:#fffbea;border:2px solid #d69e2e;border-radius:10px;padding:12px 16px;font-weight:600;margin:16px 0}
section{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px 26px;margin:22px 0;page-break-inside:avoid}
h2{margin-top:0;font-size:1.4rem;border-bottom:3px solid var(--blue);display:inline-block;padding-bottom:2px}
h3{margin:1.2em 0 .3em;font-size:1.05rem}.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:.88rem}th,td{text-align:left;padding:6px 9px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#edf2f7;font-weight:600}code{background:#edf2f7;padding:1px 5px;border-radius:4px;font-size:.85em}
img,svg{max-width:100%;height:auto}.kf li{margin:.4em 0}.b{padding:2px 9px;border-radius:99px;font-size:.78rem;font-weight:700}
.b-flagged{background:#fed7d7;color:var(--red)}.b-watch{background:#feebc8;color:var(--amber)}.b-ok{background:#c6f6d5;color:#276749}
.b-not_estimated{background:#e2e8f0;color:var(--mut)}.small{color:var(--mut);font-size:.85rem}
footer{color:var(--mut);font-size:.85rem;margin-top:30px}
@media print{body{background:#fff}section{border:none;padding:8px 0}}
"""


def _problem(ctx: dict) -> str:
    imb, iir = ctx["imb"], ctx["iir"]
    return (
        '<section id="problem"><h2>The problem</h2>'
        "<p>The hyperinsulinemic-euglycemic clamp is the reference measurement of insulin sensitivity, and it is slow, "
        "costly and rare. Many cheaper surrogate indices have been published (HOMA-IR, QUICKI, Matsuda, SPISE and others), "
        "each validated in a different population against a different clamp output. A group with a clamp dataset needs "
        "to know three things: which published formulas can be computed on its own variables, what each extra "
        "measurement buys (anthropometrics, then fasting glucose and lipids, then fasting insulin, then an OGTT), and "
        "whether any of this holds for every subgroup in the cohort.</p>"
        f"<p>This pipeline answers them in one run. Step 1 extracts {_e(iir['n_indices'])} indices and "
        f"{_e(iir['n_omics'])} omics markers from the literature with a source quote for each value. Step 2 maps public "
        f"datasets that could hold clamp data. Step 3 fits models in cost tiers on {_e(imb['n_participants'])} participants, "
        f"compares them with every published index on the same people and checks performance by subgroup. "
        f"Insulin resistance for the AUC is defined as <code>{_e(imb['ir_rule'])}</code>, a sample-defined rule in this demo.</p>"
        '<h3>Key findings</h3><ul class="kf">' + "".join(f"<li>{_e(x)}</li>" for x in key_findings(ctx)) + "</ul></section>")


def _results(ctx: dict) -> str:
    imb = ctx["imb"]
    bt = imb["best_per_tier"]
    rows = []
    for t in sorted(bt, key=_tier_no):
        b = bt[t]
        aff, anyix = _best_index(imb, t, affordable=True), _best_index(imb, t, affordable=False)
        rows.append([t, b["n"], b["method"], _Raw(f"<code>{_e(b['formula'])}</code>"),
                     _ci(b["spearman"]["estimate"], b["spearman"]["ci_low"], b["spearman"]["ci_high"]),
                     _ci(b["auc"]["auc"], b["auc"]["ci_low"], b["auc"]["ci_high"]) if b.get("auc") else "n/a",
                     _f(b.get("boosting_ceiling_spearman")),
                     f"{aff['subject']} {_f(aff['spearman'])}" if aff else "none at this cost",
                     f"{anyix['subject']} {_f(anyix['spearman'])} (needs T{imb['comparator_tiers'].get(anyix['subject'], '?')})" if anyix else "n/a"])
    s = imb["settings"]
    return ('<section id="results"><h2>Key results per tier</h2>'
            f"<p>Out-of-fold predictions only: every participant is scored by a model that never saw them "
            f"({_e(s['outer_folds'])}x{_e(s['inner_folds'])} nested cross-validation, {_e(s['n_boot'])} bootstrap resamples for the "
            "95% CIs, seed " + _e(s["seed"]) + "). The comparison index is the best published index on the same participants, "
            "first among those that need no measurement costlier than the tier, then overall.</p>" +
            _table(["Tier", "n", "Best model", "Formula", "Spearman ρ with M (95% CI)", "AUC for IR (95% CI)",
                    "Boosting ceiling ρ", "Best index, same cost or cheaper", "Best index overall"], rows) +
            _fig(ctx["figures"].get("performance_by_tier"), "Spearman by tier: models and published indices") +
            '<p class="small">A boosting ceiling far above the formula would say the formula leaves signal behind. '
            "Models are internally validated on one cohort; none of this transports to another population unchecked.</p></section>")


def _recovery(ctx: dict) -> str:
    imb = ctx["imb"]
    pt, rec = imb["planted"], imb.get("recovery") or {}
    truth = f"{pt['intercept']:g} " + " ".join(f"{'+' if t['coef'] >= 0 else '-'} {abs(t['coef']):g}*{t['expr']}" for t in pt["terms"])
    rows = [[t, "yes" if r.get("same_terms") else "no", _f(r.get("max_rel_coef_error")),
             _Raw(f"<code>{_e(imb['recovered_formula'].get(t, ''))}</code>"), _badge("ok") if r.get("recovered") else "no"]
            for t, r in sorted(rec.items(), key=lambda kv: _tier_no(kv[0]))]
    return ('<section id="recovery"><h2>Planted-formula recovery</h2>'
            f"<p>The synthetic clamp M value was generated as <code>M = {_e(truth)} + noise</code> (noise SD {_e(pt['noise_sd'])}) "
            "in the reference population. The symbolic search never saw this formula. <b>Recovered</b> means the same terms "
            "and every coefficient within 20% of the truth. Below T3 the insulin term is not in the data, so recovery is "
            "impossible there by design.</p>" +
            _table(["Tier", "Same terms", "Worst relative coefficient error", "Symbolic formula found", "Recovered"], rows) + "</section>")


def _equity(ctx: dict) -> str:
    eq = ctx["imb"].get("equity")
    head = '<section id="equity"><h2>Equity check</h2>'
    if eq is None:
        return head + "<p>Not run: the dictionary has no SEX or population column.</p></section>"
    strat = "; ".join(f"<b>{_e(s['name'])}</b> ({_e(', '.join(s['levels']))})" for s in eq["stratifiers"])
    model_rows = [r for r in eq["rows"] if r["kind"] == "model"]
    rows = [[r["tier"], r["subject"], f"{r['stratifier']} = {r['subgroup']}", r["n"],
             _ci(r["spearman"], r["spearman_ci_low"], r["spearman_ci_high"]), _f(r["others_spearman"]),
             f"{_f(r['drop_spearman'])} ({_f(r['drop_spearman_ci_low'])} to {_f(r['drop_spearman_ci_high'])})"
             if _num(r["drop_spearman"]) else "n/a", _f(r["auc"]), _badge(str(r["status"]))] for r in model_rows]
    n_idx = len([r for r in eq["flags"] if r["kind"] == "index"])
    return (head + f"<p>Stratifiers: {strat}. They are never model inputs. Each subgroup is compared with all other "
            "participants on the same score. <b>Flagged</b>: Spearman drops by at least "
            f"{_e(eq['drop_spearman'])} or AUC by at least {_e(eq['drop_auc'])}, and the bootstrap CI of the drop lies wholly above "
            "0. <b>Watch</b>: the same drop with a CI that includes 0. Subgroups under "
            f"{_e(eq['min_n'])} participants are not estimated.</p>"
            f"<p><b>{len(eq['flags'])} flagged, {len(eq['watch'])} to watch</b> across all model and index rows"
            f" ({n_idx} flagged rows are published indices).</p>" +
            _table(["Tier", "Model", "Subgroup", "n", "Spearman ρ (95% CI)", "ρ in others", "Drop (95% CI)", "AUC", "Status"], rows) +
            _fig(ctx["figures"].get("equity"), "Equity check: best model by subgroup") +
            '<p class="small">In this synthetic cohort pop_B was built with a weaker insulin term and more noise, and sex with no '
            "difference, so a flag on pop_B and none on sex is the check working. Descriptive screen, no multiplicity "
            "correction: an occasional flag can be chance and a clean result does not show a model is fair.</p></section>")


def _skipped(ctx: dict) -> str:
    imb = ctx["imb"]
    rows = [[f"{s['name']} ({s['id']})", s["status"], s["reason"]] for s in imb["skipped_indices"]]
    extra = "".join(f"<li>{_e(k)}: {_e(v)}</li>" for k, v in imb.get("tiers_skipped", {}).items())
    return ('<section id="skipped"><h2>Skipped indices</h2>'
            "<p>These published indices were not computed, because their source prints no usable equation. A formula is never "
            "reconstructed from memory; the skip list is the honest result.</p>" +
            (_table(["Index", "Source status", "Reason"], rows) if rows else "<p>None.</p>") +
            (f"<h3>Tiers not analysed</h3><ul>{extra}</ul>" if extra else "") + "</section>")


def _limits(ctx: dict) -> str:
    iem, iir = ctx["iem"], ctx["iir"]
    vc = ", ".join(f"{k.replace('_', ' ').lower()}: {v}" for k, v in (iem.get("verdict_counts") or {}).items())
    return ('<section id="limits"><h2>Limits and provenance</h2><ul>'
            "<li>The cohort is synthetic. Results demonstrate the method, not any finding about people.</li>"
            "<li>Internal validation only; the best exportable model is chosen on the same out-of-fold error it is reported on, "
            "so its estimate is slightly optimistic.</li>"
            f"<li>Index review: {_e(iir['n_values'])} extracted values, {_e(iir['unverified_quotes'])} with an unverified quote; "
            "this demo reads saved records and ran no live search.</li>"
            f"<li>Evidence map ({_e(iem.get('n_papers'))} synthetic papers, {_e(iem.get('n_datasets'))} datasets): {_e(vc)}. "
            "These verdicts describe the synthetic fixture.</li>"
            "<li>No clinical cut-off is recommended and no model here is a diagnostic.</li></ul>"
            f"<p class=\"small\">{_e(DISCLAIMER)}</p></section>")


def build_html(ctx: dict) -> str:
    syn = ctx.get("synthetic", True)
    title = "Insulin sensitivity pipeline" + (" [SYNTHETIC DEMO]" if syn else "")
    banner = f'<div class="synthetic-banner" role="note">{_e(SYNTH)}</div>' if syn else ""
    foot = f"<footer>{_e(SYNTH) + ' ' if syn else ''}{_e(DISCLAIMER)}</footer>"
    return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>{_e(title)}</title><style>{CSS}</style></head><body><main>"
            f"<header><h1>{_e(title)}</h1><p>insulin-index-review → insulin-evidence-mapper → insulin-model-builder</p></header>"
            f"{banner}{_problem(ctx)}"
            f'<section id="workflow"><h2>Workflow</h2>{_workflow_svg(ctx)}</section>'
            f"{_results(ctx)}{_recovery(ctx)}{_equity(ctx)}{_skipped(ctx)}{_limits(ctx)}{foot}</main></body></html>")
