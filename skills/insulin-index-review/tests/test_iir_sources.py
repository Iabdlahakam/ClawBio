"""Tests for iir_sources: parsing saved PubMed / PMC records, query building, and the live client (mocked)."""

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parent.parent / "examples" / "fixtures"


def _xml(pmid):
    return (FIXTURES / f"pubmed_{pmid}.xml").read_text(encoding="utf-8")


def test_parse_pubmed_xml_katz_known_record(sources):
    # PMID 10902785, retrieved from NCBI efetch 2026-12-05
    rec = sources.parse_pubmed_xml(_xml("10902785"))[0]
    assert rec["pmid"] == "10902785"
    assert rec["doi"] == "10.1210/jcem.85.7.6661"
    assert rec["title"].startswith("Quantitative insulin sensitivity check index")
    assert "QUICKI = 1/[log(I(0)) + log(G(0))]" in rec["abstract"]
    assert rec["url"] == "https://pubmed.ncbi.nlm.nih.gov/10902785/"
    assert rec["pmcid"] is None


def test_parse_pubmed_xml_reads_pmcid_when_present(sources):
    rec = sources.parse_pubmed_xml(_xml("26930652"))[0]
    assert rec["pmcid"] == "PMC4773118"


def test_parse_pubmed_xml_keeps_labelled_sections_in_order(sources):
    rec = sources.parse_pubmed_xml(_xml("20526369"))[0]
    assert rec["abstract"].startswith("Insulin resistance is a risk factor")
    assert isinstance(rec["abstract_sections"], list) and rec["abstract_sections"]


def test_parse_pubmed_xml_record_without_abstract_gives_empty_abstract(sources):
    xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID><Article>"
           "<ArticleTitle>Only a title</ArticleTitle></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>")
    rec = sources.parse_pubmed_xml(xml)[0]
    assert rec["abstract"] == "" and rec["title"] == "Only a title"


def test_parse_pubmed_xml_rejects_garbage(sources):
    with pytest.raises(ValueError):
        sources.parse_pubmed_xml("<html>rate limited</html>")


def test_parse_pmc_xml_returns_plain_text_with_the_formula(sources):
    text = sources.parse_pmc_xml((FIXTURES / "pmc_PMC4773118.xml").read_text(encoding="utf-8"))
    assert "HOMA-IR = fasting insulin (μU/mL) × FPG (mmol/L)/22.5" in text
    assert "</" not in text and "<sec" not in text and "<p>" not in text  # no markup (a bare "<" like "P < 0.05" is text)


def test_build_pubmed_queries_default_covers_all_named_indices_and_omics(sources):
    q = sources.build_pubmed_queries(None)
    assert set(q) == {"indices", "omics"}
    for name in ["HOMA", "QUICKI", "Matsuda", "SPISE", "TyG", "METS-IR", "Stumvoll", "Gutt", "OGIS", "Avignon"]:
        assert name in q["indices"]
    assert "clamp" in q["indices"]
    for layer in ["proteomic", "metabolomic", "lipidomic"]:
        assert layer in q["omics"]


def test_build_pubmed_queries_user_question_is_wrapped_not_dropped(sources):
    q = sources.build_pubmed_queries("QUICKI children")
    assert "QUICKI children" in q["indices"]


def test_build_pubmed_queries_blank_question_means_default(sources):
    assert sources.build_pubmed_queries("   ") == sources.build_pubmed_queries(None)


def test_fixture_source_serves_records_and_pmc_text(fixture_source):
    assert fixture_source.record("3899825")["title"].startswith("Homeostasis model assessment")
    assert "22.5" in fixture_source.pmc_text("PMC4773118")
    assert fixture_source.record("999999999") is None
    assert fixture_source.pmc_text("PMC1") is None


def test_fixture_source_search_lists_every_fixture_pmid(fixture_source):
    got = fixture_source.search_pmids(max_papers=100)
    assert "10902785" in got and "37329449" in got
    assert got == sorted(set(got))


def test_live_source_search_and_fetch_use_only_public_text(sources, monkeypatch):
    """The live client sends the literature query and PMIDs, nothing else; the network is mocked here."""
    calls = []

    def fake_get(url, params):
        calls.append((url, dict(params)))
        if url.endswith("esearch.fcgi"):
            return json.dumps({"esearchresult": {"count": "2", "idlist": ["10902785", "10480510"]}})
        return _xml("10902785")

    live = sources.LiveSource()
    monkeypatch.setattr(live, "_get", fake_get)
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    assert live.search_pmids("QUICKI[tiab]", max_papers=2) == ["10902785", "10480510"]
    recs = live.fetch_records(["10902785"])
    assert recs["10902785"]["pmid"] == "10902785"
    sent = json.dumps(calls)
    assert "QUICKI[tiab]" in sent and "10902785" in sent
    assert "@" not in sent  # no email address or contact detail in any request


def test_live_source_clamps_max_papers(sources):
    assert sources.clamp_retmax(0) == 1
    assert sources.clamp_retmax(10_000) == sources.MAX_PAPERS


def test_live_source_bad_search_response_raises(sources, monkeypatch):
    live = sources.LiveSource()
    monkeypatch.setattr(live, "_get", lambda url, params: "<html>blocked</html>")
    with pytest.raises(RuntimeError):
        live.search_pmids("x", max_papers=1)


# ------------------------------------------------------------------ transient failures (found in a live run)
class _Resp:
    def __init__(self, status, text=""):
        self.status_code, self.text = status, text

    def raise_for_status(self):
        import requests
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")


def test_get_retries_transient_http_errors_then_succeeds(sources, monkeypatch):
    calls = []

    def fake_get(url, params=None, headers=None, timeout=None):
        calls.append(url)
        return _Resp(503) if len(calls) < 3 else _Resp(200, "ok-body")

    monkeypatch.setattr(sources.requests, "get", fake_get)
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    assert sources.LiveSource()._get("https://example.org/x", {}) == "ok-body"
    assert len(calls) == 3


def test_get_gives_up_after_a_bounded_number_of_attempts(sources, monkeypatch):
    calls = []
    monkeypatch.setattr(sources.requests, "get", lambda *a, **k: calls.append(1) or _Resp(500))
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    with pytest.raises(Exception):
        sources.LiveSource()._get("https://example.org/x", {})
    assert len(calls) == sources.MAX_ATTEMPTS


def test_get_does_not_retry_a_client_error(sources, monkeypatch):
    calls = []
    monkeypatch.setattr(sources.requests, "get", lambda *a, **k: calls.append(1) or _Resp(404))
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    with pytest.raises(Exception):
        sources.LiveSource()._get("https://example.org/x", {})
    assert len(calls) == 1


def test_pmc_text_failure_is_recorded_with_its_reason_not_swallowed(sources, monkeypatch):
    live = sources.LiveSource()
    monkeypatch.setattr(sources.requests, "get", lambda *a, **k: _Resp(503))
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    assert live.pmc_text("PMC4773118") is None
    assert live.errors and "PMC4773118" in live.errors[0] and "503" in live.errors[0]
