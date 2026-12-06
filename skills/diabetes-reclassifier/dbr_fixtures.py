"""dbr_fixtures.py: load the dated, pinned fixtures (Ensembl coordinates, gnomAD HLA tag frequencies, ClinVar expert-panel records).

A fixture is a snapshot taken by dbr_fetch.py / dbr_curate.py and never refreshed by a skill run. The newest file for each
prefix is used; its retrieval date is part of what a report states. Ordinary runs are fully offline.

Public surface: load_ensembl, load_gnomad_hla, load_clinvar, fixture_dates
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def _latest(prefix: str, directory: Path | None = None) -> Path:
    files = sorted((directory or FIXTURES_DIR).glob(f"{prefix}_*.json"))
    if not files:
        raise FileNotFoundError(f"no fixture {prefix}_<date>.json in {directory or FIXTURES_DIR}")
    return files[-1]


@lru_cache(maxsize=8)
def _read(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_ensembl(directory: Path | None = None) -> dict:
    return _read(str(_latest("ensembl", directory)))


def load_gnomad_hla(directory: Path | None = None) -> dict:
    return _read(str(_latest("gnomad_hla_tags", directory)))


def load_clinvar(directory: Path | None = None) -> dict:
    return _read(str(_latest("clinvar_mdep", directory)))


def fixture_dates(directory: Path | None = None) -> dict[str, str]:
    return {"ensembl": load_ensembl(directory)["retrieved"], "gnomad": load_gnomad_hla(directory)["retrieved"],
            "clinvar": load_clinvar(directory)["retrieved"]}
