"""Repository search (Zenodo, Figshare, Dryad, dbGaP, BioLINCC, Europe PMC supplements): parsers and access rules.

Known answers come from responses saved in tests/fixtures/real (URL and capture date 2026-12-05 in each file or
in the test below). Zenodo could not be captured live (TLS verification failed from the development machine), so
tests/fixtures/zenodo_search_constructed.json is built from Zenodo's documented record shape and says so.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest
import requests
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
FX = Path(__file__).parent / "fixtures"
REAL = FX / "real"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R = _load("iem_repos")


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- licences
@pytest.mark.parametrize("text,open_", [
    ("https://spdx.org/licenses/CC0-1.0.html", True),      # Dryad's licence field for every dataset in the saved search
    ("CC BY 4.0", True), ("https://creativecommons.org/licenses/by/4.0/", True), ("cc-by-4.0", True),
    ("cc-by-sa-4.0", True), ("CC0 1.0 Universal", True), ("Open Data Commons Attribution License (ODC-By)", True),
    ("cc-by-nc-4.0", False), ("CC BY-NC-ND 4.0", False), ("https://creativecommons.org/licenses/by-nd/4.0/", False),
    ("All rights reserved", False), ("", False), (None, False), ("custom terms", False),
])
def test_license_openness_known_answers(text, open_):
    assert R.classify_license(text)["open"] is open_


@settings(max_examples=60, deadline=None)
@given(st.sampled_from(["by-nc", "by-nd", "by-nc-sa", "by-nc-nd"]), st.sampled_from(["", "4.0", "3.0"]))
def test_property_noncommercial_or_noderivative_is_never_open(kind, version):
    assert R.classify_license(f"CC {kind.upper()} {version}")["open"] is False
    assert R.classify_license(f"https://creativecommons.org/licenses/{kind}/{version}/")["open"] is False


# --------------------------------------------------------------------------- Dryad
def test_parse_dryad_search_real():
    recs = R.parse_dryad_search(jload(REAL / "dryad_search_real.json"))
    assert len(recs) == 3
    r = recs[0]
    assert r["repository"] == "Dryad" and r["accession"] == "doi:10.5061/dryad.cjsxksn58"
    assert r["title"].startswith("Novel laboratory index, based on fasting blood parameters")
    assert r["license"]["open"] is True and r["access"] == "open"
    assert r["url"] == "https://datadryad.org/dataset/doi:10.5061/dryad.cjsxksn58"
    assert r["files_href"] == "https://datadryad.org/api/v2/versions/132349/files"


def test_parse_dryad_files_real():
    files = R.parse_dryad_files(jload(REAL / "dryad_files_real.json"))
    assert files[0]["name"] == "Supplementary_material_.docx" and files[0]["size"] == 28748
    assert files[0]["url"] == "https://datadryad.org/api/v2/files/851729/download"


# --------------------------------------------------------------------------- Figshare
def test_parse_figshare_search_real():
    recs = R.parse_figshare_search(jload(REAL / "figshare_search_real.json"))
    assert recs and all(r["repository"] == "Figshare" for r in recs)
    assert recs[0]["accession"] == "figshare:29406336" and recs[0]["title"] == "GRADE summary of findings."


def test_parse_figshare_article_real_gives_license_and_files():
    r = R.parse_figshare_article(jload(REAL / "figshare_article_real.json"))
    assert r["license"]["open"] is True and "CC BY 4.0" in r["license"]["text"]
    assert r["files"][0] == {"name": "Table 5.xls", "size": 9728, "ext": "xls",
                             "url": "https://ndownloader.figshare.com/files/55650198",
                             "md5": "a0096d7b35778655d80dcd66941282be"}
    assert r["access"] == "open"


# --------------------------------------------------------------------------- Zenodo (constructed fixture)
def test_parse_zenodo_open_and_restricted():
    recs = R.parse_zenodo(jload(FX / "zenodo_search_constructed.json"))
    a, b = recs
    assert a["accession"] == "zenodo:1234567" and a["license"]["open"] and a["access"] == "open"
    assert [f["name"] for f in a["files"]] == ["participants.csv", "README.pdf"]
    assert b["access"] == "restricted" and b["license"]["open"] is False


# --------------------------------------------------------------------------- dbGaP and BioLINCC: controlled access
def test_parse_gap_esummary_keeps_studies_only_and_marks_them_controlled():
    recs = R.parse_gap_esummary(jload(REAL / "gap_esummary_real.json"))
    accs = [r["accession"] for r in recs]
    assert "phs000090.v4.p1" in accs and "phs000007.v30.p11" in accs
    first = recs[0]
    assert first["access"] == "controlled" and first["files"] == [] and first["license"]["open"] is False
    assert first["n_participants"] == 12771
    assert first["url"].startswith("https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs000090")


def test_parse_biolincc_real():
    recs = R.parse_biolincc_html((REAL / "biolincc_studies_real.html").read_text(encoding="utf-8"))
    assert len(recs) == 4
    r = recs[0]
    assert r["accession"] == "biolincc:bari2d" and r["acronym"] == "BARI 2D"
    assert r["url"] == "https://biolincc.nhlbi.nih.gov/studies/bari2d/"
    assert r["access"] == "request" and r["files"] == [] and r["license"]["open"] is False


def test_controlled_and_request_access_records_are_never_downloadable():
    for r in R.parse_gap_esummary(jload(REAL / "gap_esummary_real.json")) + \
            R.parse_biolincc_html((REAL / "biolincc_studies_real.html").read_text(encoding="utf-8")):
        assert R.downloadable_files(r) == []


def test_downloadable_needs_open_access_open_licence_and_a_table_file():
    a, b = R.parse_zenodo(jload(FX / "zenodo_search_constructed.json"))
    assert [f["name"] for f in R.downloadable_files(a)] == ["participants.csv"]  # README.pdf is not a data table
    assert R.downloadable_files(b) == []  # restricted and NC


# --------------------------------------------------------------------------- Europe PMC supplementary files
def test_parse_europepmc_supplements_real():
    xml = (REAL / "europepmc_PMC13609776_excerpt.xml").read_text(encoding="utf-8")
    out = R.parse_europepmc_supplements(xml, "PMC13609776")
    assert out["license"]["open"] is True and "creativecommons.org/licenses/by/4.0" in out["license"]["url"]
    assert [f["name"] for f in out["files"]] == ["metabolites-16-00629-s001.zip"]  # listed twice in the XML, kept once
    assert out["files"][0]["url"] == "https://europepmc.org/articles/PMC13609776/bin/metabolites-16-00629-s001.zip"


def test_supplement_without_open_license_is_listed_but_not_downloadable():
    xml = ('<article><supplementary-material><media xmlns:xlink="http://www.w3.org/1999/xlink" '
           'xlink:href="table.xlsx"/></supplementary-material></article>')
    out = R.parse_europepmc_supplements(xml, "PMC1")
    rec = R.supplement_record(out, "PMC1", "https://pubmed.ncbi.nlm.nih.gov/1/", "T")
    assert rec["license"]["open"] is False and R.downloadable_files(rec) == []
    assert [f["name"] for f in rec["files"]] == ["table.xlsx"]


# --------------------------------------------------------------------------- client behaviour
class FakeResp:
    def __init__(self, payload=None, text="", status=200):
        self._p, self.text, self.status_code = payload, text, status
        self.content = text.encode()

    def json(self):
        return self._p

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


def test_one_unreachable_repository_becomes_a_warning_and_the_rest_still_run(monkeypatch):
    c = R.RepoClient(delay=0)
    calls = []

    def fake_get(url, params=None, **kw):
        calls.append((url, params))
        if "zenodo" in url:
            raise requests.exceptions.SSLError("certificate verify failed")
        if "datadryad.org/api/v2/search" in url:
            return FakeResp(jload(REAL / "dryad_search_real.json"))
        if "versions" in url:
            return FakeResp(jload(REAL / "dryad_files_real.json"))
        return FakeResp({"hits": {"hits": []}, "result": {"uids": []}, "esearchresult": {"idlist": []}}, text="<html></html>")

    monkeypatch.setattr(c, "_get", fake_get)
    monkeypatch.setattr(c, "_post", lambda url, json=None, **kw: FakeResp([]))
    out = c.search("insulin resistance clamp", repositories=("zenodo", "dryad"), per_repo=3)
    assert any("Zenodo" in w and "not searched" in w for w in out["warnings"])
    assert [r["repository"] for r in out["records"]] == ["Dryad"] * 3
    assert out["repositories_searched"] == ["Dryad"] and out["repositories_failed"] == ["Zenodo"]


def test_only_the_public_query_is_sent(monkeypatch):
    c = R.RepoClient(delay=0)
    seen = []
    monkeypatch.setattr(c, "_get", lambda url, params=None, **kw: (seen.append((url, params)), FakeResp({"hits": {"hits": []}}))[1])
    monkeypatch.setattr(c, "_post", lambda url, json=None, **kw: (seen.append((url, json)), FakeResp([]))[1])
    c.search("insulin clamp muscle", repositories=("zenodo", "figshare"), per_repo=2)
    blob = json.dumps(seen)
    assert "insulin clamp muscle" in blob and "@" not in blob and "/Users/" not in blob


def test_unknown_repository_is_an_error():
    with pytest.raises(ValueError):
        R.RepoClient(delay=0).search("q", repositories=("nope",))


# --------------------------------------------------------------------------- committed synthetic demo source
DEMO = SKILL_DIR / "examples" / "synthetic_demo"


def test_fixture_repos_cover_every_access_class_and_filter_by_repository():
    src = R.FixtureRepos(DEMO)
    out = src.search("SYNTHETIC DEMO", repositories=R.REPOSITORIES)
    by = {r["repository"]: r for r in out["records"]}
    assert set(by) == {"Zenodo", "Dryad", "Figshare", "dbGaP", "BioLINCC", "Mendeley Data", "NIDDK Central Repository"}
    assert by["Zenodo"]["license"]["open"] and by["Figshare"]["license"]["open"] is False
    assert by["dbGaP"]["access"] == "controlled" and by["BioLINCC"]["access"] == "request"
    only = src.search("SYNTHETIC DEMO", repositories=("dryad",))
    assert [r["repository"] for r in only["records"]] == ["Dryad"] and only["repositories_searched"] == ["Dryad"]


def test_fixture_supplements_and_fetch_never_leave_the_fixture_directory():
    src = R.FixtureRepos(DEMO)
    sup = src.supplements([{"pmid": "SYNTH-P1", "title": "t", "url": "u"}, {"pmid": "SYNTH-P2", "title": "t", "url": "u"}])
    assert [r["accession"] for r in sup["records"]] == ["supplement:PMCSYNTH1"]
    fetch = R.fixture_fetch(DEMO)
    assert fetch("fixture://supplementary/SYNTH_zenodo_participants.csv", 10_000).startswith(b"id,BMI")
    with pytest.raises(ValueError):
        fetch("fixture://../../../etc/passwd", 10_000)
    with pytest.raises(ValueError):
        fetch("fixture://supplementary/SYNTH_zenodo_participants.csv", 10)
