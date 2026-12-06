"""dbr_mutation.py: reproducible mutation check of the diabetes-reclassifier safety rules (maintainer tool, not a skill run).

It applies each mutation in `mutation/mutations.json` to a fresh copy of the skill, runs the skill's own test suite against the
copy, and reports which mutations the suite kills. A mutation is KILLED when the suite then fails (pytest exit code 1) and
SURVIVES when it still passes (exit code 0). Anything else (a collection error, a usage error, a timeout) is an ERROR and is
never counted as a kill. The kill score is killed / (killed + survived), and is withheld when any run errored.

Safety of the checkout: the mutation is applied to a copy in a temporary directory that symlinks the rest of the repo; the
skill's own files are never written. The result file is written only under --output.

Scope, stated so the score is not over-read: the suite run against each copy excludes this tool's own tests, and the
demo-snapshot test shells out to the repo's unmutated `clawbio` entry point, so it does not see a mutation.

    uv run python skills/diabetes-reclassifier/dbr_mutation.py --output out_mutation
    uv run python skills/diabetes-reclassifier/dbr_mutation.py --output out_mutation --only M01 M07

Public surface: apply_mutation, classify, summarise, run_all, write_result, MutationError, BaselineFailed
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date as _date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO_ROOT = SKILL_DIR.parent.parent
SKILL_NAME = SKILL_DIR.name
DEFAULT_MUTATIONS = SKILL_DIR / "mutation" / "mutations.json"
TEST_ARGS = [f"skills/{SKILL_NAME}/tests", "-x", "-q", "--tb=no", "-p", "no:cacheprovider"]
_SKIP_TOP = {"skills", ".git", ".venv", "__pycache__", ".pytest_cache", ".hypothesis", "output"}


class MutationError(ValueError):
    """The text to mutate is missing, or occurs more than once."""


class BaselineFailed(RuntimeError):
    """The unmutated suite does not pass, so no kill can be trusted."""


def apply_mutation(source: str, old: str, new: str) -> str:
    n = source.count(old)
    if n != 1:
        raise MutationError(f"the text to replace must occur exactly once, found {n} times: {old[:60]!r}")
    return source.replace(old, new)


def classify(returncode: int) -> str:
    return {1: "killed", 0: "survived"}.get(returncode, "error")


def summarise(statuses: list[str]) -> dict:
    killed, survived = statuses.count("killed"), statuses.count("survived")
    error = len(statuses) - killed - survived
    complete = bool(statuses) and error == 0
    return {"total": len(statuses), "killed": killed, "survived": survived, "error": error,
            "kill_score": round(killed / (killed + survived), 4) if complete else None, "complete": complete}


def make_mirror(root: Path) -> Path:
    """A throwaway repo root: every top-level entry symlinked, `skills/` rebuilt so only this skill is a real copy."""
    root.mkdir(parents=True, exist_ok=True)
    for p in REPO_ROOT.iterdir():
        if p.name not in _SKIP_TOP:
            (root / p.name).symlink_to(p)
    skills = root / "skills"
    skills.mkdir()
    for p in (REPO_ROOT / "skills").iterdir():
        if p.name != SKILL_NAME:
            (skills / p.name).symlink_to(p)
    dest = skills / SKILL_NAME
    shutil.copytree(SKILL_DIR, dest, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".hypothesis"))
    return dest


def suite_args(skill_copy: Path) -> list[str]:
    """pytest arguments for one copy. The tool's own tests are deselected by node id: they read the mutated source, so they would
    'kill' mutations for the wrong reason. (--ignore and --ignore-glob were tried and are not honoured under the repo's pytest.ini.)"""
    return [*TEST_ARGS, f"--deselect=skills/{Path(skill_copy).name}/tests/test_dbr_mutation.py"]


def pytest_runner(skill_copy: Path, test_args: list[str] | None = None, timeout: int = 900) -> tuple[int, list[str]]:
    root = Path(skill_copy).parent.parent
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", *(test_args or suite_args(skill_copy))], cwd=root, capture_output=True, text=True,
                           timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return -9, []
    failed = [ln.split(" - ")[0].removeprefix("FAILED ").removeprefix("ERROR ").strip() for ln in p.stdout.splitlines() if ln.startswith(("FAILED ", "ERROR "))]
    return p.returncode, failed


def run_all(spec: dict, baseline_runner=None, runner=None, mirror_root: Path | None = None, test_args: list[str] | None = None,
            timeout: int = 900) -> dict:
    runner = runner or (lambda d, a: pytest_runner(d, a, timeout))
    owns = mirror_root is None
    base = Path(tempfile.mkdtemp(prefix="dbr_mut_")) if owns else Path(mirror_root)
    try:
        if baseline_runner is None:
            rc, _ = runner(make_mirror(base / "baseline"), test_args)
        else:
            rc = baseline_runner()
        if rc != 0:
            raise BaselineFailed(f"the unmutated suite exited {rc}; fix it before measuring mutations")
        results = []
        for m in spec["mutations"]:
            skill_copy = make_mirror(base / m["id"])
            target = skill_copy / m["file"]
            target.write_text(apply_mutation(target.read_text(encoding="utf-8"), m["old"], m["new"]), encoding="utf-8")
            t0 = time.monotonic()
            rc, failed = runner(skill_copy, test_args)
            results.append({**{k: m[k] for k in ("id", "rule", "file", "description", "old", "new")}, "status": classify(rc),
                            "pytest_exit_code": rc, "first_failing_tests": failed[:3], "seconds": round(time.monotonic() - t0, 1)})
            shutil.rmtree(base / m["id"], ignore_errors=True)
        return {"baseline_passed": True, "results": results, "summary": summarise([r["status"] for r in results])}
    finally:
        if owns:
            shutil.rmtree(base, ignore_errors=True)


def _git_head() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def write_result(out: dict, spec: dict, output_dir: Path, date: str | None = None) -> Path:
    date = date or _date.today().isoformat()
    files = sorted({r["file"] for r in out["results"]})
    doc = {"tool": "dbr_mutation.py", "date": date, "skill": SKILL_NAME, "git_commit": _git_head(),
           "python": platform.python_version(), "test_command": "pytest " + " ".join(TEST_ARGS) + " --deselect=skills/diabetes-reclassifier/tests/test_dbr_mutation.py",
           "description": spec.get("description", ""),
           "source_sha256_before_mutation": {f: hashlib.sha256((SKILL_DIR / f).read_bytes()).hexdigest() for f in files if (SKILL_DIR / f).exists()},
           "baseline_passed": out["baseline_passed"], "summary": out["summary"], "results": out["results"],
           "scope_note": ("The demo-snapshot test calls the repo's unmutated clawbio entry point and so does not observe a mutation; "
                          "tests/test_dbr_mutation.py is deselected from each run. The score covers only this mutation list.")}
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"mutation_result_{date}.json"
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--output", required=True, help="directory for mutation_result_<date>.json (nothing else is written)")
    ap.add_argument("--mutations", default=str(DEFAULT_MUTATIONS))
    ap.add_argument("--only", nargs="*", help="run only these mutation ids")
    ap.add_argument("--date", help="override the date in the file name (default today)")
    ap.add_argument("--timeout", type=int, default=900, help="seconds allowed per suite run")
    args = ap.parse_args(argv)
    spec = json.loads(Path(args.mutations).read_text(encoding="utf-8"))
    if args.only:
        spec = {**spec, "mutations": [m for m in spec["mutations"] if m["id"] in set(args.only)]}
    try:
        out = run_all(spec, timeout=args.timeout)
    except BaselineFailed as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    path = write_result(out, spec, Path(args.output), args.date)
    s = out["summary"]
    for r in out["results"]:
        print(f"{r['id']} {r['status']:<8} {r['rule']}")
    print(f"killed {s['killed']} of {s['total']}; survived {s['survived']}; error {s['error']}; kill score {s['kill_score']}; wrote {path.name}")
    return 0 if s["complete"] and s["survived"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
