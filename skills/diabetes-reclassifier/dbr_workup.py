"""dbr_workup.py: the per-case report as a clinical workup (data entered, assessment, gate, genetics, interpretation).

It only re-orders and rewords what `run()` already computed, in clinical language: no new score, rule or threshold lives here.
Everything is conditional ("consistent with", "would"), never a diagnosis. The published MODY probability calculator is not curated
in this skill, so no probability is shown: the report says so instead of inventing one.

Public surface: build_workup_blocks, criteria_rows, genetic_branch_blocks, differential
"""

from __future__ import annotations

import dbr_clinical
import dbr_shields
import dbr_sources
from clawbio.common.report import DISCLAIMER

ISPAD = "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)"
MDEP = "ClinGen Monogenic Diabetes Variant Curation Expert Panel"
PANEL_GENES = "GCK, HNF1A and HNF4A"
MODY_PROBABILITY_LINE = ("MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability "
                         "cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence "
                         "(search record: clinical_cases/mody_calculator_search.md).")
FAMILY = {"parent_and_relatives": "diabetes in a parent and that parent's first-degree relatives", "none": "none reported", "unknown": "not supplied"}
AB = {"positive": "positive", "negative": "negative", "unknown": "not supplied"}
CP = {"detectable": "detectable", "undetectable": "undetectable", "unknown": "not supplied"}
PATTERN_SUBTYPE = {"GCK-MODY": "GCK-MODY", "HNF1A-MODY": "HNF1A-MODY"}
REASON_CHANGE = {
    "positive islet autoantibodies": "a repeat islet autoantibody result that is negative",
    "undetectable C-peptide": "a detectable C-peptide, particularly years after diagnosis",
    "a high calibrated type 1 GRS": "a type 1 genetic risk score that is not high, or an ancestry the score is not calibrated for",
    "an insulin-resistance pattern with negative autoantibodies and detectable C-peptide":
        "a clinician-assessed phenotype without the insulin-resistance pattern, or a family history in a parent and that parent's first-degree relatives",
}


def _quote(verified: dict, key: str) -> tuple[str, bool]:
    claim = verified["clinical"].get(key)
    ok = bool(claim and claim.get("verified"))
    return (f"\"{claim['quote']}\" ({ISPAD})" if ok else "source sentence withheld (not found verbatim)"), ok


def criteria_rows(c: dbr_clinical.Clinical, verified: dict) -> list[list[str]]:
    """Five published ISPAD criteria for considering a monogenic cause: [criterion, met / not met / not assessable, quote]."""
    def status(known: bool, met: bool) -> str:
        return "not assessable" if not known else ("met" if met else "not met")
    spec = [
        ("Diagnosis before 6 months of age", "neonatal", status(c.age_at_diagnosis is not None, (c.age_at_diagnosis or 1) < 0.5)),
        ("Family history in a parent and that parent's first-degree relatives", "mody_scenario",
         status(c.family_history != "unknown", c.family_history == "parent_and_relatives")),
        ("Islet autoantibodies absent", "no_autoantibodies", status(c.autoantibodies != "unknown", c.autoantibodies == "negative")),
        ("Preserved beta-cell function (detectable C-peptide)", "preserved_c_peptide", status(c.c_peptide != "unknown", c.c_peptide == "detectable")),
        ("Body weight (obesity does not exclude a monogenic cause; shown, never counted against)", "obesity_not_exclusion", "context" if c.bmi is not None else "not assessable"),
    ]
    return [[name, st, _quote(verified, key)[0]] for name, key, st in spec]


def _entered(case: dict, c: dbr_clinical.Clinical, genetic: str) -> list:
    e = case["entered"]
    age = f"{c.age_at_diagnosis:g} years" if c.age_at_diagnosis is not None else (e.get("age_note") or "not supplied")
    rows = [["Age at diagnosis", age], ["BMI", f"{c.bmi:g}" if c.bmi is not None else "not supplied"], ["Family history", FAMILY[c.family_history]],
            ["Autoantibodies", AB[c.autoantibodies]], ["C-peptide", CP[c.c_peptide] + (f" ({e['c_peptide_value']})" if e.get("c_peptide_value") else "")],
            ["Treatment", e.get("treatment", "not supplied")], ["HbA1c", e.get("hba1c", "not supplied")], ["Genetic data", genetic]]
    return [("h", 2, "1. Data entered"), ("p", f"{e['title']}. Case as written (synthetic): {case['vignette']}"), ("table", ["Field", "Supplied"], rows),
            ("p", "HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.")]


def _shields_lines() -> list:
    v = dbr_shields.load_verified()
    th, lim = dbr_shields.thresholds(v), dbr_shields.limitation(v)
    out = []
    if th:
        out.append(("p", f"Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): \"{th['quote']}\""))
    if lim:
        out.append(("p", f"Published limitation (Shields et al. 2012): \"{lim['quote']}\""))
    return out


def evidence_blocks() -> list:
    """The published Shields 2012 model as evidence: Table 1 coefficients, Table 2 cut-off performance, thresholds, limitation."""
    v = dbr_shields.load_verified()
    t1, t2, st = dbr_shields.table1(v), dbr_shields.table2(v), dbr_shields.status(v)
    names = {"t2d_vs_mody": "Type 2 diabetes vs MODY model (not treated with insulin within 6 months of diagnosis)",
             "t1d_vs_mody": "Type 1 diabetes vs MODY model (treated with insulin within 6 months of diagnosis)"}
    b: list = [("h", 2, "Published evidence: Shields 2012 MODY probability model"),
               ("p", f"{v['citation']}. Open access, CC BY-NC; quoted from an excerpt pinned by hash. {st['statement']} The calculator is therefore marked not computable from open sources."),
               ("h", 3, "Table 1: beta coefficients as published (one unit increase in the variable)")]
    for m, rows in t1.items():
        b.append(("p", names[m]))
        b.append(("table", ["Predictor", "Log OR (beta)", "SE", "z", "p", "OR"], [[r["label"], f"{r['beta']:g}", f"{r['se']:g}", f"{r['z']:g}", r["p"], f"{r['or']:g}"] for r in rows]))
    b.append(("h", 3, "Table 2: performance at each probability cut-off, as published"))
    for m in ("t2d_vs_mody", "t1d_vs_mody"):
        if t2[m]:
            b.append(("p", names[m]))
            b.append(("table", ["Cut-off (%)", "Sensitivity (%)", "Specificity (%)", "LR+", "PPV (%)"],
                      [[str(c), f"{x['sensitivity']:g}", f"{x['specificity']:g}", f"{x['lr_plus']:g}", f"{x['ppv']:g}"] for c, x in t2[m].items()]))
    b.append(("p", "PPV basis as printed: " + v["table2"]["ppv_basis"]["quote"]))
    th, lim = dbr_shields.thresholds(v), dbr_shields.limitation(v)
    if th:
        b.append(("p", f"Recommended testing thresholds, quoted: \"{th['quote']}\""))
    if lim:
        b.append(("p", f"Stated limitation, quoted: \"{lim['quote']}\""))
    return b


def _assessment(c: dbr_clinical.Clinical, verified: dict) -> list:
    rows = criteria_rows(c, verified)
    return [("h", 2, "2. Clinical assessment"),
            ("p", MODY_PROBABILITY_LINE),
            *_shields_lines(),
            ("p", "Published criteria for considering a monogenic cause, each against the information supplied:"),
            ("table", ["Criterion", "Result", "Source"], rows)]


def _gate(triage: dict, clinical: dbr_clinical.Clinical) -> list:
    b: list = [("h", 2, "3. Gate decision")]
    if triage["screen"]:
        why = "an override was requested" if triage["override"] else ("diagnosis before 6 months, where genetic testing is recommended regardless" if triage["neonatal_exception"] or (clinical.age_at_diagnosis is not None and clinical.age_at_diagnosis < 0.5) else "none of the features that point firmly to type 1 or type 2 diabetes were present")
        b.append(("p", f"Monogenic testing is considered: {why}."))
        return b
    reasons = triage["reasons"]
    b.append(("p", "Monogenic testing is not indicated because of " + "; ".join(reasons) + "."))
    b.append(("p", "What would change this: " + "; or ".join(REASON_CHANGE[r] for r in reasons if r in REASON_CHANGE)
              + ". A clinician can also request the screen despite this decision (--override-monogenic-triage); the override is then stated in the report. No variant analysis is shown."))
    return b


def genetic_branch_blocks(mono: dict, rec: dict, *, gate_passed: bool, abstention: dict | None, regional: list) -> list:
    """Step 4 (passed, no usable genetic data) or step 5 (genetic data present). Empty when the gate did not pass."""
    if not gate_passed:
        return []
    if mono["status"] != "SCREENED":
        test = ("Molecular genetic testing in an accredited laboratory, as a monogenic diabetes gene panel including " + PANEL_GENES
                if rec["id"] != "CONFIRM_MONOGENIC_TESTING_NEONATAL" else "Molecular genetic testing for a monogenic cause in an accredited laboratory")
        return [("h", 2, "4. Genetic data"),
                ("p", "No usable sequence data were provided, so no variant could be assessed. The clinical picture is consistent with monogenic diabetes or a misclassified diagnosis."),
                ("p", f"Test to order: {test}. A finding from a research file or an array is not a diagnosis.")]
    b: list = [("h", 2, "5. Variant analysis")]
    b.append(("p", f"Genes read: {PANEL_GENES}, using the {MDEP}'s specifications. Genes ClinGen has refuted for monogenic diabetes are not read."))
    if mono["findings"]:
        b.append(("table", ["Gene", "Variant", "Classification", "Criteria and source", "ClinVar record", "Zygosity"],
                  [[f["gene"], f["title"], f["classification"], f"{MDEP} specification {f['spec']['id']} v{f['spec']['version']}, review status \"{f['review_status']}\", last evaluated {f['last_evaluated']}; returned unchanged, not re-derived here",
                    f["vcv"], f["zygosity"]] for f in mono["findings"]]))
    else:
        b.append(("p", "No variant matched an expert-panel record in the genes read."))
    if mono["unclassified_sites"]:
        b.append(("p", f"{mono['unclassified_sites']} variant(s) in these genes have no expert-panel record. They are counted, not classified: this skill applies no generic ACMG criteria, so their pathogenicity is unknown."))
    if regional:
        b.append(("p", "Regional evidence: " + "; ".join(regional) + "."))
    elif abstention and abstention.get("regional_frequency"):
        b.append(("p", "Regional evidence: " + abstention["regional_frequency"]))
    else:
        b.append(("p", "Regional evidence: no curated regional record for the reported variants; its absence is not evidence either way."))
    if abstention:
        b.append(("p", abstention["segregation"]))
    return b


def _regional(findings: list, reference: dict) -> list[str]:
    out = []
    for f in findings:
        for v in reference["reported_variants"]:
            if v.get("gene") == f["gene"] and v.get("protein") and v["protein"].lower().replace("p.", "") in f["title"].lower():
                out.append(f"{f['gene']} {v['protein']} is reported in {v['source']} ({v.get('population')}, carriers {v.get('carrier_n')})")
    return out


def differential(c: dbr_clinical.Clinical, data: dict) -> list[dict]:
    """Monogenic, type 1 and type 2 with evidence for and against, from the inputs and findings only; ordered most to least supported."""
    mono, syn, tri, t1d = data["monogenic"], data["clinical_synthesis"], data["monogenic_triage"], data["t1d"]
    pos = [f for f in mono["findings"] if f["classification"] in ("Pathogenic", "Likely pathogenic")]
    genes = sorted({f["gene"] for f in pos})
    subtype = PATTERN_SUBTYPE.get(syn["consistent_with"] or "", None) or (f"{genes[0]}-MODY" if len(genes) == 1 else "subtype undetermined")
    high = "a high calibrated type 1 GRS" in tri["reasons"]
    m_for, m_against, t1_for, t1_against, t2_for, t2_against = [], [], [], [], [], []
    if pos:
        m_for.append("an expert-panel pathogenic or likely pathogenic finding: " + ", ".join(f"{f['gene']} {f['title']}" for f in pos))
    if c.autoantibodies == "negative":
        m_for.append("islet autoantibodies negative"); t1_against.append("islet autoantibodies negative")
    if c.family_history == "parent_and_relatives":
        m_for.append("diabetes in a parent and that parent's relatives")
    if c.c_peptide == "detectable":
        m_for.append("C-peptide detectable (preserved beta-cell function)"); t1_against.append("C-peptide detectable")
    if c.autoantibodies == "positive":
        t1_for.append("islet autoantibodies positive"); m_against.append("islet autoantibodies positive"); t2_against.append("islet autoantibodies positive")
    if c.c_peptide == "undetectable":
        t1_for.append("C-peptide undetectable"); m_against.append("C-peptide undetectable"); t2_against.append("C-peptide undetectable")
    if high:
        t1_for.append("type 1 genetic risk score high (interval wholly above the published median-case row)"); m_against.append("high type 1 genetic risk score")
    if c.insulin_resistance_pattern:
        t2_for.append("insulin-resistance pattern supplied by the clinician"); m_against.append("insulin-resistance pattern with negative autoantibodies and detectable C-peptide")
        t1_against.append("insulin-resistance pattern")
        if c.autoantibodies == "negative" and c.c_peptide == "detectable":
            t2_for.append("autoantibodies negative with detectable C-peptide")
    if c.bmi is not None and c.insulin_resistance_pattern:
        t2_for.append(f"BMI {c.bmi:g} (shown; not used as evidence against a monogenic cause)")
    if mono["status"] == "SCREENED" and not pos:
        m_against.append(f"no expert-panel pathogenic finding in {PANEL_GENES} (the screen does not cover every monogenic gene, so this does not exclude it)")
    if mono["unclassified_sites"]:
        m_for.append("an unclassified variant in the screened genes (unknown significance)")
    if t1d["gate"]["verdict"] == "ABSTAIN":
        t1_against.append("no type 1 score could be used for this ancestry (neither for nor against)")
    none = "none identified from the inputs"
    rows = [dict(dx=f"Monogenic ({subtype})", pro=m_for, con=m_against, rank=3 * len(pos) + len(m_for) - len(m_against)),
            dict(dx="Type 1", pro=t1_for, con=t1_against, rank=len(t1_for) - len(t1_against)),
            dict(dx="Type 2", pro=t2_for, con=t2_against, rank=len(t2_for) - len(t2_against))]
    for r in rows:
        r["pro"], r["con"] = r["pro"] or [none], r["con"] or [none]
    return sorted(rows, key=lambda r: -r["rank"])


def _interpretation(c: dbr_clinical.Clinical, data: dict) -> list:
    rows = differential(c, data)
    syn, rec = data["clinical_synthesis"], data["recommendation"]["recommendation"]
    b: list = [("h", 2, "6. Interpretation"), ("p", "Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):"),
               ("table", ["Rank", "Possibility", "Evidence for", "Evidence against"],
                [[str(i), r["dx"], "; ".join(r["pro"]), "; ".join(r["con"])] for i, r in enumerate(rows, 1)])]
    if syn["consistent_with"]:
        b.append(("p", f"Most likely: the findings are consistent with {syn['consistent_with']}, because {syn['basis'][0]['quote'] and 'the published pattern is matched: ' + chr(34) + syn['basis'][0]['quote'] + chr(34) + ' (' + syn['basis'][0]['source_url'] + ')'}. If confirmed by the treating team, the published context is:"))
        b.append(("ul", [f"{i['topic'].capitalize()}: \"{i['quote']}\" ({i['source_url']})" for i in syn["implications"]] or ["No verified published context is available in this run."]))
    else:
        b.append(("p", "Most likely: none can be singled out. The findings do not support one explanation above the others, and the table lists what each possibility rests on."))
        if syn.get("abstention"):
            b.append(("p", "What could clarify this: " + syn["abstention"]["step"]))
    test = rec["text"] if rec["id"] != "NO_PRIORITY_TEST" else "no further classification test is prioritised by these inputs; the treating team's own clinical confirmation stands."
    b.append(("p", f"Confirmatory test: {test}"))
    b.append(("p", "This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine."))
    return b


def build_workup_blocks(data: dict, case: dict, reference: dict) -> list:
    c = dbr_clinical.Clinical(**case["clinical"])
    verified = dbr_sources.load_verified()
    tri = data["monogenic_triage"]
    genetic = "provided (VCF, synthetic)" if data["monogenic"]["status"] != "REFUSED" else "not provided in a form that can be screened"
    b: list = [("h", 1, "Diabetes clinical workup: " + case["entered"]["title"]), ("banner", data["synthetic_label"])]
    b += _entered(case, c, genetic) + _assessment(c, verified) + _gate(tri, c)
    if tri["screen"]:
        regional = _regional(data["monogenic"]["findings"], reference)
        b += genetic_branch_blocks(data["monogenic"], data["recommendation"]["recommendation"], gate_passed=True,
                                   abstention=data["clinical_synthesis"].get("abstention"), regional=regional)
    b += _interpretation(c, data)
    b += [("h", 2, "Disclaimer"), ("p", DISCLAIMER)]
    return b
