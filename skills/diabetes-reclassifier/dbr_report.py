"""dbr_report.py: the report as a list of blocks, rendered to Markdown and to a self-contained HTML page.

Blocks: ("h", level, text) | ("p", text) | ("ul", [text]) | ("table", [header], [[cell]]) | ("banner", text).
Every report ends with the ClawBio disclaimer. Nothing here computes anything: it only shows what `data` holds.

Public surface: build_blocks, render_markdown, render_html
"""

from __future__ import annotations

import html

from clawbio.common.report import DISCLAIMER

VERDICT_TEXT = {
    "REPORT": "Reported: the person's ancestry is the population the score was built and calibrated in.",
    "RAW_ONLY": "Raw score only: no population centile is shown because none is published for this ancestry.",
    "ABSTAIN": "Abstained: no score is shown.",
}


ORAM_VERDICT_TEXT = {
    "REPORT": "Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim.",
    "RAW_ONLY": VERDICT_TEXT["RAW_ONLY"],
    "ABSTAIN": "Abstained: no score is shown.",
}


def _f(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def _t1d_blocks(t: dict) -> list:
    b: list = [("h", 2, "Type 1 diabetes genetic risk score (GRS2)")]
    g = t["gate"]
    b.append(("p", f"{VERDICT_TEXT[g['verdict']]} Reason: {g['reason_code']}. " + "; ".join(g["trace"])))
    if t.get("score") is None:
        b.append(("p", t.get("withheld_reason") or "No score was produced."))
        return b
    s = t["score"]
    rows = [["Score (measured part)", _f(s["known"])], ["Interval (all unmeasured variants bounded)", f"{_f(s['lo'])} to {_f(s['hi'])}"],
            ["DR-DQ term", _f(s["drdq"])], ["Unmeasured or unusable variants", str(len(s["unmeasured"]))]]
    if t.get("centile"):
        rows.append(["Population centile", t["centile"]["text"]])
        rows.append(["Centile basis", t["centile"]["basis"]])
    rows.append(["Evidence grade", t["evidence_grade"]])
    b.append(("table", ["Item", "Value"], rows))
    if t.get("centile") is None and g["verdict"] == "RAW_ONLY":
        b.append(("p", "No centile: the source prints no calibration for this ancestry."))
    b.append(("p", "Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval."))
    return b


def _anc(d: dict | None) -> str:
    return "not reported" if not d else ", ".join(f"{k} {v:g}%" for k, v in d.items())


def _pgs_blocks(o: dict) -> list:
    sel, sc, g, m = o["selection"], o["score"], o["gate"], o["score_meta"]
    b: list = [("h", 2, "Type 1 diabetes genetic risk score (PGS Catalog)")]
    b.append(("p", f"{ORAM_VERDICT_TEXT[g['verdict']]} Reason: {g['reason_code']}. " + "; ".join(g["trace"])))
    b.append(("h", 3, "Score chosen"))
    if m is None:
        b.append(("p", sel["reason"]))
    else:
        pub = m["publication"]
        b.append(("table", ["Item", "Value"], [
            ["PGS Catalog score", f"{m['pgs_id']} ({m['name']}), {m['variants_number']} variants, weights from the catalogue's harmonised scoring file"],
            ["Publication", f"{pub['firstauthor']} {(pub['date_publication'] or '')[:4]}, {pub['journal']}, doi:{pub['doi']} ({pub['id']})"],
            ["Development sample", f"{_anc(m['dev_ancestry'])}; cohorts: {', '.join(m['dev_cohorts']) or 'not reported'}"],
            ["Evaluation samples", f"{_anc(m['eval_ancestry'])}; cohorts: {', '.join(m['eval_cohorts']) or 'not reported'}"],
            ["Scoring file", f"GRCh37 sha256 {m['files']['GRCh37']['sha256'][:16]}..., retrieved {m['scoring_file_retrieved']}: {m['files']['GRCh37']['url']}"]]))
        b.append(("p", "Why this one: " + sel["reason"]))
        b.append(("ul", [f"{r['id']}: {r['text']}" + (" (design choice of this skill)" if r["design_choice"] else "") for r in sel["rules"]]))
    b.append(("p", f"Licence statement from the catalogue: \"{o['license']}\" Trait: {sel['trait']['label']} ({sel['trait']['id']}). Source: {sel['source']} (retrieved {sel['retrieved']})."))
    b.append(("h", 3, "Score and coverage"))
    rows = [["Status", sc["status"]]]
    if sc["n_expected"]:
        rows.append(["Variants found of expected", f"{sc['n_observed']} of {sc['n_expected']} (minimum {sc['min_coverage']:.0%}; coverage {_f(sc['coverage'], 3)})"])
    if sc["known"] is not None:
        rows += [["Score (sum of catalogue weight x allele count)", _f(sc["known"], 3)], ["Interval (missing variants bounded)", f"{_f(sc['lo'], 3)} to {_f(sc['hi'], 3)}"]]
    if sc["missing"]:
        rows.append(["Missing, with reason", "; ".join(f"{k} ({sc['missing_reasons'][k]})" for k in sc["missing"])])
    if sc["status"] == "REFUSED_COVERAGE":
        rows.append(["Refused because", "fewer variants found than the stated minimum; a score from the rest would not be the published score"])
    b.append(("table", ["Item", "Value"], rows))
    pc = o["percentile"]
    b.append(("p", ("Percentile: " + (f"the catalogue names {', '.join(pc['metrics'])}; not used. " if pc["available"] else "none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. ") + pc["reason"])))
    cu = o["cutoffs"]
    b.append(("p", f"Published cut-offs (Oram 2016, PubMed abstract): {_f(cu['t1d'], 3)} (50th T1D centile, indicates T1D) and {_f(cu['t2d'], 3)} (5th T1D centile, indicates T2D). {cu['reason']}"))
    if m is not None and m["auroc"]:
        b.append(("table", ["Catalogue evaluation (AUROC)", "Ancestry of the sample set", "Samples", "Cohorts"],
                  [[f"{a['estimate']:g} ({a['ppm']})", a["ancestry"], str(a["n"]), ", ".join(a["cohorts"])] for a in m["auroc"]]))
        b.append(("p", "The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it."))
    b.append(("h", 3, "Candidates"))
    b.append(("p", f"{sel['n_scores']} type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. "
                   f"HLA rows are imputed HLA alleles that a genotype file cannot score."))
    b.append(("table", ["PGS ID", "Name", "Variants", "HLA rows", "MHC variants", "Development", "Evaluation", "Passes rules"],
              [[c["pgs_id"], c["name"], str(c["variants"]), str(c["hla_rows"]), str(c["mhc_snps"]), _anc(c["dev_ancestry"]), _anc(c["eval_ancestry"]),
                "yes" if c["passes"] else "no: " + ", ".join(c["failed"])] for c in o["candidates"] if c["inspected"]]))
    b.append(("h", 3, "Oram 2016 and Patel 2016 (published context)"))
    pub = o["published"]
    b.append(("p", f"The Oram weights are not curated from the paper: {o['oram_paper_weights']['explanation']}"))
    b.append(("p", f"Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC {_f(pub['auc_mody_vs_t1d'])} in {pub['n_mody']} MODY and "
                   f"{pub['n_t1d']} T1D (Patel 2016); T1D vs T2D AUC {_f(pub['auc_t1d_vs_t2d'])} (Oram 2016, {pub['n_variants']} variants)."))
    b.append(("p", "Sources: " + "; ".join(f"{x['citation']} {x['url']} (retrieved {x['retrieved']})" for x in o["sources"].values())))
    return b


def _part_blocks(p: dict) -> list:
    b: list = [("h", 2, "Partitioned polygenic scores (Udler 2018)")]
    g = p["gate"]
    b.append(("p", f"{VERDICT_TEXT[g['verdict']]} Reason: {g['reason_code']}. " + "; ".join(g["trace"])))
    if p.get("clusters") is None:
        return b
    rows = [[c["label"], _f(c["known"]), f"{_f(c['lo'])} to {_f(c['hi'])}", _f(c["share_lo"], 2) + " to " + _f(c["share_hi"], 2)] for c in p["clusters"]]
    b.append(("table", ["Process", "Weighted score", "Interval", "Share of maximum"], rows))
    b.append(("p", ("Dominant process: " + p["dominant_label"] + ".") if p.get("dominant") else "No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured."))
    b.append(("p", "Descriptive only. The dominance rule (leader's lowest share above every other process's highest) is this skill's own choice, not a published ranking. A partitioned score is not a treatment indication."))
    return b


def _mono_blocks(m: dict) -> list:
    b: list = [("h", 2, "Monogenic diabetes screen (ClinGen MDEP)")]
    b.append(("p", f"Status: {m['status']}" + (f" ({m['reason_code']})." if m.get("reason_code") else ".")))
    for n in m.get("notes", []):
        b.append(("p", n))
    if m["status"] != "SCREENED":
        b.append(("p", "No finding is not a negative result here: the screen did not look."))
        return b
    b.append(("table", ["Gene", "Specification", "Records in gene", "Covered", "ClinGen gene validity"],
              [[g["gene"], f"{g['spec']['id']} v{g['spec']['version']}", str(g["records_in_gene"]), "yes" if g["covered"] else "NOT COVERED", ", ".join(g["validity"])] for g in m["genes"]]))
    if m["findings"]:
        b.append(("table", ["Gene", "ClinVar", "Classification (expert panel)", "Review status", "Last evaluated", "Zygosity"],
                  [[f["gene"], f["vcv"], f["classification"], f["review_status"], f["last_evaluated"], f["zygosity"]] for f in m["findings"]]))
        b.append(("p", "Each classification above is the ClinGen Monogenic Diabetes Expert Panel's own, returned unchanged. It was not re-derived here."))
    else:
        b.append(("p", "No variant matched an expert-panel record in the covered genes."))
    b.append(("p", f"Variants in these genes with no expert-panel record: {m['unclassified_sites']}. They are counted, not classified: this skill applies no generic ACMG criteria."))
    if m["excluded_refuted_genes"]:
        b.append(("p", "Genes ClinGen has refuted for monogenic diabetes are never read: " + ", ".join(m["excluded_refuted_genes"]) + "."))
    return b


def build_blocks(d: dict) -> list:
    b: list = [("h", 1, "Diabetes reclassification report")]
    if d.get("run_label"):
        b.append(("banner", d["synthetic_label"]))
    a = d["ancestry"]
    b.append(("h", 2, "Ancestry"))
    b.append(("p", f"Used: {a['superpop'] or 'none'} (method: {a['method']}). " + " ".join(a["notes"])))
    b.append(("h", 2, "Confirm next"))
    r = d["recommendation"]["recommendation"]
    b.append(("p", r["text"]))
    if r["basis"]:
        b.append(("ul", [f"\"{x['quote']}\" ({x['source']})" for x in r["basis"]]))
    if r["design_choice"]:
        b.append(("p", "This rule is a design choice of the skill, not a published rule."))
    if d["recommendation"]["also_applied"]:
        b.append(("p", "Other rules that also applied: " + ", ".join(d["recommendation"]["also_applied"]) + "."))
    for n in d["recommendation"]["notes"]:
        b.append(("p", n))
    for c in d["recommendation"]["context"]:
        b.append(("p", f"Context: \"{c['quote']}\" ({c['source']})"))
    b += _t1d_blocks(d["t1d"]) + _pgs_blocks(d["t1d_pgs"]) + _mono_blocks(d["monogenic"]) + _part_blocks(d["partition"])
    b.append(("h", 2, "Clinical inputs"))
    b.append(("table", ["Input", "Value"], [[k, str(v)] for k, v in d["recommendation"]["inputs"].items()]))
    if d["withheld"]:
        b.append(("h", 2, "Source claims withheld"))
        b.append(("ul", [f"{w['path']}: {w['reason']}" for w in d["withheld"]]))
    b.append(("h", 2, "Not confirmed"))
    b.append(("ul", d["unconfirmed"]))
    b.append(("h", 2, "Disclaimer"))
    b.append(("p", DISCLAIMER))
    return b


def render_markdown(blocks: list) -> str:
    out: list[str] = []
    for blk in blocks:
        k = blk[0]
        if k == "h":
            out.append("#" * blk[1] + " " + blk[2])
        elif k == "p":
            out.append(blk[1])
        elif k == "banner":
            out.append("> **" + blk[1] + "**")
        elif k == "ul":
            out.append("\n".join(f"- {x}" for x in blk[1]))
        elif k == "table":
            out.append("| " + " | ".join(blk[1]) + " |\n|" + "---|" * len(blk[1]) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in blk[2]))
    return "\n\n".join(out) + "\n"


def render_html(blocks: list) -> str:
    e = html.escape
    out = ["<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Diabetes reclassification report</title>",
           "<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}"
           "td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>"]
    for blk in blocks:
        k = blk[0]
        if k == "h":
            out.append(f"<h{blk[1]}>{e(blk[2])}</h{blk[1]}>")
        elif k == "p":
            out.append(f"<p>{e(blk[1])}</p>")
        elif k == "banner":
            out.append(f"<p class=\"banner\"><strong>{e(blk[1])}</strong></p>")
        elif k == "ul":
            out.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in blk[1]) + "</ul>")
        elif k == "table":
            out.append("<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in blk[1]) + "</tr>"
                       + "".join("<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in row) + "</tr>" for row in blk[2]) + "</table>")
    out.append("</body></html>")
    return "\n".join(out) + "\n"
