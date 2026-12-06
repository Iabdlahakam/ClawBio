"""dbr_partition.py: Udler 2018 partitioned polygenic scores for type 2 diabetes processes.

Method (verified quotes in curation.json, `partition.statements`): "GRSs were generated for each cluster by multiplying a
variant's genotype dosage by its cluster weight. Only the top-weighted variants falling above the threshold ... were included
in the GRS for each cluster", with the threshold 0.75. Five clusters: two of reduced beta-cell function (Beta-Cell, Proinsulin)
and three of insulin resistance (Obesity, Lipodystrophy, Liver).

What this is NOT. The paper prints no per-person reference distribution, so a cluster score has no percentile and the five
scores are on different scales. The "dominant process" reported here compares each cluster's score as a SHARE OF THE MAXIMUM
ATTAINABLE weighted dosage for that cluster. That ranking is this skill's descriptive choice, not a published one, and it is only
named when the interval of the leading cluster's share is clear of every other cluster's interval. It is never a treatment
indication, and the gate (dbr_gate) abstains outside the European ancestry the loci were selected in.

Risk allele. S1 prints the risk allele and `position_alleles` (chrom_pos_ref_alt). A variant is usable only if that position
and allele pair agree with Ensembl on GRCh37 (or GRCh38), which also fixes the strand of the printed letter.

Public surface: build_model, score, PVar, PartModel, ClusterScore, Result
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

CLUSTERS = ("beta_cell", "proinsulin", "obesity", "lipodystrophy", "liver")


@dataclass
class PVar:
    rsid: str
    locus: str
    risk_allele: str | None
    weights: dict
    population: str = ""
    usable: bool = True
    reason: str | None = None
    chrom: str | None = None
    GRCh37: int | None = None
    GRCh38: int | None = None
    ref: str | None = None
    alts: list = field(default_factory=list)


@dataclass
class PartModel:
    variants: list
    cutoff: float
    labels: dict

    def panel(self) -> dict[str, dict]:
        return {v.rsid: {"chrom": v.chrom, "GRCh37": v.GRCh37, "GRCh38": v.GRCh38, "ref": v.ref, "alts": v.alts, "effect": v.risk_allele}
                for v in self.variants if v.usable}


@dataclass
class ClusterScore:
    known: float
    lo: float
    hi: float
    max_possible: float
    n_variants: int


@dataclass
class Result:
    clusters: dict
    dominant: str | None
    unmeasured: list
    complete: bool


def _v(claim: dict | None) -> dict | None:
    return claim.get("values") if claim and claim.get("verified") else None


def build_model(verified: dict, ensembl: dict) -> PartModel:
    p = verified["partition"]
    cutoff_claim = p["cutoff_claim"]
    cutoff = cutoff_claim["value"] if cutoff_claim.get("verified") else None
    header = p["header"]["quote"].split(" ")[3:8] if p["header"].get("verified") else None
    labels = dict(zip(CLUSTERS, header)) if header else {}
    ev = ensembl["variants"]
    out: list[PVar] = []
    for it in p["variants"]:
        s1, s3 = _v(it["s1"]), _v(it["s3"])
        v = PVar(rsid=it["rsid"], locus=(s3 or s1 or {}).get("locus", ""), risk_allele=None, weights={}, population=it.get("population", ""))
        if not (s1 and s3):
            v.usable, v.reason = False, "SOURCE_VALUE_WITHHELD"
            out.append(v)
            continue
        v.weights = {c: s3[c] for c in CLUSTERS}
        v.risk_allele = s1["risk_allele"]
        e = ev.get(v.rsid)
        if e is None:
            v.usable, v.reason = False, "NO_ENSEMBL_RECORD"
            out.append(v)
            continue
        alleles = e["GRCh38"]["allele_string"].split("/")
        v.ref, v.alts, v.chrom = alleles[0], alleles[1:], e["GRCh38"]["chrom"]
        v.GRCh37, v.GRCh38 = e["GRCh37"]["pos"], e["GRCh38"]["pos"]
        parts = s1["position_alleles"].split("_")
        listed = set(parts[2:4]) if len(parts) == 4 else set()
        e37 = e["GRCh37"]["allele_string"].split("/")
        if len(parts) != 4 or parts[0] != e["GRCh37"]["chrom"] or int(parts[1]) != e["GRCh37"]["pos"]:
            v.usable, v.reason = False, "POSITION_DISAGREES_WITH_ENSEMBL"
        elif not listed <= set(e37) or s1["risk_allele"] not in listed:
            v.usable, v.reason = False, "ALLELES_DISAGREE_WITH_ENSEMBL"
        elif any(len(a) != 1 for a in alleles):
            v.usable, v.reason = False, "NOT_A_SNV"
        out.append(v)
    return PartModel(out, cutoff, labels)


def score(model: PartModel, dosage: dict[str, int | None]) -> Result:
    """`dosage[rsid]` = copies (0-2) of the risk allele, or None when not measured."""
    cutoff = model.cutoff
    clusters: dict[str, ClusterScore] = {}
    unmeasured: set[str] = set()
    for c in CLUSTERS:
        known, miss, mx, n = [], [], [], 0
        for v in sorted(model.variants, key=lambda x: x.rsid):
            w = v.weights.get(c) if v.weights else None
            if w is None or cutoff is None or w < cutoff:
                continue
            n += 1
            mx.append(2 * w)
            d = dosage.get(v.rsid) if v.usable else None
            if d is None:
                miss.append(2 * w)
                unmeasured.add(v.rsid)
            else:
                known.append(w * d)
        k = math.fsum(known)
        clusters[c] = ClusterScore(k, k, k + math.fsum(miss), math.fsum(mx), n)
    dominant = None
    share = {c: (cs.known / cs.max_possible if cs.max_possible else 0.0) for c, cs in clusters.items()}
    top = max(share, key=lambda c: (share[c], c))
    if share[top] > 0:
        lo_top = clusters[top].lo / clusters[top].max_possible
        others = [clusters[c].hi / clusters[c].max_possible for c in clusters if c != top and clusters[c].max_possible]
        if all(lo_top > o for o in others):
            dominant = top
    return Result(clusters, dominant, sorted(unmeasured), not unmeasured)
