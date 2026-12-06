"""Reference tables preserve published assertions and withhold unsupported claims."""

import json

from hypothesis import given, strategies as st

from dbr_testkit import load


def test_reference_coverage_and_provenance():
    db = load("dbr_reference").load_reference()
    assert not db["withheld"]
    for table in ("clinical_definitions", "reported_variants", "genetic_risk_scores"):
        assert db[table]
        for entry in db[table]:
            assert entry["evidence"]
            for claim in entry["evidence"].values():
                assert claim["quote"] and claim["source_url"].startswith("https://")
                assert claim["licence"] and claim["retrieved"]
    assert {"qatar_mody", "kuwait_mody", "emirati_gdm", "clinvar", "clingen_ere"} <= {
        entry["source"] for entry in db["reported_variants"]
    }
    assert {"qatar_prs", "shim_prs"} <= {entry["source"] for entry in db["genetic_risk_scores"]}
    assert {"weighted", "unweighted"} <= {
        entry["construction"] for entry in db["genetic_risk_scores"]
    }
    assert all(row["scope"] and row["difference"] for row in db["clinical_definitions"])


def test_regional_known_answers():
    """Elashi et al., PMC9820507 abstract; Shim et al., PMC10584889 Table 2."""
    db = load("dbr_reference").load_reference()
    qatar = [row for row in db["reported_variants"] if row["source"] == "qatar_mody"]
    assert all(row["n"] == "14,364" for row in qatar)
    assert {"DM", "DM?"} <= {row["classification"] for row in qatar}
    assert any(
        row["source"] == "shim_prs" and row.get("or_per_sd") == "1.83"
        for row in db["genetic_risk_scores"]
    )


def test_reassessment_preserves_regional_assertions():
    db = load("dbr_reference").load_reference()
    reviewed = {row["variant_id"]: row for row in db["reclassification_check"]}
    for row in db["reported_variants"]:
        if row["source"] not in {"qatar_mody", "kuwait_mody", "emirati_gdm"}:
            continue
        if row["framework"] == "ACMG/AMP":
            continue
        check = reviewed[row["id"]]
        assert check["original_classification"] == row.get("classification")
        assert check["reason"]
        if check["classification"] is None:
            assert check["agreement"] == "withheld"
        else:
            assert check["agreement"] in {"agreement", "disagreement"}
            assert check["criteria"] and check["evidence"]


@given(st.text(alphabet="xyz0123456789", min_size=1))
def test_value_absent_from_quote_is_withheld(bad_value):
    module = load("dbr_reference")
    source = {"example": {"url": "https://example.org", "licence": "CC BY", "retrieved": "2026-12-06"}}
    values, evidence, withheld = module.resolve_fields(
        {"n": {"value": bad_value, "quote": "Cohort: 14,364", "source": "example"}},
        source, {"example": "Cohort: 14,364"},
    )
    assert values == {"n": None}
    assert evidence == {}
    assert withheld["n"]


def test_export_three_tables_and_review(tmp_path):
    module = load("dbr_reference")
    module.export_reference(tmp_path)
    data = json.loads((tmp_path / "reference.json").read_text())
    assert data == module.load_reference()
    assert (tmp_path / "reclassification_check.tsv").is_file()


def test_exact_allele_agreement_and_disagreement():
    """ClinGen ERepo d5d2e5b3-43bd-4c42-a38d-791aad7cd241 and 74d8f360-8f66-4226-92b9-8c48395cfbff."""
    db = load("dbr_reference").load_reference()
    regional = {row["id"]: row for row in db["reported_variants"] if row["source"] == "qatar_mody"}
    checks = {regional[row["variant_id"]]["rsid"]: row for row in db["reclassification_check"]
              if regional[row["variant_id"]]["rsid"]}
    assert checks["rs137853238"]["agreement"] == "agreement"
    assert checks["rs137853238"]["classification"] == "Pathogenic"
    assert checks["rs104894005"]["agreement"] == "disagreement"
    assert checks["rs104894005"]["classification"] == "Benign"
    assert "BA1, BP5, PP2" in checks["rs104894005"]["criteria"]
    assert checks["rs104894005"]["original_classification"] == "DM"


def test_rsid_alone_does_not_transfer_an_expert_call():
    module = load("dbr_reference")
    case = {"id": "regional", "source": "qatar_mody", "framework": "HGMD",
            "gene": "GCK", "rsid": "rs104894005", "protein": "p.Glu279Ter", "classification": "DM"}
    expert = next(row for row in module.load_reference()["reported_variants"]
                  if row["id"] == "erepo_glu279gln")
    check, = module.reclassification_check([case, expert])
    assert check["classification"] is None
    assert check["agreement"] == "withheld"
