"""Mendeley Data (via DataCite + Mendeley's public API) and the NIDDK Central Repository (listed, never opened).

Known answers come from responses saved in tests/fixtures/real, all captured 2026-12-05:
  * mendeley_dataset_9z7ncwvxnz_real.json: https://data.mendeley.com/public-api/datasets/9z7ncwvxnz
  * datacite_mendeley_euglycemic_clamp_real.json: https://api.datacite.org/dois?query="euglycemic clamp"&prefix=10.17632
  * mendeley_9z7ncwvxnz_main_data_for_mendeley.csv: the dataset's own file (CC BY 4.0), 95 rows
  * niddk_studies_selected_real.json: 4 of the 217 studies in the page data of
    https://repository.niddk.nih.gov/search/study/ (RISE Adult, RISE Pediatric, BetaFat, A2ALL), whole `_source`
Where a test needs a condition the real responses do not contain (a non-commercial licence, an embargo, a
"preeclampsia" text) it edits a copy of a real response or builds a small one, and says so.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import requests
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
REAL = Path(__file__).parent / "fixtures" / "real"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R = _load("iem_repos")
T = _load("iem_tables")


def jload(name):
    return json.loads((REAL / name).read_text(encoding="utf-8"))


class FakeResp:
    def __init__(self, obj=None, text=None, bad_json=False):
        self._obj, self._bad = obj, bad_json
        self.text = text if text is not None else json.dumps(obj)
        self.status_code = 200

    def json(self):
        if self._bad:
            raise ValueError("Expecting value: line 1 column 1 (char 0)")
        return self._obj


def sugar():
    return R.parse_mendeley_dataset(jload("mendeley_dataset_9z7ncwvxnz_real.json"))


# --------------------------------------------------------------------------- registration
def test_new_repositories_are_registered():
    assert "mendeley" in R.REPOSITORIES and "niddk" in R.REPOSITORIES
    assert R._NAMES["mendeley"] == "Mendeley Data" and R._NAMES["niddk"] == "NIDDK Central Repository"


# --------------------------------------------------------------------------- Mendeley identifiers
@pytest.mark.parametrize("ref", ["10.17632/9z7ncwvxnz", "10.17632/9z7ncwvxnz.1", "doi:10.17632/9z7ncwvxnz.1",
                                 "https://doi.org/10.17632/9z7ncwvxnz.1", "https://data.mendeley.com/datasets/9z7ncwvxnz/1",
                                 "https://data.mendeley.com/datasets/9z7ncwvxnz", "9z7ncwvxnz", " 9Z7NCWVXNZ "])
def test_mendeley_id_accepts_doi_url_or_bare_id(ref):
    assert R.mendeley_id(ref) == "9z7ncwvxnz"


@pytest.mark.parametrize("bad", ["", "10.5281/zenodo.123", "https://example.com/datasets/9z7ncwvxnz", "../../etc/passwd",
                                 "9z7ncwvxnz/../x", "short"])
def test_mendeley_id_rejects_anything_else(bad):
    with pytest.raises(ValueError):
        R.mendeley_id(bad)


@settings(deadline=None)
@given(st.text(alphabet="0123456789abcdefghijklmnopqrstuvwxyz", min_size=10, max_size=10), st.integers(1, 9))
def test_mendeley_id_round_trips_through_every_form(ident, version):
    for form in (ident, f"10.17632/{ident}", f"10.17632/{ident}.{version}", f"https://doi.org/10.17632/{ident}.{version}",
                 f"https://data.mendeley.com/datasets/{ident}/{version}"):
        assert R.mendeley_id(form) == ident


# --------------------------------------------------------------------------- DataCite discovery
def test_datacite_lists_each_mendeley_dataset_once_in_order():
    assert R.parse_datacite_mendeley(jload("datacite_mendeley_euglycemic_clamp_real.json")) == ["p7m35ys5m9", "9z7ncwvxnz"]


def test_datacite_ignores_other_prefixes_and_malformed_entries():
    obj = {"data": [{"id": "10.5281/zenodo.1"}, {"id": "nonsense"}, {}, {"id": "10.17632/abcdefghij.2"}]}
    assert R.parse_datacite_mendeley(obj) == ["abcdefghij"]
    assert R.parse_datacite_mendeley({}) == []


# --------------------------------------------------------------------------- Mendeley record (SUGAR, 9z7ncwvxnz)
def test_sugar_record_basics():
    r = sugar()
    assert r["repository"] == "Mendeley Data" and r["accession"] == "mendeley:9z7ncwvxnz"
    assert r["title"] == "SUGAR metabolomics dataset"
    assert r["url"] == "https://data.mendeley.com/datasets/9z7ncwvxnz"
    assert r["doi"] == "10.17632/9z7ncwvxnz.1" and r["published"].startswith("2018-04-30")
    assert "95 adults" in r["description"]  # the deposit's own description


def test_sugar_licence_is_cc_by_4_and_open_access():
    r = sugar()
    assert r["access"] == "open"
    assert r["license"]["open"] is True
    assert "CC BY 4.0" in r["license"]["text"]
    assert r["license"]["url"] == "http://creativecommons.org/licenses/by/4.0"


def test_sugar_only_data_tables_are_downloadable():
    r = sugar()
    names = [f["name"] for f in R.downloadable_files(r)]
    assert "main_data_for_mendeley.csv" in names and "clamp_plasma_data_for_mendeley.csv" in names
    assert not any(n.lower().endswith((".r", ".png", ".tiff")) for n in names)
    main = next(f for f in r["files"] if f["name"] == "main_data_for_mendeley.csv")
    assert main["size"] == 3082 and main["ext"] == "csv"
    assert main["url"].startswith("https://data.mendeley.com/public-files/datasets/9z7ncwvxnz/files/")
    assert main["sha256"] == "fa3fa78e6baad04156d35f2737db99ba13df76a24fe05225821973d3c052cb6c"  # as listed by Mendeley


def test_files_sharing_a_name_in_different_folders_get_distinct_names():
    """The deposit holds data_original.csv and data_processed.csv in several folders; none may overwrite another."""
    names = [f["name"] for f in sugar()["files"]]
    assert len(names) == len(set(names))
    assert sum(n.startswith("data_original") for n in names) >= 2


def test_non_commercial_licence_is_never_downloadable():
    """Edited copy of the real response: the licence block is replaced by CC BY-NC 3.0 (as on p7m35ys5m9)."""
    obj = copy.deepcopy(jload("mendeley_dataset_9z7ncwvxnz_real.json"))
    obj["data_licence"].update({"short_name": "CC BY-NC 3.0", "url": "http://creativecommons.org/licenses/by-nc/3.0",
                                "full_name": "Creative Commons Attribution Non Commercial 3.0 Unported"})
    r = R.parse_mendeley_dataset(obj)
    assert r["license"]["open"] is False and R.downloadable_files(r) == []


@pytest.mark.parametrize("edit", [{"confidential": True}, {"available": False}, {"embargo_date": "2099-01-01"}])
def test_confidential_unavailable_or_embargoed_is_not_open(edit):
    """Edited copies of the real response; Mendeley's own fields mark these states."""
    obj = copy.deepcopy(jload("mendeley_dataset_9z7ncwvxnz_real.json"))
    obj.update(edit)
    r = R.parse_mendeley_dataset(obj)
    assert r["access"] != "open" and R.downloadable_files(r) == []


def test_missing_licence_block_is_not_open():
    obj = copy.deepcopy(jload("mendeley_dataset_9z7ncwvxnz_real.json"))
    obj.pop("data_licence")
    r = R.parse_mendeley_dataset(obj)
    assert r["license"]["open"] is False and R.downloadable_files(r) == []


# --------------------------------------------------------------------------- NIDDK Central Repository
def niddk_hits():
    return jload("niddk_studies_selected_real.json")


def test_niddk_lists_clamp_studies_as_access_by_application_with_study_page_links():
    recs = R.parse_niddk_studies(niddk_hits())
    by = {r["accession"]: r for r in recs}
    assert set(by) == {"niddk:268", "niddk:269", "niddk:270"}  # A2ALL (liver transplantation) matches nothing
    rise = by["niddk:268"]
    assert rise["repository"] == "NIDDK Central Repository" and rise["title"].startswith("Restoring Insulin Secretion")
    assert rise["url"] == "https://repository.niddk.nih.gov/study/268/"
    assert rise["access"] == "request" and rise["files"] == [] and R.downloadable_files(rise) == []
    assert "application" in rise["access_note"].lower() and "not downloaded" in rise["access_note"].lower()
    assert rise["acronym"] == "RISE Adult Medication"


def test_niddk_clamp_stated_vs_only_insulin_sensitivity_keywords():
    by = {r["accession"]: r for r in R.parse_niddk_studies(niddk_hits())}
    assert by["niddk:268"]["clamp_stated"] is True
    assert "clamp" in by["niddk:268"]["match_evidence"].lower()
    for k in ("niddk:269", "niddk:270"):
        assert by[k]["clamp_stated"] is False
        assert "not stated" in by[k]["description"].lower()  # never presented as a confirmed clamp study
    # clamp-stated studies come first
    assert R.parse_niddk_studies(niddk_hits())[0]["accession"] == "niddk:268"


def test_niddk_never_calls_a_study_euglycemic_unless_its_entry_says_so():
    for r in R.parse_niddk_studies(niddk_hits()):
        assert r["euglycemic_stated"] is False
        assert "euglycemic" not in r["description"].lower()


def test_niddk_preeclampsia_is_not_a_clamp():
    """Constructed entry: 'preeclampsia' contains the letters 'clamp'; a word match must not fire on it."""
    hit = {"_id": "140", "_source": {"slug": "life_moms", "acronym": "LIFE-Moms", "name": "Lifestyle Interventions for Expectant Moms",
                                     "has_data": "Data Available for Request", "study_population_size": "933",
                                     "main_outcome_measures": "gestational diabetes, preeclampsia, preterm delivery"}}
    assert R.parse_niddk_studies([hit]) == []


def test_niddk_euglycemic_or_hyperinsulinemic_wording_counts_as_clamp_stated():
    """Constructed entry for the wording check only."""
    hit = {"_id": "1", "_source": {"slug": "x", "acronym": "X", "name": "Study X", "has_data": "Data Available for Request",
                                   "general_description": "Insulin sensitivity was measured by a hyperinsulinemic-euglycemic clamp."}}
    (r,) = R.parse_niddk_studies([hit])
    assert r["clamp_stated"] is True and r["euglycemic_stated"] is True


def test_niddk_handles_missing_or_odd_fields():
    assert R.parse_niddk_studies([]) == []
    assert R.parse_niddk_studies([{"_id": "9"}, {"_source": None}, {"_id": "8", "_source": {"name": None}}]) == []


def page_html(hits, total):
    data = {"props": {"pageProps": {"searchResults": {"hits": {"total": {"value": total}, "hits": hits}}}}}
    return f'<html><body><script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script></body></html>'


def test_niddk_page_reader_extracts_hits_and_total():
    hits, total = R.parse_niddk_page(page_html(niddk_hits(), 217))
    assert [h["_id"] for h in hits] == ["27", "270", "268", "269"] and total == 217


def test_niddk_page_reader_rejects_a_page_without_page_data():
    with pytest.raises(ValueError):
        R.parse_niddk_page("<html>maintenance</html>")


def test_niddk_client_reads_every_page_once_and_filters(monkeypatch):
    """Page data is the only listing the site offers (its text search is client-side), so the client pages through it."""
    c = R.RepoClient(delay=0)
    h = niddk_hits()
    pages = {"1": page_html(h[:2], 4), "2": page_html(h[2:], 4)}
    seen = []

    def fake_get(url, params=None, **kw):
        seen.append((url, dict(params or {})))
        return FakeResp(text=pages.get(str((params or {}).get("page")), page_html([], 4)))

    monkeypatch.setattr(c, "_get", fake_get)
    monkeypatch.setattr(R, "NIDDK_PAGE_SIZE", 2)
    out = c.search("euglycemic clamp", repositories=("niddk",), per_repo=10)
    assert [r["accession"] for r in out["records"]] == ["niddk:268", "niddk:269", "niddk:270"]
    assert [p["page"] for _, p in seen] == [1, 2]
    assert all(u.startswith("https://repository.niddk.nih.gov/") for u, _ in seen)
    n = len(seen)
    c.search("glucose disposal rate", repositories=("niddk",), per_repo=10)  # cached: no new requests
    assert len(seen) == n


def test_niddk_client_respects_the_per_repository_limit(monkeypatch):
    c = R.RepoClient(delay=0)
    monkeypatch.setattr(c, "_get", lambda url, params=None, **kw: FakeResp(text=page_html(niddk_hits(), 4)))
    out = c.search("clamp", repositories=("niddk",), per_repo=1)
    assert [r["accession"] for r in out["records"]] == ["niddk:268"]  # the clamp-stated study survives the cut


# --------------------------------------------------------------------------- Mendeley client
def test_mendeley_client_discovers_by_datacite_then_reads_each_dataset(monkeypatch):
    c = R.RepoClient(delay=0)
    seen = []
    sugar_obj = jload("mendeley_dataset_9z7ncwvxnz_real.json")

    def fake_get(url, params=None, **kw):
        seen.append((url, params))
        if "api.datacite.org" in url:
            return FakeResp(jload("datacite_mendeley_euglycemic_clamp_real.json"))
        if url.endswith("/9z7ncwvxnz"):
            return FakeResp(sugar_obj)
        if url.endswith("/p7m35ys5m9"):
            nc = copy.deepcopy(sugar_obj)
            nc.update({"id": "p7m35ys5m9", "name": "TDCPP calorimetry and euglycemic clamp manuscript"})
            nc["data_licence"].update({"short_name": "CC BY-NC 3.0", "url": "http://creativecommons.org/licenses/by-nc/3.0"})
            return FakeResp(nc)
        raise AssertionError(url)

    monkeypatch.setattr(c, "_get", fake_get)
    out = c.search("euglycemic clamp", repositories=("mendeley",), per_repo=5)
    assert [r["accession"] for r in out["records"]] == ["mendeley:p7m35ys5m9", "mendeley:9z7ncwvxnz"]
    assert [bool(R.downloadable_files(r)) for r in out["records"]] == [False, True]
    dc = next(p for u, p in seen if "datacite" in u)
    assert dc["prefix"] == "10.17632" and dc["query"] == "euglycemic clamp" and dc["resource-type-id"] == "dataset"
    assert out["repositories_searched"] == ["Mendeley Data"]


def test_mendeley_retries_when_the_api_answers_with_an_html_block_page(monkeypatch):
    """Observed 2026-12-05: one request to the public API returned an HTML page; the next returned JSON."""
    c = R.RepoClient(delay=0)
    c.retry_wait = 0
    obj = jload("mendeley_dataset_9z7ncwvxnz_real.json")
    answers = iter([FakeResp(bad_json=True, text="<!DOCTYPE html>"), FakeResp(obj)])
    monkeypatch.setattr(c, "_get", lambda url, params=None, **kw: next(answers))
    assert c.mendeley_dataset("10.17632/9z7ncwvxnz")["accession"] == "mendeley:9z7ncwvxnz"


def test_mendeley_gives_up_after_a_bounded_number_of_tries(monkeypatch):
    c = R.RepoClient(delay=0)
    c.retry_wait = 0
    calls = []
    monkeypatch.setattr(c, "_get", lambda url, params=None, **kw: (calls.append(url), FakeResp(bad_json=True, text="<html>"))[1])
    with pytest.raises(ValueError):
        c.mendeley_dataset("9z7ncwvxnz")
    assert 2 <= len(calls) <= 4


def test_mendeley_failure_is_a_warning_not_a_crash(monkeypatch):
    c = R.RepoClient(delay=0)

    def boom(url, params=None, **kw):
        raise requests.exceptions.ConnectionError("down")

    monkeypatch.setattr(c, "_get", boom)
    out = c.search("clamp", repositories=("mendeley",), per_repo=3)
    assert out["records"] == [] and out["repositories_failed"] == ["Mendeley Data"]
    assert any("Mendeley Data" in w and "not searched" in w for w in out["warnings"])


def test_mendeley_dataset_by_reference_rejects_a_bad_reference_before_any_request(monkeypatch):
    c = R.RepoClient(delay=0)
    monkeypatch.setattr(c, "_get", lambda *a, **k: pytest.fail("no request may be made"))
    with pytest.raises(ValueError):
        c.mendeley_dataset("https://evil.example/datasets/9z7ncwvxnz")


# --------------------------------------------------------------------------- the SUGAR file, assessed
def test_sugar_main_table_is_individual_level_but_has_no_clamp_or_index_variables():
    """Known answers from outside the repo: the deposit's description says 95 adults, and its file listing gives
    main_data_for_mendeley.csv with columns patient, male, white, age, weightscreen, ckd (header read from the file
    as served by Mendeley, 2026-12-05). No glucose, insulin, BMI, lipid or clamp column exists, so no
    index-versus-clamp analysis can use it."""
    data = (REAL / "mendeley_9z7ncwvxnz_main_data_for_mendeley.csv").read_bytes()
    (table,) = T.read_tables("main_data_for_mendeley.csv", data)
    assert table["header"] == ["patient", "male", "white", "age", "weightscreen", "ckd"]
    assert len(table["rows"]) == 95
    base = T.analyse_table(table, (), 3)
    assert base["status"] == "no_mapped_columns" and base["individual_level"] == "no"
    for need in (("bmi", "triglycerides", "hdl_cholesterol", "clamp_outcome"),
                 ("fasting_glucose", "fasting_insulin", "clamp_outcome"), ("clamp_outcome",)):
        res = T.analyse_table(table, need, 3)
        assert res["complete_participants"] == 0 and res["status"] == "no_mapped_columns"


# --------------------------------------------------------------------------- NIDDK availability states
def test_niddk_external_data_is_not_called_access_by_application():
    """Real entry, niddk_calerie_real.json (CALERIE, study 361): has_data is 'Data Available Externally' and the data
    sit at AgingResearchBiobank, so the NIDDK-CR application wording would be wrong."""
    (r,) = R.parse_niddk_studies(jload("niddk_calerie_real.json"))
    assert r["accession"] == "niddk:361" and r["access"] == "external"
    assert "AgingResearchBiobank" in r["access_note"] and "not downloaded" in r["access_note"].lower()
    assert "application" not in r["access_note"].lower().replace("makes no application", "")
    assert r["files"] == [] and R.downloadable_files(r) == []


@pytest.mark.parametrize("state,access", [("Data Available for Request", "request"), ("Data Available Externally", "external"),
                                          ("Data Expected", "not_available"), ("Data Not Available", "not_available"),
                                          ("", "not_available"), ("something new", "not_available")])
def test_niddk_availability_maps_to_a_non_open_access_class(state, access):
    """Constructed entry for the mapping only. Nothing NIDDK lists is ever 'open'."""
    hit = {"_id": "5", "_source": {"slug": "x", "name": "Study", "has_data": state, "external_repository_name": "ElsewhereRepo",
                                   "outcome": "insulin sensitivity by clamp"}}
    (r,) = R.parse_niddk_studies([hit])
    assert r["access"] == access and R.downloadable_files(r) == []


# --------------------------------------------------------------------------- transient server errors
def _http_error(code):
    from types import SimpleNamespace
    return requests.exceptions.HTTPError(f"{code} Server Error", response=SimpleNamespace(status_code=code))


def test_mendeley_retries_a_502_then_succeeds(monkeypatch):
    """Observed 2026-12-05: data.mendeley.com answered 502 Bad Gateway to the same dataset URL that answered 200 minutes
    earlier and later."""
    c = R.RepoClient(delay=0)
    c.retry_wait = 0
    obj = jload("mendeley_dataset_9z7ncwvxnz_real.json")
    answers = iter([_http_error(502), _http_error(503), FakeResp(obj)])

    def fake_get(url, params=None, **kw):
        a = next(answers)
        if isinstance(a, Exception):
            raise a
        return a

    monkeypatch.setattr(c, "_get", fake_get)
    assert c.mendeley_dataset("9z7ncwvxnz")["accession"] == "mendeley:9z7ncwvxnz"


def test_mendeley_gives_up_on_a_persistent_502_after_bounded_tries(monkeypatch):
    c = R.RepoClient(delay=0)
    c.retry_wait = 0
    calls = []

    def fake_get(url, params=None, **kw):
        calls.append(url)
        raise _http_error(502)

    monkeypatch.setattr(c, "_get", fake_get)
    with pytest.raises(requests.exceptions.HTTPError):
        c.mendeley_dataset("9z7ncwvxnz")
    assert len(calls) == R.MENDELEY_TRIES


def test_mendeley_does_not_retry_a_404(monkeypatch):
    c = R.RepoClient(delay=0)
    c.retry_wait = 0
    calls = []

    def fake_get(url, params=None, **kw):
        calls.append(url)
        raise _http_error(404)

    monkeypatch.setattr(c, "_get", fake_get)
    with pytest.raises(requests.exceptions.HTTPError):
        c.mendeley_dataset("9z7ncwvxnz")
    assert len(calls) == 1
