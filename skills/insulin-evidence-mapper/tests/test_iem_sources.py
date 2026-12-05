"""Tests for iem_sources against real saved PubMed/GEO responses (no network).

Fixtures in tests/fixtures/real were captured 2026-12-05 from NCBI E-utilities
and the GEO accession viewer (URLs in each file / below). Expected values were
read from those responses by hand or follow from the request that produced them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

import iem_sources as S  # noqa: E402

REAL = Path(__file__).parent / "fixtures" / "real"


def test_parse_soft_series_and_samples_gse13070():
    rec = S.parse_soft((REAL / "GSE13070_excerpt.soft").read_text(encoding="utf-8"))
    ser = rec["series"]
    assert ser["accession"] == "GSE13070"
    assert ser["title"] == "Human Insulin Resistance and Thiazolidinedione-Mediated Insulin Sensitization"
    assert ser["pubmed_ids"] == ["19841271"]
    assert any("hyperinsulinemic-euglycemic clamp" in t for t in ser["overall_design"])
    assert len(rec["samples"]) == 12
    s0 = rec["samples"][0]
    assert s0["accession"].startswith("GSM") and s0["organism"] == "Homo sapiens"
    keys = {k for k, _ in s0["characteristics"]}
    assert {"tissue", "subject", "clamp status", "insulin resistance"} <= keys
    assert ("subject", "1") in [tuple(c) for c in s0["characteristics"]]


def test_parse_soft_ignores_comment_lines_and_repeated_keys():
    text = "# comment\n^SERIES = GSEZ\n!Series_title = T\n!Series_summary = a\n!Series_summary = b\n" \
           "^SAMPLE = GSM1\n!Sample_characteristics_ch1 = k: v: w\n!Sample_characteristics_ch1 = k: x\n"
    rec = S.parse_soft(text)
    assert rec["series"]["summary"] == ["a", "b"]
    assert [tuple(c) for c in rec["samples"][0]["characteristics"]] == [("k", "v: w"), ("k", "x")]


def test_parse_pubmed_xml_real_efetch():
    papers = {p["pmid"]: p for p in S.parse_pubmed_xml((REAL / "efetch_real.xml").read_text(encoding="utf-8"))}
    assert set(papers) == {"19841271", "33888596", "20739510", "35136059"}  # the four PMIDs requested
    assert papers["33888596"]["title"].startswith("Nicotinamide mononucleotide increases muscle insulin sensitivity")
    assert papers["33888596"]["abstract"]
    assert papers["33888596"]["url"] == "https://pubmed.ncbi.nlm.nih.gov/33888596/"


def test_parse_gds_esummary_real():
    recs = S.parse_gds_esummary(json.loads((REAL / "gds_esummary_real.json").read_text()))
    assert recs["GSE159527"]["taxon"] == "Mus musculus"
    assert recs["GSE159527"]["n_samples"] == 37
    assert recs["GSE159527"]["pubmedids"] == ["35136059"]
    assert recs["GSE13070"]["taxon"] == "Homo sapiens"


def test_parse_elink_real():
    links = S.parse_elink(json.loads((REAL / "elink_real.json").read_text()))
    assert links["19841271"] == ["200013070"]
    assert "200161721" in links["20739510"]


def test_gds_uid_to_series_accession_maps_gds_records_to_their_gse():
    recs = S.parse_gds_esummary({"result": {"uids": ["1"], "1": {
        "accession": "GDS3678", "entrytype": "GDS", "gse": "14954", "taxon": "Homo sapiens",
        "n_samples": 40, "pubmedids": ["19828712"], "title": "t", "summary": "s"}}})
    assert "GSE14954" in recs and recs["GSE14954"]["accession"] == "GSE14954"


def test_pubmed_query_requires_humans_and_a_geo_link_and_is_bounded():
    q = S.build_pubmed_query("insulin resistance clamp")
    assert "humans[MeSH Terms]" in q and "pubmed_gds[Filter]" in q and "insulin resistance clamp" in q
    with pytest.raises(ValueError):
        S.build_pubmed_query("   ")
    assert S.clamp_retmax(10_000) == S.MAX_PAPERS and S.clamp_retmax(0) == 1


def test_live_source_sends_only_the_public_query(monkeypatch):
    seen = []

    def fake_get(url, params=None, headers=None, timeout=None):
        seen.append((url, dict(params or {}), dict(headers or {})))
        r = MagicMock(); r.raise_for_status = lambda: None
        r.json = lambda: {"esearchresult": {"idlist": ["1"], "count": "1"}}
        return r

    monkeypatch.setattr(S.requests, "get", fake_get)
    monkeypatch.setattr(S.time, "sleep", lambda *_: None)
    src = S.LiveSource()
    assert src.search_pubmed("insulin resistance clamp", 5) == (["1"], 1)
    url, params, headers = seen[0]
    assert url.startswith("https://eutils.ncbi.nlm.nih.gov/")
    flat = json.dumps([params, headers])
    assert "@" not in flat.replace("hello@clawbio.ai", "")  # no user e-mail or name is sent
    assert "gmail" not in flat.lower()


def test_every_uid_of_a_series_resolves_so_gds_links_do_not_warn():
    """Live run 2026-12-05: PMID 18716044 links GSE9103 (GEO uid 200009103) and its curated
    GDS3182 (uid 3182). Both uids are the same series; neither may be reported as 'not a series'."""
    esum = {"result": {"uids": ["200009103", "3182"], "200009103": {
        "accession": "GSE9103", "entrytype": "GSE", "taxon": "Homo sapiens", "n_samples": 40,
        "pubmedids": ["18716044"], "title": "t", "summary": "s"}, "3182": {
        "accession": "GDS3182", "entrytype": "GDS", "gse": "9103", "taxon": "Homo sapiens", "n_samples": 37,
        "pubmedids": ["18716044"], "title": "t", "summary": "s"}}}
    recs = S.parse_gds_esummary(esum)
    assert set(recs["GSE9103"]["uids"]) == {"200009103", "3182"}
    papers = [{"pmid": "18716044", "title": "x", "abstract": "", "url": "u"}]
    warnings: list[str] = []
    out = S._assemble({"query": "q"}, papers, {"18716044": ["200009103", "3182"]}, recs, lambda a: None, warnings, 10)
    assert out["papers"][0]["datasets"] == ["GSE9103"]
    assert not [w for w in warnings if "not a series" in w]
