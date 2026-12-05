"""Test helpers for glp1-response: the synthetic-genome writers and the hand-typed coordinates.

COORDS were read from Ensembl REST (GRCh37 and GRCh38) on 2026-12-05 and are typed out here on purpose so that no test
takes its expected value from the code or the fixture under test.
"""

import importlib.util
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent

# rsid -> (chrom, GRCh37 pos, GRCh38 pos, ref, alt)   [Ensembl REST, 2026-12-05]
COORDS = {
    "rs10305420": ("6", 39016636, 39048860, "C", "T"),
    "rs1800437": ("19", 46181392, 45678134, "G", "C"),
    "rs11760106": ("6", 39019674, 39051898, "G", "T"),
    "rs9357296": ("6", 38979128, 39011352, "A", "G"),
    "rs6923761": ("6", 39034072, 39066296, "G", "A"),
    "rs140226575": ("11", 74978732, 75267688, "G", "A"),
}
COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}

# A person with no effect allele at any of the six variants.
NO_EFFECT = {
    "rs10305420": "CC", "rs1800437": "GG", "rs11760106": "GG",
    "rs9357296": "AA", "rs6923761": "GG", "rs140226575": "GG",
}



def load(name: str):
    path = SKILL_DIR / f"{name}.py"
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(path):
        return cached
    for p in (str(REPO_ROOT), str(SKILL_DIR)):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def flip(genotype: str) -> str:
    return "".join(COMP[a] for a in genotype)


def write_23andme(path: Path, genos: dict, build: int = 37, flipped: bool = False, header_build: int | None = None,
                  extra_lines: tuple = ()) -> Path:
    """A 23andMe-style file. `build` picks the coordinate column, `header_build` the declared build."""
    hb = build if header_build is None else header_build
    lines = [f"# We are using reference human assembly build {hb}.", "# rsid\tchromosome\tposition\tgenotype"]
    for rsid, gt in genos.items():
        chrom, p37, p38, _, _ = COORDS[rsid]
        pos = p37 if build == 37 else p38
        lines.append(f"{rsid}\t{chrom}\t{pos}\t{flip(gt) if flipped else gt}")
    lines.extend(extra_lines)
    path.write_text("\n".join(lines) + "\n")
    return path


def write_vcf(path: Path, genos: dict, build: int = 38, flipped: bool = False, with_ids: bool = True) -> Path:
    lines = ["##fileformat=VCFv4.2", f"##reference=GRCh{build}", "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1"]
    for rsid, gt in genos.items():
        chrom, p37, p38, ref, alt = COORDS[rsid]
        pos = p37 if build == 37 else p38
        r, a = (COMP[ref], COMP[alt]) if flipped else (ref, alt)
        forward = {ref: "0", alt: "1"}
        code = "/".join(forward[x] for x in gt)
        lines.append(f"{chrom}\t{pos}\t{rsid if with_ids else '.'}\t{r}\t{a}\t.\tPASS\t.\tGT\t{code}")
    path.write_text("\n".join(lines) + "\n")
    return path


