"""Fixtures for the glp1-response tests. Helpers live in glp1_testkit (loaded by path: the repo has no package structure)."""

import importlib.util
import sys
from pathlib import Path

import pytest

_kit_path = Path(__file__).resolve().parent / "glp1_testkit.py"
_spec = importlib.util.spec_from_file_location("glp1_testkit", _kit_path)
_kit = importlib.util.module_from_spec(_spec)
sys.modules["glp1_testkit"] = _kit
_spec.loader.exec_module(_kit)
load = _kit.load


@pytest.fixture(scope="session")
def sources():
    return load("glp1_sources")


@pytest.fixture(scope="session")
def verified(sources):
    return sources.load_verified()


@pytest.fixture(scope="session")
def genotype():
    return load("glp1_genotype")


@pytest.fixture(scope="session")
def gate():
    return load("glp1_gate")


@pytest.fixture(scope="session")
def estimate(sources, gate):
    return load("glp1_estimate")


@pytest.fixture(scope="session")
def ancestry():
    return load("glp1_ancestry")


@pytest.fixture(scope="session")
def ld():
    return load("glp1_ld")


@pytest.fixture(scope="session")
def fixtures_mod():
    return load("glp1_fixtures")


@pytest.fixture(scope="session")
def report_mod(estimate):
    return load("glp1_report")


@pytest.fixture(scope="session")
def pipeline(sources, genotype, gate, estimate, ancestry, ld, fixtures_mod, report_mod):
    return load("glp1_response")


@pytest.fixture(scope="session")
def popgen(sources, fixtures_mod):
    return load("glp1_popgen")


@pytest.fixture(scope="session")
def gapmap(sources, fixtures_mod, popgen):
    return load("glp1_gapmap")
