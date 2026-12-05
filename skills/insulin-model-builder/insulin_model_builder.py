#!/usr/bin/env python3
"""insulin-model-builder: cost-tiered models of the hyperinsulinemic-euglycemic clamp M value.

Input: an individual-level CSV with the clamp M value and candidate variables, plus a data dictionary that maps each
column to a variable and states its unit. Output: comparator indices on the same participants, elastic net / symbolic
regression / gradient boosting in four cost tiers under nested cross-validation, agreement, AUC, calibration,
Bland-Altman, bootstrap CIs, paired DeLong and Williams tests against every published index, an exported scoring
function per tier that refuses invalid input, a TRIPOD+AI checklist and report.md with figures.

    uv run python clawbio.py run insulin-model --demo --output /tmp/imb_demo
    uv run python skills/insulin-model-builder/insulin_model_builder.py --input clamp.csv --dictionary dict.csv \
        --indices indices.json --ir-cutoff 5 --ir-cutoff-unit mg/kg/min --output /tmp/imb
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import shlex
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_PROJECT_ROOT = _HERE.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


def _load_sibling(name: str):
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(_HERE / f"{name}.py"):
        return cached
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


imb_runtime = _load_sibling("imb_runtime")
imb_data = _load_sibling("imb_data")
imb_indices = _load_sibling("imb_indices")
imb_pipeline = _load_sibling("imb_pipeline")
imb_export = _load_sibling("imb_export")
imb_report = _load_sibling("imb_report")
imb_tripod = _load_sibling("imb_tripod")
imb_equity = _load_sibling("imb_equity")

from clawbio.common.checksums import sha256_file  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version, write_result_json  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh,
)

SKILL_NAME = "insulin-model-builder"
SKILL_VERSION = skill_version(__file__)
EXAMPLES = _HERE / "examples"
DEMO_FILES = {"input": EXAMPLES / "demo_clamp.csv", "dictionary": EXAMPLES / "demo_dictionary.csv",
              "truth": EXAMPLES / "demo_planted_truth.json", "indices": EXAMPLES / "indices_iir_demo.json"}
DEFAULT_IR_QUANTILE = 0.25


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Cost-tiered models of the clamp M value with paired comparison to published indices")
    p.add_argument("--input", type=Path, help="Individual-level CSV: one row per participant, with the clamp M value")
    p.add_argument("--dictionary", type=Path, help="Data dictionary CSV (column, variable, unit, [tier, min, max, description])")
    p.add_argument("--indices", type=Path, help="insulin-index-review's indices.json (formulas, units, cost tiers)")
    p.add_argument("--output", required=True, help="Directory for report.md, tables/, figures/, exports/, result.json")
    p.add_argument("--demo", action="store_true", help="Run on the bundled synthetic cohort with a planted formula")
    p.add_argument("--planted-truth", type=Path, help="JSON of a planted formula to check recovery against (synthetic data only)")
    p.add_argument("--ir-cutoff", type=float, help="M below this is clamp-defined insulin resistance (needs --ir-cutoff-unit)")
    p.add_argument("--ir-cutoff-unit", help="Unit of --ir-cutoff, for example mg/kg/min or umol/kg/min")
    p.add_argument("--ir-quantile", type=float, help=f"Define IR as M below this quantile of the sample (default {DEFAULT_IR_QUANTILE} "
                                                     "when no cut-off is given; data-dependent)")
    p.add_argument("--outer-folds", type=int, default=5, help="Outer cross-validation folds (default 5)")
    p.add_argument("--inner-folds", type=int, default=5, help="Inner folds used to tune each method (default 5)")
    p.add_argument("--bootstrap", type=int, default=1000, help="Bootstrap resamples for confidence intervals (default 1000)")
    p.add_argument("--seed", type=int, default=0, help="Random seed (default 0)")
    p.add_argument("--insulin-pmol-per-uU", type=float, default=imb_runtime.DEFAULT_INSULIN_PMOL_PER_UU,
                   help="pmol/L per uU/mL for insulin given in pmol/L (default 6.945; some laboratories use 6.0)")
    return p


def _clean(obj):
    """JSON-safe copy: NaN and infinity become null, numpy scalars become Python numbers."""
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if hasattr(obj, "item") and not isinstance(obj, (str, bytes)):
        try:
            obj = obj.item()
        except (ValueError, AttributeError):
            return str(obj)
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    return obj


def _say(msg: str) -> None:
    print(msg, file=sys.stderr)


def _ir_cutoff_in_analysis_unit(ds, cutoff: float, unit: str, parser) -> float:
    if imb_runtime.m_unit_known(unit) and ds.m_unit == imb_runtime.M_CANONICAL_UNIT:
        return imb_runtime.convert_m(cutoff, unit)
    if imb_runtime.normalise_unit(unit) == imb_runtime.normalise_unit(ds.m_unit):
        return float(cutoff)
    parser.error(f"--ir-cutoff-unit {unit!r} cannot be converted to the data's M unit {ds.m_unit!r}; give the cut-off in {ds.m_unit}")


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = _parser()
    args = parser.parse_args(argv)

    if args.demo:
        for k in ("input", "dictionary", "indices", "planted_truth"):
            if getattr(args, k):
                parser.error(f"--demo uses the bundled files; do not combine it with --{k.replace('_', '-')}")
        args.input, args.dictionary = DEMO_FILES["input"], DEMO_FILES["dictionary"]
        args.indices, args.planted_truth = DEMO_FILES["indices"], DEMO_FILES["truth"]
    else:
        if not args.input:
            parser.error("--input is required (or use --demo)")
        if not args.dictionary:
            parser.error("--dictionary is required: a CSV that maps each column to a variable and states its unit")
        if not args.indices:
            parser.error("--indices is required: the indices.json written by insulin-index-review")
    if args.ir_cutoff is not None and not args.ir_cutoff_unit:
        parser.error("--ir-cutoff needs --ir-cutoff-unit (for example mg/kg/min): a cut-off without a unit is ambiguous")
    if args.ir_cutoff is not None and args.ir_quantile is not None:
        parser.error("give --ir-cutoff or --ir-quantile, not both")
    if args.ir_cutoff is not None and not math.isfinite(args.ir_cutoff):
        parser.error("--ir-cutoff must be a finite number")
    if args.ir_quantile is not None and not 0 < args.ir_quantile < 1:
        parser.error("--ir-quantile must be between 0 and 1")
    if args.outer_folds < 2 or args.inner_folds < 2:
        parser.error("--outer-folds and --inner-folds must be at least 2")
    if args.bootstrap < 50:
        parser.error("--bootstrap must be at least 50")
    if not math.isfinite(args.insulin_pmol_per_uU) or args.insulin_pmol_per_uU <= 0:
        parser.error("--insulin-pmol-per-uU must be a positive number")

    out = Path(args.output).expanduser().resolve()
    if (out / "report.md").exists():
        _say(f"[warning] Existing output files will be overwritten in {out}")

    try:
        indices = imb_indices.load_indices(args.indices.expanduser())
        ds = imb_data.load_dataset(args.input.expanduser(), args.dictionary.expanduser(),
                                   insulin_pmol_per_uU=args.insulin_pmol_per_uU)
        truth = None
        if args.planted_truth:
            truth = json.loads(args.planted_truth.expanduser().read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)

    cutoff = quantile = None
    if args.ir_cutoff is not None:
        cutoff = _ir_cutoff_in_analysis_unit(ds, args.ir_cutoff, args.ir_cutoff_unit, parser)
    else:
        quantile = args.ir_quantile if args.ir_quantile is not None else DEFAULT_IR_QUANTILE

    try:
        analysis = imb_pipeline.run_analysis(
            ds, indices, ir_cutoff=cutoff, ir_quantile=quantile, outer_folds=args.outer_folds,
            inner_folds=args.inner_folds, n_boot=args.bootstrap, seed=args.seed, planted_truth=truth, progress=_say)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(2)

    out.mkdir(parents=True, exist_ok=True)
    exports = {}
    for t, tr in analysis.tiers.items():
        exports[t] = imb_export.export_model(
            tr.final[tr.best][0], tier=t, method=tr.best, X=tr.X, variables_meta=ds.variables, out_dir=out / "exports",
            outcome_unit=ds.m_unit, insulin_pmol_per_uU=args.insulin_pmol_per_uU, created_by=f"{SKILL_NAME} {SKILL_VERSION}")
    imb_report.write_tables(out, ds, analysis, exports)
    imb_report.write_figures(out, ds, analysis)
    try:
        equity = imb_equity.equity_check(ds, analysis, n_boot=args.bootstrap, seed=args.seed)
    except ValueError as exc:
        print(f"Error: equity check: {exc}", file=sys.stderr)
        sys.exit(2)
    if equity is None:
        _say("[equity] the dictionary has neither SEX nor a population column; no equity check")
    else:
        imb_report.write_equity_table(out, equity)
        imb_report.write_equity_figure(out, equity)

    synthetic = bool(args.demo or truth is not None)
    tctx = {"synthetic": synthetic, "n_participants": len(ds.frame), "n_events": analysis.ir["n_events"],
            "tiers": list(analysis.tiers), "has_groups": ds.groups is not None, "outer_folds": args.outer_folds,
            "inner_folds": args.inner_folds, "n_boot": args.bootstrap, "ir_rule": analysis.ir["rule"],
            "skipped_indices": len(analysis.comparators.skipped), "comparators": len(analysis.comparators.computed),
            "methods": list(imb_pipeline.METHOD_ORDER), "equity": equity is not None}
    rows = imb_tripod.checklist(tctx)
    (out / "tripod_ai_checklist.md").write_text(imb_tripod.render_markdown(rows, tctx), encoding="utf-8")
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in imb_tripod.STATUSES}
    tripod_counts = (f"{counts['addressed']} addressed, {counts['partly']} partly, {counts['authors_to_complete']} for the "
                     f"authors, {counts['not_applicable']} not applicable")

    recovery = None
    recovery_summary = ""
    if truth is not None:
        recovery = {f"T{t}": tr.recovery for t, tr in analysis.tiers.items()}
        ok = [k for k, r in recovery.items() if r["recovered"]]
        recovery_summary = (f"recovered at {', '.join(ok)}" if ok else "not recovered at any tier") + (
            "; not recoverable below T3 because the insulin term is absent there." if ok else ".")
        if ok:
            worst = max(recovery[k]["max_rel_coef_error"] for k in ok)
            recovery_summary = (f"the planted formula was recovered at {', '.join(ok)} (same terms, worst coefficient error "
                                f"{worst * 100:.0f}%); below T3 it cannot be, because the insulin term is absent.")
    imb_report.write_report(out, {
        "ds": ds, "analysis": analysis, "exports": exports, "synthetic": synthetic, "input_name": args.input.name,
        "dictionary_name": args.dictionary.name, "indices_name": args.indices.name,
        "indices_schema": indices.get("schema", ""), "insulin_pmol_per_uU": args.insulin_pmol_per_uU,
        "has_groups": ds.groups is not None, "equity": equity, "recovery_summary": recovery_summary, "tripod_counts": tripod_counts})

    best = {}
    for t, tr in analysis.tiers.items():
        m = tr.methods[tr.best]
        best[f"T{t}"] = {"method": tr.best, "reason": tr.best_reason, "formula": tr.final[tr.best][1]["formula"],
                         "n": len(tr.X), "spearman": m["agreement"]["spearman"], "pearson": m["agreement"]["pearson"],
                         "rmse": m["agreement"]["rmse"], "r2": m["agreement"]["r2"], "auc": m["auc"],
                         "calibration_slope": m["calibration"]["slope"], "model_file": f"exports/model_T{t}.json",
                         "boosting_ceiling_spearman": tr.methods["gradient_boosting"]["agreement"]["spearman"]["estimate"]}
    result = write_result_json(
        out, SKILL_NAME, SKILL_VERSION,
        summary=_clean({"n_participants": len(ds.frame), "n_rows_read": ds.quality["n_rows_read"],
                        "n_tiers": len(analysis.tiers), "tiers": [f"T{t}" for t in analysis.tiers],
                        "n_comparators": len(analysis.comparators.computed),
                        "n_skipped_indices": len(analysis.comparators.skipped),
                        "n_equity_flags": len(equity["flags"]) if equity else None,
                        "best_spearman": {k: v["spearman"]["estimate"] for k, v in best.items()},
                        "synthetic": synthetic}),
        data=_clean({"input_name": args.input.name, "dictionary_name": args.dictionary.name,
                     "indices_name": args.indices.name, "ir_definition": analysis.ir, "best_per_tier": best,
                     "tiers_skipped": analysis.tiers_skipped, "skipped_indices": analysis.comparators.skipped,
                     "computed_indices": [{k: c[k] for k in ("id", "name", "tier", "expression", "assumed_units")}
                                          for c in analysis.comparators.computed],
                     "equity": ({k: v for k, v in equity.items() if k != "rows"} | {"n_rows": len(equity["rows"]), "table": "tables/equity.csv"}
                            if equity else None),
                     "planted_recovery": recovery, "synthetic_planted": truth is not None,
                     "settings": analysis.settings, "m_unit": ds.m_unit, "data_quality": ds.quality,
                     "tripod_ai": counts,
                     "outputs": ["report.md", "tripod_ai_checklist.md", "tables/", "figures/", "exports/"]}),
        input_checksum=sha256_file(args.input.expanduser()),
        datasets={"cohort": "bundled synthetic cohort" if args.demo else args.input.name})

    cmd: list = []
    if args.demo:
        cmd.append("--demo")
    else:
        cmd += ["--input", ReproPath(args.input.expanduser().resolve(), anchor="auto"),
                "--dictionary", ReproPath(args.dictionary.expanduser().resolve(), anchor="auto"),
                "--indices", ReproPath(args.indices.expanduser().resolve(), anchor="auto")]
        if args.planted_truth:
            cmd += ["--planted-truth", ReproPath(args.planted_truth.expanduser().resolve(), anchor="auto")]
    if args.ir_cutoff is not None:
        cmd += ["--ir-cutoff", repr(args.ir_cutoff), "--ir-cutoff-unit", shlex.quote(args.ir_cutoff_unit)]
    if args.ir_quantile is not None:
        cmd += ["--ir-quantile", repr(args.ir_quantile)]
    cmd += ["--outer-folds", str(args.outer_folds), "--inner-folds", str(args.inner_folds), "--bootstrap", str(args.bootstrap),
            "--seed", str(args.seed), "--insulin-pmol-per-uU", repr(args.insulin_pmol_per_uU),
            "--output", ReproPath(out, anchor="output_dir")]
    write_portable_commands_sh(out, ReproCommand(
        script_path=Path("skills/insulin-model-builder/insulin_model_builder.py"), args=cmd,
        comment="Replays this analysis on the same input; results are deterministic for a fixed seed."))
    from importlib.metadata import version
    write_environment_yml(out, "clawbio-insulin-model-builder",
                          [f"{p}=={version(p)}" for p in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib")],
                          python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    files = [p for p in sorted(out.rglob("*")) if p.is_file() and p.name != "checksums.sha256"]
    write_checksums(files, out, anchor=out)

    print(f"{len(analysis.tiers)} tiers, {len(analysis.comparators.computed)} comparator indices "
          f"({len(analysis.comparators.skipped)} skipped); " + "; ".join(
              f"T{t} {tr.best} rho={tr.methods[tr.best]['agreement']['spearman']['estimate']:.2f}" for t, tr in analysis.tiers.items())
          + (f"; planted formula: {recovery_summary}" if recovery_summary else ""))


if __name__ == "__main__":
    main()
