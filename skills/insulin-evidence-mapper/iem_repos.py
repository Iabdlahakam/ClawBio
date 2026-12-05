"""iem_repos.py: search public data repositories beyond GEO, and decide what may be downloaded.

Repositories: Zenodo, Figshare, Dryad (open deposits), dbGaP and BioLINCC (controlled or by-request: listed,
never downloaded), and the supplementary files of PubMed papers (via Europe PMC).

Access rules that hold everywhere in this module:

* Only the public research question is ever sent to a repository.
* A record is downloadable only if its access is open AND its licence is an open one (CC0, CC BY, CC BY-SA,
  ODC-By, ODbL, PDDL). NC and ND licences, missing licences, embargoed, restricted, controlled and by-request
  records are never downloadable.
* dbGaP and BioLINCC records carry no files: getting that data needs an access application, so this skill does
  not touch it.
* A repository that cannot be reached becomes a warning. Nothing is invented to fill its place.

Public surface:
    classify_license, downloadable_files, supplement_record
    parse_dryad_search, parse_dryad_files, parse_figshare_search, parse_figshare_article, parse_zenodo,
    parse_gap_esummary, parse_biolincc_html, parse_europepmc_supplements
    RepoClient.search(...), RepoClient.supplements(...)
"""

from __future__ import annotations

import html
import json
import re
import time
from pathlib import Path
import xml.etree.ElementTree as ET

import requests

_HEADERS = {"User-Agent": "clawbio-insulin-evidence-mapper/0.2"}
_TIMEOUT = 60
REPOSITORIES = ("zenodo", "figshare", "dryad", "dbgap", "biolincc")
_NAMES = {"zenodo": "Zenodo", "figshare": "Figshare", "dryad": "Dryad", "dbgap": "dbGaP", "biolincc": "BioLINCC"}
DATA_EXTENSIONS = {"csv", "tsv", "txt", "xlsx", "zip"}  # legacy .xls cannot be opened by this skill
_XLINK = "{http://www.w3.org/1999/xlink}href"


# --------------------------------------------------------------------------- licences
_CLOSED = re.compile(r"by[-\s]?nc|by[-\s]?nd|non[-\s]?commercial|no[-\s]?deriv", re.I)
_OPEN = re.compile(r"\bcc0\b|cc[-\s]?zero|publicdomain/zero|licenses/by(?:-sa)?/|\bcc[-\s]?by(?:[-\s]?sa)?\b|"
                   r"\bodc[-\s]?by\b|open data commons attribution|\bodbl\b|\bpddl\b|public domain dedication", re.I)


def classify_license(text) -> dict:
    """{"text", "url", "open", "reason"}. NC/ND, absent and unrecognised licences are not open."""
    t = (text or "").strip()
    url = t if t.startswith("http") else ""
    m = re.search(r"https?://\S+", t)
    if m:
        url = m.group(0).rstrip(".,)")
    if not t:
        return {"text": "", "url": "", "open": False, "reason": "no licence stated"}
    if _CLOSED.search(t):
        return {"text": t, "url": url, "open": False, "reason": "licence restricts commercial use or derivatives"}
    if _OPEN.search(t):
        return {"text": t, "url": url, "open": True, "reason": "open licence"}
    return {"text": t, "url": url, "open": False, "reason": "licence not recognised as open"}


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def downloadable_files(rec: dict) -> list[dict]:
    """Files this record allows this skill to fetch: open access, open licence, a data-table extension."""
    if rec.get("access") != "open" or not (rec.get("license") or {}).get("open"):
        return []
    return [f for f in rec.get("files", []) if f.get("ext") in DATA_EXTENSIONS and f.get("url")]


def _rec(repository, accession, title, url, license_text="", access="open", description="", files=None, **extra) -> dict:
    return {"repository": repository, "accession": accession, "title": (title or "").strip(), "url": url,
            "license": classify_license(license_text), "access": access,
            "description": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", description or ""))).strip(),
            "files": files or [], **extra}


# --------------------------------------------------------------------------- Dryad
def parse_dryad_search(obj: dict) -> list[dict]:
    out = []
    for d in (obj.get("_embedded") or {}).get("stash:datasets", []):
        ident = d.get("identifier", "")
        href = ((d.get("_links") or {}).get("stash:version") or {}).get("href")
        out.append(_rec("Dryad", ident, d.get("title"), f"https://datadryad.org/dataset/{ident}", d.get("license"),
                        access="open" if d.get("visibility") == "public" else "restricted",
                        description=d.get("abstract", ""), published=d.get("publicationDate", ""),
                        files_href=f"https://datadryad.org{href}/files" if href else None))
    return out


def parse_dryad_files(obj: dict) -> list[dict]:
    out = []
    for f in (obj.get("_embedded") or {}).get("stash:files", []):
        href = ((f.get("_links") or {}).get("stash:download") or {}).get("href")
        name = f.get("path", "")
        out.append({"name": name, "size": f.get("size"), "ext": _ext(name),
                    "url": f"https://datadryad.org{href}" if href else None, "md5": (f.get("digest") or "")
                    if f.get("digestType") == "md5" else ""})
    return out


# --------------------------------------------------------------------------- Figshare
def parse_figshare_search(arr: list) -> list[dict]:
    out = []
    for a in arr or []:
        r = _rec("Figshare", f"figshare:{a['id']}", a.get("title"), a.get("url_public_html", ""), "",
                 access="open", published=a.get("published_date", ""), doi=a.get("doi", ""),
                 detail_url=f"https://api.figshare.com/v2/articles/{a['id']}", needs_detail=True)
        r["license"]["reason"] = "licence not fetched yet"
        out.append(r)
    return out


def parse_figshare_article(a: dict) -> dict:
    lic = a.get("license") or {}
    files = []
    for f in a.get("files", []):
        if f.get("is_link_only"):
            continue
        files.append({"name": f.get("name", ""), "size": f.get("size"), "ext": _ext(f.get("name", "")),
                      "url": f.get("download_url"), "md5": f.get("computed_md5") or f.get("supplied_md5") or ""})
    public = bool(a.get("is_public")) and not a.get("is_embargoed")
    return _rec("Figshare", f"figshare:{a['id']}", a.get("title"), a.get("url_public_html", ""),
                f"{lic.get('name', '')} {lic.get('url', '')}".strip(), access="open" if public else "restricted",
                description=a.get("description", ""), files=files, published=a.get("published_date", ""),
                doi=a.get("doi", ""))


# --------------------------------------------------------------------------- Zenodo
def parse_zenodo(obj: dict) -> list[dict]:
    out = []
    for h in (obj.get("hits") or {}).get("hits", []):
        md = h.get("metadata") or {}
        lic = (md.get("license") or {}).get("id") or ""
        if not lic and md.get("rights"):
            lic = (md["rights"][0] or {}).get("id", "") or (md["rights"][0] or {}).get("link", "")
        access = md.get("access_right") or ("open" if (h.get("access") or {}).get("files") == "public" else "restricted")
        raw = h.get("files") or []
        if isinstance(raw, dict):
            raw = list((raw.get("entries") or {}).values())
        files = []
        for f in raw:
            name = f.get("key") or f.get("filename") or ""
            links = f.get("links") or {}
            files.append({"name": name, "size": f.get("size"), "ext": _ext(name),
                          "url": links.get("self") or links.get("content"), "md5": (f.get("checksum") or "").replace("md5:", "")})
        out.append(_rec("Zenodo", f"zenodo:{h['id']}", md.get("title"),
                        (h.get("links") or {}).get("self_html") or f"https://zenodo.org/records/{h['id']}", lic,
                        access=access, description=md.get("description", ""), files=files,
                        published=md.get("publication_date", ""), doi=h.get("doi", "")))
    return out


# --------------------------------------------------------------------------- dbGaP (controlled access)
def parse_gap_esummary(obj: dict) -> list[dict]:
    res = obj.get("result", {})
    out = []
    for uid in res.get("uids", []):
        d = res[uid]
        s = d.get("d_study_results") or {}
        if d.get("d_object_type") != "study" or not s.get("d_study_id"):
            continue
        n = str(s.get("d_num_participants_in_subtree", "")).strip()
        mol = [m.get("d_molecular_data_type_name", "") for m in s.get("d_study_molecular_data_type_list", []) or []]
        out.append(_rec("dbGaP", s["d_study_id"], s.get("d_study_name"),
                        f"https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id={s['d_study_id']}", "",
                        access="controlled", description=f"{s.get('d_study_design', '')}; molecular data: {', '.join(mol)}",
                        n_participants=int(n) if n.isdigit() else None, molecular_data_types=mol,
                        access_note="Controlled access: requires a dbGaP data access request. Not downloaded."))
    return out


# --------------------------------------------------------------------------- BioLINCC (by request)
def _cell(row: str, cls: str) -> str:
    m = re.search(rf'<td class="{cls}[^"]*">(.*?)</td>', row, re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip() if m else ""


def parse_biolincc_html(text: str) -> list[dict]:
    out, seen = [], set()
    for row in re.findall(r"<tr data-reqid.*?</tr>", text, re.S):
        m = re.search(r'href="/studies/([^"/]+)/?"', row)
        if not m or m.group(1) in seen:
            continue
        slug = m.group(1)
        seen.add(slug)
        out.append(_rec("BioLINCC", f"biolincc:{slug}", _cell(row, "_name"), f"https://biolincc.nhlbi.nih.gov/studies/{slug}/", "",
                        access="request", description=_cell(row, "_available_resources"), acronym=_cell(row, "_acronym"),
                        collection_type=_cell(row, "_period"),
                        access_note="Data are released on request through BioLINCC. Not downloaded."))
    return out


# --------------------------------------------------------------------------- paper supplements (Europe PMC)
def parse_europepmc_supplements(xml_text: str, pmcid: str) -> dict:
    root = ET.fromstring(xml_text)
    lic_el = root.find(".//license")
    lic_url, lic_txt = "", ""
    if lic_el is not None:
        lic_txt = re.sub(r"\s+", " ", "".join(lic_el.itertext())).strip()
        for el in lic_el.iter():
            if el.get(_XLINK):
                lic_url = el.get(_XLINK)
                break
            if el.tag.endswith("license_ref") and (el.text or "").strip():
                lic_url = el.text.strip()
                break
    seen, files = set(), []
    for sm in root.iter("supplementary-material"):
        for el in sm.iter():
            href = el.get(_XLINK)
            if href and href not in seen:
                seen.add(href)
                files.append({"name": href, "size": None, "ext": _ext(href),
                              "url": f"https://europepmc.org/articles/{pmcid}/bin/{href}", "md5": ""})
    return {"license": classify_license(f"{lic_url} {lic_txt}".strip()), "files": files}


def supplement_record(parsed: dict, pmcid: str, paper_url: str, title: str) -> dict:
    return {"repository": "Paper supplement (Europe PMC)", "accession": f"supplement:{pmcid}", "title": title,
            "url": paper_url, "license": parsed["license"], "access": "open", "description": "",
            "files": parsed["files"], "pmcid": pmcid}


# --------------------------------------------------------------------------- client
class RepoClient:
    """Rate-limited requests to the public repository APIs. Every method sends only the public question."""

    def __init__(self, delay: float = 0.4):
        self.delay = delay
        self._last = 0.0

    def _wait(self):
        wait = self.delay - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        self._last = time.monotonic()

    def _get(self, url, params=None, **kw):
        self._wait()
        r = requests.get(url, params=params, headers=_HEADERS, timeout=_TIMEOUT, **kw)
        r.raise_for_status()
        return r

    def _post(self, url, json=None, **kw):
        self._wait()
        r = requests.post(url, json=json, headers=_HEADERS, timeout=_TIMEOUT, **kw)
        r.raise_for_status()
        return r

    # one method per repository; each returns a list of records and may raise requests errors / ValueError
    def _zenodo(self, q, n):
        return parse_zenodo(self._get("https://zenodo.org/api/records", {"q": q, "type": "dataset", "size": n}).json())

    def _figshare(self, q, n):
        recs = parse_figshare_search(self._post("https://api.figshare.com/v2/articles/search",
                                                {"search_for": q, "item_type": 3, "page_size": n}).json())
        out = []
        for r in recs:
            out.append(parse_figshare_article(self._get(r["detail_url"]).json()))
        return out

    def _dryad(self, q, n):
        recs = parse_dryad_search(self._get("https://datadryad.org/api/v2/search", {"q": q, "per_page": n}).json())
        for r in recs:
            if r.get("files_href"):
                r["files"] = parse_dryad_files(self._get(r["files_href"]).json())
        return recs

    def _dbgap(self, q, n):
        ids = self._get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                        {"db": "gap", "term": q, "retmax": n * 3, "retmode": "json", "tool": "clawbio"}
                        ).json()["esearchresult"]["idlist"]
        if not ids:
            return []
        obj = self._get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                        {"db": "gap", "id": ",".join(ids), "retmode": "json", "tool": "clawbio"}).json()
        return parse_gap_esummary(obj)[:n]

    def _biolincc(self, q, n):
        return parse_biolincc_html(self._get("https://biolincc.nhlbi.nih.gov/studies/", {"q": q}).text)[:n]

    def search(self, question: str, repositories=REPOSITORIES, per_repo: int = 10) -> dict:
        unknown = [r for r in repositories if r not in REPOSITORIES]
        if unknown:
            raise ValueError(f"unknown repository: {', '.join(unknown)} (known: {', '.join(REPOSITORIES)})")
        q = (question or "").strip()
        if not q:
            raise ValueError("The research question must not be blank")
        records, warnings, ok, failed = [], [], [], []
        for key in repositories:
            name = _NAMES[key]
            try:
                recs = getattr(self, f"_{key}")(q, per_repo)
            except (requests.RequestException, ValueError, KeyError) as exc:
                failed.append(name)
                warnings.append(f"{name}: {type(exc).__name__}: {str(exc)[:160]}; this repository was not searched")
                continue
            ok.append(name)
            records.extend(recs)
        return {"query": q, "records": records, "warnings": warnings, "repositories_searched": ok,
                "repositories_failed": failed}

    def supplements(self, papers: list[dict], limit: int = 20) -> dict:
        """Supplementary-file records for PubMed papers that are in PMC. `papers` carry pmid, title, url."""
        records, warnings, skipped = [], [], 0
        for p in papers[:limit]:
            try:
                res = self._get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                                {"query": f"EXT_ID:{p['pmid']} AND SRC:MED", "format": "json", "resultType": "lite"}).json()
                hit = (res.get("resultList") or {}).get("result", [{}])
                pmcid = (hit[0] if hit else {}).get("pmcid")
                if not pmcid:
                    skipped += 1
                    continue
                xml = self._get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML").text
                parsed = parse_europepmc_supplements(xml, pmcid)
            except (requests.RequestException, ValueError, ET.ParseError) as exc:
                warnings.append(f"PMID {p['pmid']}: supplementary files could not be listed ({type(exc).__name__})")
                continue
            if parsed["files"]:
                records.append(supplement_record(parsed, pmcid, p.get("url", ""), p.get("title", "")))
        if skipped:
            warnings.append(f"{skipped} paper(s) are not in PMC; their supplementary files were not checked")
        return {"records": records, "warnings": warnings}


# --------------------------------------------------------------------------- committed synthetic demo
class FixtureRepos:
    """The synthetic demo's repository records (examples/synthetic_demo/repositories.json). Never touches the network."""

    name = "synthetic_fixture"

    def __init__(self, directory):
        self.dir = Path(directory)
        self._fx = json.loads((self.dir / "repositories.json").read_text(encoding="utf-8"))

    @staticmethod
    def _record(r: dict) -> dict:
        extra = {k: v for k, v in r.items() if k not in {"repository", "accession", "title", "url", "license_text",
                                                         "access", "description", "files"}}
        files = []
        for f in r.get("files", []):
            if isinstance(f, str):  # bare file name: lives under supplementary/
                f = {"name": f, "url": f"fixture://supplementary/{f}"}
            files.append({"name": f["name"], "size": None, "ext": f.get("ext") or _ext(f["name"]), "url": f["url"], "md5": ""})
        return _rec(r["repository"], r["accession"], r["title"], r["url"], r.get("license_text", ""), r.get("access", "open"),
                    r.get("description", ""), files, **extra)

    def search(self, question: str, repositories=REPOSITORIES, per_repo: int = 10) -> dict:
        wanted = {_NAMES[k] for k in repositories}
        recs = [self._record(r) for r in self._fx["records"] if r["repository"] in wanted]
        return {"query": question, "records": recs, "warnings": [],
                "repositories_searched": [_NAMES[k] for k in repositories], "repositories_failed": []}

    def supplements(self, papers: list[dict], limit: int = 20) -> dict:
        recs = []
        for p in papers[:limit]:
            s = self._fx["supplements"].get(p["pmid"])
            if s:
                r = self._record({**s, "repository": "Paper supplement (Europe PMC)"})
                r["pmcid"] = s["accession"].split(":", 1)[1]
                recs.append(r)
        return {"records": recs, "warnings": []}


def fixture_fetch(directory):
    """fetch(url, max_bytes) for `fixture://<path>` URLs under `directory`; refuses anything outside it."""
    root = Path(directory).resolve()

    def fetch(url: str, max_bytes: int) -> bytes:
        if not url.startswith("fixture://"):
            raise ValueError("only fixture:// URLs are available offline")
        p = (root / url[len("fixture://"):]).resolve()
        if root not in p.parents or not p.is_file():
            raise ValueError("fixture file not found")
        data = p.read_bytes()
        if len(data) > max_bytes:
            raise ValueError("file exceeds the size limit")
        return data

    return fetch
