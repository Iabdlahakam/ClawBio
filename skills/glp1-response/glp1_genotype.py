"""glp1_genotype.py: read a DTC genotype file or VCF and turn it into effect-allele dosages, refusing rather than guessing.

Two separate problems, both solved against the reference alleles and coordinates, never by assumption:

BUILD. Coordinates differ between GRCh37 and GRCh38. The declared build (file header) is checked against the positions of
the curated variants: a header that contradicts the positions refuses every positional call. Build 36 has no curated
coordinates, so it is matched by rsid and flagged `positions_verified: false`.

STRAND. For a call, two hypotheses are tried: the alleles are on the forward strand, or on the opposite strand. A hypothesis
is valid only if every called allele (complemented, for the second) is one of the variant's two reference alleles. If one
hypothesis is valid, its dosage is used. If both are valid (the A/T and C/G sites) the call is accepted only when both give
the SAME dosage (a heterozygote does); otherwise it is refused as ambiguous_strand. If neither is valid it is an
allele_mismatch (a third allele, or alleles from both strands).

Public surface: parse_genotype_file, resolve_dosage, call_variants, resolve_panel, VariantCall, Resolution, GenotypeFileError
"""

from __future__ import annotations

import gzip
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
NO_CALL = {"--", "00", "0", "-", "", "NN", "N"}
_BUILD_PATTERNS = (
    (re.compile(r"GRCh38|hg38|build\s*38", re.I), "GRCh38"),
    (re.compile(r"GRCh37|hg19|build\s*37", re.I), "GRCh37"),
    (re.compile(r"NCBI36|hg18|build\s*36", re.I), "NCBI36"),
)


class GenotypeFileError(ValueError):
    """The file is not a genotype file this skill can read."""


@dataclass(frozen=True)
class Call:
    rsid: str | None
    chrom: str
    pos: int | None
    alleles: tuple[str, ...]


@dataclass
class ParsedGenotypes:
    calls: list[Call]
    fmt: str
    declared_build: str | None
    n_no_call: int = 0

    def alleles_by_rsid(self) -> dict[str, tuple[str, ...]]:
        out: dict[str, tuple[str, ...]] = {}
        for c in self.calls:
            if c.rsid and c.rsid not in out:
                out[c.rsid] = c.alleles
        return out


@dataclass(frozen=True)
class Resolution:
    status: str                   # ok | ambiguous_strand | allele_mismatch
    dosage: int | None
    strand: str | None            # forward | flipped | either


@dataclass
class VariantCall:
    status: str                   # ok | not_on_array | ambiguous_strand | allele_mismatch | coordinate_mismatch
    dosage: int | None
    alleles: tuple[str, ...] = ()  # forward-strand alleles once resolved
    strand: str | None = None
    detail: str = ""


@dataclass
class VariantCalls:
    calls: dict[str, VariantCall]
    build: str | None
    positions_verified: bool
    build_conflict: bool = False
    notes: list[str] = field(default_factory=list)


# --- parsing --------------------------------------------------------------------------------------------------------

def _open_text(path: Path):
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "rt", encoding="utf-8", errors="replace")


def _norm_chrom(c: str) -> str:
    c = c.strip()
    c = c[3:] if c.lower().startswith("chr") else c
    return {"23": "X", "24": "Y", "25": "MT", "26": "MT"}.get(c, c)


def _declared_build(header: str) -> str | None:
    for pat, name in _BUILD_PATTERNS:
        if pat.search(header):
            return name
    return None


def _snv(alleles: list[str]) -> tuple[str, ...] | None:
    a = tuple(x.upper() for x in alleles)
    return a if a and all(x in COMP for x in a) else None


def parse_genotype_file(path: Path | str) -> ParsedGenotypes:
    path = Path(path)
    header_lines: list[str] = []
    calls: list[Call] = []
    n_no_call = 0
    fmt: str | None = None
    vcf_cols: list[str] | None = None
    with _open_text(path) as fh:
        for raw in fh:
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            if line.startswith("##fileformat=VCF"):
                fmt = "vcf"
            if line.startswith("#"):
                header_lines.append(line)
                if fmt == "vcf" and line.startswith("#CHROM"):
                    vcf_cols = line.lstrip("#").split("\t")
                if "AncestryDNA" in line:
                    fmt = fmt or "ancestrydna"
                continue
            parts = line.split("\t") if "\t" in line else line.split()
            if fmt == "vcf":
                if vcf_cols is None or len(parts) < 10:
                    continue
                chrom, pos, vid, ref, alt = parts[0], parts[1], parts[2], parts[3], parts[4]
                fields = parts[8].split(":")
                if "GT" not in fields:
                    n_no_call += 1
                    continue
                gt = parts[9].split(":")[fields.index("GT")]
                allele_list = [ref] + alt.split(",")
                idx = re.split(r"[/|]", gt)
                if any(i in (".", "") for i in idx):
                    n_no_call += 1
                    continue
                try:
                    called = [allele_list[int(i)] for i in idx]
                except (ValueError, IndexError):
                    n_no_call += 1
                    continue
                snv = _snv(called)
                if snv is None:
                    n_no_call += 1
                    continue
                calls.append(Call(vid if vid.lower().startswith("rs") else None, _norm_chrom(chrom), int(pos), snv))
                continue
            if parts[0].lower() == "rsid":                      # AncestryDNA column header (not '#'-prefixed)
                fmt = fmt or "ancestrydna"
                continue
            if len(parts) == 5 and fmt in (None, "ancestrydna"):
                fmt = "ancestrydna"
                rsid, chrom, pos, a1, a2 = parts
                snv = _snv([a1, a2]) if a1 not in NO_CALL and a2 not in NO_CALL else None
            elif len(parts) == 4:
                fmt = fmt or "23andme"
                rsid, chrom, pos, g = parts
                snv = None if g.upper() in NO_CALL else _snv(list(g))
            else:
                continue
            if snv is None:
                n_no_call += 1
                continue
            try:
                p = int(pos)
            except ValueError:
                continue
            calls.append(Call(rsid if rsid.lower().startswith("rs") else None, _norm_chrom(chrom), p, snv))
    if fmt is None or (not calls and not n_no_call):
        raise GenotypeFileError(f"{path.name}: not a 23andMe, AncestryDNA or VCF genotype file")
    return ParsedGenotypes(calls, fmt, _declared_build("\n".join(header_lines)), n_no_call)


# --- strand ---------------------------------------------------------------------------------------------------------

def resolve_dosage(alleles: tuple[str, ...], ref: str, alt: str, effect: str) -> Resolution:
    """Dosage of `effect` for a call, trying forward then opposite strand; refuses what it cannot settle."""
    pair = {ref, alt}
    forward_ok = all(a in pair for a in alleles)
    flipped_ok = all(COMP[a] in pair for a in alleles)
    d_fwd = sum(a == effect for a in alleles)
    d_rev = sum(COMP[a] == effect for a in alleles)
    if forward_ok and flipped_ok:
        if d_fwd == d_rev:
            return Resolution("ok", d_fwd, "either")
        return Resolution("ambiguous_strand", None, None)
    if forward_ok:
        return Resolution("ok", d_fwd, "forward")
    if flipped_ok:
        return Resolution("ok", d_rev, "flipped")
    return Resolution("allele_mismatch", None, None)


def _forward_alleles(alleles: tuple[str, ...], strand: str) -> tuple[str, ...]:
    return tuple(COMP[a] for a in alleles) if strand == "flipped" else alleles


# --- the curated variants -------------------------------------------------------------------------------------------

def _effect_alleles() -> dict[str, str]:
    import glp1_sources
    return {v["rsid"]: v["effect_allele"] for v in glp1_sources.load_curation()["variants"]}


def call_variants(parsed: ParsedGenotypes, coord_table: dict[str, dict], effect_alleles: dict[str, str] | None = None) -> VariantCalls:
    effect_alleles = effect_alleles or _effect_alleles()
    by_rsid: dict[str, Call] = {}
    by_pos: dict[tuple[str, int], Call] = {}
    for c in parsed.calls:
        if c.rsid and c.rsid not in by_rsid:
            by_rsid[c.rsid] = c
        if c.pos is not None:
            by_pos.setdefault((c.chrom, c.pos), c)

    votes = {"GRCh37": 0, "GRCh38": 0}
    for rsid, t in coord_table.items():
        for call in (by_rsid.get(rsid), by_pos.get((t["chrom"], t["GRCh37"])), by_pos.get((t["chrom"], t["GRCh38"]))):
            if call is None or call.pos is None or (call.rsid and call.rsid != rsid):
                continue
            for b in votes:
                if call.chrom == t["chrom"] and call.pos == t[b]:
                    votes[b] += 1

    declared, notes, conflict = parsed.declared_build, [], False
    if declared == "NCBI36":
        build, verified = "NCBI36", False
        notes.append("Build 36 declared: no build-36 coordinates are curated, so variants were matched by rsid and positions were not verified.")
    elif declared in votes:
        other = "GRCh38" if declared == "GRCh37" else "GRCh37"
        build = declared
        if votes[declared] == 0 and votes[other] > 0:
            conflict, verified = True, False
            notes.append(f"The file declares {declared} but its positions match {other}: positional calls refused.")
        else:
            verified = votes[declared] > 0
    else:
        if votes["GRCh37"] and votes["GRCh38"]:
            build, verified, conflict = None, False, True
            notes.append("Positions match both GRCh37 and GRCh38 for different variants: build refused.")
        elif votes["GRCh37"] or votes["GRCh38"]:
            build = "GRCh37" if votes["GRCh37"] else "GRCh38"
            verified = True
        else:
            build, verified = None, False
            notes.append("No build declared and no curated position found: variants matched by rsid only.")

    out: dict[str, VariantCall] = {}
    for rsid, t in coord_table.items():
        call = by_rsid.get(rsid)
        if call is None and build in ("GRCh37", "GRCh38") and not conflict:
            cand = by_pos.get((t["chrom"], t[build]))
            if cand is not None and cand.rsid is None:
                call = cand
        if call is None:
            if conflict:                                        # a build conflict taints positional matches only
                cand = by_pos.get((t["chrom"], t["GRCh37"])) or by_pos.get((t["chrom"], t["GRCh38"]))
                if cand is not None and cand.rsid is None:
                    out[rsid] = VariantCall("coordinate_mismatch", None, detail="declared build contradicts positions")
                    continue
            out[rsid] = VariantCall("not_on_array", None)
            continue
        if conflict:
            out[rsid] = VariantCall("coordinate_mismatch", None, detail="declared build contradicts positions")
            continue
        if build in ("GRCh37", "GRCh38") and call.pos is not None and (call.chrom != t["chrom"] or call.pos != t[build]):
            out[rsid] = VariantCall("coordinate_mismatch", None, detail=f"{rsid} is at {call.chrom}:{call.pos}, expected {t['chrom']}:{t[build]} on {build}")
            continue
        r = resolve_dosage(call.alleles, t["ref"], t["alt"], effect_alleles[rsid])
        if r.status == "ok":
            out[rsid] = VariantCall("ok", r.dosage, _forward_alleles(call.alleles, r.strand), r.strand)
        else:
            out[rsid] = VariantCall(r.status, None, detail=f"called {''.join(call.alleles)} against {t['ref']}/{t['alt']}")
    return VariantCalls(out, build, verified, conflict, notes)


def resolve_panel(parsed: ParsedGenotypes, panel: dict[str, dict]) -> dict[str, str]:
    """Forward-strand genotype strings for ancestry panel SNPs (matched by rsid). Unresolvable calls are left out."""
    by_rsid = parsed.alleles_by_rsid()
    out: dict[str, str] = {}
    for rsid, info in panel.items():
        alleles = by_rsid.get(rsid)
        if alleles is None:
            continue
        r = resolve_dosage(alleles, info["ref"], info["alt"], info["alt"])
        if r.status == "ok":
            out[rsid] = "".join(_forward_alleles(alleles, r.strand))
    return out
