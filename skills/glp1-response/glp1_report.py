"""glp1_report.py: report.md and report.html from one block model, so the two can never disagree.

The report is built from the run's `data` dict only (the same dict written to result.json): nothing is looked up or recomputed
here, and nothing about the input file's name, path, build or strand appears (those live in input_qc.json), which is what makes
the same individual's outputs byte-identical across builds and strands.

Public surface: build_blocks, standalone_blocks, gap_map_blocks, population_blocks, render_markdown, render_html
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

from clawbio.common.report import DISCLAIMER
from glp1_estimate import OUTCOMES
from glp1_gate import REASONS

TITLES = {"weight": "Weight loss", "hba1c": "HbA1c response", "nausea": "Nausea", "vomiting": "Vomiting"}
VERDICT_TEXT = {
    "REPORT": "REPORT: a per-person estimate with an interval is shown",
    "RAW_ONLY": "RAW_ONLY: genotype and the published effect are shown, no per-person estimate",
    "ABSTAIN": "ABSTAIN: nothing is estimated",
    "NOT_APPLICABLE": "NOT_APPLICABLE: this outcome does not apply to the inputs given",
}
STATUS_TEXT = {"ok": "called", "not_on_array": "not on the array", "ambiguous_strand": "refused: ambiguous strand",
               "allele_mismatch": "refused: allele mismatch", "coordinate_mismatch": "refused: coordinate mismatch"}
NOT_A_RECOMMENDATION = (
    "Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, "
    "and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture."
)


def _g(x, nd: int = 2) -> str:
    return f"{x:.{nd}f}".rstrip("0").rstrip(".") if abs(x) < 1000 else f"{x:.0f}"


def _estimate_text(kind: str, e: dict) -> str:
    lo, pt, hi = e["lo"], e["point"], e["hi"]
    tag = " (proxy-based: interval widened for dosage uncertainty)" if e["proxy_based"] else ""
    if e["baseline"] and not e["proxy_based"]:
        base = "no genetic shift" if kind in ("weight", "hba1c") else "OR 1 (no genetic shift)"
        return f"Baseline: {base}, interval {_g(lo)} to {_g(hi)}. No effect allele was found at the contributing variants."
    if kind == "weight":
        return (f"{_g(-pt)} kg more weight loss than a person with no effect alleles "
                f"(95% CI {_g(-hi)} to {_g(-lo)} kg){tag}.")
    if kind == "hba1c":
        return (f"{'+' if pt >= 0 else ''}{_g(pt)} percentage points of HbA1c against a person with no effect alleles "
                f"(95% CI {_g(lo)} to {_g(hi)}); positive means a smaller HbA1c reduction{tag}.")
    return f"Odds ratio {_g(pt)} against a person with no effect alleles (95% CI {_g(lo)} to {_g(hi)}){tag}."


def _published(v: dict) -> str:
    e = v["effect"]
    if e["value"] is None:
        return "withheld (the quote did not resolve)"
    unit = e["unit"]
    ci = f" (95% CI {_g(e['ci_low'])} to {_g(e['ci_high'])})" if e["ci_low"] is not None and e["ci_high"] is not None else " (no CI printed in the open text)"
    return f"{_g(e['value'], 3)} {unit}{ci}"


def _pct(x: float) -> str:
    return "0%" if x == 0 else (f"{x * 100:.4f}%" if x < 0.001 else f"{x * 100:.2f}%")


def _sig(x: float) -> str:
    return f"{x:.3g}"


RATIO_NOTES = {"zero_allele_count": "no interval (zero allele count)", "frequency_of_one": "no interval (frequency of 1)",
               "group_absent_from_gnomad_source": "group not in the gnomAD source", "reference_population_absent": "reference group absent"}


def _ratio_text(r: dict) -> str:
    if r["ratio_note"] == "reference":
        return "reference"
    if r["ratio_lo"] is not None:
        return f"{_sig(r['ratio'])} ({_sig(r['ratio_lo'])} to {_sig(r['ratio_hi'])})"
    lead = "undefined" if r["ratio"] is None else _sig(r["ratio"])
    return f"{lead}; {RATIO_NOTES.get(r['ratio_note'], r['ratio_note'])}" if r["af"] is not None else RATIO_NOTES.get(r["ratio_note"], "n/a")


def gap_map_blocks(gm: dict) -> list[tuple]:
    B: list[tuple] = [("h", 2, "Evidence-gap map: Arab, Middle Eastern and Gulf populations"),
                      ("p", "Where the evidence for each curated variant stands in Arab, Middle Eastern and Gulf populations. It maps where "
                            "evidence exists; it says nothing about how any person will respond. "
                            f"PubMed was searched on {gm['run_date']}: {gm['queries_used']} of the {gm['max_queries']} permitted queries were used."),
                      ("ul", gm["policy"])]
    rows = []
    for r in gm["rows"]:
        d, g = r["discovery"], r["gnomad_mid"]
        n = f"n = {d['n']:,}" if d["n"] is not None else "n not printed in the open text read"
        freq = "not in gnomAD" if not g else f"{_pct(g['effect_af'])} ({g['effect_ac']:,} of {g['an']:,} alleles; {g['source']})"
        rows.append([f"{r['rsid']} ({r['gene']})", r["outcome"], f"{d['label']} ({n})", freq,
                     f"yes ({len(r['me_evidence'])})" if r["arab_me_gulf_study_exists"] else "no", r["verdict"]])
    B.append(("table", ["Variant", "Outcome", "Discovery population", "gnomAD Middle Eastern effect-allele frequency",
                        "Middle Eastern study found", "Verdict"], rows))
    for r in gm["rows"]:
        d, g = r["discovery"], r["gnomad_mid"]
        B.append(("h", 3, f"{r['rsid']} ({r['gene']}): {r['verdict']}"))
        B.append(("p", f"Why: {r['verdict_reason']}."))
        B.append(("p", r["pubmed"]["statement"]))
        shown: dict[str, list[str]] = {}                       # one sentence can back several claims: print it once, say why each time

        def cite(q, why):
            if q:
                shown.setdefault(q, []).append(why)
        cite(d["n_quote"], f"discovery sample size, {d['source_url']}")
        cite(d["quote"], f"discovery population, {d['source_url']}")
        for e in r["me_evidence"]:
            for q in (e["quote"], e.get("variant_quote")):
                cite(q, f"{e['label']} [{e['kind']}], {e['link']}")
        if r["conflict"]:
            cite(r["conflict"]["quote"], f"conflicting earlier evidence, {r['conflict']['source_url']}")
        for q, whys in shown.items():
            B.append(("quote", q, "; ".join(dict.fromkeys(whys))))
        if g:
            B.append(("p", f"gnomAD record: {g['quote']} ({g['link']})"))
        if r["related_not_counted"]:
            B.append(("p", "Related records, shown and not counted:"))
            for x in r["related_not_counted"]:
                B.append(("p", f"PMID {x['pmid']} (lacks: {', '.join(x['missing'])}): {x['title']} {x['link']}"))
                for q in (x["quote"], x["variant_quote"]):
                    if q:
                        B.append(("quote", q, f"PMID {x['pmid']}, {x['link']}"))
    lv = gm.get("live_verification")
    if lv:
        if lv["failed"]:
            B.append(("alert", "PubMed quotes that did not re-resolve on the live record (treat those rows with care): "
                      + "; ".join(f"{f['rsid']} PMID {f['pmid']} ({f['reason']})" for f in lv["failed"])))
        else:
            B.append(("p", f"PubMed quotes re-checked: {lv['checked']} record(s) fetched and every quote re-resolved (a fetch, not a search query)."))
    return B


def population_blocks(pa: dict) -> list[tuple]:
    B: list[tuple] = [("h", 2, "Population frequencies and Hardy-Weinberg expectations"),
                      ("alert", "Allele frequency is not clinical response. These are population facts about how common each allele is, "
                                "not how well anyone responds to a medicine."),
                      ("h", 3, "Assumptions"), ("ul", pa["assumptions"]),
                      ("p", f"{pa['dataset']}, {pa['reference_genome']}, fetched {pa['fetched']} (pinned fixture). Ratios are Middle Eastern ÷ the group named, "
                            "with 95% confidence intervals; carriers and genotypes are Hardy-Weinberg expectations, not observed counts."),
                      ("img", "Forest plot: effect-allele frequency ratio, Middle Eastern over each other group, with 95% CI, one panel per variant",
                       pa["figure"])]
    order = {"weight": 0, "hba1c": 1, "nausea": 2, "vomiting": 3}
    for rsid in sorted(dict.fromkeys(r["rsid"] for r in pa["rows"]), key=lambda x: order[next(r["outcome_kind"] for r in pa["rows"] if r["rsid"] == x)]):
        rows = [r for r in pa["rows"] if r["rsid"] == rsid]
        B.append(("h", 3, f"{rsid} ({rows[0]['gene']}), effect allele {rows[0]['effect_allele']}: the allele is associated with {rows[0]['direction']}"))
        out = []
        for r in rows:
            if r["af"] is None:
                out.append([r["population_label"], "not in the gnomAD source", "n/a", "n/a", "n/a", "n/a", "n/a"])
                continue
            h = r["hwe"]
            out.append([r["population_label"],
                        f"{_pct(r['af'])} [{_pct(r['af_lo'])} to {_pct(r['af_hi'])}] ({r['ac']:,} of {r['an']:,} alleles; {r['source']})",
                        _ratio_text(r), _pct(h["carrier"]), f"{_pct(h['non_carrier'])} / {_pct(h['het'])} / {_pct(h['hom'])}",
                        "n/a" if r["hom_observed"] is None else f"{r['hom_observed']:,} / {r['hom_expected']:,.{1 if r['hom_expected'] < 10 else 0}f}",
                        "n/a" if r["hwe_p"] is None else f"{r['hwe_p']:.3g}"])
        B.append(("table", ["Group", "Effect-allele frequency [95% CI] (alleles counted)", "Middle Eastern ÷ group (95% CI)",
                            "Expected carriers (HWE)", "Expected 0 / 1 / 2 copies (HWE)", "Homozygotes observed / expected", "HWE exact test p"], out))
    return B


def standalone_blocks(data: dict) -> list[tuple]:
    B: list[tuple] = [("h", 1, "GLP-1 response: evidence-gap map and population analysis (research use only)"),
                      ("alert", NOT_A_RECOMMENDATION),
                      ("p", "No genotype was analysed in this run. These sections describe the six curated variants and the populations "
                            "around them, not any person.")]
    if data.get("gap_map"):
        B += gap_map_blocks(data["gap_map"])
    if data.get("population_analysis"):
        B += population_blocks(data["population_analysis"])
    B += [("h", 2, "Disclaimer"), ("p", DISCLAIMER)]
    return B


def build_blocks(data: dict) -> list[tuple]:
    B: list[tuple] = []
    B.append(("h", 1, "GLP-1 response: genetic estimate (research use only)"))
    if data.get("run_label"):
        B.append(("alert", data["run_label"]))
    B.append(("alert", NOT_A_RECOMMENDATION))
    outcomes, ctx = data["outcomes"], data["clinical_context"]

    B.append(("h", 2, "Summary"))
    rows = []
    for k in OUTCOMES:
        o = outcomes[k]
        est = _estimate_text(k, o["estimate"]) if o["estimate"] else "none"
        rows.append([TITLES[k], o["verdict"], est, o["grade"] or "n/a"])
    B.append(("table", ["Outcome", "Transferability verdict", "Genetic estimate", "Evidence grade"], rows))

    B.append(("h", 2, "Clinical context"))
    inp = ctx["inputs"]
    show = lambda x: "not given" if x is None else ("yes" if x is True else "no" if x is False else str(x))
    B.append(("table", ["Age", "Sex", "BMI", "Diabetes", "Drug"],
              [[show(inp["age"]), show(inp["sex"]), show(inp["bmi"]), show(inp["diabetes"]), show(inp["drug"])]]))
    B.append(("p", ctx["statement"]))
    if ctx["missing"]:
        B.append(("p", "Not given, so nothing was assumed for: " + ", ".join(ctx["missing"]) + "."))
    for f in ctx["quoted_predictors"]:
        B.append(("quote", f["quote"], data["sources"][f["source"]]["label"] + f" ({f['factor']})"))
    for f in ctx["genetics_vs_rest"]:
        B.append(("quote", f["quote"], data["sources"][f["source"]]["label"] + f" ({f['about']})"))

    B.append(("h", 2, "Genetic estimates"))
    for k in OUTCOMES:
        o = outcomes[k]
        B.append(("h", 3, f"{TITLES[k]}: {VERDICT_TEXT[o['verdict']]}"))
        B.append(("p", f"Read beside the clinical context above (age {show(inp['age'])}, sex {show(inp['sex'])}, drug {show(inp['drug'])}, "
                       f"diabetes {show(inp['diabetes'])}), which are the larger predictors."))
        if o["estimate"]:
            B.append(("p", "Genetic shift: " + _estimate_text(k, o["estimate"])))
            B.append(("p", f"Evidence grade (weakest contributing variant): {o['grade']}."))
        for code in o["reason_codes"]:
            if code in ("DISCOVERY_MATCH", "REPLICATED_SIMILAR_EFFECT") and o["estimate"]:
                continue
            B.append(("p", f"{code}: {REASONS.get(code, '')}"))
        for n in o["notes"]:
            B.append(("p", n))
        if o["contributors"]:
            crow = []
            for c in o["contributors"]:
                dose = "n/a" if c["dosage"] is None else f"{c['dosage']} x {c['effect_allele']}"
                crow.append([c["rsid"], c["gene"], STATUS_TEXT.get(c["call_status"], c["call_status"]), dose,
                             c["transfer_verdict"], c["grade"], "yes" if c["has_published_ci"] else "no"])
            B.append(("table", ["Variant", "Gene", "Genotype call", "Effect-allele dosage", "Transferability", "Grade", "Published CI"], crow))
            if o["verdict"] == "RAW_ONLY":
                for c in o["contributors"]:
                    B.append(("p", f"Published per-allele effect, {c['rsid']} (reference only, not a personal estimate): {_published(data['evidence'][c['rsid']])}."))
            for c in o["contributors"]:
                if c["proxy"]:
                    p = c["proxy"]
                    B.append(("p", f"PROXY-BASED: {c['rsid']} is not on the array; its dosage was taken from tag SNP {p['tag_rsid']} "
                                   f"(r2 = {_g(p['r2'])}, {p['population']})."))
                for cand in c["proxy_candidates"]:
                    if not cand["used"]:
                        B.append(("p", f"Proxy considered for {c['rsid']}: tag {cand['tag_rsid']}, r2 = {_g(cand['r2'])} ({cand['population']}); "
                                       f"not used because {cand['rejected_because'].replace('_', ' ')}."))
                if not c["proxy_candidates"] and c["call_status"] == "not_on_array":
                    B.append(("p", f"No proxy for {c['rsid']} was found on this array among the published LD partners."))

    B.append(("h", 2, "Ancestry and transferability"))
    a = data["ancestry"]
    method = {"inferred": "inferred from the genotype (ancestry-risk-profiler panel)",
              "self_report": "self-report (fallback: inference failed)",
              "self_report_mid_override": "self-report of Middle Eastern ancestry (the panel has no such class)",
              "unknown": "unknown (inference failed and nothing was self-reported)"}[a["method"]]
    B.append(("p", f"Ancestry used: {a['superpop'] or 'none'}. Method: {method}. High-Fst markers matched: {a['aim_coverage']} of 30 required."))
    for n in a["notes"]:
        B.append(("p", n))
    if a["posterior"]:
        B.append(("table", ["Population", "Posterior"], [[k, _g(v, 4)] for k, v in sorted(a["posterior"].items())]))

    B.append(("h", 2, "Variants and evidence"))
    rows = []
    for rsid, ev in data["evidence"].items():
        vr = data["variants"][rsid]
        rows.append([rsid, ev["gene"], ev["outcome"], ev["effect_allele"], STATUS_TEXT.get(vr["call_status"], vr["call_status"]),
                     _published(ev), ev["grade"], "not stated" if ev["n"] is None else f"{ev['n']:,}",
                     "n/a" if ev["p_value"] is None else f"{ev['p_value']:.1e}", ev["discovery_label"]])
    B.append(("table", ["Variant", "Gene", "Outcome", "Effect allele", "This genome", "Published per-allele effect", "Grade", "n",
                        "P", "Discovery population"], rows))
    for rsid, ev in data["evidence"].items():
        for q in ev["quotes"]:
            B.append(("quote", q["quote"], f"{data['sources'][q['source']]['label']} ({rsid}: {q['about']})"))
    B.append(("h", 3, "Sources"))
    B.append(("ul", [f"{s['label']}: {s['citation']} {s['url']}. Licence: {s['licence']}. Read: {s['text_read']}" for s in data["sources"].values()]))
    if data["withheld"]:
        B.append(("alert", "WITHHELD source values (quote did not resolve, nothing was repaired): "
                  + "; ".join(f"{w['path']} ({w['reason']})" for w in data["withheld"])))

    B.append(("h", 2, "Population context (gnomAD allele frequency)"))
    fx = data["population_context"]
    B.append(("alert", "Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each "
                       "group; it says nothing about how anyone responds to a medicine."))
    pops = fx["groups"]
    B.append(("table", ["Variant (allele)"] + [fx["labels"][p] for p in pops],
              [[f"{r} ({row['allele']})"] + ["n/a" if row['af'].get(p) is None else _g(row['af'][p], 3) for p in pops]
               for r, row in fx["variants"].items()]))
    B.append(("p", f"{fx['dataset']}, {fx['reference_genome']}, fetched {fx['fetched']} (pinned fixture; genomes). "
                   "Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported."))

    B.append(("h", 2, "What this does not do"))
    B.append(("ul", [
        "It is not a treatment recommendation and is not a medical device.",
        "It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.",
        "It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.",
        "It does not give a confident estimate when ancestry is unknown or far from the discovery population.",
        "The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.",
    ]))
    if data.get("live_verification"):
        lv = data["live_verification"]
        B.append(("h", 2, "Live verification"))
        drift = ", ".join(f"{k}: {v}" for k, v in sorted(lv["drift"].items()))
        B.append(("p", f"Upstream text compared with the hash recorded when the excerpts were cut ({drift}). Every quote was re-resolved against the live text; any that did not "
                       f"resolve are listed under WITHHELD. gnomAD re-fetch differences from the pinned fixture: {len(lv['gnomad_differences'])}."))
    if data.get("gap_map"):
        B += gap_map_blocks(data["gap_map"])
    if data.get("population_analysis"):
        B += population_blocks(data["population_analysis"])
    B.append(("h", 2, "Disclaimer"))
    B.append(("p", DISCLAIMER))
    B.append(("p", "Per-file details (build, strand, file hash) are in input_qc.json."))
    return B


def render_markdown(blocks: list[tuple]) -> str:
    out: list[str] = []
    for b in blocks:
        t = b[0]
        if t == "h":
            out.append("#" * b[1] + " " + b[2])
        elif t == "p":
            out.append(b[1])
        elif t == "alert":
            out.append("> **" + b[1] + "**")
        elif t == "ul":
            out.append("\n".join(f"- {x}" for x in b[1]))
        elif t == "quote":
            out.append(f"> “{b[1]}”\n> — {b[2]}")
        elif t == "img":
            out.append(f"![{b[1]}]({b[2]})")
        elif t == "table":
            head, rows = b[1], b[2]
            esc = lambda s: str(s).replace("|", "\\|")
            out.append("| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(esc(c) for c in r) + " |" for r in rows))
    return "\n\n".join(out) + "\n"


_CSS = ("body{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}"
        "table{border-collapse:collapse;margin:.6rem 0;width:100%;font-size:13px}th,td{border:1px solid #c9d1d9;padding:.3rem .5rem;text-align:left;vertical-align:top}"
        "th{background:#f0f3f6}blockquote{margin:.5rem 0;padding:.3rem .8rem;border-left:4px solid #8b949e;background:#f6f8fa}"
        ".alert{padding:.6rem .9rem;margin:.8rem 0;border:2px solid #9a6700;background:#fff8c5;font-weight:600}h1{font-size:1.5rem}")


def _data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def render_html(blocks: list[tuple], assets_dir: Path | None = None) -> str:
    """With assets_dir, an image block is embedded as a data URI so the page is self-contained; without it, it is a relative link."""
    e = html.escape
    out = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
           "<title>GLP-1 response: genetic estimate (research use only)</title>", f"<style>{_CSS}</style></head><body>"]
    for b in blocks:
        t = b[0]
        if t == "h":
            out.append(f"<h{b[1]}>{e(b[2])}</h{b[1]}>")
        elif t == "p":
            out.append(f"<p>{e(b[1])}</p>")
        elif t == "alert":
            out.append(f'<div class="alert">{e(b[1])}</div>')
        elif t == "ul":
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in b[1]) + "</ul>")
        elif t == "quote":
            out.append(f"<blockquote>“{e(b[1])}”<br><small>— {e(b[2])}</small></blockquote>")
        elif t == "img":
            src = _data_uri(Path(assets_dir) / b[2]) if assets_dir is not None and (Path(assets_dir) / b[2]).is_file() else b[2]
            out.append(f'<p><img alt="{e(b[1])}" src="{src}" style="max-width:100%"></p>')
        elif t == "table":
            out.append("<table><thead><tr>" + "".join(f"<th>{e(h)}</th>" for h in b[1]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in b[2]) + "</tbody></table>")
    out.append("</body></html>")
    return "\n".join(out) + "\n"
