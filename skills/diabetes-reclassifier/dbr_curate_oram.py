"""dbr_curate_oram.py: maintainer tool. Build the Oram 2016 / Patel 2016 curation from saved PubMed abstract records.

NETWORK is needed only by dbr_fetch.py (`--only pubmed`); this script reads a directory of saved records:

    uv run python skills/diabetes-reclassifier/dbr_fetch.py --downloads DIR --only pubmed
    uv run python -I skills/diabetes-reclassifier/dbr_curate_oram.py --downloads DIR --date YYYY-MM-DD

It writes curation/sources/<abstract>_excerpt.txt and curation/oram.json. Every quote is looked up in the saved abstract text and
the run stops if one is absent: a claim is never typed in from memory. The 30 weights are NOT here, because the full text and
supplement that hold them are not open access: curation/oram.json records that, with the evidence, and lists no weight.

Downloaded files are untrusted data and are read as data only.

Public surface: abstract_text, build, main
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL_DIR))
import dbr_sources  # noqa: E402

ADA_LICENCE = ("Readers may use this article as long as the work is properly cited, the use is educational and not for profit, "
               "and the work is not altered (the ADA licence line printed in the PubMed abstract record).")

SOURCES = {
    "oram_abstract": dict(pmid="26577414", doi="10.2337/dc15-1111", file="oram2016_abstract_pubmed26577414_excerpt.txt",
                          citation="Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44."),
    "patel_abstract": dict(pmid="27207547", doi="10.2337/db15-1690", file="patel2016_abstract_pubmed27207547_excerpt.txt",
                           citation="Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9."),
}

# (path, source, token, value, quote). The quote must be found in the saved abstract; the token must be in the quote.
Q_OUT = "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)"
Q_T1D = "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)."
Q_T2D = "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)."
Q_PAT = ("The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) "
         "(receiver operating characteristic area under the curve 0.87).")
Q_PCUT = "A T1D-GRS of >0.280 (>50th T1D centile) was indicative of T1D (94% specificity, 50% sensitivity)."
Q_WTCCC = "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
Q_EUR = "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."
NUMBERS = [
    ("n_variants", "oram_abstract", "30", 30, Q_OUT),
    ("auc.t1d_vs_t2d", "oram_abstract", "0.88", 0.88, Q_OUT),
    ("auc.mody_vs_t1d", "patel_abstract", "0.87", 0.87, Q_PAT),
    ("cohorts.n_mody", "patel_abstract", "805", 805, Q_PAT),
    ("cohorts.n_t1d", "patel_abstract", "1,963", 1963, Q_PAT),
    ("cohorts.n_wtccc", "oram_abstract", "3,887", 3887, Q_WTCCC),
    ("cutoffs.t1d", "oram_abstract", "0.280", 0.280, Q_T1D),
    ("cutoffs.t2d", "oram_abstract", "0.234", 0.234, Q_T2D),
    ("cutoffs.patel_t1d", "patel_abstract", "0.280", 0.280, Q_PCUT),
]
QUOTES = [("validation.european", "patel_abstract", Q_EUR)]

ACCESS = {
    "retrieved": None,
    "what_is_withheld": "the 30 variant weights and risk alleles of the Oram 2016 T1D-GRS (and so the score itself)",
    "why": "The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID.",
    "sources": [
        {"pmcid": "PMC5642867", "doi": "10.2337/dc15-1111", "open_access": False,
         "evidence": "Europe PMC search record isOpenAccess=N; /PMC5642867/supplementaryFiles answered 'Article with id PMC5642867 is not open access one'; /PMC5642867/fullTextXML answered HTTP 500."},
        {"pmcid": "PMC4920219", "doi": "10.2337/db15-1690", "open_access": False,
         "evidence": "Europe PMC search record isOpenAccess=N; /PMC4920219/fullTextXML answered HTTP 500."},
    ],
    "to_unlock": "To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant "
                 "({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
}


def abstract_text(pubmed_xml: Path) -> str:
    root = ET.fromstring(Path(pubmed_xml).read_bytes())
    parts = ["".join(el.itertext()).strip() for el in root.iter("AbstractText")]
    if not parts:
        raise ValueError(f"{pubmed_xml}: no abstract")
    return "\n".join(parts)


def _set(d: dict, path: str, v: dict) -> None:
    *head, last = path.split(".")
    for h in head:
        d = d.setdefault(h, {})
    d[last] = v


def build(downloads: Path, date: str, curation_dir: Path) -> dict:
    sources_dir = curation_dir / "sources"
    sources_dir.mkdir(parents=True, exist_ok=True)
    cur: dict = {"note": "Every value was cut from the saved PubMed abstract named in 'source' by dbr_curate_oram.py. A claim that cannot be found "
                         "word for word in its saved excerpt is withheld at run time, never repaired. The weights are not curated: see weights.access.",
                 "sources": {}}
    texts: dict[str, str] = {}
    for sid, meta in SOURCES.items():
        rec = Path(downloads) / f"pubmed_{meta['pmid']}.xml"
        text = abstract_text(rec)
        header = [f"# source: {meta['citation']}", f"# doi: {meta['doi']}   pmid: {meta['pmid']}", f"# retrieved: {date}",
                  f"# upstream_sha256: {hashlib.sha256(rec.read_bytes()).hexdigest()}", f"# licence: {ADA_LICENCE}",
                  "# Abstract only: the full text is not open access. Saved unaltered, one line per abstract section."]
        body = "\n".join(header) + "\n" + text + "\n"
        (sources_dir / meta["file"]).write_text(body, encoding="utf-8")
        texts[sid] = dbr_sources.normalise(text)
        cur["sources"][sid] = {"citation": meta["citation"], "doi": meta["doi"], "pmid": meta["pmid"], "url": f"https://pubmed.ncbi.nlm.nih.gov/{meta['pmid']}/",
                               "licence": ADA_LICENCE, "retrieved": date, "full_text_open_access": False, "file": meta["file"],
                               "sha256": hashlib.sha256((sources_dir / meta["file"]).read_bytes()).hexdigest()}
    for path, sid, token, value, quote in NUMBERS:
        _set(cur, path, {"value": value, "token": token, "quote": quote, "source": sid})
    for path, sid, quote in QUOTES:
        _set(cur, path, {"quote": quote, "source": sid})
    cur["weights"] = {"status": "WITHHELD_SOURCE_NOT_OPEN_ACCESS", "access": {**ACCESS, "retrieved": date}, "variants": []}
    bad = dbr_sources.verify_curation(cur, texts)["withheld"]
    if bad:
        raise SystemExit(f"quote not found in the saved abstract, nothing written: {bad}")
    (curation_dir / "oram.json").write_text(json.dumps(cur, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return cur


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--downloads", required=True, type=Path)
    ap.add_argument("--date", required=True, help="retrieval date, YYYY-MM-DD")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
        ap.error("--date must be YYYY-MM-DD")
    build(a.downloads, a.date, dbr_sources.CURATION_DIR)
    print("wrote curation/oram.json and two abstract excerpts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
