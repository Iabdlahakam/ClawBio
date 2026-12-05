"""Shared helpers: load the skill's sibling modules by path (the repo has no package structure)."""

import importlib.util
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
INDICES_FIXTURE = SKILL_DIR / "examples" / "indices_iir_demo.json"


def load(name: str):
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


@pytest.fixture(scope="session")
def runtime():
    return load("imb_runtime")


@pytest.fixture(scope="session")
def data_mod(runtime):
    return load("imb_data")


@pytest.fixture(scope="session")
def indices_mod(runtime, data_mod):
    return load("imb_indices")


@pytest.fixture(scope="session")
def symbolic(runtime):
    return load("imb_symbolic")


@pytest.fixture(scope="session")
def models(runtime, symbolic):
    return load("imb_models")


@pytest.fixture(scope="session")
def cv(runtime, symbolic, models):
    return load("imb_cv")


@pytest.fixture(scope="session")
def metrics():
    return load("imb_metrics")


@pytest.fixture(scope="session")
def synth(runtime):
    return load("imb_synth")


@pytest.fixture(scope="session")
def export_mod(runtime, symbolic, models):
    return load("imb_export")


@pytest.fixture(scope="session")
def tripod():
    return load("imb_tripod")


@pytest.fixture(scope="session")
def demo_files(tmp_path_factory, synth):
    """The synthetic demo dataset written once: (csv, dictionary, truth_json)."""
    d = tmp_path_factory.mktemp("synth")
    return synth.write_demo_files(d, n=500, seed=10)
