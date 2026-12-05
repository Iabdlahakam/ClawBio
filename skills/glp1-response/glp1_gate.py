"""glp1_gate.py: the transferability gate, in the style of prs-applicability-gate / prs-abstain.

Deterministic: one variant's discovery evidence and one person's ancestry call in, one verdict out, with a reason code and the
rule trace that produced it. No score is blended and nothing is estimated here.

  REPORT    the person's ancestry is in the discovery population (or the source reports a similar effect there)
  RAW_ONLY  the source retested the variant in the person's ancestry and saw only a consistent direction: genotype and the
            published effect may be shown, no per-person estimate
  ABSTAIN   anything else: ancestry unknown or uncertain, or the source has no evidence for the person's ancestry

Public surface: transfer_verdict, worst, REASONS
"""

from __future__ import annotations

POSTERIOR_FLOOR = 0.9           # an inferred ancestry below this posterior is "uncertain" (design choice, stated in SKILL.md)
ORDER = {"ABSTAIN": 0, "RAW_ONLY": 1, "REPORT": 2}

REASONS = {
    "DISCOVERY_MATCH": "The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.",
    "REPLICATED_SIMILAR_EFFECT": "The source reports a similar effect size in this ancestry.",
    "DIRECTIONAL_ONLY": "The source retested this ancestry and saw a consistent direction only (not significant): no calibrated effect.",
    "FAR_FROM_DISCOVERY": "The source has no evidence for this ancestry; it is far from the discovery population.",
    "ANCESTRY_UNKNOWN": "Ancestry could not be inferred from the genotype and none was self-reported.",
    "ANCESTRY_UNCERTAIN": "Inferred ancestry has a posterior below the floor (admixed or poorly resolved).",
    "NO_PUBLISHED_CI": "The open-access text prints no confidence interval for this effect, so no interval can be propagated.",
    "MISSING_VARIANT": "A needed variant is not on the array and no usable LD proxy was found.",
    "STRAND_AMBIGUOUS": "A homozygous A/T or C/G call: its dosage depends on the strand, so it was refused.",
    "ALLELE_MISMATCH": "The called alleles do not match the variant's reference alleles on either strand.",
    "COORDINATE_MISMATCH": "The file's position or build contradicts the variant's coordinates.",
    "SOURCE_VALUE_WITHHELD": "A source value could not be found verbatim in the saved excerpt of the paper and was withheld.",
    "UNGRADED": "No p-value was verified, so the evidence could not be graded.",
    "DRUG_NOT_SPECIFIED": "The evidence is specific to one drug and no intended drug was given.",
    "NOT_DIABETIC": "HbA1c response was studied in people with type 2 diabetes; none was reported.",
    "DIABETES_STATUS_UNKNOWN": "HbA1c response was studied in people with type 2 diabetes; status was not given.",
}


def worst(verdicts: list[str]) -> str:
    return min(verdicts, key=ORDER.__getitem__) if verdicts else "ABSTAIN"


def transfer_verdict(variant: dict, ancestry) -> dict:
    trace: list[str] = []
    sp = ancestry.superpop
    if ancestry.method == "unknown" or sp is None:
        trace.append("ancestry method is 'unknown'")
        return {"verdict": "ABSTAIN", "reason_code": "ANCESTRY_UNKNOWN", "trace": trace}
    if ancestry.method == "inferred":
        top = max((ancestry.posterior or {}).values(), default=1.0)
        trace.append(f"inferred ancestry {sp}, top posterior {top:.3f}, confidence {ancestry.confidence}")
        if ancestry.confidence == "low" or top < POSTERIOR_FLOOR:
            trace.append(f"posterior below {POSTERIOR_FLOOR} or confidence low")
            return {"verdict": "ABSTAIN", "reason_code": "ANCESTRY_UNCERTAIN", "trace": trace}
    else:
        trace.append(f"ancestry {sp} from {ancestry.method}")
    if sp in variant["discovery_super_pops"]:
        trace.append(f"{sp} is in the discovery super-populations {variant['discovery_super_pops']}")
        return {"verdict": "REPORT", "reason_code": "DISCOVERY_MATCH", "trace": trace}
    entry = variant.get("transfer", {}).get(sp)
    if entry is not None and entry.get("quote", {}).get("verified"):
        trace.append(f"source evidence for {sp}: {entry['level']}")
        if entry["level"] == "similar_effect":
            return {"verdict": "REPORT", "reason_code": "REPLICATED_SIMILAR_EFFECT", "trace": trace}
        if entry["level"] == "directional":
            return {"verdict": "RAW_ONLY", "reason_code": "DIRECTIONAL_ONLY", "trace": trace}
    trace.append(f"no source evidence for {sp}")
    return {"verdict": "ABSTAIN", "reason_code": "FAR_FROM_DISCOVERY", "trace": trace}
