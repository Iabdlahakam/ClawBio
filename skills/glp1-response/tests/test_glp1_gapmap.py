"""The evidence-gap map: one sourced row per curated variant. No test here touches the network: urlopen raises, and PubMed is
replaced by fakes. 'No study found' must carry the exact query string and the date it was run; at most 10 queries in total."""

import copy
import csv
import json
import urllib.request

import pytest
from hypothesis import given, settings, strategies as st

RUN_DATE = "2026-12-05"
ALL = ["rs10305420", "rs1800437", "rs11760106", "rs9357296", "rs6923761", "rs140226575"]


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("a test reached the network")
    monkeypatch.setattr(urllib.request, "urlopen", boom)


def variant(verified, rsid):
    return next(v for v in verified["variants"] if v["rsid"] == rsid)


def rec(pmid="111", title="", abstract="", doi=None):
    return {"pmid": pmid, "title": title, "abstract": abstract, "doi": doi}


QUALIFYING = rec("111", "GLP1R variants and semaglutide response",
                 "Background text. In 120 Saudi participants, rs10305420 carriers lost less body weight on semaglutide. Other text.",
                 doi="10.1000/saudi")


def fake(results=None, records=None):
    """(searcher, fetcher, calls): searcher returns {'count','pmids'} per query; fetcher returns the records asked for."""
    calls = {"search": [], "fetch": []}

    def searcher(q):
        calls["search"].append(q)
        return (results or {}).get(q, {"count": 0, "pmids": []})

    def fetcher(pmids):
        calls["fetch"].append(list(pmids))
        return {p: (records or {})[p] for p in pmids if p in (records or {})}
    return searcher, fetcher, calls


def empty_fixture(gapmap, verified):
    s, f, _ = fake()
    return gapmap.run_searches(verified["variants"], s, f, RUN_DATE)


# --- the query ----------------------------------------------------------------------------------------------------------

def test_query_for_one_variant_is_exact(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    assert q == ('("rs10305420"[tiab] OR GLP1R[tiab] OR Pro7Leu[tiab]) AND '
                 '(Arab*[tiab] OR "Middle East"[tiab] OR "Middle Eastern"[tiab] OR Gulf[tiab] OR Saudi[tiab] OR Emirati[tiab] OR '
                 'Qatari[tiab] OR Kuwaiti[tiab] OR Bahraini[tiab] OR Omani[tiab] OR Yemeni[tiab] OR Iraqi[tiab] OR Jordanian[tiab] OR '
                 'Lebanese[tiab] OR Egyptian[tiab] OR Iranian[tiab]) AND '
                 '(GLP-1[tiab] OR GLP1[tiab] OR semaglutide[tiab] OR tirzepatide[tiab] OR liraglutide[tiab] OR dulaglutide[tiab] OR '
                 'exenatide[tiab] OR "glucagon-like peptide"[tiab])')


def test_each_variant_gets_its_own_query_naming_its_rsid_and_gene(gapmap, verified):
    qs = {v["rsid"]: gapmap.build_query(v) for v in verified["variants"]}
    assert len(set(qs.values())) == 6
    assert "ARRB1[tiab]" in qs["rs140226575"] and "Thr370Met[tiab]" in qs["rs140226575"]
    assert "GIPR[tiab]" in qs["rs1800437"] and '"rs1800437"[tiab]' in qs["rs1800437"]
    assert "Pro7Leu" not in qs["rs11760106"]                                  # an intron variant has no protein change


# --- the budget -----------------------------------------------------------------------------------------------------------

def test_at_most_ten_queries_are_ever_sent(gapmap, verified):
    many = [copy.deepcopy(verified["variants"][0]) for _ in range(11)]
    for i, v in enumerate(many):
        v["rsid"] = f"rs{i}"
    s, f, calls = fake()
    with pytest.raises(gapmap.QueryBudgetExceeded):
        gapmap.run_searches(many, s, f, RUN_DATE)
    assert len(calls["search"]) == 10                                          # the eleventh was never sent


def test_the_six_curated_variants_use_six_of_the_ten(gapmap, verified):
    fx = empty_fixture(gapmap, verified)
    assert fx["queries_run"] == 6 and fx["max_queries"] == 10


def test_a_budget_object_counts_and_refuses(gapmap):
    b = gapmap.QueryBudget(2)
    b.spend(), b.spend()
    assert b.used == 2
    with pytest.raises(gapmap.QueryBudgetExceeded):
        b.spend()


# --- screening a record ---------------------------------------------------------------------------------------------------

def test_a_record_naming_the_variant_a_gulf_population_a_glp1_drug_and_the_outcome_qualifies(gapmap, verified):
    s = gapmap.screen_record(QUALIFYING, variant(verified, "rs10305420"))
    assert s["qualifies"] and all(s[k] for k in ("variant_named", "population_term", "glp1_term", "outcome_term"))
    assert s["quote"] == "In 120 Saudi participants, rs10305420 carriers lost less body weight on semaglutide."
    assert s["variant_quote"] is None                         # the same sentence names the variant: not quoted twice


def test_the_variant_gets_its_own_quote_when_a_different_sentence_names_it(gapmap, verified):
    r = rec(title="Liraglutide response in Iranian adults",
            abstract="We studied 233 Iranian adults on liraglutide. No significant association was found between rs6923761 and HbA1c reduction. "
                     "We genotyped rs6923761 by Sanger sequencing.")
    s = gapmap.screen_record(r, variant(verified, "rs6923761"))
    assert s["qualifies"] and s["quote"] == "We studied 233 Iranian adults on liraglutide."
    # the sentence naming the variant that carries the most other facets wins; ties go to the earliest
    assert s["variant_quote"] == "No significant association was found between rs6923761 and HbA1c reduction."

@pytest.mark.parametrize("abstract,missing", [
    ("In 120 Saudi participants, GLP1R carriers lost less body weight on semaglutide.", "variant_named"),   # gene is not the variant
    ("In 120 adults, rs10305420 carriers lost less body weight on semaglutide.", "population_term"),
    ("In 120 Saudi participants, rs10305420 carriers were obese.", "glp1_term"),
    ("In 120 Saudi participants, rs10305420 carriers took semaglutide.", "outcome_term"),
])
def test_a_record_missing_any_one_facet_does_not_qualify(gapmap, verified, abstract, missing):
    s = gapmap.screen_record(rec(abstract=abstract), variant(verified, "rs10305420"))
    assert not s["qualifies"] and s[missing] is False and s["quote"] is None


def test_the_variant_can_be_named_by_rsid_or_protein_change_in_either_letter_form(gapmap, verified):
    v = variant(verified, "rs10305420")
    base = "In 80 Emirati patients {} carriers lost less body weight on tirzepatide."
    for name in ("RS10305420", "Pro7Leu", "pro7leu", "P7L"):
        assert gapmap.screen_record(rec(abstract=base.format(name)), v)["variant_named"], name
    assert not gapmap.screen_record(rec(abstract=base.format("rs103054200")), v)["variant_named"]     # no partial ids
    assert not gapmap.screen_record(rec(abstract=base.format("xP7Ly")), v)["variant_named"]


def test_outcome_terms_follow_the_variant_outcome(gapmap, verified):
    text = "In 60 Qatari people, {} carriers had a smaller HbA1c fall on liraglutide."
    assert gapmap.screen_record(rec(abstract=text.format("rs6923761")), variant(verified, "rs6923761"))["qualifies"]
    assert not gapmap.screen_record(rec(abstract=text.format("rs10305420")), variant(verified, "rs10305420"))["outcome_term"]


@settings(deadline=None, max_examples=100)
@given(pre=st.lists(st.sampled_from(["Obesity is common.", "We enrolled 50 adults.", "Data were pooled."]), max_size=3),
       post=st.lists(st.sampled_from(["Results varied.", "More work is needed."]), max_size=3))
def test_the_quote_is_always_verbatim_text_of_the_record(gapmap, verified, pre, post):
    r = rec(title="A title", abstract=" ".join(pre + ["In 90 Saudi adults, rs10305420 carriers lost body weight on semaglutide."] + post))
    s = gapmap.screen_record(r, variant(verified, "rs10305420"))
    text = gapmap.normalise(gapmap.record_text(r))
    assert s["qualifies"] and s["quote"] in text and (s["variant_quote"] is None or s["variant_quote"] in text)


# --- running the searches ---------------------------------------------------------------------------------------------------

def test_fixture_records_the_exact_query_the_date_and_the_counts(gapmap, verified):
    v = variant(verified, "rs10305420")
    q = gapmap.build_query(v)
    s, f, calls = fake({q: {"count": 1, "pmids": ["111"]}}, {"111": QUALIFYING})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    e = fx["searches"]["rs10305420"]
    assert e["query"] == q and e["run_date"] == RUN_DATE and e["count"] == 1 and e["examined"] == ["111"] and e["complete"] is True
    assert calls["search"][0] == q
    assert fx["run_date"] == RUN_DATE and set(fx["searches"]) == set(ALL)


def test_only_a_qualifying_record_keeps_any_text_and_nothing_else_is_stored(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    other = rec("222", "Some other title", "A long abstract that must not be stored. Saudi. semaglutide.")
    s, f, _ = fake({q: {"count": 2, "pmids": ["111", "222"]}}, {"111": QUALIFYING, "222": other})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    recs = {r["pmid"]: r for r in fx["searches"]["rs10305420"]["records"]}
    assert recs["111"]["qualifies"] and recs["111"]["quote"] and recs["111"]["title"] == QUALIFYING["title"] and recs["111"]["doi"] == "10.1000/saudi"
    assert recs["222"]["qualifies"] is False and set(recs["222"]) == {"pmid", "screen", "qualifies"}
    assert "must not be stored" not in json.dumps(fx)
    assert recs["111"]["variant_quote"] is None and "related" not in recs["111"]


def test_a_near_miss_is_kept_with_its_text_flagged_related_and_never_counted(gapmap, verified):
    """Names the variant in a Saudi sample on a GLP-1 drug but studies another outcome: shown, not counted."""
    q = gapmap.build_query(variant(verified, "rs10305420"))
    near = rec("444", "Liraglutide in Saudi adults", "In 90 Saudi adults, rs10305420 T carriers had a larger HbA1c fall on liraglutide.", doi="10.1/near")
    s, f, _ = fake({q: {"count": 1, "pmids": ["444"]}}, {"444": near})
    r = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)["searches"]["rs10305420"]["records"][0]
    assert r["qualifies"] is False and r["related"] is True and r["screen"]["outcome_term"] is False
    assert r["title"] == "Liraglutide in Saudi adults" and r["doi"] == "10.1/near" and r["quote"].startswith("In 90 Saudi adults")


def test_a_record_that_does_not_name_the_variant_is_never_related(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    gene_only = rec("555", "GLP1R in Saudi adults", "In 90 Saudi adults, GLP1R carriers lost body weight on semaglutide.")
    s, f, _ = fake({q: {"count": 1, "pmids": ["555"]}}, {"555": gene_only})
    r = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)["searches"]["rs10305420"]["records"][0]
    assert "related" not in r and set(r) == {"pmid", "screen", "qualifies"}


def test_a_record_that_could_not_be_fetched_is_recorded_not_dropped_or_counted(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    s, f, _ = fake({q: {"count": 1, "pmids": ["999"]}}, {})
    e = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)["searches"]["rs10305420"]
    assert e["records"][0]["qualifies"] is False and e["records"][0]["screen"] == {"fetched": False}


def test_a_search_that_matched_more_records_than_were_examined_says_so(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    s, f, _ = fake({q: {"count": 57, "pmids": ["111"]}}, {"111": QUALIFYING})
    assert gapmap.run_searches(verified["variants"], s, f, RUN_DATE)["searches"]["rs10305420"]["complete"] is False


# --- verdicts ---------------------------------------------------------------------------------------------------------------

def item(kind="pubmed", consistent=None):
    return {"kind": kind, "consistent": consistent}


@pytest.mark.parametrize("conflicting,items,verdict", [
    (False, [], "no data in this population"),
    (True, [], "no data in this population"),                 # nothing found in this population beats a conflict elsewhere
    (False, [item()], "small single study"),
    (False, [item(), item()], "adequately studied"),
    (False, [item(), item(), item()], "adequately studied"),
    (True, [item()], "conflicting"),                          # the variant's own evidence grade is CONFLICTING
    (False, [item(consistent=True), item(consistent=False)], "conflicting"),
    (False, [item(consistent=True), item(consistent=True)], "adequately studied"),
])
def test_verdict_rules(gapmap, conflicting, items, verdict):
    assert gapmap.verdict(conflicting, items)[0] == verdict


def test_the_verdict_reason_says_when_directions_were_not_assessed(gapmap):
    assert "direction not assessed for 2" in gapmap.verdict(False, [item(), item()])[1]
    assert "direction not assessed" not in gapmap.verdict(False, [item(consistent=True), item(consistent=True)])[1]


@given(n=st.integers(0, 6), conflicting=st.booleans())
def test_only_the_four_verdicts_ever_come_out(gapmap, n, conflicting):
    assert gapmap.verdict(conflicting, [item() for _ in range(n)])[0] in gapmap.VERDICTS


@given(n=st.integers(0, 5))
def test_more_independent_studies_never_lower_the_verdict(gapmap, n):
    order = {v: i for i, v in enumerate(["no data in this population", "small single study", "adequately studied"])}
    a, b = gapmap.verdict(False, [item() for _ in range(n)])[0], gapmap.verdict(False, [item() for _ in range(n + 1)])[0]
    assert order[b] >= order[a]


# --- building the map ---------------------------------------------------------------------------------------------------------

@pytest.fixture
def gap(gapmap, verified, fixtures_mod):
    return gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), empty_fixture(gapmap, verified))


def gaprow(g, rsid):
    return next(r for r in g["rows"] if r["rsid"] == rsid)


def test_one_row_per_curated_variant_in_curation_order(gap, verified):
    assert [r["rsid"] for r in gap["rows"]] == [v["rsid"] for v in verified["variants"]]


def test_with_no_pubmed_hits_the_only_middle_eastern_evidence_is_the_curated_retest(gap):
    r = gaprow(gap, "rs10305420")
    assert [i["kind"] for i in r["me_evidence"]] == ["curated_retest"] and r["arab_me_gulf_study_exists"] is True
    assert r["me_evidence"][0]["level"] == "directional" and r["me_evidence"][0]["consistent"] is True
    assert "Middle Eastern" in r["me_evidence"][0]["quote"]
    assert r["verdict"] == "conflicting"                       # rs10305420's evidence grade is CONFLICTING in the source
    for rsid in ALL[1:]:
        assert gaprow(gap, rsid)["me_evidence"] == [] and gaprow(gap, rsid)["verdict"] == "no data in this population"


def test_no_study_found_records_the_exact_query_and_the_date(gap, gapmap, verified):
    r = gaprow(gap, "rs9357296")
    q = gapmap.build_query(variant(verified, "rs9357296"))
    assert r["arab_me_gulf_study_exists"] is False
    assert r["pubmed"]["query"] == q and r["pubmed"]["run_date"] == RUN_DATE
    assert q in r["pubmed"]["statement"] and RUN_DATE in r["pubmed"]["statement"] and "No qualifying PubMed record" in r["pubmed"]["statement"]


def test_the_statement_says_when_not_every_matched_record_was_examined(gapmap, verified, fixtures_mod):
    fx = empty_fixture(gapmap, verified)
    fx["searches"]["rs9357296"].update(count=40, complete=False)
    r = gaprow(gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), fx), "rs9357296")
    assert "not all" in r["pubmed"]["statement"].lower() and "40" in r["pubmed"]["statement"]


def test_a_qualifying_pubmed_record_makes_a_study_exist_with_a_link_and_the_quote(gapmap, verified, fixtures_mod):
    q = gapmap.build_query(variant(verified, "rs6923761"))
    rc = rec("333", "t", "In 60 Qatari people, rs6923761 carriers had a smaller HbA1c fall on liraglutide.", doi="10.1/x")
    s, f, _ = fake({q: {"count": 1, "pmids": ["333"]}}, {"333": rc})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    r = gaprow(gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), fx), "rs6923761")
    assert r["arab_me_gulf_study_exists"] is True and r["verdict"] == "small single study"
    e = r["me_evidence"][0]
    assert e["link"] == "https://pubmed.ncbi.nlm.nih.gov/333/" and e["quote"].startswith("In 60 Qatari") and e["consistent"] is None


def test_a_withheld_curated_retest_quote_is_not_counted(gapmap, verified, fixtures_mod):
    v = copy.deepcopy(verified)
    variant(v, "rs10305420")["transfer"]["MID"]["quote"]["verified"] = False
    r = gaprow(gapmap.build_gap_map(v, fixtures_mod.load_gnomad(), empty_fixture(gapmap, verified)), "rs10305420")
    assert r["me_evidence"] == [] and r["verdict"] == "no data in this population"


def test_discovery_population_and_n_carry_their_verbatim_quotes(gap):
    r = gaprow(gap, "rs10305420")
    assert r["discovery"]["n"] == 15237 and "n = 15,237" in r["discovery"]["n_quote"]
    assert r["discovery"]["super_pops"] == ["EUR"] and r["discovery"]["quote"] and r["discovery"]["source_url"].startswith("https://")
    assert gaprow(gap, "rs1800437")["discovery"]["n"] is None and "not printed" in gaprow(gap, "rs1800437")["discovery"]["n_note"]


def test_gnomad_mid_frequency_is_the_effect_allele_frequency_with_a_quote_that_matches_the_fixture(gap, gapmap, verified, fixtures_mod):
    fx = fixtures_mod.load_gnomad()
    for r in gap["rows"]:
        g = r["gnomad_mid"]
        assert g["link"].startswith("https://gnomad.broadinstitute.org/variant/") and "dataset=gnomad_r4" in g["link"]
        raw = json.loads(g["quote"].split(" = ", 1)[1])
        assert raw == fx["variants"][r["rsid"]][g["source"]]["populations"]["mid"]
        assert g["an"] == raw["an"]
    r = gaprow(gap, "rs10305420")["gnomad_mid"]
    assert (r["source"], r["alt_ac"], r["an"]) == ("exome", 1757, 4632) and r["effect_af"] == pytest.approx(1757 / 4632)
    assert r["effect_ac"] == 1757                                               # effect allele T is the alternate allele here
    flipped = copy.deepcopy(variant(verified, "rs10305420"))                    # if the effect allele were the reference allele
    flipped["effect_allele"] = "C"
    assert gapmap.build_gap_map({**verified, "variants": [flipped]}, fixtures_mod.load_gnomad(),
                                {**empty_fixture(gapmap, verified), "searches": {"rs10305420": empty_fixture(gapmap, verified)["searches"]["rs10305420"]}}
                                )["rows"][0]["gnomad_mid"]["effect_ac"] == 4632 - 1757


def test_related_records_are_listed_with_what_they_lack_and_do_not_change_the_verdict(gapmap, verified, fixtures_mod):
    q = gapmap.build_query(variant(verified, "rs9357296"))
    near = rec("444", "Semaglutide in Saudi adults", "In 90 Saudi adults, rs9357296 G carriers were studied on semaglutide.", doi="10.1/near")
    s, f, _ = fake({q: {"count": 1, "pmids": ["444"]}}, {"444": near})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    r = gaprow(gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), fx), "rs9357296")
    assert r["verdict"] == "no data in this population" and r["arab_me_gulf_study_exists"] is False and r["me_evidence"] == []
    [rel] = r["related_not_counted"]
    assert rel["pmid"] == "444" and rel["missing"] == ["outcome_term"] and rel["link"] == "https://pubmed.ncbi.nlm.nih.gov/444/"
    assert rel["quote"].startswith("In 90 Saudi adults")
    assert "1 related record" in r["pubmed"]["statement"] and "not counted" in r["pubmed"]["statement"]


def test_the_conflict_quote_is_attached_when_the_curation_has_one(gap):
    assert gaprow(gap, "rs10305420")["conflict"]["quote"] and gaprow(gap, "rs1800437")["conflict"] is None


def test_a_stale_or_incomplete_search_fixture_is_refused(gapmap, verified, fixtures_mod):
    fx = empty_fixture(gapmap, verified)
    stale = copy.deepcopy(fx)
    stale["searches"]["rs10305420"]["query"] += " AND stale"
    with pytest.raises(ValueError, match="query"):
        gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), stale)
    short = copy.deepcopy(fx)
    del short["searches"]["rs9357296"]
    with pytest.raises(ValueError, match="rs9357296"):
        gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), short)
    over = copy.deepcopy(fx)
    over["queries_run"] = 11
    with pytest.raises(ValueError, match="10"):
        gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), over)


def test_every_curated_quote_in_the_map_is_a_verified_one(gap, verified):
    ok = {q["quote"] for v in verified["variants"] for q in
          [v["n"], v["discovery_quote"], v.get("conflict")] + [t["quote"] for t in v["transfer"].values()]
          if q and q.get("verified")}
    for r in gap["rows"]:
        for q in [r["discovery"]["quote"], r["discovery"]["n_quote"]] + [e["quote"] for e in r["me_evidence"] if e["kind"] == "curated_retest"]:
            assert q is None or q in ok
        assert r["conflict"] is None or r["conflict"]["quote"] in ok


# --- csv -----------------------------------------------------------------------------------------------------------------------

def test_csv_has_one_row_per_variant_and_the_query_and_date_on_every_row(gap, gapmap, tmp_path):
    p = tmp_path / "gap_map.csv"
    gapmap.write_csv(gap, p)
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    assert [r["rsid"] for r in rows] == ALL
    for r in rows:
        assert r["pubmed_query"] and r["pubmed_query_date"] == RUN_DATE and r["verdict"] in gapmap.VERDICTS
        assert r["gnomad_mid_quote"] and r["gnomad_link"] and r["discovery_source_url"]
        assert (r["arab_me_gulf_study_exists"] == "yes") == (int(r["me_evidence_count"]) > 0)
    assert "Middle Eastern" in next(r for r in rows if r["rsid"] == "rs10305420")["me_evidence_quotes"]
    assert "related_records_not_counted" in rows[0]
    assert b"\r" not in p.read_bytes()


# --- live re-verification of the PubMed quotes (fake fetcher; efetch is not a search query) -----------------------------------------

def test_live_verification_checks_every_qualifying_quote_against_the_fetched_record(gapmap, verified):
    q = gapmap.build_query(variant(verified, "rs10305420"))
    s, f, _ = fake({q: {"count": 1, "pmids": ["111"]}}, {"111": QUALIFYING})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    _, live, calls = fake(records={"111": QUALIFYING})
    out = gapmap.verify_quotes_live(fx, live)
    assert out == {"checked": 1, "failed": []}
    near = rec("444", "t", "In 90 Saudi adults, rs10305420 T carriers had a larger HbA1c fall on liraglutide.")
    q2 = gapmap.build_query(variant(verified, "rs10305420"))
    s2, f2, _ = fake({q2: {"count": 2, "pmids": ["111", "444"]}}, {"111": QUALIFYING, "444": near})
    fx2 = gapmap.run_searches(verified["variants"], s2, f2, RUN_DATE)
    _, live4, _ = fake(records={"111": QUALIFYING, "444": dict(near, abstract="rewritten")})
    assert gapmap.verify_quotes_live(fx2, live4) == {"checked": 2, "failed": [{"rsid": "rs10305420", "pmid": "444", "reason": "quote_not_found"}]}
    changed = dict(QUALIFYING, abstract=QUALIFYING["abstract"].replace("less", "more"))
    _, live2, _ = fake(records={"111": changed})
    bad = gapmap.verify_quotes_live(fx, live2)
    assert bad["checked"] == 1 and bad["failed"] == [{"rsid": "rs10305420", "pmid": "111", "reason": "quote_not_found"}]
    _, live3, _ = fake(records={})
    assert gapmap.verify_quotes_live(fx, live3)["failed"][0]["reason"] == "record_not_fetched"


def test_live_verification_also_rechecks_the_sentence_that_names_the_variant(gapmap, verified):
    """The population sentence still resolves; only the variant sentence changed: that alone must fail the record."""
    hit = rec("333", "Liraglutide in Iranian adults",
              "We studied 233 Iranian adults on liraglutide. No significant association was found between rs6923761 and HbA1c reduction.")
    q = gapmap.build_query(variant(verified, "rs6923761"))
    s, f, _ = fake({q: {"count": 1, "pmids": ["333"]}}, {"333": hit})
    fx = gapmap.run_searches(verified["variants"], s, f, RUN_DATE)
    stored = fx["searches"]["rs6923761"]["records"][0]
    assert stored["quote"] == "We studied 233 Iranian adults on liraglutide." and stored["variant_quote"].startswith("No significant association")
    edited = dict(hit, abstract=hit["abstract"].replace("No significant association", "A strong association"))
    _, live, _ = fake(records={"333": edited})
    assert gapmap.verify_quotes_live(fx, live)["failed"] == [{"rsid": "rs6923761", "pmid": "333", "reason": "quote_not_found"}]


# --- the parsers for the two NCBI responses ----------------------------------------------------------------------------------------

def test_esearch_json_is_parsed(gapmap):
    raw = json.dumps({"esearchresult": {"count": "2", "retmax": "2", "idlist": ["31", "32"]}}).encode()
    assert gapmap.parse_esearch(raw) == {"count": 2, "pmids": ["31", "32"]}


def test_efetch_xml_is_parsed_with_labelled_abstract_parts_and_the_doi(gapmap):
    xml = ('<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>31</PMID><Article><ArticleTitle>A <i>GLP1R</i> title</ArticleTitle>'
           '<Abstract><AbstractText Label="BACKGROUND">First part.</AbstractText><AbstractText Label="RESULTS">Second part.</AbstractText></Abstract>'
           '</Article></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="pubmed">31</ArticleId>'
           '<ArticleId IdType="doi">10.1/abc</ArticleId></ArticleIdList></PubmedData></PubmedArticle>'
           '<PubmedArticle><MedlineCitation><PMID>32</PMID><Article><ArticleTitle>No abstract</ArticleTitle></Article></MedlineCitation>'
           '</PubmedArticle></PubmedArticleSet>').encode()
    out = gapmap.parse_efetch(xml)
    assert out["31"] == {"pmid": "31", "title": "A GLP1R title", "abstract": "BACKGROUND: First part. RESULTS: Second part.", "doi": "10.1/abc"}
    assert out["32"]["abstract"] == "" and out["32"]["doi"] is None


# --- the shipped, dated search ---------------------------------------------------------------------------------------------------

def test_the_shipped_search_fixture_is_consistent_with_the_curation(gapmap, verified, fixtures_mod):
    fx = gapmap.load_search_fixture()
    assert fx["queries_run"] <= 10 and fx["max_queries"] == 10 and fx["run_date"]
    g = gapmap.build_gap_map(verified, fixtures_mod.load_gnomad(), fx)          # raises on a stale query or a missing variant
    assert len(g["rows"]) == 6 and all(r["pubmed"]["query"] and r["pubmed"]["run_date"] for r in g["rows"])
