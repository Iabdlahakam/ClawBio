"""dbr_ancestry.py: ancestry from the genotype itself, by chaining to ancestry-risk-profiler's inference.

The chained skill scores a genotype against a 1000 Genomes / gnomAD-frequency panel of ancestry-informative markers (AFR, AMR,
EAS, EUR, SAS) and refuses to answer when fewer than 30 markers with Wright Fst >= 0.3 are present. Its bundled panel has 5
such markers, so on an ordinary DTC file inference fails by design and this skill falls back to self-report, saying so.

A Middle Eastern ("MID") self-report is honoured even when inference succeeds, because the panel has no such class: the
inference would file that person under the nearest of the five and over-state transferability.

Public surface: call_ancestry, AncestryCall
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CHAIN_PATH = REPO_ROOT / "skills" / "ancestry-risk-profiler" / "ancestry_risk_profiler.py"
CHAIN_NAME = "dbr_chain_ancestry_risk_profiler"
VALID_SELF_REPORT = ("AFR", "AMR", "EAS", "EUR", "SAS", "MID")


@dataclass
class AncestryCall:
    method: str                      # inferred | self_report | self_report_mid_override | unknown
    superpop: str | None
    posterior: dict | None = None
    confidence: str | None = None
    aim_coverage: int = 0
    notes: tuple = ()


def _chain():
    mod = sys.modules.get(CHAIN_NAME)
    if mod is None:
        spec = importlib.util.spec_from_file_location(CHAIN_NAME, CHAIN_PATH)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[CHAIN_NAME] = mod
        spec.loader.exec_module(mod)
    return mod


def bundled_panel() -> dict:
    chain = _chain()
    return chain.load_aisnp_panel(chain.DATA_DIR / "aisnp_panel.csv")


def call_ancestry(genotypes: dict[str, str], self_reported: str | None = None, panel: dict | None = None) -> AncestryCall:
    """`genotypes` maps rsid -> forward-strand genotype string (forward-strand genotype strings of the ancestry panel SNPs)."""
    sr = self_reported.upper() if self_reported else None
    if sr is not None and sr not in VALID_SELF_REPORT:
        raise ValueError(f"Unknown ancestry {self_reported!r}; choose from {VALID_SELF_REPORT}")
    chain = _chain()
    panel = panel if panel is not None else bundled_panel()
    coverage = sum(1 for r, info in panel.items() if r in genotypes and chain.is_aim(info))
    failure = None
    result = None
    try:
        result = chain.infer_ancestry(genotypes, panel)
    except chain.InsufficientCoverageError as exc:
        failure = str(exc)
    if sr == "MID":
        notes = ["Self-reported Middle Eastern ancestry used: the 1000 Genomes panel has no such class, so inference cannot confirm it."]
        if result is not None:
            notes.append(f"Inference alone would have said {result['inferred_ancestry']}.")
        return AncestryCall("self_report_mid_override", "MID", aim_coverage=coverage, notes=tuple(notes))
    if result is not None:
        notes = []
        if sr and sr != result["inferred_ancestry"]:
            notes.append(f"Self-report ({sr}) disagrees with inference ({result['inferred_ancestry']}); inference was used.")
        return AncestryCall("inferred", result["inferred_ancestry"], result["posterior"], result["confidence"],
                            result["aisnp_coverage"], tuple(notes))
    note = f"Ancestry inference failed: only {coverage} high-Fst marker(s) matched, 30 are required."
    if sr:
        return AncestryCall("self_report", sr, aim_coverage=coverage, notes=(note, "Self-reported ancestry used as a stated fallback."))
    return AncestryCall("unknown", None, aim_coverage=coverage, notes=(note, "No self-reported ancestry was given."))
