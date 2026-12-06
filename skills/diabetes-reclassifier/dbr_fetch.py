"""dbr_fetch.py: maintainer tool. Download every source the curation reads into one directory, unchanged.

NETWORK. Not part of a skill run. Run it when a source needs refreshing, then run dbr_curate.py on the directory:

    uv run --with openpyxl python skills/diabetes-reclassifier/dbr_fetch.py --downloads /path/to/empty_dir
    uv run --with openpyxl python skills/diabetes-reclassifier/dbr_curate.py --downloads /path/to/empty_dir --date YYYY-MM-DD

(openpyxl reads the Udler workbooks and is a maintainer-only need, so it is not a project dependency; pdftotext (poppler)
reads the Sharp supplement PDF.)

What it fetches (all public, none of it patient data):
  Europe PMC   Sharp 2019 full text + supplement, Udler 2018 full text + supplement, ISPAD 2022 full text
  PubMed       abstract records of Oram 2016 (PMID 26577414) and Patel 2016 (PMID 27207547); their full texts are not open access
  ClinGen      gene-disease validity table; Criteria Specification Registry rule sets for the Monogenic Diabetes EP
  ClinVar      every 'reviewed by expert panel' record in GCK, HNF1A, HNF4A (eutils esummary + efetch for the submitter)
  Ensembl      GRCh37 and GRCh38 coordinates and 1000 Genomes EUR frequencies of every score variant; the gene windows
  gnomAD v4    allele frequencies of the 14 HLA tag markers

Raw responses are saved as served; nothing here interprets them. Downloaded files are untrusted data: dbr_curate.py reads
them as data only.

Public surface: fetch_all, main
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
UA = {"User-Agent": "clawbio-diabetes-reclassifier-curation"}
MDEP_GENES = ("GCK", "HNF1A", "HNF4A")
GENE_WINDOWS = ("GCK", "HNF1A", "HNF4A", "BLK", "KLF11", "PAX4", "APPL1")
CSPEC_IDS = ("GN017", "GN085", "GN086")
HLA_TAGS = ("rs9275490", "rs17843689", "rs9273369", "rs17211699", "rs9469200", "rs10947332", "rs1281935", "rs62406889",
            "rs28746898", "rs12527228", "rs1794265", "rs9405117", "rs16822632", "rs117806464")


def get(url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 120, tries: int = 3) -> bytes:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=timeout) as r:        # noqa: S310 - fixed https endpoints
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))
    raise RuntimeError("unreachable")


def save(dest: Path, name: str, data: bytes) -> None:
    (dest / name).write_bytes(data)
    print(f"  {name}: {len(data):,} bytes")


def fetch_epmc(dest: Path) -> None:
    for pmc, name in (("PMC6341291", "sharp"), ("PMC6150463", "udler"), ("PMC10107883", "ispad")):
        save(dest, f"{name}.xml", get(f"{EPMC}/{pmc}/fullTextXML"))
    for pmc, folder in (("PMC6341291", "sharp_x"), ("PMC6150463", "udler_x")):
        zpath = dest / f"{folder}.zip"
        zpath.write_bytes(get(f"{EPMC}/{pmc}/supplementaryFiles"))
        with zipfile.ZipFile(zpath) as z:
            z.extractall(dest / folder)
    pdf = next((dest / "sharp_x").glob("*.pdf"))
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    (dest / "sharp_supp.txt").write_text(txt, encoding="utf-8")
    print(f"  sharp_supp.txt: {len(txt):,} chars (pdftotext -layout of the supplement PDF)")


ORAM_PMIDS = ("26577414", "27207547")


def fetch_pubmed(dest: Path) -> None:
    for pmid in ORAM_PMIDS:
        save(dest, f"pubmed_{pmid}.xml", get(f"{EUTILS}/efetch.fcgi?db=pubmed&rettype=xml&id={pmid}"))
        time.sleep(0.4)


def fetch_clingen(dest: Path) -> None:
    save(dest, "gv.csv", get("https://search.clinicalgenome.org/kb/gene-validity/download", timeout=180))
    (dest / "cs").mkdir(exist_ok=True)
    for gn in CSPEC_IDS:
        save(dest / "cs", f"{gn}.json", get(f"https://cspec.genome.network/cspec/api/SequenceVariantInterpretation/id/{gn}",
                                             headers={"Accept": "application/json"}))


def fetch_clinvar(dest: Path) -> None:
    ids: list[str] = []
    for g in MDEP_GENES:
        term = f"{g}[gene] AND \"reviewed by expert panel\"[RevStat]"
        r = json.loads(get(f"{EUTILS}/esearch.fcgi?db=clinvar&retmode=json&retmax=5000&term={urllib.request.quote(term)}"))
        ids += r["esearchresult"]["idlist"]
        time.sleep(0.4)
    ids = sorted(set(ids), key=int)
    summaries: dict[str, dict] = {}
    for i in range(0, len(ids), 100):
        r = json.loads(get(f"{EUTILS}/esummary.fcgi?db=clinvar&retmode=json&id={','.join(ids[i:i + 100])}"))["result"]
        summaries.update({k: v for k, v in r.items() if k != "uids"})
        time.sleep(0.4)
    submitters: dict[str, list[str]] = {}
    for i in range(0, len(ids), 40):
        batch = [summaries[u]["accession"] for u in ids[i:i + 40]]
        xml = get(f"{EUTILS}/efetch.fcgi?db=clinvar&rettype=vcv&retmode=xml&id={','.join(batch)}", timeout=180).decode("utf-8", "replace")
        for block in re.split(r"(?=<VariationArchive )", xml):
            m = re.search(r'Accession="(VCV\d+)"', block)
            if m:
                submitters[m.group(1)] = sorted(set(re.findall(r'<ClinVarAccession [^>]*SubmitterName="([^"]+)"', block)))
        time.sleep(0.4)
    save(dest, "clinvar_summaries.json", json.dumps({"ids": ids, "summaries": summaries}).encode())
    save(dest, "clinvar_submitters.json", json.dumps(submitters).encode())


def fetch_ensembl(dest: Path, rsids: list[str]) -> None:
    out: dict[str, dict] = {}
    for server, tag, pops in (("rest.ensembl.org", "GRCh38", 1), ("grch37.rest.ensembl.org", "GRCh37", 0)):
        res: dict[str, dict] = {}
        for i in range(0, len(rsids), 100):
            body = json.dumps({"ids": rsids[i:i + 100]}).encode()
            res.update(json.loads(get(f"https://{server}/variation/human?pops={pops}", data=body,
                                      headers={"Content-Type": "application/json", "Accept": "application/json"}, timeout=240)))
        out[tag] = res
    genes: dict[str, dict] = {}
    for sym in GENE_WINDOWS:
        genes[sym] = {}
        for server, tag in (("rest.ensembl.org", "GRCh38"), ("grch37.rest.ensembl.org", "GRCh37")):
            genes[sym][tag] = json.loads(get(f"https://{server}/lookup/symbol/homo_sapiens/{sym}", headers={"Accept": "application/json"}))
    save(dest, "ensembl_variants.json", json.dumps(out).encode())
    save(dest, "ensembl_genes.json", json.dumps(genes).encode())


def fetch_gnomad(dest: Path) -> None:
    out: dict[str, dict] = {}
    fields = "variant_id ref alt exome { ac an populations { id ac an } } genome { ac an populations { id ac an } }"
    for rs in HLA_TAGS:
        q = json.dumps({"query": "query($r:String!){ variant_search(query:$r, dataset: gnomad_r4){ variant_id } }", "variables": {"r": rs}}).encode()
        hits = json.loads(get("https://gnomad.broadinstitute.org/api", data=q, headers={"Content-Type": "application/json"}))["data"]["variant_search"]
        out[rs] = {"variants": []}
        for h in hits:
            q = json.dumps({"query": "query($v:String!){ variant(variantId:$v, dataset: gnomad_r4){ %s } }" % fields, "variables": {"v": h["variant_id"]}}).encode()
            out[rs]["variants"].append(json.loads(get("https://gnomad.broadinstitute.org/api", data=q, headers={"Content-Type": "application/json"}))["data"]["variant"])
            time.sleep(0.3)
    save(dest, "gnomad_hla_tags.json", json.dumps(out).encode())


def score_rsids(dest: Path) -> list[str]:
    """rsids of every curated score variant, read from the downloaded Sharp supplement text and the Udler S1 workbook."""
    import openpyxl
    sharp = sorted(set(re.findall(r"\brs\d+", (dest / "sharp_supp.txt").read_text(encoding="utf-8"))))
    wb = openpyxl.load_workbook(next((dest / "udler_x").glob("*s006.xlsx")), read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    udler = [str(r[2]) for r in rows[3:] if r[2] and str(r[2]).startswith("rs")]
    return sorted(set(sharp) | set(udler))


def fetch_all(dest: Path, only: set[str] | None = None) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    steps = {"epmc": lambda: fetch_epmc(dest), "pubmed": lambda: fetch_pubmed(dest), "clingen": lambda: fetch_clingen(dest), "clinvar": lambda: fetch_clinvar(dest),
             "ensembl": lambda: fetch_ensembl(dest, score_rsids(dest)), "gnomad": lambda: fetch_gnomad(dest)}
    for name, fn in steps.items():
        if only and name not in only:
            continue
        print(f"[{name}]")
        fn()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--downloads", required=True, help="directory to write the raw downloads into")
    ap.add_argument("--only", nargs="*", choices=["epmc", "pubmed", "clingen", "clinvar", "ensembl", "gnomad"])
    args = ap.parse_args(argv)
    if shutil.which("pdftotext") is None and (not args.only or "epmc" in args.only):
        print("ERROR: pdftotext (poppler) is needed to read the Sharp supplement PDF", file=sys.stderr)
        return 2
    fetch_all(Path(args.downloads), set(args.only) if args.only else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
