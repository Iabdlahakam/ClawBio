"""glp1_estimate.py: per-person estimates from published per-allele effects, with intervals, verdicts and reasons.

What is computed, and what is deliberately not:

* The estimate is the GENETIC SHIFT against a person carrying no effect allele at the curated variants: dosage x the published
  per-allele effect, and the published CI scaled the same way. It is not an absolute prediction (the sources print no
  intercept) and it is not combined with age, sex, drug or diabetes status: those are shown beside it, as the larger predictors.
* An interval is propagated only from a CI the source prints. A carrier of an allele whose effect has no printed CI gets no
  number (RAW_ONLY, NO_PUBLISHED_CI): the interval is never derived from an SE, a P value or memory. A non-carrier contributes
  exactly 0 (or OR 1) whatever the CI, so a genome with no effect alleles returns the baseline.
* Several variants are combined additively (beta) or multiplicatively (odds ratio), with the published lower and upper CI arms
  combined in quadrature (independent loci, symmetric-normal approximation; stated in SKILL.md).
* A proxy-based dosage widens the interval to cover the true dosage being one allele either way.

Public surface: estimate_all, combine_effects, Person, OUTCOMES
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import glp1_gate
from glp1_genotype import resolve_dosage
from glp1_sources import claim_value

OUTCOMES = ("weight", "hba1c", "nausea", "vomiting")
GRADE_ORDER = {"UNGRADED": 0, "CONFLICTING": 0, "SINGLE_STUDY": 1, "GWAS_SIGNIFICANT": 2}
UNITS = {
    "weight": "kg",
    "hba1c": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)",
    "nausea": "odds ratio vs a person with no effect alleles",
    "vomiting": "odds ratio vs a person with no effect alleles",
}
CONTEXT_STATEMENT = (
    "Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. "
    "They are shown beside it and are not combined into it."
)


@dataclass
class Person:
    age: int | None = None
    sex: str | None = None
    bmi: float | None = None
    diabetes: bool | None = None
    drug: str | None = None


def _clean(x: float) -> float:
    x = round(x, 6)
    return 0.0 if x == 0 else x


def combine_effects(items: list[tuple]) -> dict:
    """items: (effect, dosage[, dose_lo, dose_hi]). effect = {type, value, ci_low, ci_high} as plain numbers.

    beta: point = sum(d*v); each arm = point_i - lo_i and hi_i - point_i, combined in quadrature.
    odds_ratio: the same on the log scale, then exponentiated.
    dose_lo/dose_hi (a proxy) widen item i to the interval over d' in {dose_lo..dose_hi} while keeping the point at d.
    """
    kinds = {e["type"] for e, *_ in items}
    if len(kinds) > 1:
        raise ValueError(f"cannot combine effect types {kinds}")
    kind = kinds.pop() if kinds else "beta"
    f, inv = (math.log, math.exp) if kind == "odds_ratio" else (lambda x: x, lambda x: x)
    point = down2 = up2 = 0.0
    for item in items:
        e, d = item[0], item[1]
        dlo, dhi = (item[2], item[3]) if len(item) > 2 else (d, d)
        v, lo, hi = f(e["value"]), f(e["ci_low"]), f(e["ci_high"])
        p_i = d * v
        lo_i = min(dlo * lo, dhi * lo)
        hi_i = max(dlo * hi, dhi * hi)
        point += p_i
        down2 += (p_i - lo_i) ** 2
        up2 += (hi_i - p_i) ** 2
    return {"point": _clean(inv(point)), "lo": _clean(inv(point - math.sqrt(down2))), "hi": _clean(inv(point + math.sqrt(up2)))}


def _grade_floor(variants: list[dict]) -> str | None:
    if not variants:
        return None
    return min((v["grade"] for v in variants), key=GRADE_ORDER.__getitem__)


def _proxy_for(rsid: str, calls: dict, ld_provider, min_r2: float, typed_alleles: Callable | None):
    """(used_dosage | None, candidates[]) for a variant that is not on the array."""
    if ld_provider is None:
        return None, []
    if typed_alleles is not None:
        def is_typed(r):
            return typed_alleles(r) is not None
    else:
        def is_typed(r):
            return r in calls and calls[r].status == "ok"
    candidates, used = [], None
    for p in ld_provider.find_proxies(rsid, is_typed):
        reason, tag_dose = None, None
        if p.effect_allele_on_tag is None:
            reason = "orientation_unknown"
        elif p.r2 < min_r2:
            reason = "r2_below_threshold"
        elif p.tag_ref is None or p.tag_alt is None:
            reason = "tag_alleles_unknown"
        else:
            alleles = typed_alleles(p.tag_rsid) if typed_alleles is not None else getattr(calls.get(p.tag_rsid), "alleles", None)
            if not alleles:
                reason = "tag_not_typed"
            else:
                res = resolve_dosage(tuple(alleles), p.tag_ref, p.tag_alt, p.effect_allele_on_tag)
                if res.status != "ok":
                    reason = f"tag_call_{res.status}"
                else:
                    tag_dose = res.dosage
        is_used = reason is None and used is None
        if is_used:
            used = tag_dose
        candidates.append({"tag_rsid": p.tag_rsid, "r2": p.r2, "population": p.population, "source": p.source,
                           "effect_allele_on_tag": p.effect_allele_on_tag, "used": is_used,
                           "rejected_because": reason if reason else (None if is_used else "better_proxy_used"),
                           "tag_dosage": tag_dose})
    return used, candidates


def _outcome(kind: str, verified: dict, calls: dict, person: Person, ancestry, ld_provider, min_r2: float, typed_alleles) -> dict:
    out = {"kind": kind, "verdict": None, "reason_codes": [], "estimate": None, "grade": None, "contributors": [], "notes": [],
           "unit": UNITS[kind]}
    variants = [v for v in verified["variants"] if v["outcome_kind"] == kind]
    if kind == "hba1c" and person.diabetes is not True:
        out["verdict"] = "NOT_APPLICABLE"
        out["reason_codes"] = ["NOT_DIABETIC" if person.diabetes is False else "DIABETES_STATUS_UNKNOWN"]
        return out
    relevant, drug_unspecified = [], False
    for v in variants:
        scope = v["drug_scope"]
        if scope is not None and person.drug is not None and person.drug not in scope:
            out["notes"].append(f"{v['rsid']} left out: its evidence is {'/'.join(scope)}-specific and the intended drug is {person.drug}.")
            continue
        if scope is not None and person.drug is None and len(scope) == 1:
            drug_unspecified = True
        if v["drug_class_only"] and person.drug is not None:
            out["notes"].append(f"{v['rsid']}: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); "
                                f"it is not specific to {person.drug}.")
        relevant.append(v)
    if not relevant:
        out["verdict"] = "NOT_APPLICABLE"
        return out

    caps: list[str] = []
    reasons: list[str] = []
    gate_verdicts: list[str] = []
    items: list[tuple] = []
    any_dose = False
    for v in relevant:
        rsid = v["rsid"]
        call = calls.get(rsid)
        status = call.status if call else "not_on_array"
        gate = glp1_gate.transfer_verdict(v, ancestry)
        gate_verdicts.append(gate["verdict"])
        eff = v["effect"]
        value, lo, hi = claim_value(eff.get("value")), claim_value(eff.get("ci_low")), claim_value(eff.get("ci_high"))
        has_ci = value is not None and lo is not None and hi is not None
        c = {"rsid": rsid, "gene": v["gene"], "effect_allele": v["effect_allele"], "dosage": None, "call_status": status,
             "transfer_verdict": gate["verdict"], "transfer_reason": gate["reason_code"], "grade": v["grade"],
             "has_published_ci": has_ci, "proxy": None, "proxy_candidates": [],
             "transfer_trace": gate["trace"]}
        reasons.append(gate["reason_code"])
        dose, proxied = None, None
        if value is None:
            reasons.append("SOURCE_VALUE_WITHHELD")
            caps.append("ABSTAIN")
        if status == "ok":
            dose = call.dosage
        elif status == "not_on_array":
            dose, cands = _proxy_for(rsid, calls, ld_provider, min_r2, typed_alleles)
            c["proxy_candidates"] = cands
            if dose is not None:
                used = next(x for x in cands if x["used"])
                c["proxy"] = {k: used[k] for k in ("tag_rsid", "r2", "population", "effect_allele_on_tag", "tag_dosage", "used")}
                proxied = (max(0, dose - 1), min(2, dose + 1))
            else:
                reasons.append("MISSING_VARIANT")
                caps.append("UNRESOLVED")
        else:
            reasons.append({"ambiguous_strand": "STRAND_AMBIGUOUS", "allele_mismatch": "ALLELE_MISMATCH",
                            "coordinate_mismatch": "COORDINATE_MISMATCH"}[status])
            caps.append("UNRESOLVED")
        c["dosage"] = dose
        if dose is not None:
            any_dose = True
            if (dose > 0 or proxied) and value is not None and not has_ci:
                reasons.append("NO_PUBLISHED_CI")
                caps.append("RAW_ONLY")
            elif value is not None and (dose > 0 or proxied):
                ev = {"type": eff["type"], "value": value, "ci_low": lo, "ci_high": hi}
                items.append((ev, dose, *proxied) if proxied else (ev, dose))
        if v["grade"] == "UNGRADED":
            reasons.append("UNGRADED")
            caps.append("RAW_ONLY")
        out["contributors"].append(c)
    if drug_unspecified:
        reasons.append("DRUG_NOT_SPECIFIED")
        caps.append("RAW_ONLY")

    verdict = glp1_gate.worst(gate_verdicts)
    if "ABSTAIN" in caps:
        verdict = "ABSTAIN"
    if "UNRESOLVED" in caps:
        verdict = glp1_gate.worst([verdict, "RAW_ONLY" if any_dose else "ABSTAIN"])
    if "RAW_ONLY" in caps:
        verdict = glp1_gate.worst([verdict, "RAW_ONLY"])
    out["verdict"] = verdict
    out["reason_codes"] = list(dict.fromkeys(reasons))
    out["grade"] = _grade_floor(relevant)
    if verdict == "REPORT":
        base = 1.0 if kind in ("nausea", "vomiting") else 0.0
        proxy_based = any(c["proxy"] for c in out["contributors"])
        if items:
            est = combine_effects(items)
        else:
            est = {"point": base, "lo": base, "hi": base}
        out["estimate"] = dict(est, unit=UNITS[kind], baseline=not items, proxy_based=proxy_based,
                               type="odds_ratio" if kind in ("nausea", "vomiting") else "beta")
    return out


def estimate_all(verified: dict, calls: dict, person: Person, ancestry, ld_provider=None, min_proxy_r2: float = 0.8,
                 typed_alleles: Callable | None = None) -> dict:
    outcomes = {k: _outcome(k, verified, calls, person, ancestry, ld_provider, min_proxy_r2, typed_alleles) for k in OUTCOMES}
    inputs = {"age": person.age, "sex": person.sex, "bmi": person.bmi, "diabetes": person.diabetes, "drug": person.drug}
    quoted = [{"factor": x["factor"], "quote": x["quote"]["quote"], "source": x["quote"]["source"]}
              for x in verified.get("non_genetic", []) if x["quote"].get("verified")]
    gvr = [{"about": x["about"], "quote": x["quote"]["quote"], "source": x["quote"]["source"]}
           for x in verified.get("genetics_vs_rest", []) if x["quote"].get("verified")]
    statement = CONTEXT_STATEMENT if gvr else "The source statement on the relative size of genetic and clinical predictors could not be verified and is withheld."
    return {"outcomes": outcomes,
            "clinical_context": {"inputs": inputs, "missing": [k for k, v in inputs.items() if v is None],
                                 "statement": statement, "quoted_predictors": quoted, "genetics_vs_rest": gvr}}
