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


def _f(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def _t1d_blocks(t: dict) -> list:
    b: list = [("h", 2, "Type 1 diabetes genetic risk score (GRS2)")]
    g = t["gate"]
    b.append(("p", f"{VERDICT_TEXT[g['verdict']]} Reason: {g['reason_code']}. " + "; ".join(g["trace"])))
    inp = t.get("input")
    if inp and inp["verdict"] == "UNSUPPORTED":
        b.append(("p", f"The type 1 genetic risk score is not scored from an array. Input verdict: {inp['verdict']}, reason {inp['reason_code']}. " + "; ".join(inp["trace"]) + "."))
        b.append(("table", ["DR-DQ tag SNP", "Call status in this file"], [[k, v] for k, v in sorted(inp["tag_status"].items())]))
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


def _selection_blocks(o: dict) -> list:
    sel = o["selection"]
    b: list = [("h", 2, "Choice of the type 1 score: PGS Catalog comparison (provenance)")]
    b.append(("p", f"Chosen: {sel['chosen']}. {sel['reason']} Implemented here by {o['implemented_by']}."))
    b.append(("p", f"{sel['n_scores']} type 1 diabetes scores are in the catalogue for {sel['trait']['label']} ({sel['trait']['id']}), retrieved {sel['retrieved']}. Source: {sel['source']}. "
                   f"Licence statement from the catalogue: \"{o['license']}\""))
    b.append(("h", 3, "Selection rules"))
    b.append(("ul", [f"{r['id']}: {r['text']}" + (" (design choice of this skill)" if r["design_choice"] else "") for r in sel["rules"]] + [f"Ranking: {sel['ranking']}"]))
    b.append(("h", 3, "Selection history"))
    b.append(("ul", sel["history"]))
    b.append(("h", 3, "Candidates"))
    b.append(("p", "Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file "
                   "cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable."))
    b.append(("table", ["PGS ID", "Name", "Variants", "HLA rows", "MHC variants", "Largest AUROC sample", "AUROC in it", "Development", "Evaluation ancestry", "Passes"],
              [[c["pgs_id"], c["name"], str(c["variants"]), str(c["hla_rows"]), str(c["mhc_snps"]), str(c["evidence_n"] or "none"), "n/a" if c["best_auroc"] is None else f"{c['best_auroc']:g}",
                (f"n={c['dev_n']}, " if c["dev_n"] else "") + _anc(c["dev_ancestry"]), _anc(c["eval_ancestry"]), "yes" if c["passes"] else "no: " + ", ".join(c["failed"])]
               for c in o["candidates"] if c["inspected"]]))
    b.append(("h", 3, "Gate by ancestry"))
    b.append(("p", "The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; "
                   "they do not relax the gate."))
    ev = o["evaluations_by_ancestry"]
    b.append(("table", ["Ancestry", "Gate verdict", "Reason", "Catalogue AUROC records (AUROC, n, cohort)"],
              [[g["ancestry"], g["verdict"], g["reason_code"], "; ".join(f"{a['estimate']:g}, {a['n']}, {', '.join(a['cohorts']) or 'no cohort named'}" for a in ev.get(g["ancestry"], [])) or "none"]
               for g in o["gate_table"]]))
    if ev.get("mixed or not reported"):
        b.append(("p", "Evaluations in mixed-ancestry or unlabelled sample sets: " + "; ".join(f"{a['estimate']:g} (n={a['n']}, {a['ancestry']}, {', '.join(a['cohorts']) or 'no cohort named'})" for a in ev["mixed or not reported"]) + "."))
    cc = o["crosscheck"]
    if cc:
        b.append(("h", 3, "Cross-check of the curated GRS2 weights against the catalogue file"))
        b.append(("p", f"The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. {cc['same_allele']} of {cc['compared']} compared rows have the same effect allele; "
                       f"{cc['within_rounding']} betas agree within {cc['tolerance']} (the supplement prints two decimals); {len(cc['beyond_rounding'])} differ by more "
                       f"(largest difference {cc['max_abs_diff']:.5f}): " + (", ".join(f"{r['rsid']} supplement {r['curated']:g} vs catalogue {r['catalogue']:.4f}" for r in cc["beyond_rounding"]) or "none") +
                       f". Curated terms with no scoreable catalogue row: {', '.join(cc['curated_not_in_catalogue_scoreable']) or 'none'}. Nothing was changed on the basis of this check."))
    b.append(("p", o["percentile_note"]))
    oc = o["oram_context"]
    pub = oc["published"]
    b.append(("h", 3, "Oram 2016 and Patel 2016 (published context)"))
    b.append(("p", f"{oc['note']} {oc['explanation']}"))
    b.append(("p", f"Published (PubMed abstracts, quoted): MODY vs T1D AUC {_f(pub['auc_mody_vs_t1d'])} in {pub['n_mody']} MODY and {pub['n_t1d']} T1D (Patel 2016); T1D vs T2D AUC "
                   f"{_f(pub['auc_t1d_vs_t2d'])} (Oram 2016, {pub['n_variants']} variants); cut-offs {_f(pub['cutoff_t1d'], 3)} (50th T1D centile) and {_f(pub['cutoff_t2d'], 3)} (5th)."))
    b.append(("p", "Sources: " + "; ".join(f"{x['citation']} {x['url']} (retrieved {x['retrieved']})" for x in oc["sources"].values())))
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
    triage = d["monogenic_triage"]
    if triage["override"]:
        b.append(("p", "Monogenic triage override requested. The VCF screen remains subject to assay constraints."))
        if triage["reasons"]:
            b.append(("p", "Triage reasons: " + "; ".join(triage["reasons"]) + "."))
    if triage["neonatal_exception"]:
        b.append(("p", "The verified neonatal genetic-testing rule takes precedence over the clinical triage signals."))
    s = d["clinical_synthesis"]
    b.append(("h", 2, "Conditional clinical synthesis"))
    b.append(("p", s["statement"]))
    for evidence in s["basis"]:
        b.append(("p", f'Clinical context: “{evidence["quote"]}” ({evidence["source_url"]})'))
    for evidence in s["implications"]:
        b.append(("p", f'{evidence["topic"].capitalize()}: “{evidence["quote"]}” ({evidence["source_url"]})'))
    if s["withheld"]:
        b.append(("p", "No verified source is available in this run for: " + ", ".join(s["withheld"]) + "."))
    if s["abstention"]:
        b.append(("h", 3, "What could clarify this abstention"))
        for text in s["abstention"].values():
            if text:
                b.append(("p", text))
    b += _t1d_blocks(d["t1d"]) + _selection_blocks(d["t1d_selection"]) + _mono_blocks(d["monogenic"]) + _part_blocks(d["partition"])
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
