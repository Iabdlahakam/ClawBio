"""dbr_gate.py: the transferability gate (REPORT / RAW_ONLY / ABSTAIN), in the style of prs-applicability-gate.

Deterministic: a person's ancestry call and the verified source statements in, one verdict out, with a reason code and the rule
trace. Nothing is estimated and no score is blended here.

  REPORT    the person's ancestry is the population the score was built and calibrated in
  RAW_ONLY  the source reports the score discriminates in that ancestry but prints no calibration: the raw score and its
            interval may be shown, the population centile may not
  ABSTAIN   anything else: ancestry unknown or uncertain, the source has no evidence for it, or the evidence is unpublished

A rule that rests on a source sentence needs that sentence to have been verified; a withheld sentence abstains.

Public surface: t1d_verdict, t1d_input_verdict, gate_table, oram_verdict, partition_verdict, assay_verdict, worst, REASONS, POSTERIOR_FLOOR
"""

from __future__ import annotations

POSTERIOR_FLOOR = 0.9           # an inferred ancestry below this posterior is "uncertain" (design choice, stated in SKILL.md)
ORDER = {"ABSTAIN": 0, "RAW_ONLY": 1, "REPORT": 2}

REASONS = {
    "DISCOVERY_MATCH": "The ancestry used (inferred or self-reported: see Ancestry) is the population the score was built and calibrated in.",
    "DIRECTIONAL_ONLY": "The source says the score discriminates in this ancestry but prints no calibration: the raw score may be shown, the population centile may not.",
    "FAR_FROM_DISCOVERY": "The source has no calibrated evidence for this ancestry, or says the score may work less well in it.",
    "EVIDENCE_UNPUBLISHED": "The only statement about this ancestry in the source is an unpublished personal communication, which is not evidence.",
    "ANCESTRY_UNKNOWN": "Ancestry could not be inferred from the genotype and none was self-reported.",
    "ANCESTRY_UNCERTAIN": "Inferred ancestry has a posterior below the floor (admixed or poorly resolved).",
    "SOURCE_VALUE_WITHHELD": "A source sentence this rule rests on could not be found verbatim in the saved excerpt and was withheld.",
    "VALIDATION_MATCH": "The ancestry used (inferred or self-reported: see Ancestry) is the one the verified source text describes (white European samples).",
    "FAR_FROM_VALIDATION": "No verified source statement covers this ancestry: these scores were validated in European cohorts.",
    "ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE": "The DR-DQ term needs all 14 HLA tag SNPs read; four of them cannot always be placed on a strand from an array call, so no type 1 score is reported from an array.",
    "VCF_CARRIES_REF": "A VCF carries the REF base, which settles the strand of every tag SNP.",
    "ARRAY_CANNOT_COVER_CODING_REGIONS": "A genotyping array covers a small fraction of coding variants: a monogenic diabetes screen from it would report 'nothing found' without having looked.",
    "VARIANT_LEVEL_EVIDENCE": "Variant classifications are not calibrated to an ancestry; they rest on a ClinGen expert-panel assertion.",
}


def worst(verdicts: list[str]) -> str:
    return min(verdicts, key=ORDER.__getitem__) if verdicts else "ABSTAIN"


def _ok(claim: dict | None) -> bool:
    return bool(claim and claim.get("verified"))


def _ancestry_gate(ancestry) -> tuple[str | None, list[str], dict | None]:
    """(superpop, trace, early verdict). The early verdict is an ABSTAIN when ancestry itself cannot be used."""
    trace: list[str] = []
    sp = ancestry.superpop
    if ancestry.method == "unknown" or sp is None:
        trace.append("ancestry method is 'unknown'")
        return None, trace, {"verdict": "ABSTAIN", "reason_code": "ANCESTRY_UNKNOWN", "trace": trace}
    if ancestry.method == "inferred":
        top = max((ancestry.posterior or {}).values(), default=1.0)
        trace.append(f"inferred ancestry {sp}, top posterior {top:.3f}, confidence {ancestry.confidence}")
        if ancestry.confidence == "low" or top < POSTERIOR_FLOOR:
            trace.append(f"posterior below {POSTERIOR_FLOOR} or confidence low")
            return sp, trace, {"verdict": "ABSTAIN", "reason_code": "ANCESTRY_UNCERTAIN", "trace": trace}
    else:
        trace.append(f"ancestry {sp} from {ancestry.method}")
    return sp, trace, None


def t1d_verdict(verified: dict, ancestry) -> dict:
    t = verified["t1d"]
    sp, trace, early = _ancestry_gate(ancestry)
    if early:
        return early
    if sp == "EUR":
        if _ok(t.get("european_discovery")) and _ok(t.get("ukb_european_centile")):
            trace.append("source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)")
            return {"verdict": "REPORT", "reason_code": "DISCOVERY_MATCH", "trace": trace}
        trace.append("the sentences that establish the European calibration were withheld")
        return {"verdict": "ABSTAIN", "reason_code": "SOURCE_VALUE_WITHHELD", "trace": trace}
    if sp == "AMR":
        if _ok(t.get("hispanic_african")):
            trace.append("source: 'discriminative in Hispanics' (cites Perry et al.); no calibrated centiles outside Europeans")
            return {"verdict": "RAW_ONLY", "reason_code": "DIRECTIONAL_ONLY", "trace": trace}
        return {"verdict": "ABSTAIN", "reason_code": "SOURCE_VALUE_WITHHELD", "trace": trace + ["the Hispanic-ancestry sentence was withheld"]}
    if sp == "AFR":
        trace.append("source: 'possibly less so in Africans'; limitation to European cohorts")
        return {"verdict": "ABSTAIN", "reason_code": "FAR_FROM_DISCOVERY", "trace": trace}
    if sp == "SAS":
        trace.append("source: only an unpublished personal communication ('works well in South Asian populations')")
        return {"verdict": "ABSTAIN", "reason_code": "EVIDENCE_UNPUBLISHED", "trace": trace}
    trace.append(f"source: no statement for {sp}; limitation to European cohorts")
    return {"verdict": "ABSTAIN", "reason_code": "FAR_FROM_DISCOVERY", "trace": trace}


def oram_verdict(verified: dict, ancestry) -> dict:
    """Oram 2016 / Patel 2016 T1D-GRS: European only. Only the abstracts are quotable, so only 'white European' is verified."""
    sp, trace, early = _ancestry_gate(ancestry)
    if early:
        return early
    eur = verified["validation"]["european"]
    if not _ok(eur):
        return {"verdict": "ABSTAIN", "reason_code": "SOURCE_VALUE_WITHHELD", "trace": trace + ["the sentence that describes the validation samples was withheld"]}
    said = f"verified source text (Patel 2016 abstract): \"{eur['quote']}\""
    if sp == "EUR":
        return {"verdict": "REPORT", "reason_code": "VALIDATION_MATCH", "trace": trace + [said]}
    return {"verdict": "ABSTAIN", "reason_code": "FAR_FROM_VALIDATION",
            "trace": trace + [f"these scores were validated in European cohorts; {said}",
                              f"no verified statement supports use in {sp}; the full texts, which could describe other cohorts, are not open access"]}


def t1d_input_verdict(kind: str, strand_ambiguous_tags: list[str]) -> dict:
    """Whether the input format can support the type 1 score (GRS2). kind: 'array' or 'vcf'."""
    if kind != "array":
        return {"verdict": "SUPPORTED", "reason_code": "VCF_CARRIES_REF", "trace": ["input is a VCF: the REF base settles the strand of every tag SNP"]}
    return {"verdict": "UNSUPPORTED", "reason_code": "ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE",
            "trace": ["input is genotyping-array text, which has no REF base",
                      "DR-DQ tag SNPs whose alleles overlap their own complement, so a homozygous call can read two ways: " + ", ".join(strand_ambiguous_tags),
                      "a missing or ambiguous DR-DQ tag makes the DR-DQ term unscoreable, so the score is not reported from an array even when the tags happen to resolve"]}


def gate_table(verified: dict) -> list[dict]:
    """The T1D gate for every ancestry, with its reason code and trace, so the abstentions are documented."""
    from types import SimpleNamespace
    rows = []
    for sp in ("EUR", "AMR", "AFR", "SAS", "EAS", "MID"):
        v = t1d_verdict(verified, SimpleNamespace(method="self_report", superpop=sp, posterior=None, confidence=None))
        rows.append({"ancestry": sp, "verdict": v["verdict"], "reason_code": v["reason_code"], "trace": v["trace"]})
    return rows


def partition_verdict(verified: dict, ancestry) -> dict:
    stmts = verified["partition"]["statements"]
    sp, trace, early = _ancestry_gate(ancestry)
    if early:
        return early
    if sp == "EUR":
        if _ok(stmts.get("european")):
            trace.append("source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'")
            return {"verdict": "REPORT", "reason_code": "DISCOVERY_MATCH", "trace": trace}
        return {"verdict": "ABSTAIN", "reason_code": "SOURCE_VALUE_WITHHELD", "trace": trace + ["the European-ancestry sentence was withheld"]}
    trace.append(f"source: loci and cluster weights come from mostly European data; no evidence for {sp}")
    return {"verdict": "ABSTAIN", "reason_code": "FAR_FROM_DISCOVERY", "trace": trace}


def assay_verdict(kind: str) -> dict:
    """kind: 'array' (23andMe / AncestryDNA text) or 'vcf' (sequence data)."""
    if kind == "array":
        return {"verdict": "ABSTAIN", "reason_code": "ARRAY_CANNOT_COVER_CODING_REGIONS", "trace": ["input is genotyping-array text, not sequence data"]}
    return {"verdict": "REPORT", "reason_code": "VARIANT_LEVEL_EVIDENCE", "trace": ["input is a VCF (sequence data)"]}
