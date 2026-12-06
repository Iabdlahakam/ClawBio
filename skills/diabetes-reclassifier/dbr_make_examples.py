#!/usr/bin/env python3
"""dbr_make_examples.py: (re)write the SYNTHETIC demo genomes in examples/ from the skill's own panels. Maintainer tool; offline.

A test checks that the committed examples equal what this writes, so the demo data cannot drift from the panels.

  uv run python skills/diabetes-reclassifier/dbr_make_examples.py [--out DIR]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
for _p in (str(SKILL_DIR.parent.parent), str(SKILL_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dbr_fixtures  # noqa: E402
import dbr_monogenic  # noqa: E402
import dbr_partition  # noqa: E402
import dbr_pgs  # noqa: E402
import dbr_sources  # noqa: E402
import dbr_synthetic as Y  # noqa: E402
import dbr_t1d  # noqa: E402


def pathogenic_gck(clinvar: dict) -> dict:
    """The first (by accession) expert-panel Pathogenic GCK substitution."""
    return sorted((r for r in clinvar["records"] if r["gene"] == "GCK" and r["classification"] == "Pathogenic" and len(r["deleted"]) == 1 and len(r["inserted"]) == 1),
                  key=lambda r: r["vcv"])[0]


def build(out: Path) -> list[Path]:
    verified, ensembl, gnomad, clinvar = dbr_sources.load_verified(), dbr_fixtures.load_ensembl(), dbr_fixtures.load_gnomad_hla(), dbr_fixtures.load_clinvar()
    tm, pm = dbr_t1d.build_model(verified, ensembl, gnomad), dbr_partition.build_model(verified, ensembl)
    pgs = dbr_pgs.load_score(dbr_pgs.select_candidate(dbr_pgs.load_candidates()["candidates"])["chosen"])
    pgs_panel = pgs.model.panel()
    panels = [tm.panel(), pm.panel(), pgs_panel]
    pgs_high = {v.rsid: (2 if v.weight > 0 else 0) for v in pgs.model.variants if v.rsid in pgs_panel}    # risk-raising alleles only
    filler = tuple(Y.gene_records(ensembl, dbr_monogenic.index_clinvar(clinvar)))
    rec = pathogenic_gck(clinvar)
    gck = (rec["chrom"], rec["pos0_grch38"] + 1, rec["deleted"], rec["inserted"], "0/1")
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for name, prof, fmt, build_, extra in (
            ("synthetic_t1d_high.vcf", {**Y.profile_t1d_high(tm), **pgs_high}, "vcf", 38, filler),
            ("synthetic_t1d_low.vcf", Y.profile_t1d_low(tm), "vcf", 38, filler),
            ("synthetic_gck_variant.vcf", Y.profile_neutral(tm), "vcf", 38, filler + (gck,)),
            ("synthetic_dtc_array.txt", {**Y.profile_t1d_high(tm), **pgs_high}, "23andme", 37, ())):
        files.append(Y.write_genome(out / name, panels, Y.person_alleles(panels, prof), fmt, build_, extra_vcf_records=extra))
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=SKILL_DIR / "examples")
    for f in build(ap.parse_args().out):
        print(f)
