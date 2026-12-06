"""dbr_pgs.py: a type 1 diabetes score taken from the PGS Catalog harmonised scoring file, not curated from a paper.

Offline at run time. Everything read here is a dated fixture saved by dbr_fetch_pgs.py (catalogue metadata and performance records, two
harmonised scoring files with pinned SHA-256, Ensembl alleles). The catalogue client of the gwas-prs skill does the downloading; the
arithmetic and the strand/build handling are this skill's (dbr_genotype.call_panel), because gwas-prs matches by rsID string only.

Choosing a score (select_candidate). Four rules applied to every catalogue score for the trait; the passing score with the largest evaluation sample that
reports an AUROC is chosen (ties: the higher AUROC, then the lower PGS ID). The ranking measures how much evidence there is, not performance on its own,
and it is a design choice of this skill.
  NOT_INSPECTED    the scoring file was not read (more than 1,000 variants): the other rules cannot be checked
  COVERABLE        every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is one this skill implements (IMPLEMENTED:
                   its imputed HLA haplotype rows are handled by tag SNPs from a verified source). An HLA row nothing here can score makes full coverage
                   impossible
  TAGS_HLA_REGION  at least one variant lies in the MHC (chr6:25-34 Mb, GRCh37), where the main type 1 diabetes risk sits; a score with none is a
                   different, non-HLA score (design choice)
  HAS_AUROC        the catalogue holds at least one AUROC for it
Development ancestry is NOT a criterion: ancestry breadth is documented by the gate table and the catalogue's evaluations by ancestry, not used to
filter scores. The rules were revised after the first run; SELECTION_HISTORY says how.
Coverage in the catalogue-file scorer (load_score, score_from_calls) is the share of ALL catalogue rows found as an explicit call; a VCF site that is
absent counts as missing. That scorer is tested machinery and is not on the reported path: the reported T1D score is the implementation named in IMPLEMENTED.

Public surface: load_candidates, select_candidate, parse_scoring_text, summarise_scoring, summarise_performance, build_candidate, load_score,
                score_from_calls, reference_distribution, crosscheck_grs2, evaluations_by_ancestry, read_fixture_scoring, IMPLEMENTED, SELECTION_HISTORY,
                PgsScore, ScoringFileIntegrityError
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import dbr_fixtures
import dbr_oram

MHC = ("6", 25_000_000, 34_000_000)          # GRCh37, inclusive
MAX_INSPECT_VARIANTS = 1000
DISTRIBUTION_RE = re.compile(r"\b(mean|sd|s\.d\.|standard deviation|percentiles?|centiles?|quantiles?|distribution)\b", re.I)
RULES = [
    {"id": "NOT_INSPECTED", "text": f"The scoring file was read (at most {MAX_INSPECT_VARIANTS:,} variants).", "design_choice": False},
    {"id": "COVERABLE", "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).", "design_choice": False},
    {"id": "TAGS_HLA_REGION", "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37).", "design_choice": True},
    {"id": "HAS_AUROC", "text": "The catalogue reports at least one AUROC for the score.", "design_choice": False},
]
RANKING = "Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume."
IMPLEMENTED = {"PGS000024": "dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval)"}
SELECTION_HISTORY = [
    "2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).",
    "2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.",
]
ANCESTRY_GROUP = {"European": "EUR", "African American or Afro-Caribbean": "AFR", "African unspecified": "AFR", "Hispanic or Latin American": "AMR",
                  "South Asian": "SAS", "East Asian": "EAS", "Middle Eastern": "MID"}
MIXED = "mixed or not reported"
TOLERANCE = 0.005   # half of the last printed digit of the supplement's two-decimal betas


class ScoringFileIntegrityError(RuntimeError):
    """A saved scoring file no longer matches its pinned SHA-256."""


@dataclass
class Row:
    key: str                            # rsID, or 'row<N>' for a row without one
    rsid: str | None
    effect_allele: str
    weight: float | None
    chrom: str | None
    pos: int | None
    other_allele: str | None = None
    variant_type: str = ""
    unscoreable_reason: str | None = None


@dataclass
class ScoringFile:
    header: dict
    rows: list


def parse_scoring_text(text: str) -> ScoringFile:
    header: dict = {}
    cols: list[str] | None = None
    rows: list[Row] = []
    for line in text.splitlines():
        if line.startswith("#"):
            if "=" in line and not line.startswith("##"):
                k, _, v = line[1:].partition("=")
                header[k.strip()] = v.strip()
            continue
        if not line.strip():
            continue
        if cols is None:
            cols = [c.strip().lower() for c in line.split("\t")]
            continue
        f = dict(zip(cols, line.split("\t") + [""] * len(cols)))
        i = len(rows) + 1
        rsid = (f.get("hm_rsid") or f.get("rsid") or "").strip() or None
        ea = (f.get("effect_allele") or "").strip().upper()
        try:
            w = float(f.get("effect_weight", ""))
        except ValueError:
            w = float("nan")
        chrom = (f.get("hm_chr") or "").strip() or None
        try:
            pos = int(f.get("hm_pos", ""))
        except ValueError:
            pos = None
        vt = (f.get("variant_type") or "").strip()
        if "HLA" in vt.upper() or "HLA" in ea:
            reason = "HLA_IMPUTED_NOT_A_NUCLEOTIDE"
        elif rsid is None:
            reason = "NO_RSID"
        elif not re.fullmatch(r"[ACGT]", ea):
            reason = "EFFECT_ALLELE_NOT_A_SNV"
        elif not math.isfinite(w):
            reason = "WEIGHT_NOT_FINITE"
        elif chrom is None or pos is None:
            reason = "NO_POSITION"
        else:
            reason = None
        rows.append(Row(rsid if rsid and reason is None else f"row{i}", rsid, ea, w, chrom, pos, (f.get("hm_inferotherallele") or "").strip() or None, vt, reason))
    return ScoringFile(header, rows)


def _in_mhc(r: Row) -> bool:
    return r.unscoreable_reason is None and r.chrom == MHC[0] and r.pos is not None and MHC[1] <= r.pos <= MHC[2]


def summarise_scoring(sf: ScoringFile) -> dict:
    return {"n_rows": len(sf.rows), "scoreable_rows": sum(r.unscoreable_reason is None for r in sf.rows),
            "hla_rows": sum(r.unscoreable_reason == "HLA_IMPUTED_NOT_A_NUCLEOTIDE" for r in sf.rows), "mhc_snps": sum(_in_mhc(r) for r in sf.rows)}


def summarise_performance(results: list[dict]) -> dict:
    names: set[str] = set()
    auroc: list[dict] = []
    for rec in results:
        samples = (rec.get("sampleset") or {}).get("samples") or []
        for group in ("effect_sizes", "class_acc", "othermetrics"):
            for m in rec["performance_metrics"].get(group) or []:
                name = m.get("name_short") or m.get("name_long")
                names.add(name)
                if name == "AUROC" and m.get("estimate") is not None:
                    auroc.append({"ppm": rec.get("id"), "estimate": m["estimate"], "phenotype": rec.get("phenotyping_reported"),
                                  "n": sum(s.get("sample_number") or 0 for s in samples), "ancestry": "; ".join(dict.fromkeys(s.get("ancestry_broad") or "not reported" for s in samples)),
                                  "cohorts": list(dict.fromkeys(c["name_short"] for s in samples for c in s.get("cohorts") or []))})
    return {"n_records": len(results), "metric_names": sorted(names), "auroc": auroc, "distribution_metrics": sorted(n for n in names if DISTRIBUTION_RE.search(n))}


def build_candidate(meta: dict, perf_results: list[dict], scoring: dict | None, files: dict | None = None) -> dict:
    """One compact candidate record from the catalogue's score metadata, performance records and (if read) the scoring-file summary."""
    anc = meta.get("ancestry_distribution") or {}
    dev = meta.get("samples_training") or []
    perf = summarise_performance(perf_results)
    pub = meta["publication"]
    c = {"id": meta["id"], "name": meta["name"], "variants_number": meta["variants_number"], "genome_build": meta.get("variants_genomebuild"),
         "weight_type": meta.get("weight_type"), "method_name": meta.get("method_name"), "trait_reported": meta.get("trait_reported"),
         "date_release": meta.get("date_release"), "matches_publication": meta.get("matches_publication"),
         "publication": {k: pub.get(k) for k in ("id", "title", "doi", "PMID", "journal", "firstauthor", "date_publication")},
         "license": meta.get("license"), "dev_n": sum(s.get("sample_number") or 0 for s in dev) or None,
         "dev_cohorts": list(dict.fromkeys(co["name_short"] for s in dev for co in s.get("cohorts") or [])),
         "dev_ancestry": (anc.get("dev") or {}).get("dist"), "eval_ancestry": (anc.get("eval") or {}).get("dist"),
         "eval_cohorts": list(dict.fromkeys(co for a in perf["auroc"] for co in a["cohorts"])), "performance": perf,
         "inspected": scoring is not None, "hla_rows": None, "scoreable_rows": None, "mhc_snps": None}
    if scoring is not None:
        c.update(hla_rows=scoring["hla_rows"], scoreable_rows=scoring["scoreable_rows"], mhc_snps=scoring["mhc_snps"])
    else:
        c["not_inspected_reason"] = f"more than {MAX_INSPECT_VARIANTS:,} variants"
    if files:
        c["files"] = files
    return c


def _evidence(c: dict) -> tuple[int, float]:
    recs = (c.get("performance") or {}).get("auroc") or []
    if not recs:
        return 0, 0.0
    n = max(a.get("n") or 0 for a in recs)
    return n, max(a["estimate"] for a in recs if (a.get("n") or 0) == n)


def select_candidate(candidates: list[dict], implemented: dict | None = None) -> dict:
    implemented = IMPLEMENTED if implemented is None else implemented
    table = []
    for c in candidates:
        n, best = _evidence(c)
        if not c.get("inspected"):
            failed = ["NOT_INSPECTED"]
        else:
            failed = []
            if c["scoreable_rows"] != c["variants_number"] and c["id"] not in implemented:
                failed.append("COVERABLE")
            if not c["mhc_snps"]:
                failed.append("TAGS_HLA_REGION")
            if not (c.get("performance") or {}).get("auroc"):
                failed.append("HAS_AUROC")
        table.append({"id": c["id"], "name": c.get("name"), "variants_number": c["variants_number"], "passes": not failed, "failed": failed,
                      "evidence_n": n or None, "best_auroc": best or None})
    passing = sorted((t for t in table if t["passes"]), key=lambda t: (-t["evidence_n"], -t["best_auroc"], t["id"]))
    table.sort(key=lambda t: t["id"])
    if not passing:
        return {"chosen": None, "table": table, "rules": RULES, "ranking": RANKING, "history": SELECTION_HISTORY, "reason": "No catalogue score passes all four rules."}
    ch = passing[0]
    return {"chosen": ch["id"], "table": table, "rules": RULES, "ranking": RANKING, "history": SELECTION_HISTORY,
            "reason": (f"{ch['id']} ({ch.get('name')}, {ch['variants_number']} variants) has the largest evaluation sample with an AUROC ({ch['evidence_n']:,} samples, "
                       f"AUROC {ch['best_auroc']:g}) of the {len(passing)} scores that pass all four rules.")}


def load_candidates(directory: Path | None = None) -> dict:
    return json.loads(dbr_fixtures._latest("pgs_t1d_candidates", directory).read_text(encoding="utf-8"))


def reference_distribution(cands: dict, pgs_id: str) -> dict:
    c = next(x for x in cands["candidates"] if x["id"] == pgs_id)
    found = (c.get("performance") or {}).get("distribution_metrics") or []
    if found:
        return {"available": True, "metrics": found, "reason": "The catalogue names a distribution-like metric; reading it into a percentile is not implemented."}
    s = cands["performance_scan"]
    return {"available": False, "metrics": [],
            "reason": (f"The PGS Catalog holds no score distribution for {pgs_id}: its {c['performance']['n_records']} performance records report only "
                       f"{', '.join(c['performance']['metric_names']) or 'no metric'}. The same holds for all {s['n_scores']} type 1 diabetes scores "
                       f"({s['n_records']} records, retrieved {cands['retrieved']}). No percentile is computed, because a percentile needs a reference distribution.")}


def read_fixture_scoring(pgs_id: str, build: str = "GRCh37", directory: Path | None = None) -> str:
    """The text of a saved harmonised scoring file, after its SHA-256 check."""
    d = Path(directory or dbr_fixtures.FIXTURES_DIR)
    meta = next(c for c in load_candidates(d)["candidates"] if c["id"] == pgs_id)
    return _read_pinned(d, meta["files"][build])


def crosscheck_grs2(model, scoring_text: str) -> dict:
    """Compare the GRS2 betas curated from the Sharp 2019 supplement with the catalogue's PGS000024 file, row by row on rsID. The catalogue file is an
    independent source: agreement supports the curation, disagreement is reported and nothing is changed."""
    cat = {r.rsid: r for r in parse_scoring_text(scoring_text).rows if r.unscoreable_reason is None}
    out = {"tolerance": TOLERANCE, "catalogue_scoreable": len(cat), "compared": 0, "same_allele": 0, "within_rounding": 0, "beyond_rounding": [],
           "allele_differs": [], "max_abs_diff": 0.0, "curated_not_in_catalogue_scoreable": [], "catalogue_not_in_curated": []}
    seen = set()
    for t in model.terms:
        seen.add(t.rsid)
        r = cat.get(t.rsid)
        if r is None:
            out["curated_not_in_catalogue_scoreable"].append(t.rsid)
            continue
        out["compared"] += 1
        if r.effect_allele != t.listed:
            out["allele_differs"].append({"rsid": t.rsid, "curated": t.listed, "catalogue": r.effect_allele})
            continue
        out["same_allele"] += 1
        diff = abs(r.weight - t.beta)
        out["max_abs_diff"] = max(out["max_abs_diff"], diff)
        if diff <= TOLERANCE:
            out["within_rounding"] += 1
        else:
            out["beyond_rounding"].append({"rsid": t.rsid, "curated": t.beta, "catalogue": r.weight, "diff": round(diff, 5)})
    out["catalogue_not_in_curated"] = sorted(set(cat) - seen)
    return out


def evaluations_by_ancestry(cands: dict, pgs_id: str) -> dict:
    """The catalogue's AUROC records for one score, grouped by the ancestry of the evaluation sample; mixed or unlabelled sets are kept apart."""
    c = next(x for x in cands["candidates"] if x["id"] == pgs_id)
    groups: dict[str, list] = {}
    for a in c["performance"]["auroc"]:
        groups.setdefault(ANCESTRY_GROUP.get(a["ancestry"], MIXED), []).append(a)
    order = [*dict.fromkeys(ANCESTRY_GROUP.values()), MIXED]
    return {k: groups[k] for k in order if k in groups}


@dataclass
class PgsScore:
    meta: dict
    rows: list
    model: dbr_oram.OramModel
    n_expected: int
    row_reasons: dict = field(default_factory=dict)


def _read_pinned(directory: Path, info: dict) -> str:
    path = directory / info["file"]
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != info["sha256"]:
        raise ScoringFileIntegrityError(f"{info['file']}: sha256 {digest} != pinned {info['sha256']}")
    return gzip.decompress(data).decode("utf-8")


def load_score(pgs_id: str, directory: Path | None = None, meta_override: dict | None = None) -> PgsScore:
    d = Path(directory or dbr_fixtures.FIXTURES_DIR)
    meta = meta_override or next(c for c in load_candidates(d)["candidates"] if c["id"] == pgs_id)
    f37 = parse_scoring_text(_read_pinned(d, meta["files"]["GRCh37"]))
    f38 = parse_scoring_text(_read_pinned(d, meta["files"]["GRCh38"]))
    if len(f37.rows) != len(f38.rows) or any((a.effect_allele, a.weight) != (b.effect_allele, b.weight) for a, b in zip(f37.rows, f38.rows)):
        raise ValueError(f"{pgs_id}: the GRCh37 and GRCh38 harmonised files do not describe the same rows")
    ens = json.loads(dbr_fixtures._latest("pgs_ensembl", d).read_text(encoding="utf-8"))["variants"]
    variants, reasons = [], {}
    for a, b in zip(f37.rows, f38.rows):
        reason = a.unscoreable_reason or b.unscoreable_reason
        e = ens.get(a.rsid or "")
        chrom = ref = None
        alts: list = []
        if reason is None:
            if e is None:
                reason = "NOT_IN_ENSEMBL_FIXTURE"
            else:
                parts = e["GRCh38"]["allele_string"].split("/")
                ref, alts = parts[0], parts[1:]
                chrom = e["GRCh38"]["chrom"]
                if (e["GRCh37"]["pos"], e["GRCh38"]["pos"]) != (a.pos, b.pos) or a.chrom != chrom:
                    reason = "POSITION_DISAGREES_WITH_ENSEMBL"
                elif a.effect_allele not in parts:
                    reason = "EFFECT_ALLELE_NOT_IN_ENSEMBL_ALLELES"
        if reason:
            reasons[a.key] = reason
            variants.append(dbr_oram.Variant(a.key, a.effect_allele, a.weight if a.weight is not None else float("nan")))
        else:
            variants.append(dbr_oram.Variant(a.key, a.effect_allele, a.weight, chrom, a.pos, b.pos, ref, alts))
    model = dbr_oram.OramModel(variants=variants, n_expected=len(variants), withheld_reason=None)
    return PgsScore(meta, f37.rows, model, len(variants), reasons)


def score_from_calls(score: PgsScore, vc, min_coverage: float = dbr_oram.MIN_COVERAGE):
    """Score from dbr_genotype.call_panel output. Only an explicit call (status 'ok') is found; everything else is missing and named."""
    dos = {k: c.dosage for k, c in vc.calls.items() if c.status == "ok"}
    r = dbr_oram.score(score.model, dos, min_coverage)
    r.detail = {**r.detail, "call_status": {**{k: c.status for k, c in vc.calls.items()}, **{k: f"unscoreable: {why}" for k, why in score.row_reasons.items()}}}
    return r
