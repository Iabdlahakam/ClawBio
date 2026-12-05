"""Shared helpers: load the skill's sibling modules by path (the repo has no package structure)."""

import importlib.util
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
FIXTURES = SKILL_DIR / "examples" / "fixtures"


def load(name: str):
    if name in sys.modules and getattr(sys.modules[name], "__file__", "") == str(SKILL_DIR / f"{name}.py"):
        return sys.modules[name]
    sys.path.insert(0, str(SKILL_DIR.parent.parent))
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def sources():
    return load("iir_sources")


@pytest.fixture(scope="session")
def extract():
    return load("iir_extract")


@pytest.fixture(scope="session")
def build():
    load("iir_sources")
    load("iir_extract")
    load("iir_formulas")
    return load("iir_build")


@pytest.fixture(scope="session")
def fixture_source(sources):
    return sources.FixtureSource(FIXTURES)
