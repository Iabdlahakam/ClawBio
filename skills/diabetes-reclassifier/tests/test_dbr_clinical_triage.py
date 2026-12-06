"""Clinical triage applies before the monogenic VCF screen."""

from pathlib import Path

import pytest

HIGH_GRS_VCF = Path(__file__).resolve().parent.parent / "examples" / "synthetic_t1d_high.vcf"


@pytest.mark.parametrize(
    ("ancestry", "autoantibodies", "reason"),
    [("EUR", "negative", "high"), ("AFR", "positive", "autoantibod")],
)
def test_default_triage_skips_monogenic_screen(
    pipeline, clinical, tmp_path, monkeypatch, ancestry, autoantibodies, reason,
):
    """Use the same clinical inputs and genome as the existing high-GRS demos."""
    def unexpected_screen(*args, **kwargs):
        pytest.fail("The default VCF run called the monogenic variant screen.")

    monkeypatch.setattr(pipeline.dbr_monogenic, "screen", unexpected_screen)
    result = pipeline.run(
        HIGH_GRS_VCF, tmp_path,
        clinical=clinical.Clinical(age_at_diagnosis=9.0, autoantibodies=autoantibodies),
        self_reported_ancestry=ancestry,
    )
    assert result["monogenic"]["status"] == "NOT_INDICATED"
    report = (tmp_path / "report.md").read_text(encoding="utf-8").lower()
    assert "monogenic testing is not indicated" in report
    assert reason in report


def test_override_runs_screen_and_replays(pipeline, tmp_path):
    args = [
        "--input", str(HIGH_GRS_VCF), "--output", str(tmp_path),
        "--self-reported-ancestry", "EUR", "--override-monogenic-triage",
    ]
    assert pipeline.main(args) == 0
    import json
    result = json.loads((tmp_path / "result.json").read_text())["data"]
    assert result["monogenic"]["status"] == "SCREENED"
    assert result["monogenic_triage"]["override"] is True
    assert "override" in (tmp_path / "report.md").read_text().lower()
    assert "--override-monogenic-triage" in (tmp_path / "reproducibility/commands.sh").read_text()


def test_synthesis_withholds_unverified_implications():
    from dbr_testkit import load
    synthesis = load("dbr_clinical_synthesis")
    evidence = synthesis.load_evidence()
    evidence["implications"]["GCK-MODY"]["treatment"]["verified"] = False
    result = synthesis.synthesise("GCK-MODY", evidence)
    assert "consistent with GCK-MODY" in result["statement"]
    assert "if confirmed in an accredited laboratory" in result["statement"].lower()
    assert "treatment" in result["withheld"]
    assert not any(row["topic"] == "treatment" for row in result["implications"])


def test_actionable_abstention_in_qatari_case(pipeline, clinical, tmp_path):
    fixtures = Path(__file__).resolve().parent / "clinical_validation/fixtures"
    result = pipeline.run(
        fixtures / "synthetic_qatari_ambiguous.vcf", tmp_path,
        clinical=clinical.Clinical(autoantibodies="negative", family_history="parent_and_relatives"),
        self_reported_ancestry="MID",
    )
    synthesis = result["clinical_synthesis"]
    assert result["monogenic"]["findings"] == []
    assert result["t1d"]["gate"]["verdict"] == "ABSTAIN"
    assert synthesis["consistent_with"] is None
    report = (tmp_path / "report.md").read_text().lower()
    assert "accredited" in report
    assert "family segregation" in report
    assert "regional frequency evidence is insufficient" in report
