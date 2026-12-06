"""dbr_sources: every number must be found word for word in a saved excerpt, in the right table column, or it is withheld."""

import copy
import hashlib
import json

import pytest
from hypothesis import given, settings, strategies as st

SRC = {"s": "# provenance line is not evidence\nPTPN22 rs2476601 1.89 0.64 A Onengut\nTAGAP rs1738074 0.92 -0.08 T Poicot\n"
            "The score was generated from the sum of each allele weighted by its beta."}
META = {"s": {"tables": {"S5": {"from_right": {"snp": 5, "or": 4, "beta": 3, "allele": 2}}}}}


def texts(sources):
    return {"s": sources.normalise(SRC["s"])}


def row(quote, **values):
    return {"quote": quote, "source": "s", "table": "S5", "values": values}


def test_number_claim_passes_when_quote_token_and_value_agree(sources):
    c = {"quote": "weighted by its beta", "token": "0.64", "value": 0.64, "source": "s"}
    t = {"s": sources.normalise("PTPN22 rs2476601 1.89 0.64 A Onengut")}
    c["quote"] = "rs2476601 1.89 0.64 A"
    assert sources.verify_claim(c, t, META) is None


def test_quote_not_in_source_is_withheld(sources):
    c = {"quote": "rs2476601 1.89 0.65 A", "token": "0.65", "value": 0.65, "source": "s"}
    assert sources.verify_claim(c, texts(sources), META) == "quote_not_found"


def test_token_must_be_a_standalone_number_not_a_fragment_of_another(sources):
    t = {"s": sources.normalise("rs1 1.55 0.55 A")}
    c = {"quote": "rs1 1.55 0.55 A", "token": "0.5", "value": 0.5, "source": "s"}
    assert sources.verify_claim(c, t, META) == "token_not_standalone"


def test_unicode_minus_and_unsigned_token_with_sign_word(sources):
    t = {"s": sources.normalise("the effect was a reduction of 0.20 units")}
    ok = {"quote": "a reduction of 0.20 units", "token": "0.20", "value": -0.2, "source": "s", "sign_word": "reduction"}
    assert sources.verify_claim(ok, t, META) is None
    bad = dict(ok, sign_word="increase")
    assert sources.verify_claim(bad, t, META) == "sign_unjustified"


def test_row_claim_checks_the_column_not_just_the_number(sources):
    t = texts(sources)
    good = row("PTPN22 rs2476601 1.89 0.64 A Onengut", snp="rs2476601", beta=0.64, **{"or": 1.89}, allele="A")
    assert sources.verify_claim(good, t, META) is None
    swapped = row("PTPN22 rs2476601 1.89 0.64 A Onengut", snp="rs2476601", beta=1.89)       # the OR given as the beta
    assert sources.verify_claim(swapped, t, META) == "column_mismatch"


@pytest.mark.parametrize("token,value", [("6.02164596076205e-07", 6.02164596076205e-07), ("4.87987790830674E-08", 4.87987790830674e-08), ("1.5e+2", 150.0), ("-2e-3", -0.002)])
def test_scientific_notation_is_a_printed_number(sources, token, value):
    assert sources.parse_number(token) == pytest.approx(value, rel=1e-12)


def test_row_claim_with_scientific_notation_weight(sources):
    t = {"s": sources.normalise("S3 ZZEF1 rs8068804 4.87987790830674e-08 0 0.43")}
    m = {"s": {"tables": {"S3": {"from_left": {"snp": 2, "beta_cell": 3, "proinsulin": 4}}}}}
    c = {"quote": "S3 ZZEF1 rs8068804 4.87987790830674e-08 0 0.43", "source": "s", "table": "S3", "values": {"snp": "rs8068804", "beta_cell": 4.87987790830674e-08, "proinsulin": 0}}
    assert sources.verify_claim(c, t, m) is None
    c["values"]["beta_cell"] = 4.88
    assert sources.verify_claim(c, t, m) == "column_mismatch"


def test_row_claim_negative_beta_and_wrong_allele(sources):
    t = texts(sources)
    assert sources.verify_claim(row("TAGAP rs1738074 0.92 -0.08 T Poicot", snp="rs1738074", beta=-0.08, allele="T"), t, META) is None
    assert sources.verify_claim(row("TAGAP rs1738074 0.92 -0.08 T Poicot", snp="rs1738074", beta=0.08, allele="T"), t, META) == "column_mismatch"
    assert sources.verify_claim(row("TAGAP rs1738074 0.92 -0.08 T Poicot", snp="rs1738074", beta=-0.08, allele="C"), t, META) == "column_mismatch"


def test_provenance_header_lines_are_not_evidence(sources, tmp_path):
    p = tmp_path / "x.txt"
    p.write_text(SRC["s"])
    assert "provenance line" not in sources.read_excerpt(p)


def test_verify_curation_withholds_and_lists_and_does_not_mutate(sources):
    cur = {"sources": {}, "x": {"beta": row("PTPN22 rs2476601 1.89 0.64 A Onengut", snp="rs2476601", beta=0.99)},
           "y": {"quote": "weighted by its beta", "source": "s"}}
    before = copy.deepcopy(cur)
    out = sources.verify_curation(cur, texts(sources), META)
    assert cur == before
    assert out["x"]["beta"]["verified"] is False and out["x"]["beta"]["values"] is None
    assert out["y"]["verified"] is True
    assert out["withheld"] == [{"path": "x.beta", "reason": "column_mismatch"}]


def test_a_tampered_excerpt_is_refused(sources, tmp_path):
    f = tmp_path / "e.txt"
    f.write_text("PTPN22 rs2476601 1.89 0.64 A Onengut\n")
    cur = {"sources": {"s": {"file": "e.txt", "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}}}
    assert sources.load_source_texts(cur, tmp_path)["s"]
    f.write_text("PTPN22 rs2476601 1.89 0.99 A Onengut\n")
    with pytest.raises(sources.SourceIntegrityError):
        sources.load_source_texts(cur, tmp_path)


@settings(deadline=None)
@given(st.floats(min_value=-50, max_value=50, allow_nan=False, allow_infinity=False))
def test_parse_number_round_trips_a_printed_value(sources, x):
    token = f"{x:.6f}"
    assert sources.parse_number(token) == pytest.approx(float(token))


@given(st.text(alphabet=" \t\n abc12.-", max_size=60))
def test_normalise_is_idempotent(sources, s):
    assert sources.normalise(sources.normalise(s)) == sources.normalise(s)


def test_shipped_curation_verifies_with_nothing_withheld(sources):
    v = sources.load_verified()
    assert v["withheld"] == [], v["withheld"][:5]
