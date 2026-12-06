"""dbr_synthetic.py: SYNTHETIC genomes for the demo and the positive / negative control tests. Never a real person.

A synthetic genome is written from the skill's own scoring panels: for each panel variant the alleles that give a chosen number of
copies of the scored allele. It can be written as a 23andMe-style array file or a VCF, on GRCh37 or GRCh38, and with every allele
on the opposite strand, so the same person can be fed in eight ways and the outputs compared byte for byte.

  profile_t1d_high   DR3/DR4 (the highest-risk Table S3 pair) and every risk allele at 2 copies
  profile_t1d_low    no risk haplotype, and every risk allele absent
  profile_neutral    reference at every variant

Public surface: person_alleles, write_genome, profile_t1d_high, profile_t1d_low, profile_neutral, gene_records, SYNTHETIC_LABEL
"""

from __future__ import annotations

from pathlib import Path

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
SYNTHETIC_LABEL = ("SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. "
                   "It shows the pipeline working, nothing more.")
DR3, DQ8 = "rs9273369", "rs9275490"


def _other(entry: dict) -> str:
    """The allele that is NOT the scored one."""
    return entry["ref"] if entry["effect"] != entry["ref"] else entry["alts"][0]


def person_alleles(panels: list[dict], dosages: dict[str, int], default: str = "ref_effect") -> dict[str, tuple[str, str]]:
    """rsid -> two forward-strand alleles. `dosages` = copies of the scored allele (first panel in `panels` that lists the rsid wins);
    a variant not in `dosages` is homozygous for the allele that is NOT the scored one when default == 'ref_effect' (i.e. reference-like)."""
    out: dict[str, tuple[str, str]] = {}
    for panel in panels:
        for rsid, e in panel.items():
            if rsid in out:
                continue
            d = dosages.get(rsid)
            eff, oth = e["effect"], _other(e)
            if d is None:
                d = 0
            out[rsid] = tuple([eff] * d + [oth] * (2 - d))
    return out


def _entry(panels: list[dict], rsid: str) -> dict:
    return next(p[rsid] for p in panels if rsid in p)


def write_genome(path: Path, panels: list[dict], alleles: dict[str, tuple[str, str]], fmt: str = "vcf", build: int = 38, flipped: bool = False,
                 extra_vcf_records: tuple = (), label: str = SYNTHETIC_LABEL) -> Path:
    """`extra_vcf_records` = (chrom, pos, ref, alt, gt) tuples written as they are (VCF only; positions are the caller's build)."""
    path = Path(path)
    flip = (lambda a: COMP[a]) if flipped else (lambda a: a)
    if fmt == "23andme":
        lines = [f"# {label}", f"# We are using reference human assembly build {build}.", "# rsid\tchromosome\tposition\tgenotype"]
        for rsid, al in alleles.items():
            e = _entry(panels, rsid)
            lines.append(f"{rsid}\t{e['chrom']}\t{e[f'GRCh{build}']}\t{''.join(flip(a) for a in al)}")
    else:
        lines = ["##fileformat=VCFv4.2", f"##reference=GRCh{build}", f"##source={label}", "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC"]
        recs = []
        for rsid, al in alleles.items():
            e = _entry(panels, rsid)
            ref = e["ref"]
            alts = sorted({a for a in al if a != ref}) or [e["alts"][0]]
            pool = [ref] + alts
            gt = "/".join(str(pool.index(a)) for a in al)
            recs.append((e["chrom"], e[f"GRCh{build}"], rsid, flip(ref), ",".join(flip(a) for a in alts), gt))
        for chrom, pos, ref, alt, gt in extra_vcf_records:
            recs.append((chrom, pos, ".", ref, alt, gt))
        for chrom, pos, vid, ref, alt, gt in sorted(recs, key=lambda r: (str(r[0]).zfill(2), r[1])):
            lines.append(f"{chrom}\t{pos}\t{vid}\t{ref}\t{alt}\t.\tPASS\t.\tGT\t{gt}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def profile_t1d_high(t1d_model) -> dict[str, int]:
    """DR3/DR4 plus 2 copies of every risk-INCREASING listed allele; protective listed alleles absent (so their risk allele is at 2)."""
    d = {h.marker: 0 for h in t1d_model.haps}
    d[DR3], d[DQ8] = 1, 1
    d.update({t.rsid: (2 if (t.beta or 0) > 0 else 0) for t in t1d_model.terms if t.usable})
    return d


def profile_t1d_low(t1d_model) -> dict[str, int]:
    """No risk haplotype, no risk-increasing allele, and 2 copies of every protective listed allele."""
    d = {h.marker: 0 for h in t1d_model.haps}
    d.update({t.rsid: (2 if (t.beta or 0) < 0 else 0) for t in t1d_model.terms if t.usable})
    return d


def profile_neutral(t1d_model) -> dict[str, int]:
    return {h.marker: 0 for h in t1d_model.haps} | {t.rsid: 0 for t in t1d_model.terms if t.usable}


def gene_records(ensembl: dict, clinvar_index: dict, build: str = "GRCh38", per_gene: int = 3) -> list[tuple]:
    """Synthetic filler records inside each screened gene (so the VCF 'covers' it), at positions with no expert-panel record."""
    out = []
    for gene in ("GCK", "HNF1A", "HNF4A"):
        g = ensembl["genes"][gene][build]
        pos, n = g["start"] + 2000, 0
        while n < per_gene:
            if not any(k[0] == build and k[1] == g["chrom"] and k[2] == pos for k in clinvar_index):
                out.append((g["chrom"], pos, "A", "G", "0/1"))
                n += 1
            pos += 997
    return out
