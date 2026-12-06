"""dbr_t1d.py: the type 1 diabetes genetic risk score GRS2 of Sharp et al. 2019, with an honest interval and a published centile bracket.

The score (every rule below is a verified quote in curation.json, `t1d.*`):
  * DR-DQ locus: 14 haplotypes are tagged by 14 SNPs (Table S1; the minor allele marks the haplotype). Two haplotype copies
    are read. If the pair has a Table S3 interaction row, the person gets that ONE beta ("assigned a single score at the DR-DQ
    locus"); otherwise the betas of the haplotypes add.
  * 21 other HLA SNPs (Table S4): beta x copies of the listed allele ("coded to the minor allele for HLA loci").
  * 32 non-HLA SNPs (Table S5): beta x number of RISK alleles. A negative beta marks the listed allele as protective, so the
    risk allele is the other one and the term is |beta| x (2 - copies of the listed allele). This reading is not spelled out in
    the paper; it is the one that reproduces Table 1 (see simulate_quantiles and the scale-check test: the literal
    "beta x listed allele" reading is off by about 5 score units at every centile).

An unusable or missing term does not stop the score: its contribution is bounded by [min(0, 2*beta), max(0, 2*beta)] and the
interval says so. A missing DR-DQ tag SNP is different: the DR-DQ term cannot be bounded by one number, so the score is not
produced (reason MISSING_DRDQ). The centile is a BRACKET between published Table 1 grid points, never an interpolation:
Table 1 is the UK Biobank European population centile and covers the 70th to 99.9th only.

HLA tag allele. The supplement does not print which letter is the minor allele. It is read from the dated gnomAD v4 NFE
frequency fixture: the one allele whose frequency is within a factor of 3 of the haplotype frequency Table S1 prints for that tag
(and at most 0.5). Zero or two candidates withhold the tag.

Public surface: build_model, strand_ambiguous, score, centile_bracket, simulate_quantiles, resolve_tag_allele, Grs2Model, Hap, Term, Result
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
TAG_FACTOR = 3.0
PALINDROMIC_FACTOR = 2.0


@dataclass
class Hap:
    id: str
    marker: str
    beta: float | None
    freq: float | None
    effect_allele: str | None = None
    reason: str | None = None
    chrom: str | None = None
    GRCh37: int | None = None
    GRCh38: int | None = None
    ref: str | None = None
    alts: list = field(default_factory=list)


@dataclass
class Term:
    rsid: str
    kind: str                       # hla_other | non_hla
    listed: str | None              # allele as printed
    beta: float | None              # as printed
    scored: str = "listed"          # listed | other: which allele copies are counted
    usable: bool = True
    reason: str | None = None
    maf: float | None = None
    chrom: str | None = None
    GRCh37: int | None = None
    GRCh38: int | None = None
    ref: str | None = None
    alts: list = field(default_factory=list)
    eur_freq: float | None = None

    @property
    def weight(self) -> float | None:
        return None if self.beta is None else (abs(self.beta) if self.scored == "other" else self.beta)


@dataclass
class GridPoint:
    pop_centile: float
    grs2: float


@dataclass
class Grs2Model:
    haps: list
    interactions: dict
    terms: list
    grid: list

    def panel(self) -> dict[str, dict]:
        """Panel for dbr_genotype.call_panel: every variant that can be scored, keyed by rsid, effect = the allele whose dosage score() reads."""
        out = {}
        for h in self.haps:
            if h.effect_allele and h.ref:
                out[h.marker] = {"chrom": h.chrom, "GRCh37": h.GRCh37, "GRCh38": h.GRCh38, "ref": h.ref, "alts": h.alts, "effect": h.effect_allele}
        for t in self.terms:
            if t.usable:
                out[t.rsid] = {"chrom": t.chrom, "GRCh37": t.GRCh37, "GRCh38": t.GRCh38, "ref": t.ref, "alts": t.alts, "effect": t.listed}
        return out

    def strand_ambiguous_tags(self) -> list[str]:
        """DR-DQ tag SNPs whose alleles overlap their own complement, sorted: an array call at one of them cannot always be placed on a strand."""
        return sorted(h.marker for h in self.haps if h.ref and strand_ambiguous(h.ref, h.alts))


def strand_ambiguous(ref: str | None, alts: list) -> bool:
    """True if the allele set overlaps its own complement: a homozygous array call can then read two ways on opposite strands."""
    alleles = {a for a in [ref, *alts] if a}
    return bool(alleles & {COMP[a] for a in alleles if a in COMP})


@dataclass
class Result:
    known: float | None = None         # sum over the measured terms (None when the DR-DQ term cannot be scored)
    lo: float | None = None
    hi: float | None = None
    drdq: float | None = None
    complete: bool = False
    unmeasured: list = field(default_factory=list)
    reason: str | None = None
    detail: dict = field(default_factory=dict)


def _v(claim: dict | None, key: str = "values") -> dict | None:
    return claim.get(key) if claim and claim.get("verified") else None


def _alleles(ens_entry: dict) -> tuple[str, list[str]]:
    parts = ens_entry["GRCh38"]["allele_string"].split("/")
    return parts[0], parts[1:]


def resolve_tag_allele(hap_freq: float | None, records: list[dict], ensembl_alleles: set[str]) -> tuple[str | None, str | None]:
    """The minor (haplotype) allele of a tag SNP from gnomAD NFE counts, or (None, reason)."""
    if hap_freq is None:
        return None, "HAPLOTYPE_FREQUENCY_WITHHELD"
    freq: dict[str, float] = {}
    ref = None
    for r in records:
        if not r["nfe_an"]:
            continue
        ref = r["ref"]
        freq[r["alt"]] = freq.get(r["alt"], 0.0) + r["nfe_ac"] / r["nfe_an"]
    if ref is None:
        return None, "NO_GNOMAD_FREQUENCY"
    freq[ref] = 1.0 - sum(v for k, v in freq.items() if k != ref)
    cand = [a for a, f in freq.items() if hap_freq / TAG_FACTOR <= f <= hap_freq * TAG_FACTOR and f <= 0.5 and a in ensembl_alleles]
    if len(cand) != 1:
        return None, "TAG_ALLELE_AMBIGUOUS" if cand else "TAG_ALLELE_NOT_FOUND"
    return cand[0], None


def _term_usability(kind: str, listed: str, maf: float | None, ens: dict) -> tuple[str, str | None, str | None]:
    """(allele to count, reason or None, note). The allele is the listed one on Ensembl's forward strand."""
    ref, alts = _alleles(ens)
    alleles = [ref] + alts
    if any(len(a) != 1 for a in alleles) or len(listed) != 1:
        return listed, "NOT_A_SNV", None
    if listed in alleles:
        listed_fwd = listed
    elif COMP[listed] in alleles and not (len(alleles) == 2 and COMP[alleles[0]] == alleles[1]):
        listed_fwd = COMP[listed]
    else:
        return listed, "ALLELE_NOT_IN_ENSEMBL", None
    palindromic = len(alleles) == 2 and COMP[alleles[0]] == alleles[1]
    if palindromic:
        freq = ens.get("eur_freq_1000g") or {}
        if maf is None or listed not in freq:
            return listed, "PALINDROMIC_STRAND_UNRESOLVED", None
        if not (maf / PALINDROMIC_FACTOR <= freq[listed] <= maf * PALINDROMIC_FACTOR) or (maf / PALINDROMIC_FACTOR <= freq[COMP[listed]] <= maf * PALINDROMIC_FACTOR):
            return listed, "PALINDROMIC_STRAND_UNRESOLVED", None
    return listed_fwd, None, None


def build_model(verified: dict, ensembl: dict, gnomad: dict) -> Grs2Model:
    t = verified["t1d"]
    ev = ensembl["variants"]
    haps: list[Hap] = []
    for h in t["hla_haplotypes"]:
        row = _v(h["row"])
        marker = h["marker"]
        hap = Hap(id=h["id"], marker=marker, beta=row["beta"] if row else None, freq=row["freq"] if row else None)
        e = ev.get(marker)
        if e:
            ref, alts = _alleles(e)
            hap.chrom, hap.GRCh37, hap.GRCh38, hap.ref, hap.alts = e["GRCh38"]["chrom"], e["GRCh37"]["pos"], e["GRCh38"]["pos"], ref, alts
            hap.effect_allele, hap.reason = resolve_tag_allele(hap.freq, gnomad["variants"].get(marker, []), {ref, *alts})
        else:
            hap.reason = "NO_ENSEMBL_RECORD"
        if hap.beta is None:
            hap.effect_allele, hap.reason = None, "SOURCE_VALUE_WITHHELD"
        haps.append(hap)
    interactions = {}
    for it in t["interactions"]:
        row = _v(it["row"])
        if row:
            key = tuple(sorted((f"{row['hap1_dqa1']}-{row['hap1_dqb1']}", f"{row['hap2_dqa1']}-{row['hap2_dqb1']}")))
            interactions[key] = row["beta"]
    terms: list[Term] = []
    for kind, items in (("hla_other", t["hla_other"]), ("non_hla", t["non_hla"])):
        for it in items:
            row = _v(it["row"])
            rsid = it["rsid"]
            term = Term(rsid=rsid, kind=kind, listed=row["allele"] if row else None, beta=row["beta"] if row else None,
                        maf=row.get("maf") if row else None)
            e = ev.get(rsid)
            if row is None:
                term.usable, term.reason = False, "SOURCE_VALUE_WITHHELD"
            elif e is None:
                term.usable, term.reason = False, "NO_ENSEMBL_RECORD"
            else:
                ref, alts = _alleles(e)
                term.chrom, term.GRCh37, term.GRCh38, term.ref, term.alts = e["GRCh38"]["chrom"], e["GRCh37"]["pos"], e["GRCh38"]["pos"], ref, alts
                allele, reason, _ = _term_usability(kind, row["allele"], term.maf, e)
                term.listed = allele
                if reason:
                    term.usable, term.reason = False, reason
                if kind == "non_hla" and row["beta"] < 0:
                    term.scored = "other"
                f = (e.get("eur_freq_1000g") or {})
                term.eur_freq = f.get(allele)
            terms.append(term)
    grid = sorted((GridPoint(v["pop_centile"], v["grs2"]) for v in (_v(g) for g in t["centile_grid"]) if v), key=lambda g: g.pop_centile)
    return Grs2Model(haps, interactions, terms, grid)


def score(model: Grs2Model, dosage: dict[str, int | None]) -> Result:
    """`dosage[rsid]` = copies (0-2) of the allele named in model.panel()[rsid]['effect'], or None when not measured."""
    copies: list[str] = []
    for h in model.haps:
        d = dosage.get(h.marker)
        if h.beta is None or h.effect_allele is None or d is None:
            return Result(reason="MISSING_DRDQ", detail={"marker": h.marker, "why": h.reason or "not measured"})
        copies += [h.id] * d
    if len(copies) > 2:
        return Result(reason="DRDQ_INCONSISTENT", detail={"copies": len(copies), "haplotypes": sorted(set(copies))})
    key = tuple(sorted(copies))
    beta = {h.id: h.beta for h in model.haps}
    drdq = model.interactions[key] if len(key) == 2 and key in model.interactions else math.fsum(beta[c] for c in copies)
    known, lo_add, hi_add, unmeasured = [drdq], [], [], []
    for t in sorted(model.terms, key=lambda x: x.rsid):
        d = dosage.get(t.rsid) if t.usable else None
        w = t.weight
        if d is None or w is None:
            unmeasured.append(t.rsid)
            if w is not None:
                lo_add.append(min(0.0, 2 * w))
                hi_add.append(max(0.0, 2 * w))
            else:
                return Result(reason="SOURCE_VALUE_WITHHELD", detail={"rsid": t.rsid})
            continue
        known.append(w * ((2 - d) if t.scored == "other" else d))
    k = math.fsum(known)
    return Result(known=k, lo=k + math.fsum(lo_add), hi=k + math.fsum(hi_add), drdq=drdq, complete=not unmeasured, unmeasured=unmeasured)


def centile_bracket(model: Grs2Model, lo: float, hi: float) -> dict:
    """Published Table 1 centiles that bound a score interval. lower None = below the first grid point; upper None = above the last.
    A score equal to a grid value counts as at that centile. Nothing is interpolated."""
    grid = model.grid
    lower = None
    for g in grid:
        if g.grs2 <= lo:
            lower = g.pop_centile
    upper = next((g.pop_centile for g in grid if g.grs2 > hi), None)
    lo_txt = f"{lower}th" if lower is not None else f"below the {grid[0].pop_centile}th"
    if lower is None:
        text = f"below the {grid[0].pop_centile}th population centile" if upper is not None else "outside the published range"
    elif upper is None:
        text = f"at or above the {lower}th population centile (the highest published point)"
    elif lower == upper:
        text = f"at the {lower}th population centile"
    else:
        text = f"between the {lower}th and {upper}th population centiles"
    return {"lower": lower, "upper": upper, "text": text, "basis": "UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)"}


def simulate_quantiles(model: Grs2Model, n: int, seed: int, centiles: list[float]) -> list[float]:
    """Scores of n genotypes drawn from the published frequencies (Hardy-Weinberg, independent loci), through score() itself.

    Frequencies: Table S1 haplotype frequencies (European-Americans), Table S4 minor allele frequencies, 1000 Genomes EUR for
    Table S5. The four unusable repeat variants contribute their expected value 2 x MAF x beta. Maintainer/validation tool."""
    rng = random.Random(seed)
    haps = [h for h in model.haps]
    p_other = 1.0 - math.fsum(h.freq for h in haps)
    weights = [h.freq for h in haps] + [p_other]
    usable = [t for t in model.terms if t.usable]
    expected = math.fsum(2 * t.maf * t.weight for t in model.terms if not t.usable and t.maf is not None)
    scores = []
    for _ in range(n):
        pair = rng.choices(range(len(weights)), weights=weights, k=2)
        d = {h.marker: 0 for h in haps}
        for i in pair:
            if i < len(haps):
                d[haps[i].marker] += 1
        for t in usable:
            f = t.maf if t.kind == "hla_other" else t.eur_freq
            d[t.rsid] = (rng.random() < f) + (rng.random() < f)
        r = score(model, {**d, **{t.rsid: None for t in model.terms if not t.usable}})
        scores.append(r.known + expected)
    scores.sort()
    return [scores[min(n - 1, int(c / 100 * n))] for c in centiles]
