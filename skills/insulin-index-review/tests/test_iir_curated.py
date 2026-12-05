"""Integrity tests for data/curated_extractions.json and the iir_build step.

The hard rules under test: every value carries a source link and a verbatim quote found in the saved record;
abstract-only extractions are marked; a formula is never written down when its source does not print it.
"""

import json
import math
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
CURATED = SKILL / "data" / "curated_extractions.json"

REQUIRED_INDICES = ["homa_ir", "quicki", "matsuda_isi", "spise", "tyg", "tyg_bmi", "mets_ir", "tg_hdl_ratio",
                    "stumvoll", "gutt", "ogis", "avignon"]
TIERS = {"anthropometric", "fasting_routine_lab", "insulin", "ogtt", "omics", "not_determined"}


@pytest.fixture(scope="module")
def curated():
    return json.loads(CURATED.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def texts(build, fixture_source, curated):
    return build.resolve_sources(curated, fixture_source)


def _fields(obj, path=""):
    """Yield every dict that looks like an extracted field (has a 'quote' or 'status' beside 'value')."""
    if isinstance(obj, dict):
        if "value" in obj and ("quote" in obj or "status" in obj):
            yield path, obj
        for k, v in obj.items():
            yield from _fields(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _fields(v, f"{path}[{i}]")


def test_all_required_indices_are_present(curated):
    ids = [i["id"] for i in curated["indices"]]
    for want in REQUIRED_INDICES:
        assert want in ids
    assert len(ids) == len(set(ids))


def test_every_value_has_source_and_a_quote_that_is_verbatim_in_the_saved_record(curated, texts, extract):
    n = 0
    for path, f in _fields(curated):
        if f["value"] is None:
            assert f.get("status") == "not_stated_in_source", path
            assert f.get("source") in curated["sources"], path
            continue
        n += 1
        assert f.get("source") in curated["sources"], path
        assert f.get("quote"), f"{path}: value without a quote"
        text = texts[f["source"]]["text"]
        assert extract.quote_in_text(f["quote"], text), f"{path}: quote not found verbatim in {f['source']}: {f['quote'][:80]}"
    assert n > 100  # a sanity floor: the file really is populated


def test_every_source_has_a_url_a_kind_and_a_retrieval_date(curated):
    assert curated["retrieved"] == "2026-12-05"
    for key, s in curated["sources"].items():
        assert s["url"].startswith("https://")
        assert s["kind"] in {"pubmed_abstract", "pmc_fulltext"}
        assert key.split(":")[0] in {"pubmed", "pmc"}


def test_scope_is_abstract_only_exactly_when_the_source_is_an_abstract(build, curated, texts):
    rows = build.evidence_rows(curated, texts)
    assert rows
    for r in rows:
        want = "abstract_only" if r["source_id"].startswith("pubmed:") else "pmc_fulltext"
        assert r["scope"] == want
    # SPISE's formula is quoted from the abstract, so it is flagged; the HOMA-IR formula comes from a PMC full text
    spise_formula = next(r for r in rows if r["index_id"] == "spise" and r["field"] == "formula")
    homa_formula = next(r for r in rows if r["index_id"] == "homa_ir" and r["field"] == "formula")
    assert spise_formula["scope"] == "abstract_only"
    assert homa_formula["scope"] == "pmc_fulltext"


def test_formula_is_withheld_when_the_source_does_not_print_it(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    for name in ("stumvoll", "gutt", "ogis"):
        assert idx[name]["formula"]["status"] == "not_in_source", name
        assert idx[name]["formula"]["expression"] is None
        assert idx[name]["formula"]["text"] is None
    assert idx["avignon"]["formula"]["status"] == "partial"
    assert idx["avignon"]["formula"]["expression"] is None  # VD is not defined in the abstract


def test_machine_readable_formulas_reproduce_the_original_papers(build, curated, texts):
    """Known answers worked by hand from the formula each paper prints (see test_iir_formulas for sources)."""
    f = build.load_formulas()
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    ev = f.safe_eval
    assert ev(idx["quicki"]["formula"]["expression"], {"I0": 10.0, "G0": 100.0}) == pytest.approx(1 / 3)
    assert ev(idx["spise"]["formula"]["expression"], {"HDL_C": 50.0, "TG": 100.0, "BMI": 25.0}) == pytest.approx(6.637690059442601)
    assert ev(idx["matsuda_isi"]["formula"]["expression"],
              {"G0": 100.0, "I0": 10.0, "G_mean": 100.0, "I_mean": 10.0}) == pytest.approx(10.0)
    assert ev(idx["homa_ir"]["formula"]["expression"], {"I0": 9.0, "G0": 5.0}) == pytest.approx(2.0)
    assert ev(idx["tyg"]["formula"]["expression"], {"TG": 150.0, "FPG": 100.0}) == pytest.approx(8.922658299524402)


def test_formula_quotes_contain_the_constants_the_expression_uses(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    q = lambda k: idx[k]["formula"]["source_quote"]
    assert "600" in q("spise") and "0.185" in q("spise") and "1.338" in q("spise")
    assert "10,000" in q("matsuda_isi") and "square root" in q("matsuda_isi")
    assert "1/[log(I(0)) + log(G(0))]" in q("quicki")
    assert "22.5" in q("homa_ir")
    assert "Ln" in q("tyg") and "/2" in q("tyg")


def test_homa_ir_formula_is_labelled_secondary_because_the_original_abstract_has_none(build, curated, texts, fixture_source, extract):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    homa = idx["homa_ir"]
    assert homa["formula"]["source_is_original_paper"] is False
    orig = fixture_source.record("3899825")["abstract"]
    assert "22.5" not in orig  # the reason it is secondary: Matthews 1985's abstract never prints the constant


def test_log_base_and_units_for_quicki_and_matsuda_come_from_an_independent_open_access_paper(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    quicki_units = idx["quicki"]["formula"]["unit_quote"]
    assert "log 10" in quicki_units and "mg/dL" in quicki_units and "μU/mL" in quicki_units
    assert idx["quicki"]["formula"]["unit_source"].startswith("pmc:")
    assert "mg/dL" in idx["matsuda_isi"]["formula"]["unit_quote"]


def test_non_clamp_comparators_are_flagged_not_hidden(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    by_paper = {(i["id"], v["paper"]): v for i in idx.values() for v in i["validations"]}
    assert by_paper[("tyg_bmi", "pubmed:26930652")]["clamp_validated"] is False
    assert by_paper[("tyg_bmi", "pubmed:26930652")]["comparator"] == "HOMA-IR"
    assert by_paper[("avignon", "pubmed:10375055")]["clamp_validated"] is False
    assert by_paper[("tg_hdl_ratio", "pubmed:14623617")]["clamp_validated"] is False
    assert by_paper[("homa_ir", "pubmed:3899825")]["clamp_validated"] is True
    assert by_paper[("quicki", "pubmed:10902785")]["clamp_validated"] is True
    assert by_paper[("spise", "pubmed:27471037")]["clamp_validated"] is True


def test_known_statistics_match_the_abstracts(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}

    def stat(index, paper, name):
        v = next(v for v in idx[index]["validations"] if v["paper"] == paper)
        return next(s for s in v["statistics"] if s["name"] == name)["value"]

    assert stat("quicki", "pubmed:10902785", "r") == pytest.approx(0.78)
    assert stat("matsuda_isi", "pubmed:10480510", "r") == pytest.approx(0.73)
    assert stat("homa_ir", "pubmed:3899825", "Rs") == pytest.approx(0.88)
    assert stat("homa_ir", "pubmed:10857969", "r") == pytest.approx(-0.820)
    assert stat("spise", "pubmed:27471037", "AUC") == pytest.approx(0.797)
    assert stat("tyg", "pubmed:20484475", "r") == pytest.approx(-0.681)
    assert stat("mets_ir", "pubmed:29535168", "rho") == pytest.approx(-0.622)


def test_sample_sizes_are_never_summed_silently(build, curated, texts):
    """Where n is the sum of group sizes in the quote (Katz, Guerrero-Romero), the row says so."""
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    katz = next(v for v in idx["quicki"]["validations"] if v["paper"] == "pubmed:10902785")
    assert katz["n"]["value"] == 56 and katz["n"]["derived_from_quote"] is True
    spise = next(v for v in idx["spise"]["validations"] if v["paper"] == "pubmed:27471037")
    assert spise["n"]["value"] == 1260 and spise["n"].get("derived_from_quote") is not True


def test_cost_tiers_are_valid_and_follow_the_variable_type(build, curated, texts):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    tier = lambda k: {v["symbol"]: v["cost_tier"] for v in idx[k]["variables"]}
    assert tier("spise") == {"HDL_C": "fasting_routine_lab", "TG": "fasting_routine_lab", "BMI": "anthropometric"}
    assert tier("quicki") == {"I0": "insulin", "G0": "fasting_routine_lab"}
    assert tier("matsuda_isi") == {"G0": "fasting_routine_lab", "I0": "insulin", "G_mean": "ogtt", "I_mean": "ogtt"}
    assert tier("tyg_bmi")["BMI"] == "anthropometric"
    for i in idx.values():
        assert i["cost_tier_basis"]
        for v in i["variables"]:
            assert v["cost_tier"] in TIERS


def test_rationale_is_quoted_or_explicitly_absent_never_paraphrased(build, curated, texts, extract):
    idx = {i["id"]: i for i in build.build_indices(curated, texts)}
    for i in idx.values():
        for v in i["variables"]:
            r = v["rationale"]
            if r["value"] is None:
                assert r["status"] == "not_stated_in_source"
            else:
                assert extract.quote_in_text(r["quote"], texts[r["source"]]["text"])
    q = {v["symbol"]: v["rationale"] for v in idx["quicki"]["variables"]}
    assert "critical information about insulin sensitivity" in q["I0"]["quote"]
    assert q["I0"]["quote"] == q["G0"]["quote"]


def test_omics_entries_record_platform_layer_and_outcome(build, curated, texts):
    omics = build.build_omics(curated, texts)
    layers = {o["layer"] for o in omics}
    assert layers == {"proteomic", "metabolomic", "lipidomic"}
    for o in omics:
        assert o["platform"]["value"] and o["platform"]["quote"]
        # "incident" is only claimed where the abstract says the diabetes cases arose during follow-up
        assert o["outcome_type"] in {"clamp", "incident_t2d", "clamp_and_t2d_prediction"}
        assert o["cost_tier"] == "omics"
        assert o["n"]["quote"]
    by = {o["pmid"]: o for o in omics}
    assert "proximity extension assay" in by["37329449"]["platform"]["value"]
    assert "liquid chromatography" in by["21423183"]["platform"]["value"]
    assert "triple quadrupole" in by["40644319"]["platform"]["value"]
    assert by["21423183"]["outcome_type"] == "incident_t2d"
    assert by["37329449"]["outcome_type"] == "clamp"


def test_evidence_rows_have_the_documented_columns_and_no_unsourced_value(build, curated, texts):
    rows = build.evidence_rows(curated, texts)
    for r in rows:
        assert set(build.CSV_COLUMNS) <= set(r)
        if r["value"] not in ("", None):
            assert r["source_url"].startswith("https://") and r["quote"], r
            assert r["quote_verified"] is True
    assert {r["record_type"] for r in rows} == {"index", "omics"}


def test_a_quote_that_is_not_in_the_record_is_reported_and_marked_unverified(build, curated, fixture_source):
    broken = json.loads(json.dumps(curated))
    spise = next(i for i in broken["indices"] if i["id"] == "spise")
    spise["formula"]["text"]["quote"] = "SPISE = 700 × HDL-C(0.185)/(TG(0.2) × BMI(1.338))"  # wrong constant
    texts = build.resolve_sources(broken, fixture_source)
    problems = build.verify(broken, texts)
    assert any("spise" in p and "formula" in p for p in problems)
    rows = build.evidence_rows(broken, texts)
    bad = next(r for r in rows if r["index_id"] == "spise" and r["field"] == "formula")
    assert bad["quote_verified"] is False
    idx = {i["id"]: i for i in build.build_indices(broken, texts)}
    assert idx["spise"]["formula"]["status"] == "unverified"
    assert idx["spise"]["formula"]["expression"] is None  # an unverified quote never yields a machine-readable formula


def test_validate_curation_demands_source_and_quote(build):
    ok = {"indices": [], "omics": [], "sources": {}}
    assert build.validate_curation(ok) == ok
    with pytest.raises(ValueError):
        build.validate_curation({"indices": [{"id": "x", "formula": {"text": {"value": "a=b", "source": "pubmed:1"}}}]})
    with pytest.raises(ValueError):
        build.validate_curation("not an object")
