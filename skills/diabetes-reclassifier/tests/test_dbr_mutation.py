"""Tests for dbr_mutation.py, the reproducible mutation check of the skill's safety rules.

Known answer for the score: killed / (killed + survived), so 3 killed of 4 is 0.75; a mutation that could not be applied or
whose run errored is not a kill and makes the score unavailable rather than inflating it.
"""

import json
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

SKILL = Path(__file__).resolve().parent.parent
REQUIRED_RULES = {"strand_guessing", "source_quote_not_checked", "african_ancestry_reported", "array_screened", "refuted_genes_not_listed",
                  "classification_rederived", "partition_dominance_without_separation", "medicine_advice_added", "abstain_still_scores",
                  "protective_allele_read_literally", "disclaimer_dropped", "vus_is_a_finding", "array_scored_for_type1", "hla_row_counted_as_coverable"}


@pytest.fixture(scope="module")
def mut():
    from dbr_testkit import load
    return load("dbr_mutation")


@pytest.fixture(scope="module")
def spec():
    return json.loads((SKILL / "mutation" / "mutations.json").read_text(encoding="utf-8"))


def test_the_mutation_list_has_unique_ids_and_every_required_field(spec):
    ms = spec["mutations"]
    assert len({m["id"] for m in ms}) == len(ms) >= 30
    for m in ms:
        assert {"id", "rule", "file", "old", "new", "description"} <= set(m) and m["old"] != m["new"] and m["description"]


def test_the_list_covers_the_named_safety_rules(spec):
    assert REQUIRED_RULES <= {m["rule"] for m in spec["mutations"]}


def test_every_mutation_applies_exactly_once_to_the_current_source_and_still_compiles(mut, spec):
    for m in spec["mutations"]:
        src = (SKILL / m["file"]).read_text(encoding="utf-8")
        assert src.count(m["old"]) == 1, f"{m['id']}: old text must occur exactly once in {m['file']}"
        compile(mut.apply_mutation(src, m["old"], m["new"]), m["file"], "exec")


def test_apply_mutation_refuses_missing_or_repeated_text(mut):
    with pytest.raises(mut.MutationError):
        mut.apply_mutation("a b c", "zzz", "y")
    with pytest.raises(mut.MutationError):
        mut.apply_mutation("a a", "a", "b")
    assert mut.apply_mutation("x == 1", "==", "!=") == "x != 1"


@given(st.text(alphabet="abc ", min_size=1, max_size=20), st.text(alphabet="xyz", min_size=1, max_size=5))
def test_a_mutation_is_undone_by_applying_its_reverse(mut, base, new):
    src = base + "|" + "Q"                       # "Q" occurs once: base has no capital letters
    assert mut.apply_mutation(mut.apply_mutation(src, "Q", new + "Q"), new + "Q", "Q") == src


def test_kill_score_known_answers(mut):
    assert mut.summarise(["killed", "killed", "killed", "survived"]) == {"total": 4, "killed": 3, "survived": 1, "error": 0, "kill_score": 0.75, "complete": True}
    s = mut.summarise(["killed", "error"])
    assert s["kill_score"] is None and s["complete"] is False                # an errored run never counts as a kill
    assert mut.summarise([])["kill_score"] is None


def test_exit_codes_are_classified_strictly(mut):
    assert mut.classify(1) == "killed" and mut.classify(0) == "survived"
    assert {mut.classify(c) for c in (2, 3, 4, 5, -9)} == {"error"}          # collection errors, usage errors and timeouts are not kills


def test_run_all_uses_the_injected_runner_and_never_touches_the_skill_source(mut, spec, tmp_path):
    before = {p.name: p.read_bytes() for p in SKILL.glob("*.py")}
    seen = []

    def runner(mutant_dir, test_args):
        seen.append(mutant_dir)
        killed = "dbr_genotype.py" in {p.name for p in Path(mutant_dir).glob("*.py")}
        return (1 if "M0" in str(test_args) or killed else 0), ["tests/x.py::test_a FAILED"]

    out = mut.run_all({"mutations": spec["mutations"][:3]}, baseline_runner=lambda: 0, runner=runner, mirror_root=tmp_path)
    assert [r["id"] for r in out["results"]] == [m["id"] for m in spec["mutations"][:3]]
    assert before == {p.name: p.read_bytes() for p in SKILL.glob("*.py")}
    assert len(set(seen)) == len(seen) == 3                                     # a fresh copy per mutation


def test_a_failing_baseline_stops_the_run(mut, spec, tmp_path):
    with pytest.raises(mut.BaselineFailed):
        mut.run_all({"mutations": spec["mutations"][:1]}, baseline_runner=lambda: 1, runner=lambda d, a: (1, []), mirror_root=tmp_path)


def test_the_result_artifact_has_no_absolute_paths_and_records_the_date_and_every_mutation(mut, spec, tmp_path):
    out = mut.run_all({"mutations": spec["mutations"][:2]}, baseline_runner=lambda: 0, runner=lambda d, a: (1, ["t FAILED"]), mirror_root=tmp_path)
    path = mut.write_result(out, spec, tmp_path / "res", date="2026-12-06")
    assert path.name == "mutation_result_2026-12-06.json"
    text = path.read_text(encoding="utf-8")
    assert str(tmp_path) not in text and "/Users/" not in text
    data = json.loads(text)
    assert data["date"] == "2026-12-06" and len(data["results"]) == 2 and data["summary"]["kill_score"] == 1.0
    assert data["results"][0]["old"] and data["results"][0]["new"]           # the list is saved with the result


def test_the_mutated_suite_excludes_this_tools_own_tests(mut):
    """The first full runs killed seven mutations through test_dbr_mutation.py itself (it reads the mutated copy), because
    --ignore and --ignore-glob were not honoured under the repo's pytest.ini; --deselect is. Deselect by node id."""
    args = mut.suite_args(Path("whatever") / "skills" / "diabetes-reclassifier")
    assert "--deselect=skills/diabetes-reclassifier/tests/test_dbr_mutation.py" in args
    assert not [a for a in args if a.startswith("--ignore")]


def test_the_exclusion_really_removes_the_tests_from_collection_in_a_real_mirror(mut, tmp_path):
    """Behavioural check in the same kind of mirror the runner uses (the repo's own pytest.ini applies there)."""
    import subprocess, sys
    skill = mut.make_mirror(tmp_path / "m")
    root = skill.parent.parent
    base = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "skills/diabetes-reclassifier/tests"]
    everything = subprocess.run(base, cwd=root, capture_output=True, text=True).stdout
    excluded = subprocess.run(base + [a for a in mut.suite_args(skill) if a.startswith("--deselect")], cwd=root, capture_output=True, text=True).stdout
    assert "test_dbr_mutation.py::" in everything
    assert "test_dbr_mutation" not in excluded and "test_dbr_gate.py::" in excluded
