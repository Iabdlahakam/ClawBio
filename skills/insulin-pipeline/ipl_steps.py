"""ipl_steps.py: run insulin-index-review, insulin-evidence-mapper and insulin-model-builder in order on demo data.

Each step is the skill's own script, run as a subprocess with its own --output under <out>/steps/. The index review's
indices.json is handed to the evidence mapper and the model builder, so the formulas the builder compares against are the
ones the review just extracted. The model builder is not run with its own --demo flag (which pins its bundled indices
file); it gets the same bundled synthetic cohort, dictionary and planted truth through --input, --dictionary and
--planted-truth. The evidence mapper runs on its own synthetic fixture: it does not supply the cohort.

Public surface: STEP_DIRS, StepResult, StepFailed, run_step, run_chain
"""

from __future__ import annotations

import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

_SKILLS = Path(__file__).resolve().parent.parent
SCRIPTS = {
    "insulin-index-review": _SKILLS / "insulin-index-review" / "insulin_index_review.py",
    "insulin-evidence-mapper": _SKILLS / "insulin-evidence-mapper" / "insulin_evidence_mapper.py",
    "insulin-model-builder": _SKILLS / "insulin-model-builder" / "insulin_model_builder.py",
}
STEP_DIRS = {"insulin-index-review": "1-insulin-index-review", "insulin-evidence-mapper": "2-insulin-evidence-mapper",
             "insulin-model-builder": "3-insulin-model-builder"}
MODEL_EXAMPLES = _SKILLS / "insulin-model-builder" / "examples"
PASSTHROUGH = ("--outer-folds", "--inner-folds", "--bootstrap", "--seed")
TAIL = 1500


@dataclass
class StepResult:
    name: str
    returncode: int
    seconds: float
    stderr_tail: str = ""


class StepFailed(RuntimeError):
    def __init__(self, result: StepResult):
        self.result = result
        super().__init__(f"step {result.name} failed (exit code {result.returncode}); last output: "
                         f"{result.stderr_tail.strip() or 'none'}")


def run_step(name: str, argv: list[str], out_dir: Path) -> StepResult:
    t0 = time.monotonic()
    proc = subprocess.run([sys.executable, str(SCRIPTS[name]), *argv], capture_output=True, text=True, errors="replace")
    return StepResult(name=name, returncode=proc.returncode, seconds=round(time.monotonic() - t0, 1),
                      stderr_tail=(proc.stderr or proc.stdout)[-TAIL:])


def run_chain(out: Path, passthrough: dict[str, str], *, runner=run_step) -> list[StepResult]:
    """Run the three steps; stop at the first failure with StepFailed. `passthrough` flags go to the model builder."""
    out = Path(out)
    d = {k: out / "steps" / v for k, v in STEP_DIRS.items()}
    indices = d["insulin-index-review"] / "indices.json"
    plan = [
        ("insulin-index-review", ["--demo", "--output", str(d["insulin-index-review"])]),
        ("insulin-evidence-mapper", ["--demo", "--indices", str(indices), "--output", str(d["insulin-evidence-mapper"])]),
        ("insulin-model-builder", ["--input", str(MODEL_EXAMPLES / "demo_clamp.csv"),
                                   "--dictionary", str(MODEL_EXAMPLES / "demo_dictionary.csv"),
                                   "--indices", str(indices),
                                   "--planted-truth", str(MODEL_EXAMPLES / "demo_planted_truth.json"),
                                   *[x for k in PASSTHROUGH if k in passthrough for x in (k, str(passthrough[k]))],
                                   "--output", str(d["insulin-model-builder"])]),
    ]
    results = []
    for name, argv in plan:
        res = runner(name, argv, d[name])
        results.append(res)
        if res.returncode != 0:
            raise StepFailed(res)
    return results
