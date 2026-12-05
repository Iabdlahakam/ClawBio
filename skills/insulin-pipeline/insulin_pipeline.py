#!/usr/bin/env python3
"""insulin-pipeline: insulin-index-review -> insulin-evidence-mapper -> insulin-model-builder, end to end on demo data.

Writes one presentation-ready HTML report (problem, workflow, key results per tier, planted-formula recovery, equity
check, skipped indices, a clear synthetic-data label) plus each step's own outputs under steps/.

    uv run python clawbio.py run insulin-pipeline --demo --output /tmp/insulin_pipeline
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))


def _load_sibling(name: str):
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(_HERE / f"{name}.py"):
        return cached
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ipl_steps = _load_sibling("ipl_steps")
ipl_report = _load_sibling("ipl_report")

from clawbio.common.report import DISCLAIMER, skill_version, write_result_json  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh,
)

SKILL_NAME = "insulin-pipeline"
SKILL_VERSION = skill_version(__file__)


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Run the three insulin skills end to end on synthetic demo data and write one HTML report")
    p.add_argument("--demo", action="store_true", help="Run on the bundled synthetic data (the only mode)")
    p.add_argument("--output", required=True, help="Directory for report.html, report.md, result.json, steps/")
    p.add_argument("--outer-folds", type=int, help="Outer cross-validation folds for the model builder (default: its own)")
    p.add_argument("--inner-folds", type=int, help="Inner folds (default: its own)")
    p.add_argument("--bootstrap", type=int, help="Bootstrap resamples (default: its own)")
    p.add_argument("--seed", type=int, help="Random seed (default: its own)")
    return p


def _say(msg: str) -> None:
    print(msg, file=sys.stderr)


def _report_md(ctx: dict) -> str:
    L = ["# Insulin pipeline: index review, evidence map, model builder", "",
         f"> **{ipl_report.SYNTH}**", "",
         "The presentation-ready report is `report.html` (self-contained, opens in any browser).", "", "## Key findings", ""]
    L += [f"- {x}" for x in ipl_report.key_findings(ctx)]
    L += ["", "## Steps", ""]
    L += [f"- `steps/{ipl_steps.STEP_DIRS[s['name']]}/report.md` ({s['name']}, {s['seconds']:.0f} s)" for s in ctx["steps"]]
    return "\n".join(L + ["", "---", "", DISCLAIMER, ""])


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = _parser()
    args = parser.parse_args(argv)
    if not args.demo:
        parser.error("--demo is required: this pipeline runs on the bundled synthetic data only. For real data run "
                     "insulin-index-review, insulin-evidence-mapper and insulin-model-builder one by one.")
    for k in ("outer_folds", "inner_folds", "bootstrap"):
        v = getattr(args, k)
        if v is not None and v < (50 if k == "bootstrap" else 2):
            parser.error(f"--{k.replace('_', '-')} is too small")
    out = Path(args.output).expanduser().resolve()
    if (out / "report.html").exists():
        _say(f"[warning] Existing output files will be overwritten in {out}")
    out.mkdir(parents=True, exist_ok=True)
    passthrough = {f"--{k.replace('_', '-')}": str(getattr(args, k)) for k in ("outer_folds", "inner_folds", "bootstrap", "seed")
                   if getattr(args, k) is not None}

    _say("[pipeline] running insulin-index-review, insulin-evidence-mapper, insulin-model-builder (the last takes about a minute)")
    try:
        results = ipl_steps.run_chain(out, passthrough)
    except ipl_steps.StepFailed as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)

    ctx = ipl_report.load_steps(out, results)
    (out / "report.html").write_text(ipl_report.build_html(ctx), encoding="utf-8")
    (out / "report.md").write_text(_report_md(ctx), encoding="utf-8")

    imb = ctx["imb"]
    eq = imb["equity"]
    write_result_json(
        out, SKILL_NAME, SKILL_VERSION,
        summary={"synthetic": True, "steps_run": len(results), "n_participants": imb["n_participants"],
                 "tiers": sorted(imb["best_per_tier"]),
                 "best_spearman": {t: b["spearman"]["estimate"] for t, b in imb["best_per_tier"].items()},
                 "n_equity_flags": len(eq["flags"]) if eq else None, "n_skipped_indices": len(imb["skipped_indices"])},
        data={"steps": [{"name": r.name, "seconds": r.seconds, "output": f"steps/{ipl_steps.STEP_DIRS[r.name]}/"} for r in results],
              "key_findings": ipl_report.key_findings(ctx), "planted_recovery": imb["recovery"],
              "equity_flags": [{k: r[k] for k in ("tier", "kind", "subject", "stratifier", "subgroup", "n")} for r in (eq["flags"] if eq else [])],
              "skipped_indices": imb["skipped_indices"], "settings": imb["settings"], "outputs": ["report.html", "report.md", "steps/"]},
        input_checksum="", datasets={"cohort": "bundled synthetic cohort", "evidence": "bundled synthetic fixture"})

    cmd: list = ["--demo"]
    for k, v in passthrough.items():
        cmd += [k, v]
    cmd += ["--output", ReproPath(out, anchor="output_dir")]
    write_portable_commands_sh(out, ReproCommand(
        script_path=Path("skills/insulin-pipeline/insulin_pipeline.py"), args=cmd,
        comment="Replays the three-step demo; results are deterministic for a fixed seed."))
    from importlib.metadata import version
    write_environment_yml(out, "clawbio-insulin-pipeline",
                          [f"{p}=={version(p)}" for p in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "requests")],
                          python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    write_checksums([p for p in sorted(out.rglob("*")) if p.is_file() and p.name != "checksums.sha256"], out, anchor=out)
    print(f"Wrote report.html; {len(results)} steps; " + "; ".join(ipl_report.key_findings(ctx)[:1]))


if __name__ == "__main__":
    main()
