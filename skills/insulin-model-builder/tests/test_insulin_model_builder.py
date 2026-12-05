"""End to end: the builder, run exactly as on a real dataset, recovers the planted formula and keeps its promises."""

import importlib.util
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def load(name):
    path = SKILL_DIR / f"{name}.py"
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(path):
        return cached
    sys.path.insert(0, str(SKILL_DIR.parent.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytestmark = pytest.mark.slow
FAST = ["--outer-folds", "3", "--inner-folds", "3", "--bootstrap", "200", "--seed", "1"]
INDICES = SKILL_DIR / "examples" / "indices_iir_demo.json"
SCRIPT = SKILL_DIR / "insulin_model_builder.py"


def _run(argv):
    mod = load("insulin_model_builder")
    mod.main([str(a) for a in argv])


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory):
    synth = load("imb_synth")
    d = tmp_path_factory.mktemp("e2e")
    csv_p, dic_p, truth_p = synth.write_demo_files(d / "in", n=500, seed=10)
    out = d / "out"
    _run(["--input", csv_p, "--dictionary", dic_p, "--indices", INDICES, "--planted-truth", truth_p, "--output", out,
          "--ir-cutoff", "5.0", "--ir-cutoff-unit", "mg/kg/min", *FAST])
    return out, (csv_p, dic_p, truth_p)


def _res(out):
    return json.loads((Path(out) / "result.json").read_text())


def test_all_outputs_exist(run_dir):
    out, _ = run_dir
    for rel in ("report.md", "tripod_ai_checklist.md", "result.json", "tables/performance.csv", "tables/paired_tests.csv",
                "tables/comparators.csv", "tables/skipped_indices.csv", "tables/models.csv", "tables/oof_predictions.csv",
                "exports/imb_scoring.py", "exports/model_T1.json", "exports/model_T4.json",
                "figures/performance_by_tier.png", "figures/observed_vs_predicted.png", "figures/bland_altman.png",
                "figures/calibration.png", "figures/roc.png",
                "reproducibility/commands.sh", "reproducibility/environment.yml", "reproducibility/checksums.sha256"):
        assert (out / rel).is_file() and (out / rel).stat().st_size > 0, rel


def test_the_planted_formula_is_recovered(run_dir):
    out, _ = run_dir
    rec = _res(out)["data"]["planted_recovery"]
    assert rec["T3"]["recovered"] and rec["T3"]["same_terms"], rec["T3"]
    assert rec["T3"]["max_rel_coef_error"] < 0.2
    assert rec["T4"]["same_terms"], "OGTT distractors must not displace the true terms"
    # below tier 3 the insulin term cannot exist, so the formula cannot be recovered there
    assert not rec["T1"]["recovered"] and not rec["T2"]["recovered"]


def test_cost_tiers_order_performance_and_boosting_is_a_ceiling_not_a_winner_by_default(run_dir):
    out, _ = run_dir
    perf = pd.read_csv(out / "tables" / "performance.csv")
    sp = perf[perf.subject == "symbolic"].set_index("tier")["spearman"]
    # margin 0.10: the noisier pop_B of the demo cohort dilutes the pooled T3 gain (it was 0.15 before the population label)
    assert sp["T3"] > sp["T2"] > 0.2 and sp["T3"] > sp["T1"] + 0.10
    ceiling = perf[perf.subject == "gradient_boosting"].set_index("tier")["spearman"]
    assert ceiling["T3"] < sp["T3"] + 0.05, "boosting cannot beat the true formula by much"
    for c in ("pearson", "pearson_ci_low", "pearson_ci_high", "spearman_ci_low", "spearman_ci_high", "auc", "auc_ci_low",
              "auc_ci_high", "rmse", "r2", "n"):
        assert c in perf.columns
    assert (perf.pearson_ci_low < perf.pearson).all() and (perf.pearson < perf.pearson_ci_high).all()


def test_comparators_skip_every_formula_not_in_source_and_list_them(run_dir):
    out, _ = run_dir
    sk = pd.read_csv(out / "tables" / "skipped_indices.csv")
    assert set(sk.id) == {"stumvoll", "gutt", "ogis", "predim", "avignon"}
    assert sk.set_index("id").loc["gutt", "reason"].startswith("formula not in source")
    comp = pd.read_csv(out / "tables" / "comparators.csv")
    assert {"homa_ir", "quicki", "matsuda_isi", "spise", "tyg", "tyg_bmi", "mets_ir", "tg_hdl_ratio"} <= set(comp.id)
    report = (out / "report.md").read_text()
    assert "Skipped indices" in report and "stumvoll" in report.lower()


def test_paired_comparison_against_every_computed_index(run_dir):
    out, _ = run_dir
    pt = pd.read_csv(out / "tables" / "paired_tests.csv")
    perf = pd.read_csv(out / "tables" / "performance.csv")
    n_idx = len(pd.read_csv(out / "tables" / "comparators.csv"))
    assert n_idx == 8
    sub = pt[(pt.tier == "T3") & (pt.model == "symbolic")]
    assert set(sub.index_id) == set(pd.read_csv(out / "tables" / "comparators.csv").id) and len(sub) == n_idx
    for c in ("delta_auc", "delong_p", "delong_p_holm", "delta_pearson", "williams_p", "williams_p_holm",
              "delta_spearman", "delta_spearman_ci_low", "delta_spearman_ci_high", "n_paired"):
        assert c in pt.columns
    homa = sub[sub.index_id == "homa_ir"].iloc[0]
    assert homa.delta_pearson > 0 and homa.williams_p < 0.05          # M is built from I0, HDL-C and BMI, not glucose
    assert (pt.n_paired > 50).all()


def test_same_participants_for_model_and_comparators(run_dir):
    out, _ = run_dir
    perf = pd.read_csv(out / "tables" / "performance.csv")
    pt = pd.read_csv(out / "tables" / "paired_tests.csv")
    t3 = perf[perf.tier == "T3"]
    n_model = int(t3[t3.subject == "symbolic"].n.iloc[0])
    idx_rows = t3[t3.kind == "index"]
    assert len(idx_rows) == len(pd.read_csv(out / "tables" / "comparators.csv"))
    assert (idx_rows.n <= n_model).all()
    sub = pt[(pt.tier == "T3") & (pt.model == "symbolic")].set_index("index_id")
    for _, r in idx_rows.iterrows():
        assert sub.loc[r.subject, "n_paired"] == r.n          # the paired test used exactly the comparator's participants
    assert (perf[perf.kind == "index"].orientation.isin([-1, 1])).all()


def test_best_model_per_tier_is_exportable_and_scores_like_the_report(run_dir):
    out, _ = run_dir
    best = _res(out)["data"]["best_per_tier"]
    assert set(best) == {"T1", "T2", "T3", "T4"}
    assert all(b["method"] in ("elastic_net", "symbolic") for b in best.values())   # boosting is a ceiling, not exported
    mod = load("imb_runtime")
    m = mod.load_model(out / "exports" / "model_T3.json")
    v = {x["name"] for x in m.spec["variables"]}
    rec = {"BMI": (27.0, "kg/m2"), "HDL_C": (1.3, "mmol/L"), "I0": (60.0, "pmol/L"), "TG": (1.2, "mmol/L"),
           "G0": (5.0, "mmol/L"), "AGE": (45.0, "years"), "SBP": (120.0, "mmHg"), "WAIST": (92.0, "cm"),
           "LDL_C": (3.0, "mmol/L"), "SEX": ("F", "category")}
    s = m.score({k: r for k, r in rec.items() if k in v})
    assert 0 < s < 25
    with pytest.raises(mod.ScoringError):
        m.score({k: r for k, r in rec.items() if k in v and k != "I0"})


def test_report_contents_and_privacy(run_dir):
    out, (csv_p, dic_p, truth_p) = run_dir
    text = (out / "report.md").read_text()
    assert "ClawBio is a research and educational tool. It is not a medical device" in text
    for needle in ("Bland", "calibration", "DeLong", "Williams", "nested", "Skipped indices", "TRIPOD+AI", "T3"):
        assert needle.lower() in text.lower(), needle
    blob = text + (out / "result.json").read_text() + (out / "tripod_ai_checklist.md").read_text()
    assert str(csv_p.parent) not in blob and str(Path.home()) not in blob
    assert csv_p.name in blob                                   # the file name, not the path, is recorded
    head = (out / "tables" / "oof_predictions.csv").read_text().splitlines()[0].split(",")
    assert "participant" not in " ".join(head).lower() and "row" in head          # positions, not ids


def test_result_json_envelope_and_ir_definition(run_dir):
    out, _ = run_dir
    r = _res(out)
    assert r["skill"] == "insulin-model-builder" and r["summary"]["n_tiers"] == 4
    ir = r["data"]["ir_definition"]
    assert ir["cutoff"] == 5.0 and ir["unit"] == "mg/kg/min" and ir["rule"].startswith("M <")
    assert 0 < ir["n_events"] < r["summary"]["n_participants"]
    assert r["data"]["skipped_indices"] and r["data"]["synthetic_planted"] is True


def test_checksums_cover_every_output_and_verify(run_dir):
    out, _ = run_dir
    lines = (out / "reproducibility" / "checksums.sha256").read_text().strip().splitlines()
    labels = {l.split("  ", 1)[1] for l in lines}
    assert {"report.md", "result.json", "exports/imb_scoring.py", "tables/performance.csv"} <= labels
    for l in lines:
        h, lab = l.split("  ", 1)
        assert hashlib.sha256((out / lab).read_bytes()).hexdigest() == h, lab
    assert "" in (out / "reproducibility" / "commands.sh").read_text()


def test_ir_cutoff_in_another_unit_gives_the_same_labels(run_dir, tmp_path):
    out, (csv_p, dic_p, truth_p) = run_dir
    out2 = tmp_path / "o2"
    _run(["--input", csv_p, "--dictionary", dic_p, "--indices", INDICES, "--output", out2,
          "--ir-cutoff", "27.755", "--ir-cutoff-unit", "umol/kg/min", *FAST])
    a, b = _res(out)["data"]["ir_definition"], _res(out2)["data"]["ir_definition"]
    assert a["n_events"] == b["n_events"] and b["cutoff"] == pytest.approx(5.0, abs=0.01) and b["unit"] == "mg/kg/min"
    assert _res(out2)["data"]["planted_recovery"] is None


def test_a_real_dataset_drops_in_without_code_changes(run_dir, tmp_path):
    """Other column names, other units, shuffled columns, an extra id column and unused columns: same answer."""
    out, (csv_p, dic_p, truth_p) = run_dir
    raw = pd.read_csv(csv_p)
    dic = pd.read_csv(dic_p).fillna("")
    ren = {c: f"RISC_{c.upper()}" for c in raw.columns}
    raw2 = raw.rename(columns=ren)
    raw2["centre_notes"] = "free text, never read"
    raw2 = raw2[list(raw2.columns[::-1])]
    d2 = dic.copy()
    d2["column"] = d2["column"].map(ren)
    csv2, dic2 = tmp_path / "risc_like.csv", tmp_path / "risc_like_dictionary.csv"
    raw2.to_csv(csv2, index=False)
    d2.to_csv(dic2, index=False)
    out2 = tmp_path / "o3"
    _run(["--input", csv2, "--dictionary", dic2, "--indices", INDICES, "--output", out2,
          "--ir-cutoff", "5.0", "--ir-cutoff-unit", "mg/kg/min", *FAST])
    a = pd.read_csv(out / "tables" / "performance.csv").set_index(["tier", "subject"])
    b = pd.read_csv(out2 / "tables" / "performance.csv").set_index(["tier", "subject"])
    np.testing.assert_allclose(a.spearman.to_numpy(), b.loc[a.index].spearman.to_numpy(), atol=1e-6)
    assert "RISC_" not in (out2 / "exports" / "model_T3.json").read_text()      # models speak canonical variable names


def test_tiers_without_variables_are_skipped_and_said_so(tmp_path):
    synth = load("imb_synth")
    csv_p, dic_p, _ = synth.write_demo_files(tmp_path / "in", n=260, seed=2)
    raw = pd.read_csv(csv_p)
    dic = pd.read_csv(dic_p).fillna("")
    ogtt = [c for c, v in zip(dic["column"], dic["variable"]) if re.fullmatch(r"[GI](30|60|90|120)", str(v))]
    raw.drop(columns=ogtt).to_csv(csv_p, index=False)
    dic[~dic["column"].isin(ogtt)].to_csv(dic_p, index=False)
    out = tmp_path / "o"
    _run(["--input", csv_p, "--dictionary", dic_p, "--indices", INDICES, "--output", out, *FAST])
    r = _res(out)
    assert r["summary"]["n_tiers"] == 3 and r["data"]["tiers_skipped"] == {"T4": "no OGTT variables in the dictionary"}
    assert "T4" in (out / "report.md").read_text() and "no OGTT variables" in (out / "report.md").read_text()
    sk = {s["id"]: s["reason"] for s in r["data"]["skipped_indices"]}
    assert "matsuda_isi" in sk and "missing" in sk["matsuda_isi"]


def test_cli_errors_are_clear(tmp_path, run_dir):
    _, (csv_p, dic_p, _) = run_dir
    py = [sys.executable, str(SCRIPT)]
    r = subprocess.run([*py, "--input", str(csv_p), "--output", str(tmp_path / "x")], capture_output=True, text=True)
    assert r.returncode != 0 and "--dictionary" in r.stderr
    r = subprocess.run([*py, "--input", str(csv_p), "--dictionary", str(dic_p), "--output", str(tmp_path / "x")],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "--indices" in r.stderr
    r = subprocess.run([*py, "--output", str(tmp_path / "x")], capture_output=True, text=True)
    assert r.returncode != 0 and "--input" in r.stderr
    r = subprocess.run([*py, "--demo", "--ir-cutoff", "5", "--output", str(tmp_path / "x")], capture_output=True, text=True)
    assert r.returncode != 0 and "--ir-cutoff-unit" in r.stderr


def test_existing_output_is_flagged_before_overwriting(run_dir, capsys):
    out, (csv_p, dic_p, _) = run_dir
    small = ["--outer-folds", "3", "--inner-folds", "3", "--bootstrap", "50", "--seed", "1"]
    _run(["--input", csv_p, "--dictionary", dic_p, "--indices", INDICES, "--output", out, *small])
    assert "overwritten" in capsys.readouterr().err
