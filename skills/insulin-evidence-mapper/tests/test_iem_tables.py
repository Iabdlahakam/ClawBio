"""Opening supplementary tables (CSV/TSV/XLSX/ZIP, stdlib only) and deciding whether they hold individual-level data."""

from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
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


T = _load("iem_tables")
SPISE_NEED = ("bmi", "triglycerides", "hdl_cholesterol", "clamp_outcome")

CSV = ("id,BMI,TG (mg/dl),HDL (mg/dl),M-value (mg/kg/min)\n"
       "p1,31.2,150,42,5.1\np2,27.0,110,55,7.9\np3,35.5,210,38,3.2\np4,24.1,90,61,9.4\n")


def csv_bytes(text=CSV):
    return text.encode("utf-8")


def make_xlsx(rows, sheet="Sheet1", strings_shared=True):
    """A minimal valid .xlsx written with zipfile, so the reader is tested without openpyxl."""
    def col(i):
        return chr(ord("A") + i)
    shared, cells = [], []
    for r, row in enumerate(rows, 1):
        cs = []
        for c, v in enumerate(row):
            ref = f"{col(c)}{r}"
            if v is None or v == "":
                continue
            if isinstance(v, (int, float)):
                cs.append(f'<c r="{ref}"><v>{v}</v></c>')
            elif strings_shared:
                shared.append(str(v))
                cs.append(f'<c r="{ref}" t="s"><v>{len(shared) - 1}</v></c>')
            else:
                cs.append(f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>')
        cells.append(f'<row r="{r}">{"".join(cs)}</row>')
    sst = "".join(f"<si><t>{s}</t></si>" for s in shared)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("xl/workbook.xml", f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                   f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   f'<sheet name="{sheet}" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">{sst}</sst>')
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                   f'<sheetData>{"".join(cells)}</sheetData></worksheet>')
    return buf.getvalue()


ROWS = [["id", "BMI", "TG (mg/dl)", "HDL (mg/dl)", "M-value (mg/kg/min)"],
        ["p1", 31.2, 150, 42, 5.1], ["p2", 27.0, 110, 55, 7.9], ["p3", 35.5, 210, 38, 3.2], ["p4", 24.1, 90, 61, 9.4]]


def analyse(tables, need=SPISE_NEED, min_n=3):
    return T.analyse_table(tables[0], need, min_n)


# --------------------------------------------------------------------------- reading
def test_read_csv():
    t = T.read_tables("t.csv", csv_bytes())[0]
    assert t["header"][0] == "id" and len(t["rows"]) == 4 and t["rows"][0][1] == "31.2"


def test_read_tsv_and_semicolon():
    tsv = CSV.replace(",", "\t")
    assert T.read_tables("t.tsv", tsv.encode())[0]["header"][2] == "TG (mg/dl)"
    assert T.read_tables("t.txt", tsv.encode())[0]["header"][2] == "TG (mg/dl)"
    assert T.read_tables("t.csv", CSV.replace(",", ";").encode())[0]["header"][4] == "M-value (mg/kg/min)"


def test_read_xlsx_shared_and_inline_strings():
    for shared in (True, False):
        t = T.read_tables("t.xlsx", make_xlsx(ROWS, strings_shared=shared))[0]
        assert t["header"] == ROWS[0] and t["rows"][1][1] == "27.0"
        assert t["sheet"] == "Sheet1" and len(t["rows"]) == 4


def test_read_zip_with_table_inside_and_ignores_other_members():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("data/part.csv", CSV)
        z.writestr("readme.pdf", b"%PDF")
    tabs = T.read_tables("s.zip", buf.getvalue())
    assert len(tabs) == 1 and tabs[0]["name"] == "data/part.csv"


def test_zip_bomb_and_oversize_inputs_are_refused():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("big.csv", "a,b\n" + "1,2\n" * 200)
    with pytest.raises(ValueError, match="too large"):
        T.read_tables("s.zip", buf.getvalue(), max_uncompressed=100)
    with pytest.raises(ValueError, match="too large"):
        T.read_tables("t.csv", csv_bytes(), max_uncompressed=10)


def test_unsupported_and_corrupt_files_give_value_errors():
    for name, data in [("t.pdf", b"x"), ("t.xlsx", b"not a zip"), ("t.zip", b"not a zip"), ("t.docx", b"PK")]:
        with pytest.raises(ValueError):
            T.read_tables(name, data)


def test_gzipped_csv():
    import gzip
    assert T.read_tables("t.csv.gz", gzip.compress(csv_bytes()))[0]["header"][1] == "BMI"


# --------------------------------------------------------------------------- individual-level decision
def test_individual_table_with_subject_ids_is_complete():
    a = analyse(T.read_tables("t.csv", csv_bytes()))
    assert a["individual_level"] == "yes" and a["status"] == "individual_complete"
    assert a["n_participants"] == 4 and a["complete_participants"] == 4
    assert a["columns"]["triglycerides"]["unit"] == "mg/dl" and a["subject_column"] == "id"


def test_xlsx_and_csv_give_the_same_answer():
    a = analyse(T.read_tables("t.csv", csv_bytes()))
    b = analyse(T.read_tables("t.xlsx", make_xlsx(ROWS)))
    for k in ("individual_level", "status", "n_participants", "complete_participants"):
        assert a[k] == b[k]


def test_summary_table_is_not_individual_level():
    summary = "Characteristic,Mean (SD)\nBMI (kg/m2),31.2 (4.5)\nTG (mg/dl),150 (40)\nHDL (mg/dl),42 (9)\n"
    a = analyse(T.read_tables("t.csv", summary.encode()))
    assert a["individual_level"] == "no" and a["status"] == "summary_table"


def test_plus_minus_cells_are_group_summaries():
    t = "id,BMI,TG (mg/dl),HDL (mg/dl),M-value (mg/kg/min)\ng1,31 ± 4,150 ± 40,42 ± 9,5.1 ± 1\ng2,27 ± 3,110 ± 30,55 ± 8,7.9 ± 2\ng3,35 ± 5,210 ± 50,38 ± 7,3.2 ± 1\n"
    a = analyse(T.read_tables("t.csv", t.encode()))
    assert a["individual_level"] == "no" and a["status"] == "summary_table"


def test_no_subject_column_is_unverified_and_participants_unknown():
    t = "BMI,TG (mg/dl),HDL (mg/dl),M-value (mg/kg/min)\n31,150,42,5.1\n27,110,55,7.9\n35,210,38,3.2\n"
    a = analyse(T.read_tables("t.csv", t.encode()))
    assert a["individual_level"] == "unverified" and a["n_participants"] is None
    assert a["status"] == "individual_no_subject_id"


def test_missing_lipid_unit_is_not_guessed():
    t = "id,BMI,TG,HDL,M-value (mg/kg/min)\np1,31,150,42,5.1\np2,27,110,55,7.9\np3,35,210,38,3.2\n"
    a = analyse(T.read_tables("t.csv", t.encode()))
    assert a["status"] == "individual_partial" and a["complete_participants"] == 0
    assert a["columns"]["triglycerides"]["status_counts"]["unit_missing"] == 3


def test_fewer_rows_than_minimum_is_not_individual_level():
    t = "id,BMI\np1,31\np2,27\n"
    a = analyse(T.read_tables("t.csv", t.encode()), need=("bmi",))
    assert a["individual_level"] == "no" and a["status"] == "too_few_rows"


def test_table_without_any_recognised_column():
    a = analyse(T.read_tables("t.csv", b"gene,count\nA,3\nB,4\nC,5\n"))
    assert a["status"] == "no_mapped_columns" and a["individual_level"] == "no"


def test_repeated_rows_count_participants_once():
    t = "id,BMI\np1,31\np1,31.1\np2,27\np2,27.2\np3,35\np3,35.4\n"
    a = analyse(T.read_tables("t.csv", t.encode()), need=("bmi",))
    assert a["n_participants"] == 3 and a["n_rows"] == 6


def test_reference_column_found_for_each_reference():
    a = T.analyse_table(T.read_tables("t.csv", csv_bytes())[0], SPISE_NEED, 3)
    assert a["columns"]["clamp_outcome"]["n_usable"] == 4
    si = CSV.replace("M-value (mg/kg/min)", "Si (10-4 min-1/(uU/ml))")
    b = T.analyse_table(T.read_tables("t.csv", si.encode())[0], ("bmi", "triglycerides", "hdl_cholesterol", "fsivgtt_si"), 3)
    assert b["status"] == "individual_complete" and "clamp_outcome" not in b["columns"]


# --------------------------------------------------------------------------- properties
@settings(deadline=None, max_examples=40)
@given(st.lists(st.tuples(st.integers(10, 60), st.integers(1, 9)), min_size=3, max_size=8))
def test_property_group_summaries_never_become_individual_level(vals):
    lines = ["id,BMI,TG (mg/dl)"] + [f"p{i},{m} ± {s},{m * 5} ± {s}" for i, (m, s) in enumerate(vals)]
    a = analyse(T.read_tables("t.csv", "\n".join(lines).encode()), need=("bmi", "triglycerides"))
    assert a["individual_level"] != "yes"


@settings(deadline=None, max_examples=40)
@given(st.permutations(range(4)))
def test_property_row_order_does_not_change_the_result(order):
    rows = [ROWS[0]] + [ROWS[1 + i] for i in order]
    base = analyse(T.read_tables("t.xlsx", make_xlsx(ROWS)))
    other = analyse(T.read_tables("t.xlsx", make_xlsx(rows)))
    for k in ("individual_level", "status", "n_participants", "complete_participants"):
        assert base[k] == other[k]
