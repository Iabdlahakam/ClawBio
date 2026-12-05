"""Inspecting repository records and supplementary files against each analysis's required variables."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R = _load("iem_repos")
I = _load("iem_inspect")
DOC = json.loads((Path(__file__).parent / "fixtures" / "indices_iir_demo.json").read_text(encoding="utf-8"))

SPISE_CSV = ("id,BMI,TG (mg/dl),HDL (mg/dl),M-value (mg/kg/min)\n"
             "p1,31,150,42,5.1\np2,27,110,55,7.9\np3,35,210,38,3.2\np4,24,90,61,9.4\n").encode()
HOMA_ONLY = ("id,fasting insulin (uU/ml),fasting glucose (mg/dl)\np1,12,96\np2,9,88\np3,20,110\n").encode()
SUMMARY = b"Characteristic,Mean (SD)\nBMI (kg/m2),31.2 (4.5)\nTG (mg/dl),150 (40)\n"


def rec(files, license_text="CC BY 4.0", access="open", accession="zenodo:1", **kw):
    return {"repository": "Zenodo", "accession": accession, "title": "T", "url": "https://z/1", "access": access,
            "license": R.classify_license(license_text), "description": "",
            "files": [{"name": n, "size": len(b), "ext": n.rsplit(".", 1)[-1], "url": f"https://x/{n}", "md5": ""}
                      for n, b in files], **kw}


def fetcher(blobs):
    calls = []

    def f(url, max_bytes):
        calls.append(url)
        return blobs[url.rsplit("/", 1)[-1]]
    f.calls = calls
    return f


def run(recs, blobs, analyses=("spise-vs-clamp",)):
    f = fetcher(blobs)
    out = I.inspect_records(recs, f, list(analyses), DOC, min_participants=3)
    return out, f


def test_open_record_is_opened_and_assessed_per_analysis():
    out, f = run([rec([("p.csv", SPISE_CSV)])], {"p.csv": SPISE_CSV}, ("spise-vs-clamp", "homa-ir-vs-clamp"))
    r = out[0]
    assert r["files"][0]["opened"] is True and f.calls == ["https://x/p.csv"]
    assert r["by_analysis"]["spise-vs-clamp"]["status"] == "individual_complete"
    assert r["by_analysis"]["homa-ir-vs-clamp"]["status"] == "individual_partial"   # no insulin/glucose columns
    assert r["individual_level"] == "yes"


def test_fsivgtt_reference_needs_si_column_and_is_labelled():
    out, _ = run([rec([("p.csv", SPISE_CSV)])], {"p.csv": SPISE_CSV}, ("spise-vs-fsivgtt",))
    a = out[0]["by_analysis"]["spise-vs-fsivgtt"]
    assert a["status"] == "individual_partial" and "not a clamp" in a["reference_label"].lower()
    assert "fsivgtt_si" in a["missing_columns"]


def test_other_index_uses_its_own_variables():
    out, _ = run([rec([("h.csv", HOMA_ONLY)])], {"h.csv": HOMA_ONLY}, ("homa-ir-vs-clamp",))
    a = out[0]["by_analysis"]["homa-ir-vs-clamp"]
    assert a["status"] == "individual_partial" and a["missing_columns"] == ["clamp_outcome"]
    assert a["complete_participants"] == 0


def test_summary_table_gets_summary_status():
    out, _ = run([rec([("s.csv", SUMMARY)])], {"s.csv": SUMMARY})
    assert out[0]["individual_level"] == "no" and out[0]["by_analysis"]["spise-vs-clamp"]["status"] == "summary_table"


def test_unopenable_or_oversize_files_are_reported_not_hidden():
    def bad(url, max_bytes):
        raise ValueError("file exceeds the size limit")
    out = I.inspect_records([rec([("p.csv", SPISE_CSV)])], bad, ["spise-vs-clamp"], DOC, 3)
    f = out[0]["files"][0]
    assert f["opened"] is False and "size limit" in f["note"] and out[0]["individual_level"] == "not_opened"


def test_non_open_and_controlled_records_are_listed_with_a_reason_and_never_fetched():
    recs = [rec([("a.csv", SPISE_CSV)], license_text="CC BY-NC 4.0", accession="zenodo:2"),
            rec([], access="controlled", accession="phs1", access_note="Controlled access. Not downloaded."),
            rec([], access="request", accession="biolincc:x")]
    out, f = run(recs, {})
    assert f.calls == []
    assert [r["individual_level"] for r in out] == ["not_opened"] * 3
    assert "licence" in out[0]["note"].lower() and "controlled" in out[1]["note"].lower()


def test_inspect_only_records_are_opened_even_without_an_open_licence():
    """GEO's own supplementary tables: public, no explicit licence. Opened to look, never kept."""
    r = rec([("c.csv", SPISE_CSV)], license_text="", accession="geo-supplement:GSE1", inspect_only=True)
    out, f = run([r], {"c.csv": SPISE_CSV})
    assert f.calls and out[0]["individual_level"] == "yes" and out[0]["downloadable"] is False


def test_best_table_is_chosen_when_a_file_has_several():
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("summary.csv", SUMMARY)
        z.writestr("ind.csv", SPISE_CSV)
    out, _ = run([rec([("z.zip", buf.getvalue())])], {"z.zip": buf.getvalue()})
    assert out[0]["by_analysis"]["spise-vs-clamp"]["status"] == "individual_complete"
    assert out[0]["by_analysis"]["spise-vs-clamp"]["table"] == "ind.csv"


def test_geo_supplementary_pseudo_records_open_only_files_that_can_hold_participant_variables():
    base = "ftp://ftp.ncbi.nlm.nih.gov/geo/series/GSE1nnn/GSE1/suppl/"
    ds = {"accession": "GSE1", "url": "https://g/1", "series": {"supplementary_files": [
        base + "GSE1_clinical.xlsx", base + "GSE1_RAW.tar", base + "GSE1_counts.txt.gz",
        base + "GSE1_phenotype_table.csv.gz", base + "GSE1_normalized_expression.csv.gz"]}}
    r = I.geo_supplement_record(ds)
    # expression matrices (counts, normalised data) cannot hold clinical variables and are not fetched
    assert [f["name"] for f in r["files"]] == ["GSE1_clinical.xlsx", "GSE1_phenotype_table.csv.gz"]
    assert r["files"][0]["url"] == "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE1nnn/GSE1/suppl/GSE1_clinical.xlsx"
    assert r["files"][1]["ext"] == "csv"
    assert r["inspect_only"] is True and R.downloadable_files(r) == []
    only_matrix = {"accession": "GSE2", "url": "u", "series": {"supplementary_files": [base + "GSE2_counts.txt.gz"]}}
    assert I.geo_supplement_record(only_matrix) is None
    assert I.geo_supplement_record({"accession": "GSE3", "url": "u", "series": {"supplementary_files": []}}) is None
