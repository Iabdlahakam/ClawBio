"""dbr_genotype.py: read a DTC genotype file or VCF and resolve panel variants to dosages, refusing rather than guessing.

BUILD. Positions differ between GRCh37 and GRCh38. The declared build (file header) is checked against the positions of the
panel variants found in the file: a header that contradicts the positions refuses every positional call. Build 36 has no
panel coordinates, so it is matched by rsid and flagged `positions_verified: false`.

STRAND. Two hypotheses are tried for a call: the alleles are on the forward strand, or the opposite strand. A hypothesis is
valid only if every called allele (complemented, for the second) is one of the variant's two panel alleles.
  * a VCF record carries its REF base, which settles the strand without ambiguity (REF is the reference base on the
    strand the file is written in): REF equal to the panel reference is forward; equal to its complement, flipped;
    anything else is an allele_mismatch;
  * a genotype text file has no REF: if both hypotheses are valid (A/T and C/G sites) the call is accepted only when both
    give the SAME dosage (a heterozygote does), otherwise it is refused as ambiguous_strand.

ABSENT SITES. A VCF lists variant sites only. A site that is absent is a homozygous-reference call only for a sequencing VCF
the caller says is callable there (`assume_reference_if_absent`); an array cannot say, and stays `not_on_array`.

Public surface: parse_genotype_file, call_panel, resolve_panel, resolve_dosage, minimal_variant, Call, VcfRecord, ParsedGenotypes,
VariantCall, VariantCalls, GenotypeFileError
"""

from __future__ import annotations

import gzip
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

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
    alleles: tuple[str, ...]            # as called, forward or opposite strand as the file is written
    ref: str | None = None              # VCF only: the REF base


@dataclass(frozen=True)
class VcfRecord:
    chrom: str
    pos: int
    ref: str
    alts: tuple[str, ...]
    gt: tuple[str, ...] | None          # called allele sequences, None for a no-call


@dataclass
class ParsedGenotypes:
    calls: list[Call]
    kind: str                           # array | vcf
    fmt: str                            # 23andme | ancestrydna | vcf
    declared_build: str | None
    n_no_call: int = 0
    records: list[VcfRecord] = field(default_factory=list)
    header: str = ""


@dataclass(frozen=True)
class Resolution:
    status: str                         # ok | ambiguous_strand | allele_mismatch
    dosage: int | None
    strand: str | None                  # forward | flipped | either


@dataclass
class VariantCall:
    status: str                         # ok | assumed_reference | not_on_array | ambiguous_strand | allele_mismatch | coordinate_mismatch
    dosage: int | None
    alleles: tuple[str, ...] = ()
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


def norm_chrom(c: str) -> str:
    c = c.strip()
    c = c[3:] if c.lower().startswith("chr") else c
    return {"23": "X", "24": "Y", "25": "MT", "26": "MT"}.get(c, c)


def _declared_build(header: str) -> str | None:
    for pat, name in _BUILD_PATTERNS:
        if pat.search(header):
            return name
    return None


def _bases(alleles: list[str]) -> tuple[str, ...] | None:
    a = tuple(x.upper() for x in alleles)
    return a if a and all(re.fullmatch(r"[ACGT]+", x) for x in a) else None


def minimal_variant(pos: int, ref: str, alt: str) -> tuple[int, str, str]:
    """Trim the bases ref and alt share (prefix, then suffix): (1-based pos, deleted, inserted), with no anchor base.
    Not left- or right-aligned: two spellings of an edit inside a repeat stay different."""
    i = 0
    while i < len(ref) and i < len(alt) and ref[i] == alt[i]:
        i += 1
    ref, alt, pos = ref[i:], alt[i:], pos + i
    while ref and alt and ref[-1] == alt[-1]:
        ref, alt = ref[:-1], alt[:-1]
    return pos, ref, alt


def parse_genotype_file(path: Path | str, keep: Callable[[str, int], bool] | None = None) -> ParsedGenotypes:
    """`keep(chrom, pos)` limits which VCF records are retained (a whole-genome VCF has millions); array lines are always kept."""
    path = Path(path)
    header_lines: list[str] = []
    calls: list[Call] = []
    records: list[VcfRecord] = []
    n_no_call = 0
    fmt: str | None = None
    with _open_text(path) as fh:
        for raw in fh:
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            if line.startswith("##fileformat=VCF"):
                fmt = "vcf"
            if line.startswith("#"):
                header_lines.append(line)
                if "AncestryDNA" in line:
                    fmt = fmt or "ancestrydna"
                continue
            parts = line.split("\t") if "\t" in line else line.split()
            if fmt == "vcf":
                if len(parts) < 10:
                    continue
                chrom, pos_s, vid, ref, alt_s = parts[0], parts[1], parts[2], parts[3].upper(), parts[4].upper()
                try:
                    pos = int(pos_s)
                except ValueError:
                    continue
                chrom = norm_chrom(chrom)
                if keep is not None and not keep(chrom, pos):
                    continue
                alts = tuple(a for a in alt_s.split(",") if a not in (".", "*", ""))
                fields = parts[8].split(":")
                gt: tuple[str, ...] | None = None
                if "GT" in fields:
                    code = parts[9].split(":")[fields.index("GT")]
                    idx = re.split(r"[/|]", code)
                    pool = [ref] + alt_s.split(",")
                    try:
                        if not any(i in (".", "") for i in idx):
                            gt = tuple(pool[int(i)] for i in idx)
                    except (ValueError, IndexError):
                        gt = None
                if gt is None:
                    n_no_call += 1
                records.append(VcfRecord(chrom, pos, ref, alts, gt))
                if gt is not None and all(re.fullmatch(r"[ACGT]+", a) for a in gt):
                    calls.append(Call(vid if vid.lower().startswith("rs") else None, chrom, pos, gt, ref))
                continue
            if parts[0].lower() == "rsid":                       # AncestryDNA column header (not '#'-prefixed)
                fmt = fmt or "ancestrydna"
                continue
            if not re.fullmatch(r"(rs\w+|i\d+)", parts[0], re.I):      # an array row starts with an rsid or a vendor id
                continue
            if len(parts) == 5 and fmt in (None, "ancestrydna"):
                fmt = "ancestrydna"
                rsid, chrom, pos_s, a1, a2 = parts
                snv = _bases([a1, a2]) if a1 not in NO_CALL and a2 not in NO_CALL else None
            elif len(parts) == 4:
                fmt = fmt or "23andme"
                rsid, chrom, pos_s, g = parts
                snv = None if g.upper() in NO_CALL else _bases(list(g))
            else:
                continue
            if snv is None:
                n_no_call += 1
                continue
            try:
                pos = int(pos_s)
            except ValueError:
                continue
            calls.append(Call(rsid if rsid.lower().startswith("rs") else None, norm_chrom(chrom), pos, snv))
    header = "\n".join(header_lines)
    if fmt is None or (not calls and not records and not n_no_call):
        raise GenotypeFileError(f"{path.name}: not a 23andMe, AncestryDNA or VCF genotype file")
    return ParsedGenotypes(calls, "vcf" if fmt == "vcf" else "array", fmt, _declared_build(header), n_no_call, records, header)


# --- strand ---------------------------------------------------------------------------------------------------------

def _comp(a: str) -> str | None:
    return COMP.get(a) if len(a) == 1 else None


def resolve_dosage(alleles: tuple[str, ...], ref: str, other: str, effect: str, call_ref: str | None = None) -> Resolution:
    """Dosage of `effect` for a call, where {ref, other} are the panel's two alleles on the forward strand.

    With `call_ref` (a VCF REF) the strand is read from it; without, both strands are tried and a call valid on both is
    accepted only if both agree."""
    pair = {ref, other}
    if call_ref is not None:
        if call_ref == ref:
            strand = "forward"
        elif _comp(call_ref) == ref:
            strand = "flipped"
        else:
            return Resolution("allele_mismatch", None, None)
        seen = alleles if strand == "forward" else tuple(_comp(a) or "?" for a in alleles)
        if not all(a in pair for a in seen):
            return Resolution("allele_mismatch", None, None)
        return Resolution("ok", sum(a == effect for a in seen), strand)
    flipped = tuple(_comp(a) or "?" for a in alleles)
    forward_ok = all(a in pair for a in alleles)
    flipped_ok = all(a in pair for a in flipped)
    d_fwd = sum(a == effect for a in alleles)
    d_rev = sum(a == effect for a in flipped)
    if forward_ok and flipped_ok:
        return Resolution("ok", d_fwd, "either") if d_fwd == d_rev else Resolution("ambiguous_strand", None, None)
    if forward_ok:
        return Resolution("ok", d_fwd, "forward")
    if flipped_ok:
        return Resolution("ok", d_rev, "flipped")
    return Resolution("allele_mismatch", None, None)


def _pair(entry: dict) -> tuple[str, str]:
    """(ref, other) for a panel entry: the other allele is the effect allele, or the first alt if the effect IS the reference."""
    ref, effect = entry["ref"], entry["effect"]
    other = effect if effect != ref else entry["alts"][0]
    return ref, other


def call_panel(parsed: ParsedGenotypes, panel: dict[str, dict], assume_reference_if_absent: bool = False) -> VariantCalls:
    """Dosage of each panel variant's `effect` allele. `panel[rsid]` = {chrom, GRCh37, GRCh38, ref, alts, effect}."""
    by_rsid: dict[str, Call] = {}
    by_pos: dict[tuple[str, int], Call] = {}
    for c in parsed.calls:
        if c.rsid and c.rsid not in by_rsid:
            by_rsid[c.rsid] = c
        if c.pos is not None:
            by_pos.setdefault((c.chrom, c.pos), c)

    votes = {"GRCh37": 0, "GRCh38": 0}
    for rsid, t in panel.items():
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
            build, verified = ("GRCh37" if votes["GRCh37"] else "GRCh38"), True
        else:
            build, verified = None, False
            notes.append("No build declared and no panel position found: variants matched by rsid only.")

    out: dict[str, VariantCall] = {}
    for rsid, t in panel.items():
        call = by_rsid.get(rsid)
        if call is None and build in ("GRCh37", "GRCh38") and not conflict:
            cand = by_pos.get((t["chrom"], t[build]))
            if cand is not None and cand.rsid is None:
                call = cand
        if call is None:
            cand = by_pos.get((t["chrom"], t["GRCh37"])) or by_pos.get((t["chrom"], t["GRCh38"])) if conflict else None
            if cand is not None and cand.rsid is None:
                out[rsid] = VariantCall("coordinate_mismatch", None, detail="declared build contradicts positions")
            elif assume_reference_if_absent and parsed.kind == "vcf":
                ref, other = _pair(t)
                r = resolve_dosage((ref, ref), ref, other, t["effect"], call_ref=ref)
                out[rsid] = VariantCall("assumed_reference", r.dosage, (ref, ref), "forward", "absent from the VCF, assumed homozygous reference")
            else:
                out[rsid] = VariantCall("not_on_array", None)
            continue
        if conflict:
            out[rsid] = VariantCall("coordinate_mismatch", None, detail="declared build contradicts positions")
            continue
        if build in ("GRCh37", "GRCh38") and call.pos is not None and (call.chrom != t["chrom"] or call.pos != t[build]):
            out[rsid] = VariantCall("coordinate_mismatch", None, detail=f"{rsid} is at {call.chrom}:{call.pos}, expected {t['chrom']}:{t[build]} on {build}")
            continue
        ref, other = _pair(t)
        r = resolve_dosage(call.alleles, ref, other, t["effect"], call_ref=call.ref)
        if r.status == "ok":
            fwd = tuple(_comp(a) or a for a in call.alleles) if r.strand == "flipped" else call.alleles
            out[rsid] = VariantCall("ok", r.dosage, fwd, r.strand)
        else:
            out[rsid] = VariantCall(r.status, None, detail=f"called {''.join(call.alleles)} against {ref}/{other}")
    return VariantCalls(out, build, verified, conflict, notes)


def resolve_panel(parsed: ParsedGenotypes, panel: dict[str, dict]) -> dict[str, str]:
    """Forward-strand genotype strings for ancestry-panel SNPs (matched by rsid; `panel[rsid]` = {ref, alt}). Unresolvable calls are left out."""
    by_rsid = {c.rsid: c for c in parsed.calls if c.rsid}
    out: dict[str, str] = {}
    for rsid, info in panel.items():
        c = by_rsid.get(rsid)
        if c is None:
            continue
        r = resolve_dosage(c.alleles, info["ref"], info["alt"], info["alt"], call_ref=c.ref)
        if r.status == "ok":
            out[rsid] = "".join(_comp(a) or a for a in c.alleles) if r.strand == "flipped" else "".join(c.alleles)
    return out
