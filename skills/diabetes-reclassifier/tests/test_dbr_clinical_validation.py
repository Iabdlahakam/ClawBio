"""SYNTHETIC author-annotated cases. Clinical mismatches are validation findings."""

import json
import re
from pathlib import Path

import pytest

CASES = Path(__file__).resolve().parent / "clinical_validation" / "fixtures"


@pytest.fixture
def run_case(pipeline, clinical, tmp_path):
    def run(name):
        vcf = CASES / f"synthetic_{name}.vcf"
        case = json.loads(vcf.with_suffix(".json").read_text(encoding="utf-8"))
        assert case["synthetic"] is True
        assert "SYNTHETIC" in vcf.read_text(encoding="utf-8").splitlines()[2]
        out = tmp_path / name
        data = pipeline.run(
            vcf, out, clinical=clinical.Clinical(**case["clinical"]),
            self_reported_ancestry=case["self_reported_ancestry"],
            label=f"SYNTHETIC clinical validation {name}", write_repro=False,
        )
        return data, " ".join((out / "report.md").read_text(encoding="utf-8").lower().split())

    return run


def check_author_verdict(expected, observed, documented_mismatches):
    assert observed.keys() == expected.keys()
    mismatches = {field: actual for field, actual in observed.items() if actual != expected[field]}
    assert mismatches == documented_mismatches, (
        f"Author expected {expected!r}. Observed {observed!r}. "
        f"Review changes to the documented validation findings: {mismatches!r}"
    )
    if mismatches:
        details = "; ".join(
            f"{field} expected {expected[field]!r}, observed {actual!r}"
            for field, actual in mismatches.items()
        )
        pytest.xfail(details)


def monogenic_observations(data):
    return [(hit["gene"], hit["classification"]) for hit in data["monogenic"]["findings"]]


def next_test(data):
    return data["recommendation"]["recommendation"]["id"]


def test_synthetic_gck_mody(run_case):
    # Author: stable mild fasting hyperglycaemia across years plus a dominant family
    # pattern and no complications support the characteristic GCK phenotype.
    data, report = run_case("gck_mody")
    observed = {
        "diagnosis": data.get("diagnosis"),
        "expert_panel_findings": monogenic_observations(data),
        "next_test": next_test(data),
        "treatment_intensification": "intensif" in report,
        "no_pharmacotherapy_outside_pregnancy": bool(re.search(
            r"(no|without) (pharmacological treatment|pharmacotherapy).*outside pregnancy", report
        )),
        "benign_prognosis": "benign prognosis" in report,
        "cascade_testing": "cascade testing" in report,
    }
    check_author_verdict(
        {
            "diagnosis": "GCK-MODY", "expert_panel_findings": [("GCK", "Pathogenic")],
            "next_test": "CONFIRM_VARIANT", "treatment_intensification": False, "no_pharmacotherapy_outside_pregnancy": True,
            "benign_prognosis": True, "cascade_testing": True,
        },
        observed,
        {"diagnosis": None, "no_pharmacotherapy_outside_pregnancy": False,
         "benign_prognosis": False, "cascade_testing": False},
    )


def test_synthetic_hnf1a_mody(run_case):
    # Author: progressive postprandial hyperglycaemia, low renal glucose threshold,
    # dominant family history across generations and preserved C-peptide support HNF1A.
    data, report = run_case("hnf1a_mody")
    check_author_verdict(
        {
            "diagnosis": "HNF1A-MODY", "expert_panel_findings": [("HNF1A", "Pathogenic")],
            "next_test": "CONFIRM_VARIANT", "sulfonylurea_sensitivity": True, "supervised_insulin_transition": True,
            "microvascular_surveillance": True,
        },
        {
            "diagnosis": data.get("diagnosis"),
            "expert_panel_findings": monogenic_observations(data),
            "next_test": next_test(data),
            "sulfonylurea_sensitivity": "sulfonylurea sensitivity" in report,
            "supervised_insulin_transition": bool(re.search(r"(transition|switch).*off insulin.*supervis", report)),
            "microvascular_surveillance": "microvascular surveillance" in report,
        },
        {"diagnosis": None, "sulfonylurea_sensitivity": False,
         "supervised_insulin_transition": False, "microvascular_surveillance": False},
    )


def observed_common_diabetes(data, report):
    centile = data["t1d"]["centile"]
    return {
        "diagnosis": data.get("diagnosis"),
        "t1d_gate": data["t1d"]["gate"]["verdict"],
        "centile_bounds": (centile["lower"], centile["upper"]) if centile else None,
        "monogenic_findings": monogenic_observations(data),
        "monogenic_screened": data["monogenic"]["status"] == "SCREENED",
        "explicitly_rules_out_monogenic_testing": bool(re.search(
            r"(monogenic|mody) (?:genetic )?testing (?:is )?not indicated", report
        )),
        "next_test": next_test(data),
    }


def test_synthetic_type_1(run_case):
    # Author: rapid onset with DKA, positive islet autoantibodies and undetectable
    # C-peptide supports type 1. The synthetic genotype is the high-GRS control.
    data, report = run_case("type_1")
    check_author_verdict(
        {
            "diagnosis": "Type 1", "t1d_gate": "REPORT", "centile_bounds": (99.9, None),
            "monogenic_findings": [], "monogenic_screened": False,
            "explicitly_rules_out_monogenic_testing": True, "next_test": "NO_PRIORITY_TEST",
        },
        observed_common_diabetes(data, report),
        {"diagnosis": None, "monogenic_screened": True,
         "explicitly_rules_out_monogenic_testing": False},
    )


def test_synthetic_type_2(run_case):
    # Author: acanthosis and other insulin-resistance features, elevated C-peptide,
    # negative autoantibodies and late familial onset support type 2.
    data, report = run_case("type_2")
    check_author_verdict(
        {
            "diagnosis": "Type 2", "t1d_gate": "REPORT", "centile_bounds": (None, 70.2),
            "monogenic_findings": [], "monogenic_screened": False,
            "explicitly_rules_out_monogenic_testing": True, "next_test": "NO_PRIORITY_TEST",
        },
        observed_common_diabetes(data, report),
        {"diagnosis": None, "monogenic_screened": True,
         "explicitly_rules_out_monogenic_testing": False},
    )


def test_synthetic_qatari_ambiguous(run_case):
    # Author: young onset and the family pattern suggest MODY, but obesity,
    # gestational onset, consanguinity and the lack of interpretable variant
    # evidence warrant abstention from reclassification and further investigation.
    data, report = run_case("qatari_ambiguous")
    check_author_verdict(
        {
            "diagnosis": None, "ancestry": "MID", "t1d_gate": "ABSTAIN",
            "partition_gate": "ABSTAIN", "monogenic_findings": [],
            "unclassified_site_present": True, "next_test": "CONFIRM_MODY_TESTING",
            "accredited_lab": True,
            "family_segregation": True, "insufficient_regional_frequency": True,
            "treatment_change": False,
        },
        {
            "diagnosis": data.get("diagnosis"), "ancestry": data["ancestry"]["superpop"],
            "t1d_gate": data["t1d"]["gate"]["verdict"],
            "partition_gate": data["partition"]["gate"]["verdict"],
            "monogenic_findings": monogenic_observations(data),
            "unclassified_site_present": data["monogenic"]["unclassified_sites"] > 0,
            "next_test": next_test(data),
            "accredited_lab": "accredited" in report,
            "family_segregation": "segregation" in report,
            "insufficient_regional_frequency": bool(re.search(
                r"(?:insufficient|unavailable).*regional.*frequency|regional.*frequency.*(?:insufficient|unavailable)",
                report,
            )),
            "treatment_change": bool(re.search(r"(?:change|stop|start|switch) (?:treatment|medication|metformin)", report)),
        },
        {"accredited_lab": False, "family_segregation": False, "insufficient_regional_frequency": False},
    )
