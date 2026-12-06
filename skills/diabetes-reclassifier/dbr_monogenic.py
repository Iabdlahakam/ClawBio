"""dbr_monogenic.py: a monogenic diabetes screen that returns ClinGen expert-panel classifications and nothing it derived itself.

What it does, and refuses to do:
  * Routing. A gene is screened only if the ClinGen Criteria Specification Registry has a Monogenic Diabetes Expert Panel
    specification for it (GCK, HNF1A, HNF4A: verified registry rows in curation.json). A gene whose specification claim is
    withheld is NOT screened and never falls back to generic ACMG/AMP criteria.
  * Classification. A called variant that has a ClinVar record 'reviewed by expert panel' submitted by the ClinGen Monogenic
    Diabetes VCEP returns THAT record's classification, review status, date and accession, unchanged. A called variant in a
    specified gene with no such record is counted and left unclassified: the specification's criteria need case, segregation,
    functional or frequency evidence a VCF cannot supply, and this skill does not apply generic criteria in their place.
  * Refuted genes. A gene whose every ClinGen Monogenic Diabetes gene-disease validity assertion is Refuted is excluded: its
    variants are not read into any output (the gene name is listed as excluded, nothing about its variants is).
  * Assay. Array text cannot cover coding regions: refused. A VCF is screened only where it has records; a gene with no record
    in its window is reported as NOT covered, never as clear, and a VCF with no records in any screened gene is NOT_ASSESSABLE.
  * Build and strand. Matching is done in the declared build; a declared build that contradicts where the records fall is a
    BUILD_CONFLICT. A SNV whose REF is the complement of the expected reference base is matched on the opposite strand and
    counted. Insertions and deletions are matched on their minimal (trimmed) representation on either build (GRCh37 by the exact
    per-gene coordinate offset); they are not left- or right-aligned against the genome, so a differently spelled indel in a repeat
    can be missed. A miss is not a negative.

Public surface: screen, spec_genes, refuted_genes, gene_validity, windows, screen_windows, keep_predicate, index_clinvar
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))
import dbr_gate  # noqa: E402
import dbr_genotype  # noqa: E402

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
_GV = re.compile(r"GENE=(\S+) DISEASE=(.+?) MONDO=(\S+) MOI=(\S+) CLASSIFICATION=(\S+) DATE=(\S+) GCEP=(.+)$")
_SPEC = re.compile(r"SPEC=(\S+) GENE=(\S+) VERSION=(\S+) STATUS=(\S+) UPDATED=(\S+) LABEL=(.+)$")
POSITIVE = {"Definitive", "Strong", "Moderate"}
REFUTED = {"Refuted", "Disputed"}
NOT_SCREENED_GENES = ("BLK", "KLF11", "PAX4", "APPL1")


def _verified_quotes(claims: list[dict]) -> list[str]:
    return [c["quote"] for c in claims if c.get("verified")]


def gene_validity(verified: dict) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for q in _verified_quotes(verified["monogenic"]["gene_validity"]):
        m = _GV.match(q)
        if m:
            out.setdefault(m.group(1), []).append({"disease": m.group(2), "mondo": m.group(3), "moi": m.group(4), "classification": m.group(5), "date": m.group(6)})
    return out


def refuted_genes(verified: dict) -> list[str]:
    """Genes whose monogenic-diabetes assertions include a Refuted/Disputed one and no Definitive/Strong/Moderate one."""
    genes = []
    for gene, rows in gene_validity(verified).items():
        md = [r["classification"] for r in rows if r["disease"] == "monogenic diabetes"]
        if md and any(c in REFUTED for c in md) and not any(c in POSITIVE for c in md):
            genes.append(gene)
    return sorted(genes)


def spec_genes(verified: dict) -> dict[str, dict]:
    out = {}
    for q in _verified_quotes(verified["monogenic"]["specifications"]):
        m = _SPEC.match(q)
        if m:
            out[m.group(2)] = {"id": m.group(1), "version": m.group(3), "status": m.group(4), "updated": m.group(5), "label": m.group(6)}
    return out


def windows(ensembl: dict, genes) -> dict[str, dict[str, tuple[str, int, int]]]:
    return {g: {b: (ensembl["genes"][g][b]["chrom"], ensembl["genes"][g][b]["start"], ensembl["genes"][g][b]["end"]) for b in ("GRCh37", "GRCh38")}
            for g in genes if g in ensembl["genes"]}


def screen_windows(ensembl: dict, clinvar: dict | None, genes) -> dict[str, dict[str, tuple[str, int, int]]]:
    """Gene windows widened to the span of the expert panel's own curated variants (it curates promoter and flanking variants)."""
    ws = windows(ensembl, genes)
    for r in (clinvar or {}).get("records", []):
        g = ws.get(r["gene"])
        if not g:
            continue
        for build, pos in (("GRCh38", r["pos0_grch38"] + 1), ("GRCh37", r["pos0_grch38"] + 1 + r["offset_37_minus_38"])):
            c, s, e = g[build]
            g[build] = (c, min(s, pos), max(e, pos))
    return ws


def keep_predicate(ensembl: dict, genes, extra=None, clinvar: dict | None = None):
    """For dbr_genotype.parse_genotype_file(keep=...): True for a record inside any listed gene window on either build, or `extra(chrom, pos)`."""
    spans = [w for per in screen_windows(ensembl, clinvar, genes).values() for w in per.values()]

    def keep(chrom: str, pos: int) -> bool:
        return any(c == chrom and s <= pos <= e for c, s, e in spans) or bool(extra and extra(chrom, pos))
    return keep


def index_clinvar(clinvar: dict) -> dict[tuple, dict]:
    """(build, chrom, 1-based minimal pos, deleted, inserted) -> record. GRCh37 positions are the GRCh38 ones shifted by the record's own
    37-38 offset, which is constant per gene in these three genes (a fixture test fails if a refresh changes that)."""
    idx: dict[tuple, dict] = {}
    for r in clinvar["records"]:
        pos, d, i = dbr_genotype.minimal_variant(r["pos0_grch38"] + 1, r["deleted"], r["inserted"])      # ClinVar keeps a whole repeat run: trim it like the VCF side
        idx[("GRCh38", r["chrom"], pos, d, i)] = r
        idx[("GRCh37", r["chrom"], pos + r["offset_37_minus_38"], d, i)] = r        # exact: the 37-38 offset is constant per gene (tested)
    return idx


def _in(ws: dict, build: str, chrom: str, pos: int) -> str | None:
    for g, per in ws.items():
        c, s, e = per[build]
        if c == chrom and s <= pos <= e:
            return g
    return None


def _alt_alleles(rec) -> list[str]:
    return [a for a in (rec.gt or ()) if a != rec.ref]


def _zygosity(rec) -> str:
    return "homozygous" if rec.gt and len(set(rec.gt)) == 1 else "heterozygous"


def screen(parsed, verified: dict, ensembl: dict, clinvar: dict, declared_build: str | None = None) -> dict:
    out = {"status": None, "reason_code": None, "build": None, "genes": [], "findings": [], "unclassified_sites": 0, "flipped_strand_sites": 0,
           "excluded_refuted_genes": [], "genes_without_specification": [], "notes": []}
    gate = dbr_gate.assay_verdict(parsed.kind)
    if gate["verdict"] == "ABSTAIN":
        return {**out, "status": "REFUSED", "reason_code": gate["reason_code"], "notes": gate["trace"]}
    specs = spec_genes(verified)
    refuted = refuted_genes(verified)
    wanted = [g for g in ("GCK", "HNF1A", "HNF4A") if g in ensembl["genes"]]
    screened = [g for g in wanted if g in specs and g not in refuted]
    out["genes_without_specification"] = sorted(g for g in wanted if g not in specs)
    out["excluded_refuted_genes"] = sorted(g for g in refuted if g in ensembl["genes"])
    screen_w = screen_windows(ensembl, clinvar, screened)
    refuted_w = windows(ensembl, out["excluded_refuted_genes"])

    declared = declared_build or parsed.declared_build
    counts = {b: sum(1 for r in parsed.records if _in(screen_w, b, r.chrom, r.pos) or _in(refuted_w, b, r.chrom, r.pos)) for b in ("GRCh37", "GRCh38")}
    if declared in counts:
        other = "GRCh38" if declared == "GRCh37" else "GRCh37"
        if counts[declared] == 0 and counts[other] > 0:
            return {**out, "status": "REFUSED", "reason_code": "BUILD_CONFLICT", "notes": [f"The file declares {declared} but its records fall in the gene windows of {other}."]}
        build = declared
    elif counts["GRCh37"] != counts["GRCh38"]:
        build = "GRCh37" if counts["GRCh37"] > counts["GRCh38"] else "GRCh38"
        out["notes"].append(f"No build declared; the records fit {build}.")
    else:
        build = None
    if build not in ("GRCh37", "GRCh38"):
        return {**out, "status": "NOT_ASSESSABLE", "reason_code": "NO_RECORDS_IN_SCREENED_GENES", "notes": out["notes"] + ["No record fell in any screened gene window on either build, so the build could not be read from the data."]}
    out["build"] = build

    per_gene = {g: 0 for g in screened}
    idx = index_clinvar(clinvar)
    for rec in parsed.records:
        if _in(refuted_w, build, rec.chrom, rec.pos):
            continue                                         # a refuted gene's variants are never read into any output
        gene = _in(screen_w, build, rec.chrom, rec.pos)
        if gene is None:
            continue
        per_gene[gene] += 1
        for alt in sorted(set(_alt_alleles(rec))):
            pos, d, i = dbr_genotype.minimal_variant(rec.pos, rec.ref, alt)
            hit, flipped = idx.get((build, rec.chrom, pos, d, i)), False
            if hit is None and len(d) == 1 and len(i) == 1 and d in COMP and i in COMP:
                hit, flipped = idx.get((build, rec.chrom, pos, COMP[d], COMP[i])), True
            if hit is None:
                out["unclassified_sites"] += 1
                continue
            out["flipped_strand_sites"] += flipped
            out["findings"].append({"gene": hit["gene"], "vcv": hit["vcv"], "title": hit["title"], "classification": hit["classification"],
                                    "review_status": hit["review_status"], "last_evaluated": hit["last_evaluated"], "submitter": hit["submitter"],
                                    "zygosity": _zygosity(rec), "grade": "EXPERT_PANEL", "strand_flipped": flipped,
                                    "spec": {"id": specs[hit["gene"]]["id"], "version": specs[hit["gene"]]["version"]}})
    out["findings"].sort(key=lambda f: (f["gene"], f["vcv"]))
    validity = gene_validity(verified)
    out["genes"] = [{"gene": g, "spec": {"id": specs[g]["id"], "version": specs[g]["version"]}, "records_in_gene": per_gene[g], "covered": per_gene[g] > 0,
                     "validity": sorted({r["classification"] for r in validity.get(g, []) if r["disease"] == "monogenic diabetes"})} for g in screened]
    if not any(g["covered"] for g in out["genes"]):
        return {**out, "status": "NOT_ASSESSABLE", "reason_code": "NO_RECORDS_IN_SCREENED_GENES",
                "notes": out["notes"] + ["The VCF has no record inside any screened gene: it may not cover them, so nothing can be said."]}
    out["status"], out["reason_code"] = "SCREENED", None
    return out
