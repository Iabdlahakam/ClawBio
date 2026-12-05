"""insulin-pipeline: chains insulin-index-review -> insulin-evidence-mapper -> insulin-model-builder into one HTML report."""

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
ROOT = SKILL_DIR.parent.parent


def load(name):
    path = SKILL_DIR / f"{name}.py"
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(path):
        return cached
    sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _perf(tier, subject, kind, rho, lo, hi, auc=0.9, n=400):
    return {"tier": tier, "subject": subject, "kind": kind, "n": n, "n_events": 100, "spearman": rho,
            "spearman_ci_low": lo, "spearman_ci_high": hi, "auc": auc, "auc_ci_low": auc - .03, "auc_ci_high": auc + .03,
            "rmse": 0.6, "best_exportable": subject == "symbolic"}


def _ctx(synthetic=True):
    flag = {"tier": "T3", "kind": "model", "subject": "symbolic", "stratifier": "population", "subgroup": "pop_B", "n": 138,
            "spearman": 0.766, "spearman_ci_low": 0.69, "spearman_ci_high": 0.83, "others_spearman": 0.927, "auc": 0.87,
            "auc_ci_low": 0.8, "auc_ci_high": 0.92, "others_auc": 0.96, "status": "flagged", "status_auc": "watch",
            "drop_spearman": 0.161, "drop_spearman_ci_low": 0.08, "drop_spearman_ci_high": 0.24, "n_events": 30}
    return {
        "synthetic": synthetic,
        "steps": [{"name": "insulin-index-review", "seconds": 1.2}, {"name": "insulin-evidence-mapper", "seconds": 0.9},
                  {"name": "insulin-model-builder", "seconds": 40.0}],
        "iir": {"n_indices": 13, "n_omics": 5, "n_values": 168, "unverified_quotes": 0,
                "formula_status": {"extracted": 8, "partial": 1, "not_in_source": 4}},
        "iem": {"verdict_counts": {"READY_TO_ANALYZE": 1, "MISSING_INFORMATION": 2}, "n_papers": 6, "n_datasets": 6,
                "analyses": ["spise-vs-clamp"], "synthetic_demo": True},
        "imb": {
            "n_participants": 496, "ir_rule": "M < 4.1 mg/kg/min", "m_unit": "mg/kg/min",
            "best_per_tier": {
                "T2": {"method": "symbolic", "formula": "1 + BMI", "n": 460, "spearman": {"estimate": 0.76, "ci_low": 0.72, "ci_high": 0.80},
                       "auc": {"auc": 0.87, "ci_low": 0.84, "ci_high": 0.90}, "boosting_ceiling_spearman": 0.74},
                "T3": {"method": "symbolic", "formula": "6 + 2*ln(HDL_C) <0.3 & x", "n": 462,
                       "spearman": {"estimate": 0.93, "ci_low": 0.91, "ci_high": 0.94},
                       "auc": {"auc": 0.96, "ci_low": 0.93, "ci_high": 0.97}, "boosting_ceiling_spearman": 0.92}},
            "performance": [_perf("T2", "symbolic", "model", .76, .72, .80), _perf("T2", "tyg", "index", .45, .38, .52),
                            _perf("T3", "symbolic", "model", .93, .91, .94), _perf("T3", "homa_ir", "index", .65, .60, .70)],
            "comparator_tiers": {"tyg": 2, "homa_ir": 3},
            "skipped_indices": [{"id": "gutt", "name": "Gutt", "status": "not_in_source", "reason": "formula not in source"}],
            "recovery": {"T3": {"recovered": True, "same_terms": True, "max_rel_coef_error": 0.07}, "T2": {"recovered": False, "same_terms": False, "max_rel_coef_error": None}},
            "planted": {"intercept": 6.5, "noise_sd": 0.6, "terms": [{"coef": 2.2, "expr": "ln(HDL_C)"}]},
            "recovered_formula": {"T3": "6.1 + 2.1*ln(HDL_C)"},
            "equity": {"stratifiers": [{"name": "population", "levels": ["pop_A", "pop_B"], "n_unrecorded": 0}],
                       "flags": [flag], "watch": [], "rows": [flag], "drop_spearman": 0.1, "drop_auc": 0.05, "min_n": 20},
            "settings": {"outer_folds": 5, "inner_folds": 5, "n_boot": 1000, "seed": 0}},
        "figures": {"performance_by_tier": None, "equity": None},
    }


@pytest.fixture(scope="module")
def report():
    return load("ipl_report")


def test_html_has_every_required_section_in_order(report):
    h = report.build_html(_ctx())
    ids = re.findall(r'<section id="([a-z-]+)"', h)
    assert ids == ["problem", "workflow", "results", "recovery", "equity", "skipped", "limits"]


def test_synthetic_label_is_unmissable_and_first(report):
    h = report.build_html(_ctx())
    assert "[SYNTHETIC DEMO]" in re.search(r"<title>(.*?)</title>", h).group(1)
    body = h[h.index("<body"):]
    assert body.index("SYNTHETIC DATA") < body.index('<section id="problem"')
    assert h.count("SYNTHETIC DATA") >= 2               # banner and footer
    assert "SYNTHETIC DATA" not in report.build_html(_ctx(synthetic=False)).split("<style>")[0]


def test_html_is_self_contained_and_leaks_no_path(report):
    h = report.build_html(_ctx())
    assert not re.search(r'(src|href)="https?://', h) and "<script" not in h and "<link" not in h
    assert "/Users/" not in h and "/tmp/" not in h and "/private/" not in h


def test_cell_text_is_escaped(report):
    h = report.build_html(_ctx())
    assert "&lt;0.3 &amp; x" in h and "<0.3 & x" not in h


def test_equity_flags_and_skipped_indices_are_shown_with_their_numbers(report):
    h = report.build_html(_ctx())
    eq = h[h.index('<section id="equity"'):h.index('<section id="skipped"')]
    assert "pop_B" in eq and "flagged" in eq and "0.77" in eq and "0.93" in eq
    sk = h[h.index('<section id="skipped"'):h.index('<section id="limits"')]
    assert "Gutt" in sk and "formula not in source" in sk


def test_equity_section_says_so_when_there_is_no_stratifier(report):
    c = _ctx()
    c["imb"]["equity"] = None
    h = report.build_html(c)
    assert "no SEX or population column" in h[h.index('<section id="equity"'):h.index('<section id="skipped"')]


def test_recovery_section_states_recovered_and_not_recovered_tiers(report):
    h = report.build_html(_ctx())
    rec = h[h.index('<section id="recovery"'):h.index('<section id="equity"')]
    assert "T3" in rec and "recovered" in rec.lower() and "6.5" in rec and "2.2" in rec


def test_key_findings_quote_the_numbers_they_were_given(report):
    f = report.key_findings(_ctx())
    text = " ".join(f)
    assert "0.76" in text and "0.93" in text                 # T2 -> T3 gain, from the inputs
    assert "pop_B" in text and "flagged" in text
    assert "0.65" in text                                    # best published index at T3


def test_key_findings_say_nothing_about_a_flag_when_there_is_none(report):
    c = _ctx()
    c["imb"]["equity"]["flags"] = []
    assert "flagged" not in " ".join(report.key_findings(c)).replace("no subgroup was flagged", "")


# ---- orchestration ------------------------------------------------------------------------------------------------

def test_a_failing_step_stops_the_chain_and_names_the_step(tmp_path):
    steps = load("ipl_steps")
    ran = []

    def fake(name, argv, out_dir):
        ran.append(name)
        return steps.StepResult(name=name, returncode=3 if name == "insulin-evidence-mapper" else 0, seconds=0.1,
                                stderr_tail="boom: network down" if name == "insulin-evidence-mapper" else "")

    with pytest.raises(steps.StepFailed) as ei:
        steps.run_chain(tmp_path, {}, runner=fake)
    assert ran == ["insulin-index-review", "insulin-evidence-mapper"]
    assert "insulin-evidence-mapper" in str(ei.value) and "boom: network down" in str(ei.value)


def test_chain_hands_index_review_output_to_the_next_steps(tmp_path):
    steps = load("ipl_steps")
    calls = {}

    def fake(name, argv, out_dir):
        calls[name] = argv
        return steps.StepResult(name=name, returncode=0, seconds=0.0, stderr_tail="")

    steps.run_chain(tmp_path, {"--bootstrap": "200", "--seed": "3"}, runner=fake)
    iir_json = str(tmp_path / "steps" / "1-insulin-index-review" / "indices.json")
    assert calls["insulin-evidence-mapper"][calls["insulin-evidence-mapper"].index("--indices") + 1] == iir_json
    mb = calls["insulin-model-builder"]
    assert mb[mb.index("--indices") + 1] == iir_json
    assert "--planted-truth" in mb and "--input" in mb and "--dictionary" in mb and "--demo" not in mb
    assert mb[mb.index("--bootstrap") + 1] == "200" and mb[mb.index("--seed") + 1] == "3"


def test_cli_registration_allows_only_the_documented_flags():
    sys.path.insert(0, str(ROOT))
    from clawbio import cli
    e = cli.SKILLS["insulin-pipeline"]
    assert e["script"].name == "insulin_pipeline.py" and e["demo_args"] == ["--demo"] and e["no_input_required"]
    assert {"--outer-folds", "--inner-folds", "--bootstrap", "--seed"} <= set(e["allowed_extra_flags"])


# ---- end to end -----------------------------------------------------------------------------------------------------

@pytest.mark.slow
def test_demo_end_to_end(tmp_path):
    mod = load("insulin_pipeline")
    out = tmp_path / "o"
    mod.main(["--demo", "--output", str(out), "--outer-folds", "3", "--inner-folds", "3", "--bootstrap", "200", "--seed", "1"])
    html = (out / "report.html").read_text(encoding="utf-8")
    assert re.findall(r'<section id="([a-z-]+)"', html) == ["problem", "workflow", "results", "recovery", "equity", "skipped", "limits"]
    assert "SYNTHETIC DATA" in html and "pop_B" in html and "Stumvoll" in html
    assert "<svg" in html and "data:image/png;base64," in html
    assert "/Users/" not in html and str(tmp_path) not in html
    for rel in ("steps/1-insulin-index-review/indices.json", "steps/2-insulin-evidence-mapper/result.json",
                "steps/3-insulin-model-builder/tables/equity.csv", "result.json", "report.md",
                "reproducibility/commands.sh", "reproducibility/environment.yml", "reproducibility/checksums.sha256"):
        assert (out / rel).is_file(), rel
    r = json.loads((out / "result.json").read_text())
    assert r["summary"]["synthetic"] is True and r["summary"]["steps_run"] == 3
    assert r["data"]["planted_recovery"]["T3"]["recovered"] is True
    assert r["summary"]["n_equity_flags"] >= 1
    assert str(tmp_path) not in json.dumps(r)
    assert "not a medical device" in html
