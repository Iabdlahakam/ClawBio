"""iir_sources.py: PubMed / PMC access for the insulin-index-review skill.

All network I/O lives here, plus parsers for saved records (the tests and --demo use those).
Only the literature query and PMIDs / PMC ids are ever sent; no user, patient or file data, and no contact detail.

Public surface:
    build_pubmed_queries, clamp_retmax, MAX_PAPERS, pubmed_url, pmc_url
    parse_pubmed_xml, parse_pmc_xml
    LiveSource (search_pmids, fetch_records, pmc_text) and FixtureSource (same, plus record)
"""

from __future__ import annotations

import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
EUROPEPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov"
PMC = "https://pmc.ncbi.nlm.nih.gov/articles"
MAX_PAPERS = 100
_TIMEOUT = 60
_HEADERS = {"User-Agent": "clawbio-insulin-index-review/0.1"}
_DELAY = 0.34  # NCBI allows about 3 requests per second without an API key
MAX_ATTEMPTS = 3  # tries per request for transient failures (HTTP 429 and 5xx, timeouts, dropped connections)
_RETRY_STATUS = {429, 500, 502, 503, 504}

INDEX_TERMS = ["HOMA", "QUICKI", "Matsuda", "SPISE", "TyG", "METS-IR", "Stumvoll", "Gutt", "OGIS", "Avignon",
               "TG/HDL"]


def pubmed_url(pmid: str) -> str:
    return f"{PUBMED}/{pmid}/"


def pmc_url(pmcid: str) -> str:
    return f"{PMC}/{pmcid}/"


def clamp_retmax(n: int) -> int:
    return max(1, min(int(n), MAX_PAPERS))


def build_pubmed_queries(question: str | None) -> dict[str, str]:
    """The two PubMed queries a run sends: surrogate indices vs the clamp, and omics markers.

    A blank question means the default review. A non-blank question narrows the index query only.
    """
    q = (question or "").strip()
    names = " OR ".join(f'"{t}"[tiab]' for t in INDEX_TERMS)
    core = (f'(clamp[tiab] AND ("insulin sensitivity"[tiab] OR "insulin resistance"[tiab]) AND '
            f'(surrogate[tiab] OR index[tiab] OR score[tiab] OR {names}) AND humans[MeSH Terms])')
    indices = f"({q}) AND {core}" if q else core
    omics = ('((proteomic*[tiab] OR metabolomic*[tiab] OR lipidomic*[tiab]) AND '
             '(clamp[tiab] OR "incident type 2 diabetes"[tiab] OR "incident diabetes"[tiab] OR "risk of developing diabetes"[tiab]) '
             'AND (insulin[tiab] OR diabetes[tiab]) AND humans[MeSH Terms])')
    return {"indices": indices, "omics": omics}


# --------------------------------------------------------------------------- parsers
def _text(el: ET.Element | None) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def parse_pubmed_xml(xml_text: str) -> list[dict]:
    """Parse an efetch PubMed XML document into records. Raises ValueError if it is not PubMed XML."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"not XML: {exc}") from exc
    if root.tag != "PubmedArticleSet":
        raise ValueError(f"not a PubmedArticleSet (got <{root.tag}>)")
    records = []
    for art in root.findall("PubmedArticle"):
        pmid = _text(art.find("./MedlineCitation/PMID"))
        a = art.find("./MedlineCitation/Article")
        sections = [(ab.get("Label"), _text(ab)) for ab in (a.findall("./Abstract/AbstractText") if a is not None else [])]
        ids = {i.get("IdType"): _text(i) for i in art.findall("./PubmedData/ArticleIdList/ArticleId")}
        year = _text(art.find(".//Journal/JournalIssue/PubDate/Year")) or _text(art.find(".//Journal/JournalIssue/PubDate/MedlineDate"))
        records.append({
            "pmid": pmid,
            "title": _text(a.find("ArticleTitle")) if a is not None else "",
            "abstract_sections": sections,
            "abstract": " ".join(t for _, t in sections),
            "doi": ids.get("doi"),
            "pmcid": ids.get("pmc"),
            "journal": _text(art.find(".//Journal/ISOAbbreviation")) or _text(art.find(".//Journal/Title")),
            "year": year,
            "url": pubmed_url(pmid),
        })
    return records


def parse_pmc_xml(xml_text: str) -> str:
    """Plain text of a PMC full-text XML document (tags removed, whitespace collapsed)."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"not XML: {exc}") from exc
    return re.sub(r"\s+", " ", " ".join(root.itertext())).strip()


# --------------------------------------------------------------------------- sources
class FixtureSource:
    """Serves records saved in a directory: pubmed_<PMID>.xml and pmc_<PMCID>.xml. No network."""

    name = "saved records (examples/fixtures)"

    def __init__(self, directory: Path):
        self.dir = Path(directory)
        self._cache: dict[str, dict | None] = {}

    def record(self, pmid: str) -> dict | None:
        if pmid not in self._cache:
            f = self.dir / f"pubmed_{pmid}.xml"
            self._cache[pmid] = parse_pubmed_xml(f.read_text(encoding="utf-8"))[0] if f.is_file() else None
        return self._cache[pmid]

    def pmc_text(self, pmcid: str) -> str | None:
        f = self.dir / f"pmc_{pmcid}.xml"
        return parse_pmc_xml(f.read_text(encoding="utf-8")) if f.is_file() else None

    def search_pmids(self, query_or_max=None, max_papers: int | None = None) -> list[str]:
        limit = max_papers if max_papers is not None else (query_or_max if isinstance(query_or_max, int) else MAX_PAPERS)
        ids = sorted({p.stem.split("_", 1)[1] for p in self.dir.glob("pubmed_*.xml")})
        return ids[: clamp_retmax(limit)]

    def fetch_records(self, pmids: list[str]) -> dict[str, dict]:
        return {p: r for p in pmids if (r := self.record(p))}


class LiveSource:
    """PubMed E-utilities and Europe PMC. Sends the literature query, PMIDs and PMC ids only."""

    name = "PubMed / Europe PMC"

    def __init__(self):
        self.errors: list[str] = []  # fetch failures that did not stop the run; the CLI reports them as warnings

    def _get(self, url: str, params: dict) -> str:
        """GET with bounded retries on transient failures. A client error (4xx other than 429) is not retried."""
        last: Exception | None = None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            time.sleep(_DELAY * attempt)
            try:
                resp = requests.get(url, params={**params, "tool": "clawbio"}, headers=_HEADERS, timeout=_TIMEOUT)
                if resp.status_code in _RETRY_STATUS:
                    last = requests.HTTPError(f"{resp.status_code} error")
                    continue
                resp.raise_for_status()
                return resp.text
            except (requests.ConnectionError, requests.Timeout) as exc:
                last = exc
        raise requests.RequestException(f"{last} after {MAX_ATTEMPTS} attempts")

    def search_pmids(self, query: str, max_papers: int) -> list[str]:
        body = self._get(f"{EUTILS}/esearch.fcgi", {"db": "pubmed", "term": query, "retmode": "json",
                                                    "retmax": clamp_retmax(max_papers)})
        try:
            return list(json.loads(body)["esearchresult"]["idlist"])
        except (ValueError, KeyError) as exc:
            raise RuntimeError(f"PubMed search returned something other than a result list: {body[:80]!r}") from exc

    def fetch_records(self, pmids: list[str]) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for i in range(0, len(pmids), 50):
            chunk = pmids[i:i + 50]
            body = self._get(f"{EUTILS}/efetch.fcgi", {"db": "pubmed", "id": ",".join(chunk), "retmode": "xml"})
            for rec in parse_pubmed_xml(body):
                out[rec["pmid"]] = rec
        return out

    def pmc_text(self, pmcid: str) -> str | None:
        try:
            return parse_pmc_xml(self._get(f"{EUROPEPMC}/{pmcid}/fullTextXML", {}))
        except (requests.RequestException, ValueError) as exc:
            self.errors.append(f"{pmcid}: could not fetch full text ({exc})")
            return None
