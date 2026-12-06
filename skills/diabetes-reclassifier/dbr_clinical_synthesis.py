"""Clinical triage and conditional interpretation of diabetes reclassifier findings."""

from pathlib import Path

import dbr_clinical
import dbr_sources

EVIDENCE_PATH = Path(__file__).resolve().parent / "curation" / "clinical_synthesis.json"
GENE_PATTERNS = {"GCK": "GCK-MODY", "HNF1A": "HNF1A-MODY"}


def load_evidence() -> dict:
    curated = dbr_sources.load_curation(EVIDENCE_PATH)
    texts = {}
    for key, meta in curated["sources"].items():
        try:
            texts.update(dbr_sources.load_source_texts({"sources": {key: meta}}, EVIDENCE_PATH.parent / "sources"))
        except (OSError, dbr_sources.SourceIntegrityError):
            # A missing or altered excerpt withholds its claims, not other sources.
            continue
    return dbr_sources.verify_curation(curated, texts)


def triage(clinical, t1d: dict, verified: dict, *, override: bool = False) -> dict:
    """Evaluate the screening policy using clinical inputs and only a calibrated GRS."""
    threshold = dbr_clinical.high_grs2_threshold(verified)
    lower = (t1d["score"] or {}).get("lo")
    high = (
        t1d["gate"]["verdict"] == "REPORT"
        and t1d.get("centile") is not None
        and lower is not None and threshold is not None and lower >= threshold
    )
    type2 = (
        clinical.insulin_resistance_pattern and clinical.autoantibodies == "negative"
        and clinical.c_peptide == "detectable"
    )
    reasons = []
    if clinical.autoantibodies == "positive":
        reasons.append("positive islet autoantibodies")
    if clinical.c_peptide == "undetectable":
        reasons.append("undetectable C-peptide")
    if high:
        reasons.append("a high calibrated type 1 GRS")
    if type2:
        reasons.append("an insulin-resistance pattern with negative autoantibodies and detectable C-peptide")
    neonatal = (
        verified["clinical"]["neonatal"].get("verified")
        and clinical.age_at_diagnosis is not None and clinical.age_at_diagnosis < 0.5
    )
    return {
        "screen": neonatal or override or not reasons,
        "reasons": reasons, "override": override, "neonatal_exception": neonatal and bool(reasons),
        "type2_pattern": type2,
    }


def pattern_for(clinical, triage_result: dict, monogenic: dict) -> str | None:
    genes = {
        hit["gene"] for hit in monogenic["findings"]
        if hit["classification"] in ("Pathogenic", "Likely pathogenic")
        and hit["zygosity"] == "heterozygous"
    }
    if len(genes) == 1 and not triage_result["reasons"]:
        return GENE_PATTERNS.get(next(iter(genes)))
    if genes:
        return None
    if clinical.autoantibodies == "positive" and clinical.c_peptide == "undetectable":
        return "Type 1"
    if triage_result["type2_pattern"] and "a high calibrated type 1 GRS" not in triage_result["reasons"]:
        return "Type 2"
    return None


def synthesise(pattern: str | None, evidence: dict) -> dict:
    """Use only verified quotations and retain the names of withheld topics."""
    result = {"consistent_with": None, "statement": "The findings do not support a single clinical synthesis.",
              "basis": [], "implications": [], "withheld": []}
    if pattern is None:
        return result
    basis = evidence["patterns"][pattern]
    if not basis.get("verified"):
        result["withheld"] = ["clinical interpretation"]
        return result
    result["consistent_with"] = pattern
    result["basis"] = [_quoted(basis, evidence)]
    confirmation = "in an accredited laboratory" if pattern.endswith("-MODY") else "by the clinical team"
    result["statement"] = f"Findings are consistent with {pattern}. If confirmed {confirmation}, the published implications are listed below."
    if pattern in GENE_PATTERNS.values():
        result["statement"] += " A diabetes specialist can assess which published implications apply."
    for topic, claim in evidence["implications"][pattern].items():
        if claim and claim.get("verified"):
            result["implications"].append({"topic": topic, **_quoted(claim, evidence)})
        else:
            result["withheld"].append(topic)
    return result


def _quoted(claim: dict, evidence: dict) -> dict:
    return {"quote": claim["quote"], "source_url": evidence["sources"][claim["source"]]["url"]}


def next_on_abstention(monogenic: dict, recommendation: dict, ancestry: str | None, t1d: dict,
                       partition: dict) -> dict | None:
    unresolved = monogenic.get("unclassified_sites", 0) or any(
        hit["classification"] in ("Uncertain significance", "VUS") for hit in monogenic["findings"]
    )
    if unresolved and recommendation["id"] == "CONFIRM_MODY_TESTING":
        return {
            "step": "Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.",
            "segregation": "A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.",
            "regional_frequency": "Regional frequency evidence is insufficient to interpret the variant from the local fixtures."
            if ancestry == "MID" else None,
        }
    if t1d["gate"]["verdict"] == "ABSTAIN" or partition["gate"]["verdict"] == "ABSTAIN":
        return {
            "step": recommendation["text"] if recommendation["id"] != "NO_PRIORITY_TEST"
            else "Review the clinical phenotype and existing laboratory results with the diabetes team.",
            "segregation": "Family segregation does not resolve polygenic score applicability.",
            "regional_frequency": None,
        }
    return None
