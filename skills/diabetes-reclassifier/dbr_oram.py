"""dbr_oram.py: the 30-variant type 1 diabetes genetic risk score (T1D-GRS) of Oram 2016, with Patel 2016 for MODY versus T1D.

Status of the weights. The 30 weights and risk alleles are in a source that is not open access (curation/oram.json, `weights.access`).
Until each of the 30 is a verified quote the score is WITHHELD: one unverified weight withholds all of it, and no other score
(the GRS2 of Sharp 2019 is a different 67-variant score) is shown in its place. What IS verified, from the PubMed abstracts, is the
published discrimination (AUC 0.88 T1D vs T2D, Oram; AUC 0.87 MODY vs T1D, Patel) and the two published T1D-centile cut-offs.

Given verified weights the score is the sum of weight x risk-allele count over the observed variants. No missing variant is imputed:
each widens an interval by [min(0, 2w), max(0, 2w)]. Below MIN_COVERAGE of the 30 variants observed the score is refused and the missing
rsIDs are named. A published cut-off is applied only when the score scale is verified to be the paper's (`scale_verified`).

Public surface: load_verified_oram, published, published_claims, build_model, score, cutoff_bracket, withheld_explanation,
                OramModel, Variant, OramResult, MIN_COVERAGE, ORAM_CURATION
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import dbr_sources

ORAM_CURATION = dbr_sources.CURATION_DIR / "oram.json"
MIN_COVERAGE = 0.9      # design choice of this skill, not a published threshold: at least 27 of the 30 variants must be observed


@dataclass
class Variant:
    rsid: str
    effect: str                         # the risk allele, forward strand
    weight: float
    chrom: str | None = None
    GRCh37: int | None = None
    GRCh38: int | None = None
    ref: str | None = None
    alts: list = field(default_factory=list)


@dataclass
class OramModel:
    variants: list
    n_expected: int | None
    withheld_reason: str | None
    cutoffs: dict = field(default_factory=dict)
    scale_verified: bool = False

    def panel(self) -> dict[str, dict]:
        return {v.rsid: {"chrom": v.chrom, "GRCh37": v.GRCh37, "GRCh38": v.GRCh38, "ref": v.ref, "alts": v.alts, "effect": v.effect}
                for v in self.variants if v.ref}


@dataclass
class OramResult:
    status: str                         # SCORED | WITHHELD | REFUSED_COVERAGE
    reason: str | None = None
    known: float | None = None
    lo: float | None = None
    hi: float | None = None
    coverage: float | None = None
    n_observed: int = 0
    n_expected: int | None = None
    observed: list = field(default_factory=list)
    missing: list = field(default_factory=list)
    detail: dict = field(default_factory=dict)


def load_verified_oram(path=None) -> dict:
    return dbr_sources.load_verified(path or ORAM_CURATION)


def _val(node: dict | None):
    return dbr_sources.claim_value(node)


def published_claims(v: dict) -> dict[str, dict]:
    """The curated claims behind every published number, with their quotes, keyed by name."""
    return {"n_variants": v["n_variants"], "auc_t1d_vs_t2d": v["auc"]["t1d_vs_t2d"], "auc_mody_vs_t1d": v["auc"]["mody_vs_t1d"],
            "n_mody": v["cohorts"]["n_mody"], "n_t1d": v["cohorts"]["n_t1d"], "n_wtccc": v["cohorts"]["n_wtccc"],
            "cutoff_t1d": v["cutoffs"]["t1d"], "cutoff_t2d": v["cutoffs"]["t2d"]}


def published(v: dict) -> dict:
    """Verified published numbers; None where a claim was withheld."""
    out = {k: _val(c) for k, c in published_claims(v).items()}
    for k in ("n_variants", "n_mody", "n_t1d", "n_wtccc"):
        out[k] = None if out[k] is None else int(out[k])
    return out


def _valid_weight(x) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(x) and x > 0


def build_model(v: dict, ensembl: dict) -> OramModel:
    """A scorable model only if all n_variants weights are verified, finite and positive; otherwise withheld with a reason."""
    n = _val(v.get("n_variants"))
    cut = {"t1d": _val(v.get("cutoffs", {}).get("t1d")), "t2d": _val(v.get("cutoffs", {}).get("t2d"))}
    claims = (v.get("weights") or {}).get("variants") or []
    if not claims:
        return OramModel([], None if n is None else int(n), "NO_WEIGHTS_CURATED", cut)
    if any(not c.get("verified") or not _valid_weight(c.get("value")) for c in claims):
        return OramModel([], None if n is None else int(n), "WEIGHT_UNVERIFIED", cut)
    if n is None or len(claims) != int(n):
        return OramModel([], None if n is None else int(n), "WEIGHT_COUNT_MISMATCH", cut)
    ev = (ensembl or {}).get("variants", {})
    vs = []
    for c in claims:
        e = ev.get(c["rsid"])
        chrom = g37 = g38 = ref = None
        alts: list = []
        if e:
            parts = e["GRCh38"]["allele_string"].split("/")
            chrom, g37, g38, ref, alts = e["GRCh38"]["chrom"], e["GRCh37"]["pos"], e["GRCh38"]["pos"], parts[0], parts[1:]
        vs.append(Variant(c["rsid"], c["effect_allele"], float(c["value"]), chrom, g37, g38, ref, alts))
    return OramModel(vs, int(n), None, cut)


def withheld_explanation(v: dict, model: OramModel) -> str:
    acc = (v.get("weights") or {}).get("access") or v.get("weights") or {}
    why = acc.get("why") or "A weight could not be verified."
    return (f"Score withheld ({model.withheld_reason}). {why} The score is not estimated, reconstructed from memory or replaced by another score. "
            f"{acc.get('to_unlock', '')}").strip()


def score(model: OramModel, dosages: dict, min_coverage: float = MIN_COVERAGE) -> OramResult:
    """dosages: rsid -> risk-allele count (0..2) or None. Missing variants are never imputed."""
    if model.withheld_reason:
        return OramResult("WITHHELD", model.withheld_reason, n_expected=model.n_expected)
    n = len(model.variants)
    seen = [v for v in model.variants if dosages.get(v.rsid) is not None]
    miss = [v for v in model.variants if dosages.get(v.rsid) is None]
    cov = len(seen) / n if n else 0.0
    base = dict(coverage=cov, n_observed=len(seen), n_expected=n, observed=[v.rsid for v in seen], missing=[v.rsid for v in miss])
    if not seen or cov < min_coverage:
        return OramResult("REFUSED_COVERAGE", "COVERAGE_BELOW_THRESHOLD", detail={"min_coverage": min_coverage}, **base)
    known = math.fsum(v.weight * dosages[v.rsid] for v in seen)
    lo = known + math.fsum(min(0.0, 2 * v.weight) for v in miss)      # a missing protective variant (negative weight) can only lower the score
    hi = known + math.fsum(max(0.0, 2 * v.weight) for v in miss)
    return OramResult("SCORED", None, known, lo, hi, **base)


def cutoff_bracket(model: OramModel, lo: float, hi: float) -> dict:
    """Place an interval against the two published T1D-centile cut-offs; off unless the score scale is verified to be the paper's."""
    if not model.scale_verified:
        return {"text": None, "reason": "SCALE_NOT_VERIFIED: the paper's score scale (its normalisation) is in the full text, which is not open access, "
                                        "so a score computed here is not compared with the published 0.234 and 0.280 cut-offs."}
    t1d, t2d = model.cutoffs.get("t1d"), model.cutoffs.get("t2d")
    if t1d is None or t2d is None:
        return {"text": None, "reason": "CUTOFF_WITHHELD"}
    if lo > t1d:
        text = "above the published T1D 50th-centile cut-off"
    elif hi < t2d:
        text = "below the published T1D 5th-centile cut-off"
    elif lo > t2d and hi < t1d:
        text = "between the published T1D 5th-centile and 50th-centile cut-offs"
    else:
        text = "interval spans a published cut-off: no band is stated"
    return {"text": text, "reason": None}
