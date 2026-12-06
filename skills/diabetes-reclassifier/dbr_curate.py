"""dbr_curate.py: maintainer tool. Turn the raw downloads (dbr_fetch.py) into the shipped excerpts, claims and fixtures.

NO NETWORK. Reads only --downloads, writes only under the skill folder (curation/, fixtures/):

    uv run python skills/diabetes-reclassifier/dbr_curate.py --downloads DIR --date 2026-12-06

Nothing is typed by hand. Every claim is cut from a download by a parser or a fixed sentence that must be found word for word,
and the build STOPS (CurationError) if one is not: a changed source can never silently become a changed number. The excerpt
files hold only the lines that back a claim, under `# ` provenance headers; the shipped test suite re-verifies every claim
against them on every run (dbr_sources.verify_curation).

Rendering notes (the excerpt line IS the source line, normalised):
  Sharp supplement   one line per table row, as pdftotext -layout printed it (S1, S3, S4, S5), whitespace collapsed
  Sharp Table 1      one line per GRS2 row, the JATS table cells in order, prefixed `GRS2-row`
  Udler workbooks    one line per row, the cells in column order, prefixed `S1` / `S3`; numbers as the workbook stores them
  ClinGen            one line per Monogenic Diabetes GCEP row as KEY=value pairs, the CSV cells verbatim
  CSpec              one line per rule set as KEY=value pairs, JSON fields verbatim

Public surface: build, CurationError
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL_DIR))
import dbr_sources as S  # noqa: E402

CLUSTERS = ("beta_cell", "proinsulin", "obesity", "lipodystrophy", "liver")
HAP_ROW = re.compile(r"^\d\d:0[\dX] \d\d:\d\d [\d.]+ rs\d+ [\d.]+ [\d.]+ -?[\d.]+$")
INT_ROW = re.compile(r"^\d\d:0[\dX] \d\d:\d\d \d\d:0[\dX] \d\d:\d\d [\d.]+E-\d+ [\d.]+ -?[\d.]+$")
SNP_ROW = re.compile(r"^.+ rs\d+ [\d.]+ -?[\d.]+ [ACGT]+ \S+$")
CSPEC_MDEP = {"GN017": "HNF1A", "GN085": "HNF4A", "GN086": "GCK"}


class CurationError(RuntimeError):
    """A source no longer says what the curation needs it to say."""


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def xml_text(path: Path) -> str:
    return S.normalise("".join(ET.parse(path).getroot().itertext()))


def xml_licence(path: Path) -> str:
    node = ET.parse(path).getroot().find(".//license")
    if node is None:
        raise CurationError(f"{path.name}: no <license> element in the JATS record")
    return S.normalise("".join(node.itertext()))


def grab(text: str, pattern: str, what: str) -> str:
    """The exact substring of `text` that `pattern` matches. Stops the build if there is none."""
    m = re.search(pattern, text)
    if not m:
        raise CurationError(f"not found in the source: {what}")
    return m.group(0)


def row_claim(source: str, table: str, line: str, values: dict) -> dict:
    return {"quote": line, "source": source, "table": table, "values": values}


def _num(s: str):
    return float(s)


# --- Sharp 2019 -----------------------------------------------------------------------------------------------------

def sharp_text_lines(dl: Path) -> tuple[list[str], dict]:
    text = xml_text(dl / "sharp.xml")
    sents = {
        "interaction_rule": grab(text, r"For haplogenotypes with an identified interaction, each person was assigned a single score at the DR-DQ locus\.", "interaction rule"),
        "no_interaction_rule": grab(text, r"For haplogenotypes with no interaction identified, the score was generated from the sum of each allele weighted by its beta\.", "no-interaction rule"),
        "remaining_loci_rule": grab(text, r"The remaining loci were then added to the total score by multiplying the number of risk alleles by the β for each variant\.", "remaining loci rule"),
        "hla_coding": grab(text, r"Odds ratios and βs were coded to correspond with the minor allele for HLA loci, as this tagged the presence of an allele subtype\.", "HLA coding"),
        "sign_meaning": grab(text, r"Positive β-values therefore imply a risk-increasing effect from an allele and negative values imply a risk-decreasing effect\.", "sign meaning"),
        "european_discovery": grab(text, r"The T1DGC data consisted of a collection of white Caucasian case and control subjects \(6,670 T1D case and 9,416 control subjects\)", "T1DGC cohort"),
        "ukb_european_centile": grab(text, r"Centile in UK Biobank European population\.", "UKB European centile footnote"),
        "limitation": grab(text, r"A limitation of T1D GRS2 is its use of genetic information discovered and validated in European Caucasian cohorts\.", "limitation sentence"),
        "hispanic_african": grab(text, r"Initial data from Perry et al\. \(17\) and others suggest that the T1D GRS2 will be discriminative in Hispanics, but possibly less so in Africans", "Hispanic/African sentence"),
        "south_asian_unpublished": grab(text, r"although our own unpublished work \(R\.A\.O\., M\.N\.W\., and C\.S\. Yajnik, personal communication\) suggests that the score works well in South Asian populations", "South Asian sentence"),
        "auc_abstract": grab(text, r"The T1D GRS2 was highly discriminative for all T1D \(area under the curve \[AUC\] 0\.92; P < 0\.0001 vs\. older scores\)", "AUC sentence"),
        "replicated_ukb": grab(text, r"replicated our findings in UK Biobank by using the AUC of the ROC", "UKB replication sentence"),
        "n_variants": grab(text, r"The T1D GRS2 used 67 single nucleotide polymorphisms \(SNPs\) and accounted for interactions between 18 HLA DR-DQ haplotype combinations\.", "67 SNPs sentence"),
    }
    lines = list(sents.values())
    grid = []
    root = ET.parse(dl / "sharp.xml").getroot()
    for tw in root.iter("table-wrap"):
        head = [S.normalise("".join(c.itertext())) for c in tw.find(".//tr")]
        if len(head) > 2 and head[2] == "GRS2":
            for tr in list(tw.iter("tr"))[1:]:
                cells = [S.normalise("".join(c.itertext())) for c in tr]
                if cells[0].startswith("T1D centile"):            # the next block (GRS1, HLA types) starts with its own header row
                    break
                line = "GRS2-row " + " ".join(cells)
                lines.append(line)
                grid.append(row_claim("sharp_text", "GRS2_ROW", line, {"t1d_centile": _num(cells[0]), "pop_centile": _num(cells[1]), "grs2": _num(cells[2])}))
    if len(grid) != 7:
        raise CurationError(f"expected 7 GRS2 rows in Sharp Table 1, found {len(grid)}")
    claims = {k: {"quote": v, "source": "sharp_text"} for k, v in sents.items()}
    claims["centile_grid"] = grid
    return lines, claims


def sharp_supp(dl: Path) -> tuple[list[str], dict]:
    raw = (dl / "sharp_supp.txt").read_text(encoding="utf-8").splitlines()
    norm = [S.normalise(ln) for ln in raw]
    full = S.normalise(" ".join(raw))

    def section(start: str, end: str) -> list[str]:
        out, on = [], False
        for ln in norm:
            if ln.startswith(start):
                on = True
                continue
            if on and ln.startswith(end):
                break
            if on and ln:
                out.append(ln)
        return out

    lines: list[str] = []
    hap, inter, hla_other, non_hla = [], [], [], []
    for ln in section("Supplementary Table S1.", "*Frequency of HLA haplotypes"):
        if HAP_ROW.match(ln):
            t = ln.split()
            lines.append(ln)
            hap.append({"id": f"{t[0]}-{t[1]}", "marker": t[3], "row": row_claim("sharp_supp", "S1", ln, {
                "dqa1": t[0], "dqb1": t[1], "freq": _num(t[2]), "marker": t[3], "or": _num(t[5]), "beta": _num(t[6])})})
    for ln in section("Supplementary Table S3.", "Supplementary Table S4"):
        if INT_ROW.match(ln):
            t = ln.split()
            lines.append(ln)
            inter.append({"hap1": f"{t[0]}-{t[1]}", "hap2": f"{t[2]}-{t[3]}", "row": row_claim("sharp_supp", "S3", ln, {
                "hap1_dqa1": t[0], "hap1_dqb1": t[1], "hap2_dqa1": t[2], "hap2_dqb1": t[3], "p": t[4], "or": _num(t[5]), "beta": _num(t[6])})})
    for ln in section("Supplementary Table S4.", "*Minor allele frequency"):
        if SNP_ROW.match(ln):
            t = ln.split()
            lines.append(ln)
            hla_other.append({"rsid": t[-5], "row": row_claim("sharp_supp", "S4", ln, {
                "snp": t[-5], "or": _num(t[-4]), "beta": _num(t[-3]), "allele": t[-2], "maf": _num(t[-1])})})
    for ln in section("Supplementary Table S5.", "Supplementary Table S6"):
        if SNP_ROW.match(ln):
            t = ln.split()
            lines.append(ln)
            non_hla.append({"rsid": t[-5], "gene": t[0], "row": row_claim("sharp_supp", "S5", ln, {
                "snp": t[-5], "or": _num(t[-4]), "beta": _num(t[-3]), "allele": t[-2]})})
    if (len(hap), len(inter), len(hla_other), len(non_hla)) != (14, 18, 21, 32):
        raise CurationError(f"Sharp supplement row counts (S1,S3,S4,S5) = {(len(hap), len(inter), len(hla_other), len(non_hla))}, expected (14, 18, 21, 32)")
    fig = grab(full, r"For haplotypes with an interaction the beta is taken from Table S3, without an interaction it is scored independently for each haplotype of the pair\.", "Fig S2 legend")
    marker_note = grab(full, r"Minor allele corresponds to the presence of the indicated haplotype", "S1 marker footnote")
    auc_tail = grab(full, r"0\.891 \(0\.875 - 0\.906\) 0\.921 \(0\.907-0\.935\)", "S6 AUC row")
    lines += [fig, marker_note, auc_tail]
    claims = {
        "hla_haplotypes": hap, "interactions": inter, "hla_other": hla_other, "non_hla": non_hla,
        "fig_s2_rule": {"quote": fig, "source": "sharp_supp"}, "marker_is_minor_allele": {"quote": marker_note, "source": "sharp_supp"},
        "auc_ukb": {"point": {"quote": auc_tail, "source": "sharp_supp", "token": "0.921", "value": 0.921},
                    "ci_low": {"quote": auc_tail, "source": "sharp_supp", "token": "0.907", "value": 0.907},
                    "ci_high": {"quote": auc_tail, "source": "sharp_supp", "token": "0.935", "value": 0.935},
                    "note": "last of five AUC columns in Table S6 (T1D GRS2 per the table's column order); read from the PDF layout"},
    }
    return lines, claims


# --- Udler 2018 -----------------------------------------------------------------------------------------------------

def _rows(path: Path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    return list(wb.worksheets[0].iter_rows(values_only=True))


def _cell(v) -> str:
    return S.normalise(str(v)) if v is not None else "None"


def udler(dl: Path) -> tuple[dict, dict]:
    text = xml_text(dl / "udler.xml")
    sents = {
        "grs_construction": grab(text, r"GRSs were generated for each cluster by multiplying a variant.s genotype dosage by its cluster weight\. Only the top-weighted variants falling above the threshold, as defined above, were included in the GRS for each cluster\.", "GRS construction"),
        "cutoff": grab(text, r"the top set of strongest-weighted variants for each cluster were included in the model using a cutoff weighting of 0\.75", "0.75 cutoff"),
        "european": grab(text, r"Because DIAGRAMv3 contains study populations of mostly European ancestry", "European ancestry sentence"),
        "beta_cell_clusters": grab(text, r"Two clusters contained variant-trait associations indicative of reduced beta cell function, differing from each other by high versus low proinsulin levels\.", "beta-cell clusters sentence"),
        "ir_clusters": grab(text, r"The three other clusters displayed features of insulin resistance: obesity mediated \(high body mass index \[BMI\] and waist circumference \[WC\]\), .lipodystrophy-like. fat distribution", "insulin-resistance clusters sentence"),
        "dosage": grab(text, r"SNPs were included in genetic risks scores as allele dosages\.", "dosage sentence"),
    }
    s1_rows = {_cell(r[2]): r for r in _rows(next((dl / "udler_x").glob("*s006.xlsx")))[3:] if r[2] and str(r[2]).startswith("rs")}
    s3_rows = [r for r in _rows(next((dl / "udler_x").glob("*s008.xlsx")))[2:] if r[1] and str(r[1]).startswith("rs")]
    if len(s1_rows) < 90 or len(s3_rows) != 94:
        raise CurationError(f"Udler workbooks: {len(s1_rows)} S1 rows, {len(s3_rows)} S3 rows")
    cutoff = 0.75
    header_cells = [_cell(c) for c in _rows(next((dl / "udler_x").glob("*s008.xlsx")))[1][:7]]
    s3_header = "S3 " + " ".join(header_cells)
    variants, s1_lines, s3_lines = [], [], [s3_header]
    for r in s3_rows:
        w = [float(r[i]) for i in range(2, 7)]
        if max(w) < cutoff:
            continue
        rsid = _cell(r[1])
        if rsid not in s1_rows:
            raise CurationError(f"Udler S3 variant {rsid} has no S1 row")
        a = s1_rows[rsid]
        l1 = "S1 " + " ".join([_cell(a[1]), _cell(a[2]), _cell(a[4]), _cell(a[5]), _cell(a[12])])
        l3 = "S3 " + " ".join(_cell(c) for c in r[:7])
        s1_lines.append(l1)
        s3_lines.append(l3)
        t1, t3 = l1.split(" "), l3.split(" ")
        variants.append({"rsid": rsid, "population": _cell(a[12]),
                         "s1": row_claim("udler_s1", "S1", l1, {"locus": t1[1], "variant": t1[2], "position_alleles": t1[3], "risk_allele": t1[4]}),
                         "s3": row_claim("udler_s3", "S3", l3, {"locus": t3[1], "snp": t3[2], **{c: float(t3[3 + i]) for i, c in enumerate(CLUSTERS)}})})
    claims = {"statements": {k: {"quote": v, "source": "udler_text"} for k, v in sents.items()}, "cutoff_claim": {
        "quote": sents["cutoff"], "source": "udler_text", "token": "0.75", "value": 0.75}, "variants": variants,
        "header": {"quote": s3_header, "source": "udler_s3"}}
    return {"udler_text": list(sents.values()), "udler_s1": s1_lines, "udler_s3": s3_lines}, claims


# --- ClinGen --------------------------------------------------------------------------------------------------------

def clingen(dl: Path) -> tuple[dict, dict]:
    rows = list(csv.reader((dl / "gv.csv").read_text(encoding="utf-8").splitlines()[4:]))
    gv_lines, gv_claims = [], []
    for r in rows:
        if len(r) >= 10 and r[9].startswith("Monogenic Diabetes"):
            line = S.normalise(f"GENE={r[0]} DISEASE={r[2]} MONDO={r[3]} MOI={r[4]} CLASSIFICATION={r[6]} DATE={r[8][:10]} GCEP={r[9]}")
            gv_lines.append(line)
            gv_claims.append({"quote": line, "source": "clingen_gv"})
    if not any("CLASSIFICATION=Refuted" in ln for ln in gv_lines):
        raise CurationError("the ClinGen table lists no Refuted monogenic diabetes gene: refuse to ship a refuted-gene rule on nothing")
    cs_lines, cs_claims = [], []
    for gn, gene in CSPEC_MDEP.items():
        d = json.loads((dl / "cs" / f"{gn}.json").read_text(encoding="utf-8"))
        if "Monogenic Diabetes Expert Panel" not in d["label"] or gene not in d["label"]:
            raise CurationError(f"{gn} is not the Monogenic Diabetes EP specification for {gene}: {d['label']}")
        line = S.normalise(f"SPEC={gn} GENE={gene} VERSION={d['version']} STATUS={d['currentStatus']} UPDATED={d['lastUpdated'][:10]} LABEL={d['label']}")
        cs_lines.append(line)
        cs_claims.append({"quote": line, "source": "cspec_mdep"})
    return {"clingen_gv": gv_lines, "cspec_mdep": cs_lines}, {"gene_validity": gv_claims, "specifications": cs_claims}


# --- ISPAD ----------------------------------------------------------------------------------------------------------

def ispad(dl: Path) -> tuple[list[str], dict]:
    t = xml_text(dl / "ispad.xml")
    sents = {
        "neonatal": grab(t, r"All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status\.", "neonatal rule"),
        "mody_scenario": grab(t, r"A family history of diabetes in a parent and first.degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D", "MODY scenario"),
        "no_autoantibodies": grab(t, r"Absence of islet autoantibodies, especially if checked at diagnosis\.", "autoantibody sentence"),
        "preserved_c_peptide": grab(t, r"Preserved β.cell function, with low insulin requirements and detectable C.peptide \(either in blood or urine\) over an extended partial remission phase \(at least 5 years after diagnosis\)", "C-peptide sentence"),
        "obesity_not_exclusion": grab(t, r"highlighting the importance of considering a monogenic cause even when obesity may be present\.", "obesity sentence"),
        "referral": grab(t, r"Referral to a specialist in monogenic diabetes or an interested clinical genetics unit", "referral sentence"),
    }
    return list(sents.values()), {k: {"quote": v, "source": "ispad2022"} for k, v in sents.items()}


# --- fixtures -------------------------------------------------------------------------------------------------------

def ensembl_fixture(dl: Path, date: str) -> dict:
    raw = json.loads((dl / "ensembl_variants.json").read_text(encoding="utf-8"))
    genes = json.loads((dl / "ensembl_genes.json").read_text(encoding="utf-8"))
    variants = {}
    for rsid, v38 in raw["GRCh38"].items():
        entry: dict = {}
        for build in ("GRCh37", "GRCh38"):
            maps = [m for m in raw[build][rsid]["mappings"] if m["coord_system"] == "chromosome" and "_" not in m["seq_region_name"]]
            if len(maps) != 1:
                raise CurationError(f"{rsid} {build}: {len(maps)} primary-assembly mappings")
            m = maps[0]
            entry[build] = {"chrom": m["seq_region_name"], "pos": m["start"], "allele_string": m["allele_string"], "strand": m["strand"]}
        eur = {}
        for p in v38.get("populations", []):
            if p["population"] == "1000GENOMES:phase_3:EUR":
                eur[p["allele"]] = round(p["frequency"], 6)
        entry["eur_freq_1000g"] = eur or None
        variants[rsid] = entry
    gw = {sym: {b: {"chrom": g[b]["seq_region_name"], "start": g[b]["start"], "end": g[b]["end"], "strand": g[b]["strand"], "hgnc": g[b].get("display_name")}
                for b in ("GRCh37", "GRCh38")} for sym, g in genes.items()}
    return {"retrieved": date, "source": "Ensembl REST (rest.ensembl.org GRCh38; grch37.rest.ensembl.org GRCh37): /variation/human?pops=1 and /lookup/symbol",
            "variants": variants, "genes": gw}


def gnomad_fixture(dl: Path, date: str) -> dict:
    raw = json.loads((dl / "gnomad_hla_tags.json").read_text(encoding="utf-8"))
    out = {}
    for rs, d in raw.items():
        recs = []
        for v in d["variants"]:
            ac = an = 0
            for part in ("exome", "genome"):
                for p in ((v.get(part) or {}).get("populations") or []):
                    if p["id"] == "nfe":
                        ac += p["ac"]
                        an += p["an"]
            recs.append({"variant_id": v["variant_id"], "ref": v["ref"], "alt": v["alt"], "nfe_ac": ac, "nfe_an": an})
        out[rs] = recs
    return {"retrieved": date, "source": "gnomAD v4 GraphQL (gnomad.broadinstitute.org/api), non-Finnish European allele counts, exomes + genomes summed", "variants": out}


def spdi_to_vcf(spdi: str) -> tuple[str, int, str, str]:
    """NC_000007.14:44150047:C:G -> (chrom, 1-based pos, ref, alt) for a substitution. Deletions and insertions keep the SPDI
    form: (chrom, 0-based pos, deleted, inserted), flagged by the caller."""
    acc, pos, dele, ins = spdi.split(":")
    chrom = str(int(acc.split(".")[0].split("_")[1]))
    return chrom, int(pos), dele, ins


def clinvar_fixture(dl: Path, date: str) -> dict:
    d = json.loads((dl / "clinvar_summaries.json").read_text(encoding="utf-8"))
    subs = json.loads((dl / "clinvar_submitters.json").read_text(encoding="utf-8"))
    mdep = "ClinGen Monogenic Diabetes Variant Curation Expert Panel"
    records, dropped = [], {"not_mdep_submitter": 0, "no_spdi": 0, "not_expert_panel": 0, "gene_not_screened": 0}
    for uid in d["ids"]:
        s = d["summaries"][uid]
        gc = s["germline_classification"]
        if gc.get("review_status") != "reviewed by expert panel":
            dropped["not_expert_panel"] += 1
            continue
        if mdep not in subs.get(s["accession"], []):
            dropped["not_mdep_submitter"] += 1
            continue
        genes = [g["symbol"] for g in s.get("genes", [])]
        gene = next((g for g in genes if g in ("GCK", "HNF1A", "HNF4A")), None)
        vs = s["variation_set"][0]
        spdi = vs.get("canonical_spdi")
        if gene is None:
            dropped["gene_not_screened"] += 1
            continue
        if not spdi or not spdi.startswith("NC_0000"):
            dropped["no_spdi"] += 1
            continue
        chrom, pos0, dele, ins = spdi_to_vcf(spdi)
        loc37 = next((x for x in vs["variation_loc"] if x["assembly_name"] == "GRCh37"), None)
        loc38 = next((x for x in vs["variation_loc"] if x["assembly_name"] == "GRCh38"), None)
        if not loc37 or not loc38:
            dropped["no_spdi"] += 1
            continue
        records.append({"vcv": s["accession"], "title": s["title"], "gene": gene, "chrom": chrom, "pos0_grch38": pos0, "deleted": dele, "inserted": ins,
                        "pos_grch37": int(loc37["start"]) if len(dele) == 1 and len(ins) == 1 else None,
                        "offset_37_minus_38": int(loc37["start"]) - int(loc38["start"]),
                        "classification": gc["description"], "review_status": gc["review_status"], "last_evaluated": gc.get("last_evaluated", "")[:10].replace("/", "-"),
                        "submitter": mdep})
    return {"retrieved": date, "source": "NCBI ClinVar eutils esummary + efetch (VCV); records whose review status is 'reviewed by expert panel' and whose submitter is the ClinGen MDEP",
            "dropped": dropped, "records": records}


# --- assembly -------------------------------------------------------------------------------------------------------

def write_excerpt(dest: Path, name: str, lines: list[str], meta: dict, date: str) -> dict:
    header = [f"# source: {meta['citation']}", f"# doi: {meta.get('doi', '')}  pmcid: {meta.get('pmcid', '')}  pmid: {meta.get('pmid', '')}",
              f"# retrieved: {date}", f"# licence: {meta['licence']}", f"# rendering: {meta.get('rendering', 'lines are verbatim from the source, whitespace normalised')}",
              "# Excerpt only: the lines that back a curated value. The full source is not redistributed; see the DOI/URL."]
    body = "\n".join(header + lines) + "\n"
    data = body.encode("utf-8")
    (dest / name).write_bytes(data)
    out = {k: v for k, v in meta.items() if k not in ("rendering",)}
    out["file"], out["sha256"] = name, sha(data)
    return out


def build(dl: Path, date: str, skill_dir: Path = SKILL_DIR) -> dict:
    cur_dir, src_dir, fx_dir = skill_dir / "curation", skill_dir / "curation" / "sources", skill_dir / "fixtures"
    for d in (src_dir, fx_dir):
        d.mkdir(parents=True, exist_ok=True)
    t_lines, t_claims = sharp_text_lines(dl)
    s_lines, s_claims = sharp_supp(dl)
    u_lines, u_claims = udler(dl)
    cg_lines, cg_claims = clingen(dl)
    i_lines, i_claims = ispad(dl)
    up = lambda *names: sha(b"".join((dl / n).read_bytes() for n in names))  # noqa: E731
    meta = {
        "sharp_text": {"citation": "Sharp SA et al. Development and Standardization of an Improved Type 1 Diabetes Genetic Risk Score for Use in Newborn Screening and Incident Diagnosis. Diabetes Care 2019;42:200-207.",
                       "doi": "10.2337/dc18-1785", "pmcid": "PMC6341291", "licence": xml_licence(dl / "sharp.xml"), "retrieved": date,
                       "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6341291/", "upstream_sha256": up("sharp.xml"),
                       "rendering": "sentences are verbatim from the PMC JATS full text; GRS2-row lines are the Table 1 cells in order",
                       "tables": {"GRS2_ROW": {"from_left": {"t1d_centile": 1, "pop_centile": 2, "grs2": 3}}}},
        "sharp_supp": {"citation": "Sharp SA et al. 2019, Supplementary Data (Tables S1, S3, S4, S5, S6 and Fig. S2 legend).", "doi": "10.2337/dc18-1785", "pmcid": "PMC6341291",
                       "licence": xml_licence(dl / "sharp.xml"), "retrieved": date, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6341291/",
                       "upstream_sha256": up("sharp_supp.txt"), "text_read": "Supplementary PDF, text layer (pdftotext -layout).",
                       "tables": {"S1": {"from_right": {"dqa1": 7, "dqb1": 6, "freq": 5, "marker": 4, "r2": 3, "or": 2, "beta": 1}},
                                  "S3": {"from_right": {"hap1_dqa1": 7, "hap1_dqb1": 6, "hap2_dqa1": 5, "hap2_dqb1": 4, "p": 3, "or": 2, "beta": 1}},
                                  "S4": {"from_right": {"snp": 5, "or": 4, "beta": 3, "allele": 2, "maf": 1}},
                                  "S5": {"from_right": {"snp": 5, "or": 4, "beta": 3, "allele": 2, "source": 1}}}},
        "udler_text": {"citation": "Udler MS et al. Type 2 diabetes genetic loci informed by multi-trait associations point to disease mechanisms and subtypes: A soft clustering analysis. PLoS Med 2018;15(9):e1002654.",
                       "doi": "10.1371/journal.pmed.1002654", "pmcid": "PMC6150463", "licence": xml_licence(dl / "udler.xml"), "retrieved": date,
                       "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6150463/", "upstream_sha256": up("udler.xml")},
        "udler_s1": {"citation": "Udler MS et al. 2018, S1 Table (list of SNPs; risk allele, alleles, population).", "doi": "10.1371/journal.pmed.1002654", "pmcid": "PMC6150463",
                     "licence": xml_licence(dl / "udler.xml"), "retrieved": date, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6150463/",
                     "upstream_sha256": up(*[f"udler_x/{p.name}" for p in sorted((dl / "udler_x").glob("*s006.xlsx"))]),
                     "rendering": "xlsx row cells in order: locus, variant, position_alleles, risk allele, population; prefixed S1",
                     "tables": {"S1": {"from_left": {"locus": 1, "variant": 2, "position_alleles": 3, "risk_allele": 4}}}},
        "udler_s3": {"citation": "Udler MS et al. 2018, S3 Table (clustering results: variant weights per cluster).", "doi": "10.1371/journal.pmed.1002654", "pmcid": "PMC6150463",
                     "licence": xml_licence(dl / "udler.xml"), "retrieved": date, "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6150463/",
                     "upstream_sha256": up(*[f"udler_x/{p.name}" for p in sorted((dl / "udler_x").glob("*s008.xlsx"))]),
                     "rendering": "xlsx row cells in order: locus, SNP, Beta-Cell, Proinsulin, Obesity, Lipodystrophy, Liver; prefixed S3",
                     "tables": {"S3": {"from_left": {"locus": 1, "snp": 2, "beta_cell": 3, "proinsulin": 4, "obesity": 5, "lipodystrophy": 6, "liver": 7}}}},
        "clingen_gv": {"citation": "ClinGen Gene-Disease Validity curations, Monogenic Diabetes Gene Curation Expert Panel rows (search.clinicalgenome.org/kb/gene-validity).", "doi": "", "pmid": "",
                       "licence": "ClinGen data are released for reuse; terms: https://clinicalgenome.org/docs/terms-of-use/ (licence text not re-verified in this build)", "retrieved": date,
                       "url": "https://search.clinicalgenome.org/kb/gene-validity", "upstream_sha256": up("gv.csv"),
                       "rendering": "KEY=value pairs, the CSV cells verbatim (GENE, DISEASE LABEL, MONDO, MOI, CLASSIFICATION, CLASSIFICATION DATE, GCEP)"},
        "cspec_mdep": {"citation": "ClinGen Criteria Specification Registry: Monogenic Diabetes Expert Panel rule sets GN017, GN085, GN086.", "doi": "", "pmid": "",
                       "licence": "ClinGen data are released for reuse; terms: https://clinicalgenome.org/docs/terms-of-use/ (licence text not re-verified in this build)", "retrieved": date,
                       "url": "https://cspec.genome.network/cspec/ui/svi/", "upstream_sha256": up(*[f"cs/{g}.json" for g in CSPEC_MDEP]),
                       "rendering": "KEY=value pairs from the registry JSON fields (label, version, currentStatus, lastUpdated)"},
        "ispad2022": {"citation": "Greeley SAW et al. ISPAD Clinical Practice Consensus Guidelines 2022: The diagnosis and management of monogenic diabetes in children and adolescents. Pediatr Diabetes 2022;23:1188-1211.",
                      "doi": "10.1111/pedi.13426", "pmcid": "PMC10107883", "licence": xml_licence(dl / "ispad.xml"), "retrieved": date,
                      "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/", "upstream_sha256": up("ispad.xml")},
    }
    lines = {"sharp_text": t_lines, "sharp_supp": s_lines, "ispad2022": i_lines, **u_lines, **cg_lines}
    fname = {"sharp_text": "sharp2019_text_PMC6341291_excerpt.txt", "sharp_supp": "sharp2019_supplement_PMC6341291_excerpt.txt",
             "udler_text": "udler2018_text_PMC6150463_excerpt.txt", "udler_s1": "udler2018_S1_PMC6150463_excerpt.txt",
             "udler_s3": "udler2018_S3_PMC6150463_excerpt.txt", "clingen_gv": "clingen_gene_validity_monogenic_diabetes_excerpt.txt",
             "cspec_mdep": "clingen_cspec_mdep_excerpt.txt", "ispad2022": "ispad2022_PMC10107883_excerpt.txt"}
    sources = {sid: write_excerpt(src_dir, fname[sid], lines[sid], meta[sid], date) for sid in meta}
    curation = {
        "curated": date,
        "note": "Every value was cut from the source named in 'source' by dbr_curate.py. A claim that cannot be found word for word in its saved excerpt is withheld at run time, never repaired.",
        "sources": sources,
        "t1d": {"score": "T1D GRS2 (Sharp 2019)", **{k: v for k, v in t_claims.items()}, **s_claims},
        "partition": u_claims,
        "monogenic": {**cg_claims},
        "clinical": {k: v for k, v in i_claims.items()},
    }
    (cur_dir / "curation.json").write_text(json.dumps(curation, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (fx_dir / f"ensembl_{date}.json").write_text(json.dumps(ensembl_fixture(dl, date), indent=1) + "\n", encoding="utf-8")
    (fx_dir / f"gnomad_hla_tags_{date}.json").write_text(json.dumps(gnomad_fixture(dl, date), indent=1) + "\n", encoding="utf-8")
    cv = clinvar_fixture(dl, date)
    (fx_dir / f"clinvar_mdep_{date}.json").write_text(json.dumps(cv, separators=(",", ":")) + "\n", encoding="utf-8")
    verified = S.load_verified(cur_dir / "curation.json", S.load_source_texts(curation, src_dir))
    if verified["withheld"]:
        raise CurationError(f"{len(verified['withheld'])} claims do not verify against their own excerpts: {verified['withheld'][:3]}")
    return {"claims_withheld": 0, "clinvar_records": len(cv["records"]), "clinvar_dropped": cv["dropped"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--downloads", required=True)
    ap.add_argument("--date", required=True, help="retrieval date, YYYY-MM-DD")
    args = ap.parse_args(argv)
    try:
        print(json.dumps(build(Path(args.downloads), args.date), indent=1))
    except CurationError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
