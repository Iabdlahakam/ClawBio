"""The clinical-workup report: order of sections, gate language, and the five clinical cases (all SYNTHETIC)."""

import re

import pytest
from hypothesis import given, settings, strategies as st

from dbr_testkit import load  # loaded by conftest

SECTIONS = ["Data entered", "Clinical assessment", "Gate decision"]
CODE = re.compile(r"\b(CLINICAL_TRIAGE|NOT_INDICATED|REPORT|RAW_ONLY|DISCOVERY_MATCH|ANCESTRY_UNCERTAIN|FAR_FROM_DISCOVERY|[A-Z]+_[A-Z_]{3,})\b")


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    pipeline = load("diabetes_reclassifier")
    out = tmp_path_factory.mktemp("clinical_demo")
    pipeline.run_clinical_demo(out)
    return out


def text(demo, name):
    return (demo / name / "report.md").read_text(encoding="utf-8")


def headings(md):
    return [re.sub(r"^#+\s*\d*\.?\s*", "", h) for h in re.findall(r"^## .*$", md, re.M)]


def test_demo_runs_the_five_clinical_cases(demo):
    names = {p.name for p in demo.iterdir() if p.is_dir()} - {"reproducibility"}
    assert names == {"gck_mody", "hnf1a_mody", "type_1", "type_2", "qatari_ambiguous"}


def test_sections_come_in_the_required_order(demo):
    for case in ("gck_mody", "type_1", "qatari_ambiguous"):
        hs = headings(text(demo, case))
        pos = [hs.index(s) for s in SECTIONS]
        assert pos == sorted(pos)
        assert hs.index("Interpretation") == len(hs) - 2  # then Disclaimer last
        assert hs[-1] == "Disclaimer"


def test_data_entered_precedes_any_conclusion(demo):
    md = text(demo, "qatari_ambiguous")
    first_conclusion = min(md.find(w) for w in ("Gate decision", "Interpretation"))
    assert md.find("Data entered") < first_conclusion
    for field in ("Age at diagnosis", "BMI", "Family history", "Autoantibodies", "C-peptide", "Treatment", "HbA1c", "Genetic data"):
        assert field in md


def test_banner_and_disclaimer_kept(demo):
    from clawbio.common.report import DISCLAIMER
    for case in ("gck_mody", "type_2"):
        md = text(demo, case)
        assert "SYNTHETIC DEMONSTRATION" in md and DISCLAIMER in md


def test_failed_gate_states_reason_and_shows_no_variant_screen(demo):
    for case in ("type_1", "type_2"):
        md = text(demo, case)
        assert "monogenic testing is not indicated because" in md.lower()
        assert "what would change this" in md.lower()
        assert "Variant analysis" not in md
        assert "VCV" not in md


def test_passing_gate_with_variant_shows_classification_and_source(demo):
    md = text(demo, "gck_mody")
    assert "Variant analysis" in md and "Pathogenic" in md and "VCV000016134" in md
    assert "ClinGen Monogenic Diabetes" in md
    assert "GCK-MODY" in md and "confirm" in md.lower()


def test_unclassified_variant_is_not_classified_and_regional_gap_is_stated(demo):
    md = text(demo, "qatari_ambiguous")
    assert "not classified" in md.lower()
    assert "regional" in md.lower() and "insufficient" in md.lower()


def test_no_reason_codes_leak_into_clinical_text(demo):
    for case in ("gck_mody", "hnf1a_mody", "type_1", "type_2", "qatari_ambiguous"):
        leaked = CODE.findall(text(demo, case))
        assert not leaked, (case, leaked)


def test_interpretation_is_conditional_and_ranks_three_diagnoses(demo):
    for case in ("gck_mody", "type_1", "type_2", "qatari_ambiguous"):
        md = text(demo, case)
        for label in ("Monogenic", "Type 1", "Type 2"):
            assert label in md
        assert "most likely" in md.lower()
        assert "not a diagnosis" in md.lower()


def test_mody_probability_is_never_invented(demo):
    md = text(demo, "gck_mody")
    assert "not computed" in md.lower()
    assert "prints its beta coefficients but not its intercept" in md and "mody_calculator_search.md" in md
    assert "no intercept is derived or guessed" in md
    assert ">25%" in md and ">10%" in md and "solely white Europeans" in md
    assert not re.search(r"MODY probability[^.\n]*\d+(\.\d+)?\s*%", md)


def test_no_genetic_data_branch_names_the_test(workup):
    blocks = workup.genetic_branch_blocks(
        {"status": "REFUSED", "findings": [], "unclassified_sites": 0},
        {"id": "CONFIRM_MODY_TESTING"}, gate_passed=True, abstention=None, regional=[])
    md = " ".join(str(b) for b in blocks)
    assert "consistent with monogenic diabetes or a misclassified diagnosis" in md
    assert "GCK" in md and "HNF1A" in md and "HNF4A" in md


@settings(deadline=None, max_examples=40)
@given(st.sampled_from(["positive", "negative", "unknown"]), st.sampled_from(["detectable", "undetectable", "unknown"]),
       st.booleans())
def test_criteria_list_is_total_and_never_blank(workup_mod, ab, cp, fh):
    clin = workup_mod.Clinical(autoantibodies=ab, c_peptide=cp, family_history="parent_and_relatives" if fh else "none")
    rows = workup_mod.criteria_rows(clin, workup_mod.VERIFIED)
    assert len(rows) == 5 and all(r[1] in ("met", "not met", "not assessable", "context") and r[2] for r in rows)


@pytest.fixture(scope="module")
def workup():
    return load("dbr_workup")


@pytest.fixture(scope="module")
def workup_mod(workup):
    workup.Clinical = workup.dbr_clinical.Clinical
    workup.VERIFIED = workup.dbr_sources.load_verified()
    return workup


def test_every_case_carries_the_mody_probability_line_once(demo):
    for case in ("gck_mody", "hnf1a_mody", "type_1", "type_2", "qatari_ambiguous"):
        assert text(demo, case).lower().count("mody probability: not computed") == 1


def test_index_report_carries_the_published_evidence_and_the_not_computable_marker(demo):
    md = (demo / "report.md").read_text(encoding="utf-8")
    assert "Shields 2012" in md and "not computable from open sources" in md
    assert "| Parent diabetic | 1.74 |" in md and "| Parent diabetic | 3.14 |" in md  # Table 1, as printed
    assert "| 30 | 97 | 86 | 6.7 | 24.4 |" in md                                        # Table 2, T2D vs MODY at 30%
