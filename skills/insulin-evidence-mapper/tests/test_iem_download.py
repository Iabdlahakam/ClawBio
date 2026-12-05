"""Downloading openly licensed individual-level datasets: what is fetched, what is kept, what is recorded."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R = _load("iem_repos")
D = _load("iem_download")

INDIVIDUAL = ("id,BMI,TG (mg/dl),HDL (mg/dl),M-value (mg/kg/min)\n"
              "p1,31.2,150,42,5.1\np2,27.0,110,55,7.9\np3,35.5,210,38,3.2\n").encode()
SUMMARY = b"Characteristic,Mean (SD)\nBMI (kg/m2),31.2 (4.5)\nTG (mg/dl),150 (40)\n"


def record(files, license_text="CC BY 4.0", access="open", accession="zenodo:42", repo="Zenodo"):
    return {"repository": repo, "accession": accession, "title": "T", "url": "https://zenodo.org/records/42",
            "license": R.classify_license(license_text), "access": access, "description": "",
            "files": [{"name": n, "size": len(b), "ext": n.rsplit(".", 1)[-1], "url": f"https://x.org/{n}", "md5": ""}
                      for n, b in files]}


class Fetcher:
    def __init__(self, blobs):
        self.blobs, self.calls = dict(blobs), []

    def __call__(self, url, max_bytes):
        self.calls.append(url)
        name = url.rsplit("/", 1)[-1]
        data = self.blobs[name]
        if len(data) > max_bytes:
            raise ValueError("file exceeds the size limit")
        return data


def run(tmp_path, recs, blobs, **kw):
    f = Fetcher(blobs)
    out = D.download_open_individual_level(recs, tmp_path / "data" / "public", fetch=f, today="2026-12-05", **kw)
    return out, f


def test_individual_level_open_file_is_saved_with_provenance(tmp_path):
    out, f = run(tmp_path, [record([("participants.csv", INDIVIDUAL)])], {"participants.csv": INDIVIDUAL})
    d = tmp_path / "data" / "public" / "zenodo_42"
    assert (d / "participants.csv").read_bytes() == INDIVIDUAL
    prov = json.loads((d / "provenance.json").read_text())
    assert prov["license"]["text"] == "CC BY 4.0" and prov["source_url"] == "https://zenodo.org/records/42"
    assert prov["download_date"] == "2026-12-05"
    assert prov["files"][0]["sha256"] == hashlib.sha256(INDIVIDUAL).hexdigest()
    assert prov["files"][0]["file_url"] == "https://x.org/participants.csv"
    assert prov["files"][0]["individual_level"]["n_participants"] == 3
    assert out["downloaded"][0]["accession"] == "zenodo:42" and out["skipped"] == []


def test_summary_table_is_not_kept(tmp_path):
    out, _ = run(tmp_path, [record([("summary.csv", SUMMARY)])], {"summary.csv": SUMMARY})
    assert not (tmp_path / "data" / "public" / "zenodo_42").exists()
    assert out["downloaded"] == [] and "not individual-level" in out["skipped"][0]["reason"]


def test_non_open_licence_restricted_and_controlled_records_are_never_fetched(tmp_path):
    recs = [record([("a.csv", INDIVIDUAL)], license_text="CC BY-NC 4.0", accession="zenodo:1"),
            record([("b.csv", INDIVIDUAL)], access="restricted", accession="zenodo:2"),
            record([("c.csv", INDIVIDUAL)], license_text="", accession="figshare:3"),
            record([], access="controlled", accession="phs000090.v4.p1", repo="dbGaP"),
            record([], access="request", accession="biolincc:bari2d", repo="BioLINCC")]
    out, f = run(tmp_path, recs, {})
    assert f.calls == [] and out["downloaded"] == []
    assert {s["accession"] for s in out["skipped"]} == {"zenodo:1", "zenodo:2", "figshare:3", "phs000090.v4.p1", "biolincc:bari2d"}
    assert not (tmp_path / "data").exists()


def test_non_table_files_are_not_fetched(tmp_path):
    out, f = run(tmp_path, [record([("README.pdf", b"%PDF"), ("data.docx", b"PK")])], {})
    assert f.calls == []


def test_oversize_file_is_skipped(tmp_path):
    out, _ = run(tmp_path, [record([("big.csv", INDIVIDUAL)])], {"big.csv": INDIVIDUAL}, max_bytes=10)
    assert out["downloaded"] == [] and "size limit" in out["skipped"][0]["reason"]


def test_existing_different_file_is_never_overwritten(tmp_path):
    d = tmp_path / "data" / "public" / "zenodo_42"
    d.mkdir(parents=True)
    (d / "participants.csv").write_bytes(b"mine")
    out, _ = run(tmp_path, [record([("participants.csv", INDIVIDUAL)])], {"participants.csv": INDIVIDUAL})
    assert (d / "participants.csv").read_bytes() == b"mine"
    assert out["downloaded"] == [] and "already exists" in out["skipped"][0]["reason"]


def test_rerun_with_identical_file_is_idempotent(tmp_path):
    recs = [record([("participants.csv", INDIVIDUAL)])]
    run(tmp_path, recs, {"participants.csv": INDIVIDUAL})
    out, _ = run(tmp_path, recs, {"participants.csv": INDIVIDUAL})
    assert out["downloaded"][0]["files"][0]["status"] == "already present (identical)"


def test_summary_table_files_are_written(tmp_path):
    out, _ = run(tmp_path, [record([("participants.csv", INDIVIDUAL)])], {"participants.csv": INDIVIDUAL})
    D.write_summary(tmp_path / "data" / "public", out)
    rows = list(csv.DictReader((tmp_path / "data" / "public" / "SUMMARY.csv").open()))
    assert rows[0]["accession"] == "zenodo:42" and rows[0]["license"] == "CC BY 4.0" and rows[0]["download_date"] == "2026-12-05"
    md = (tmp_path / "data" / "public" / "SUMMARY.md").read_text()
    assert "zenodo:42" in md and "https://zenodo.org/records/42" in md and "participants.csv" in md


@settings(deadline=None, max_examples=60)
@given(accession=st.text(alphabet="abc:/.\\ -_%0123456789", min_size=1, max_size=40),
       name=st.text(alphabet="abc/.\\_-", min_size=1, max_size=30))
def test_property_saved_paths_never_escape_the_destination(accession, name):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "public"
        p = D.safe_path(root, accession, name)
        assert root.resolve() in p.resolve().parents


# --------------------------------------------------------------------------- repository checksums (Mendeley lists SHA-256)
def _with_sha(rec, sha):
    rec["files"][0]["sha256"] = sha
    return rec


def test_file_whose_sha256_differs_from_the_repository_listing_is_not_kept(tmp_path):
    rec = _with_sha(record([("p.csv", INDIVIDUAL)]), hashlib.sha256(b"something else").hexdigest())
    res = D.download_open_individual_level([rec], tmp_path, fetch=Fetcher({"p.csv": INDIVIDUAL}), today="2026-12-05")
    assert res["downloaded"] == [] and not (tmp_path / "zenodo_42").exists()
    assert "checksum" in res["skipped"][0]["reason"].lower()


def test_file_whose_sha256_matches_the_listing_is_kept(tmp_path):
    rec = _with_sha(record([("p.csv", INDIVIDUAL)]), hashlib.sha256(INDIVIDUAL).hexdigest())
    res = D.download_open_individual_level([rec], tmp_path, fetch=Fetcher({"p.csv": INDIVIDUAL}), today="2026-12-05")
    assert [d["accession"] for d in res["downloaded"]] == ["zenodo:42"]


def test_a_record_without_a_listed_checksum_is_unaffected(tmp_path):
    rec = record([("p.csv", INDIVIDUAL)])
    res = D.download_open_individual_level([rec], tmp_path, fetch=Fetcher({"p.csv": INDIVIDUAL}), today="2026-12-05")
    assert len(res["downloaded"]) == 1
