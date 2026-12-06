"""Fixtures for the diabetes-reclassifier tests. Helpers live in dbr_testkit (loaded by path)."""

import importlib.util
import sys
from pathlib import Path

import pytest

_kit_path = Path(__file__).resolve().parent / "dbr_testkit.py"
_spec = importlib.util.spec_from_file_location("dbr_testkit", _kit_path)
_kit = importlib.util.module_from_spec(_spec)
sys.modules["dbr_testkit"] = _kit
_spec.loader.exec_module(_kit)
load = _kit.load


@pytest.fixture(scope="session")
def sources():
    return load("dbr_sources")


@pytest.fixture(scope="session")
def verified(sources):
    return sources.load_verified()


@pytest.fixture(scope="session")
def genotype():
    return load("dbr_genotype")


@pytest.fixture(scope="session")
def fixtures_mod():
    return load("dbr_fixtures")


@pytest.fixture(scope="session")
def t1d(sources, genotype, fixtures_mod):
    return load("dbr_t1d")


@pytest.fixture(scope="session")
def t1d_model(t1d, verified, fixtures_mod):
    return t1d.build_model(verified, fixtures_mod.load_ensembl(), fixtures_mod.load_gnomad_hla())


@pytest.fixture(scope="session")
def gate():
    return load("dbr_gate")


@pytest.fixture(scope="session")
def ancestry():
    return load("dbr_ancestry")


@pytest.fixture(scope="session")
def partition(sources, genotype, fixtures_mod):
    return load("dbr_partition")


@pytest.fixture(scope="session")
def part_model(partition, verified, fixtures_mod):
    return partition.build_model(verified, fixtures_mod.load_ensembl())


@pytest.fixture(scope="session")
def mono(sources, genotype, fixtures_mod, gate):
    return load("dbr_monogenic")


@pytest.fixture(scope="session")
def clinvar(fixtures_mod):
    return fixtures_mod.load_clinvar()


@pytest.fixture(scope="session")
def ensembl(fixtures_mod):
    return fixtures_mod.load_ensembl()


@pytest.fixture(scope="session")
def clinical():
    return load("dbr_clinical")


@pytest.fixture(scope="session")
def pipeline(clinical):
    return load("diabetes_reclassifier")


@pytest.fixture(scope="session")
def synth():
    return load("dbr_synthetic")


@pytest.fixture(scope="session")
def made_examples():
    return load("dbr_make_examples")


@pytest.fixture(scope="session")
def oram(sources, genotype, fixtures_mod, gate):
    return load("dbr_oram")


@pytest.fixture(scope="session")
def oram_verified(oram):
    return oram.load_verified_oram()
