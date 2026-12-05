"""iem_sources.py: PubMed and GEO access for the insulin-evidence-mapper skill.

All network I/O lives here, plus parsers for the saved responses the tests use.
Only the public literature query is ever sent; no user, patient or file data.

Public surface:
    build_pubmed_query, clamp_retmax, MAX_PAPERS
    parse_soft, parse_pubmed_xml, parse_gds_esummary, parse_elink
    LiveSource.collect(...) and FixtureSource.collect(...), which return the
    same structure: {"search", "papers", "datasets", "warnings"}.
"""

from __future__ import annotations

import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
GEO_VIEW = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov"
MAX_PAPERS = 100
MAX_SOFT_BYTES = 60 * 1024 * 1024
_TIMEOUT = 60
_HEADERS = {"User-Agent": "clawbio-insulin-evidence-mapper/0.1"}
_PARAMS = {"tool": "clawbio"}
_DELAY = 0.34  # NCBI allows ~3 requests/s without an API key


# --------------------------------------------------------------------------- queries
def build_pubmed_query(question: str) -> str:
    """Wrap a research question so PubMed returns human studies that GEO links to."""
    q = (question or "").strip()
    if not q:
        raise ValueError("The research question must not be blank")
    return f"({q}) AND humans[MeSH Terms] AND pubmed_gds[Filter]"


def clamp_retmax(n: int) -> int:
    return max(1, min(int(n), MAX_PAPERS))


def pubmed_url(pmid: str) -> str:
    return f"{PUBMED}/{pmid}/"


def geo_url(acc: str) -> str:
    return f"{GEO_VIEW}?acc={acc}"


def soft_url(acc: str) -> str:
    return f"{GEO_VIEW}?acc={acc}&targ=all&form=text&view=brief"


# --------------------------------------------------------------------------- parsers
_SERIES_LIST_FIELDS = {
    "Series_summary": "summary", "Series_overall_design": "overall_design",
    "Series_pubmed_id": "pubmed_ids", "Series_type": "types",
    "Series_supplementary_file": "supplementary_files", "Series_platform_id": "platform_ids",
}
_PROTOCOL_FIELDS = ("Sample_treatment_protocol_ch1", "Sample_growth_protocol_ch1",
                    "Sample_extract_protocol_ch1", "Sample_data_processing")


def parse_soft(text: str) -> dict:
    """Parse a GEO SOFT 'brief' record into {"series": {...}, "samples": [...]}.

    Lines starting with '#' are ignored so saved excerpts can carry a header.
    Repeated attributes (characteristics, summary lines) are kept in order.
    """
    series: dict = {"accession": "", "title": "", "summary": [], "overall_design": [], "pubmed_ids": [],
                    "types": [], "supplementary_files": [], "platform_ids": []}
    samples: list[dict] = []
    cur: dict | None = None
    in_series = False
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("^"):
            kind, _, val = line[1:].partition(" = ")
            in_series = kind == "SERIES"
            cur = None
            if in_series:
                series["accession"] = val.strip()
            elif kind == "SAMPLE":
                cur = {"accession": val.strip(), "title": "", "source_name": "", "organism": "",
                       "characteristics": [], "description": "", "protocols": [],
                       "library_strategy": "", "series_ids": [], "platform_id": ""}
                samples.append(cur)
            continue
        if not line.startswith("!"):
            continue
        key, _, val = line[1:].partition(" = ")
        val = val.strip()
        if in_series:
            if key == "Series_title":
                series["title"] = val
            elif key in _SERIES_LIST_FIELDS and val:
                series[_SERIES_LIST_FIELDS[key]].append(val)
        elif cur is not None:
            if key == "Sample_title":
                cur["title"] = val
            elif key == "Sample_source_name_ch1":
                cur["source_name"] = val
            elif key == "Sample_organism_ch1":
                cur["organism"] = val
            elif key == "Sample_description":
                cur["description"] = (cur["description"] + " " + val).strip()
            elif key == "Sample_library_strategy":
                cur["library_strategy"] = val
            elif key == "Sample_platform_id":
                cur["platform_id"] = val
            elif key == "Sample_series_id":
                cur["series_ids"].append(val)
            elif key == "Sample_characteristics_ch1":
                k, sep, v = val.partition(":")
                cur["characteristics"].append((k.strip(), v.strip()) if sep else ("unlabelled", val))
            elif key in _PROTOCOL_FIELDS and val:
                cur["protocols"].append(val)
    return {"series": series, "samples": samples}


def parse_pubmed_xml(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    out = []
    for art in root.iter("PubmedArticle"):
        pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
        title = "".join(art.find(".//ArticleTitle").itertext()).strip() if art.find(".//ArticleTitle") is not None else ""
        parts = []
        for ab in art.findall(".//Abstract/AbstractText"):
            txt = "".join(ab.itertext()).strip()
            label = ab.get("Label")
            parts.append(f"{label}: {txt}" if label else txt)
        year = art.findtext(".//Journal/JournalIssue/PubDate/Year") or ""
        doi = ""
        for aid in art.findall(".//ArticleIdList/ArticleId"):
            if aid.get("IdType") == "doi":
                doi = (aid.text or "").strip()
        out.append({"pmid": pmid, "title": title, "abstract": " ".join(parts),
                    "journal": (art.findtext(".//Journal/Title") or "").strip(), "year": year,
                    "doi": doi, "url": pubmed_url(pmid)})
    return out


def parse_gds_esummary(obj: dict) -> dict[str, dict]:
    """Map GEO series accession -> record. GDS records are re-keyed to their GSE."""
    res = obj.get("result", {})
    recs: dict[str, dict] = {}
    for uid in res.get("uids", []):
        d = res[uid]
        etype = d.get("entrytype")
        if etype == "GSE":
            acc = d.get("accession", "")
        elif etype == "GDS" and d.get("gse"):
            acc = f"GSE{d['gse']}"
        else:
            continue
        rec = {"uid": uid, "accession": acc, "entrytype": etype, "title": d.get("title", ""),
               "summary": d.get("summary", ""), "taxon": d.get("taxon", ""), "gdstype": d.get("gdstype", ""),
               "n_samples": int(d.get("n_samples") or 0), "pubmedids": [str(p) for p in d.get("pubmedids", [])],
               "suppfile": d.get("suppfile", ""), "ftplink": d.get("ftplink", ""), "gpl": str(d.get("gpl", "") or "")}
        if etype == "GDS":
            rec["via_gds"] = d.get("accession")
        rec["uids"] = [uid]
        if acc in recs:  # a series can arrive as its GSE record and as curated GDS records
            rec["uids"] = recs[acc]["uids"] + [uid]
        if acc not in recs or etype == "GSE":
            recs[acc] = rec
        else:
            recs[acc]["uids"] = rec["uids"]
    return recs


def parse_elink(obj: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for ls in obj.get("linksets", []):
        for pmid in ls.get("ids", []):
            uids = out.setdefault(str(pmid), [])
            for db in ls.get("linksetdbs", []):
                if db.get("linkname") == "pubmed_gds":
                    uids.extend(str(u) for u in db.get("links", []))
    return out


# --------------------------------------------------------------------------- shared assembly
def _assemble(search: dict, papers: list[dict], links: dict[str, list[str]], records: dict[str, dict],
              soft_loader, warnings: list[str], max_datasets: int) -> dict:
    uid_to_acc = {u: a for a, r in records.items() for u in (r.get("uids") or [r.get("uid")]) if u}
    wanted: list[str] = []
    for p in papers:
        accs = []
        for uid in links.get(p["pmid"], []):
            acc = uid_to_acc.get(uid)
            if acc and acc not in accs:
                accs.append(acc)
            elif not acc:
                warnings.append(f"PMID {p['pmid']}: GEO record {uid} is not a series (GSE/GDS) and was skipped")
        p["datasets"] = accs
        p["n_linked_datasets"] = len(accs)
        for a in accs:
            if a not in wanted:
                wanted.append(a)
    if len(wanted) > max_datasets:
        warnings.append(f"{len(wanted)} datasets linked; inspected the first {max_datasets} (raise --max-datasets)")
        wanted = wanted[:max_datasets]
    datasets = {}
    for acc in wanted:
        rec = records[acc]
        soft = soft_loader(acc)
        if soft is None:
            warnings.append(f"{acc}: sample annotations could not be downloaded; assessed from the GEO summary only")
        datasets[acc] = {"accession": acc, "url": geo_url(acc), "soft_url": soft_url(acc) if soft else None,
                         "gds": rec, "series": (soft or {}).get("series", {}), "samples": (soft or {}).get("samples", []),
                         "soft_status": "downloaded" if soft else "unavailable"}
    return {"search": search, "papers": papers, "datasets": datasets, "warnings": warnings}


# --------------------------------------------------------------------------- live source
class LiveSource:
    """NCBI E-utilities (PubMed, GEO DataSets) and the GEO accession viewer."""

    name = "live"

    def __init__(self):
        self._last = 0.0

    def _get(self, url, params=None):
        wait = _DELAY - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()
        r = requests.get(url, params=params, headers=_HEADERS, timeout=_TIMEOUT)
        r.raise_for_status()
        return r

    def _eutil(self, name, params):
        return self._get(f"{EUTILS}/{name}.fcgi", {**_PARAMS, **params})

    def search_pubmed(self, pubmed_query: str, retmax: int):
        r = self._eutil("esearch", {"db": "pubmed", "term": pubmed_query, "retmax": retmax,
                                    "retmode": "json", "sort": "relevance"}).json()["esearchresult"]
        return [str(i) for i in r.get("idlist", [])], int(r.get("count", 0))

    def fetch_papers(self, pmids):
        out = []
        for i in range(0, len(pmids), 100):
            r = self._eutil("efetch", {"db": "pubmed", "id": ",".join(pmids[i:i + 100]), "retmode": "xml"})
            out.extend(parse_pubmed_xml(r.text))
        return out

    def link_gds(self, pmids):
        out: dict[str, list[str]] = {}
        for i in range(0, len(pmids), 100):
            params = [("dbfrom", "pubmed"), ("db", "gds"), ("linkname", "pubmed_gds"), ("retmode", "json"),
                      ("tool", "clawbio")] + [("id", p) for p in pmids[i:i + 100]]
            out.update(parse_elink(self._get(f"{EUTILS}/elink.fcgi", params).json()))
        return out

    def gds_records(self, uids):
        recs: dict[str, dict] = {}
        uids = list(dict.fromkeys(uids))
        for i in range(0, len(uids), 100):
            r = self._eutil("esummary", {"db": "gds", "id": ",".join(uids[i:i + 100]), "retmode": "json"})
            for acc, rec in parse_gds_esummary(r.json()).items():
                merged = list(dict.fromkeys(recs.get(acc, {}).get("uids", []) + rec["uids"]))
                if acc not in recs or rec["entrytype"] == "GSE":
                    recs[acc] = rec
                recs[acc]["uids"] = merged
        return recs

    def fetch_soft(self, acc):
        try:
            r = self._get(GEO_VIEW, {"acc": acc, "targ": "all", "form": "text", "view": "brief"})
        except requests.RequestException:
            return None
        if len(r.content) > MAX_SOFT_BYTES:
            return None
        return parse_soft(r.text)

    def collect(self, question: str, retmax: int, max_datasets: int) -> dict:
        q = build_pubmed_query(question)
        warnings: list[str] = []
        pmids, total = self.search_pubmed(q, clamp_retmax(retmax))
        papers = self.fetch_papers(pmids) if pmids else []
        links = self.link_gds([p["pmid"] for p in papers]) if papers else {}
        uids = [u for v in links.values() for u in v]
        records = self.gds_records(uids) if uids else {}
        search = {"query": question, "pubmed_query": q, "pubmed_total_matches": total, "retrieved": len(papers),
                  "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "source": "live",
                  "filters": ["humans[MeSH Terms]", "pubmed_gds[Filter]"]}
        return _assemble(search, papers, links, records, self.fetch_soft, warnings, max_datasets)


# --------------------------------------------------------------------------- synthetic fixture source
class FixtureSource:
    """Reads the committed synthetic demo (examples/synthetic_demo). Never touches the network."""

    name = "synthetic_fixture"

    def __init__(self, directory: Path):
        self.dir = Path(directory)

    def collect(self, question: str, retmax: int, max_datasets: int) -> dict:
        fx = json.loads((self.dir / "synthetic_fixture.json").read_text(encoding="utf-8"))
        warnings: list[str] = []
        papers = []
        for p in fx["papers"]:
            papers.append({k: v for k, v in p.items() if k != "datasets"} | {"url": p["url"]})
        links = {p["pmid"]: [fx["datasets"][a]["gds"]["uid"] for a in p["datasets"]] for p in fx["papers"]}
        records = {a: d["gds"] for a, d in fx["datasets"].items()}

        def loader(acc):
            f = self.dir / "soft" / f"{acc}.soft.txt"
            return parse_soft(f.read_text(encoding="utf-8")) if f.exists() else None

        search = {"query": question, "pubmed_query": "(synthetic demo; no PubMed query was run)",
                  "pubmed_total_matches": len(papers), "retrieved": len(papers),
                  "retrieved_at": fx["captured"], "source": "synthetic_fixture", "filters": []}
        out = _assemble(search, papers, links, records, loader, warnings, max_datasets)
        for acc, d in out["datasets"].items():  # point links at the committed files, not at live pages
            rel = f"skills/insulin-evidence-mapper/examples/synthetic_demo/soft/{acc}.soft.txt"
            d["url"] = rel if (self.dir / "soft" / f"{acc}.soft.txt").exists() else \
                "skills/insulin-evidence-mapper/examples/synthetic_demo/synthetic_fixture.json"
            d["soft_url"] = rel if d["samples"] or d["series"] else None
        return out
