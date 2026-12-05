"""Quote verification: a value whose quote does not resolve in the saved excerpt is withheld, never repaired."""

import copy
import hashlib
import json

import pytest
from hypothesis import given, strategies as st

TEXTS = {"s": "The effect was an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg) in 15,237 people."}


def claim(**kw):
    base = {"value": -0.76, "token": "0.76", "sign_word": "loss", "source": "s",
            "quote": "an additional 0.76 kg weight loss per allele"}
    base.update(kw)
    return base


def test_parse_number_handles_the_printed_forms(sources):
    assert sources.parse_number("15,237") == 15237
    assert sources.parse_number("−1.27") == -1.27          # U+2212 minus
    assert sources.parse_number("0·08") == 0.08            # Lancet middle-dot decimal
    assert sources.parse_number("2.9 × 10−10") == pytest.approx(2.9e-10)
    assert sources.parse_number("6·0 × 10-5") == pytest.approx(6.0e-5)


@given(st.floats(min_value=0.001, max_value=1e6, allow_nan=False, allow_infinity=False))
def test_parse_number_round_trips_printed_decimals(sources, x):
    token = f"{x:.4f}"
    assert sources.parse_number(token) == pytest.approx(float(token))
    assert sources.parse_number("−" + token) == pytest.approx(-float(token))


def test_a_resolving_claim_passes(sources):
    assert sources.verify_claim(claim(), TEXTS) is None


def test_quote_not_in_source_fails(sources):
    assert sources.verify_claim(claim(quote="an additional 0.77 kg weight loss per allele"), TEXTS) == "quote_not_found"


def test_value_not_in_quote_fails(sources):
    assert sources.verify_claim(claim(value=-0.80, token="0.80"), TEXTS) == "token_not_in_quote"


def test_value_that_disagrees_with_its_token_fails(sources):
    assert sources.verify_claim(claim(value=-0.99), TEXTS) == "value_disagrees_with_token"


def test_unknown_source_fails(sources):
    assert sources.verify_claim(claim(source="nope"), TEXTS) == "source_not_loaded"


def test_negative_value_with_unsigned_token_needs_a_sign_word_in_the_quote(sources):
    assert sources.verify_claim(claim(sign_word=None), TEXTS) == "sign_unjustified"
    assert sources.verify_claim(claim(sign_word="gain"), TEXTS) == "sign_unjustified"


def test_explicit_sign_in_token_must_match(sources):
    c = {"value": 1.27, "token": "−1.27", "source": "s", "quote": "[−1.27, −0.34] kg"}
    assert sources.verify_claim(c, TEXTS) == "value_disagrees_with_token"


def test_quote_matching_survives_whitespace_only(sources):
    assert sources.verify_claim(claim(quote="an additional 0.76 kg  weight\nloss per allele"), TEXTS) is None


def cur(**over):
    c = {"sources": {}, "variants": [{"rsid": "rsX", "effect": {"value": claim(), "ci_low": None}}]}
    c["variants"][0]["effect"].update(over)
    return c


def test_unresolved_claim_is_withheld_not_repaired(sources):
    bad = claim(quote="an additional 0.76 kg weight gain per allele")
    out = sources.verify_curation(cur(value=bad), TEXTS)
    eff = out["variants"][0]["effect"]["value"]
    assert eff["verified"] is False and eff["value"] is None
    assert out["withheld"] == [{"path": "variants[0].effect.value", "reason": "quote_not_found"}]


def test_resolved_claim_is_kept_and_marked(sources):
    out = sources.verify_curation(cur(), TEXTS)
    assert out["variants"][0]["effect"]["value"]["verified"] is True
    assert out["variants"][0]["effect"]["value"]["value"] == -0.76
    assert out["withheld"] == []


def test_verify_curation_does_not_mutate_its_input(sources):
    c = cur()
    before = copy.deepcopy(c)
    sources.verify_curation(c, TEXTS)
    assert c == before


def test_a_null_field_is_never_filled_in(sources):
    out = sources.verify_curation(cur(), TEXTS)
    assert out["variants"][0]["effect"]["ci_low"] is None


def test_text_only_quote_is_verified_too(sources):
    c = {"variants": [{"rsid": "r", "conflict": {"quote": "an additional 0.76 kg", "source": "s"}}]}
    assert sources.verify_curation(c, TEXTS)["withheld"] == []
    c["variants"][0]["conflict"]["quote"] = "an invented sentence"
    assert sources.verify_curation(c, TEXTS)["withheld"][0]["reason"] == "quote_not_found"


def test_source_file_hash_mismatch_is_refused(sources, tmp_path):
    f = tmp_path / "paper.xml"
    f.write_text("<a>hello</a>")
    good = hashlib.sha256(f.read_bytes()).hexdigest()
    cur_ = {"sources": {"s": {"file": "paper.xml", "sha256": good}}}
    assert sources.load_source_texts(cur_, tmp_path)["s"] == "hello"
    cur_["sources"]["s"]["sha256"] = "0" * 64
    with pytest.raises(sources.SourceIntegrityError):
        sources.load_source_texts(cur_, tmp_path)


def test_evidence_grade_rules(sources):
    assert sources.evidence_grade(2.9e-10, conflicting=False) == "GWAS_SIGNIFICANT"
    assert sources.evidence_grade(2.9e-10, conflicting=True) == "CONFLICTING"
    assert sources.evidence_grade(6.0e-5, conflicting=False) == "SINGLE_STUDY"
    assert sources.evidence_grade(5e-8, conflicting=False) == "SINGLE_STUDY"      # threshold is strict: p < 5e-8
    assert sources.evidence_grade(None, conflicting=False) == "UNGRADED"


# --- live fetches: same verification, run against whatever the source serves now -----------------------------------

def test_live_text_that_changed_a_number_withholds_the_claim(sources, tmp_path):
    """Provenance on a live fetch: the pinned quote no longer resolves, so the value is withheld (never recalled)."""
    original = "<a>an additional 0.76 kg weight loss per allele</a>".encode()
    drifted = "<a>an additional 0.67 kg weight loss per allele</a>".encode()
    cur_ = {"sources": {"s": {"file": "x", "sha256": "0" * 64, "upstream_sha256": hashlib.sha256(original).hexdigest(),
                              "fetch_url": "http://example.invalid/x"}},
            "variants": [{"rsid": "r", "effect": {"value": claim()}}]}
    texts = sources.fetch_source_texts(cur_, fetcher=lambda url: drifted)
    out = sources.verify_curation(cur_, texts)
    assert out["variants"][0]["effect"]["value"]["value"] is None
    drift = sources.drift_report(cur_, fetcher=lambda url: drifted)
    assert drift == {"s": "sha256_changed"}
    assert sources.drift_report(cur_, fetcher=lambda url: original) == {"s": "unchanged"}


# --- excerpt fixtures: only the sentences that back a curated value are redistributed ---------------------------------

FULL = ("<article><p>Background that must not be redistributed. The effect was an additional 0.76 kg weight loss per allele "
        "(95% CI, [−1.27, −0.34] kg). More text we do not quote.</p><p>Results said 15,237 people took part. The end.</p></article>")
META = {"s": {"doi": "10.1000/x", "pmcid": "PMC1", "licence": "CC BY-NC-ND 4.0", "citation": "A paper"}}
QUOTES_CUR = {"sources": META, "variants": [
    {"rsid": "r", "effect": {"value": claim(), "n": {"value": 15237, "token": "15,237", "source": "s", "quote": "15,237 people took part"}},
     "again": {"quote": "an additional 0.76 kg weight loss per allele", "source": "s"}}]}


def test_excerpt_keeps_only_the_quoted_text_and_the_provenance(sources):
    import xml.etree.ElementTree as ET
    data = sources.build_excerpt("s", QUOTES_CUR, FULL.encode(), retrieved="2026-12-05")
    root = ET.fromstring(data)
    assert root.get("doi") == "10.1000/x" and root.get("pmcid") == "PMC1"
    assert root.get("retrieved") == "2026-12-05" and root.get("licence") == "CC BY-NC-ND 4.0"
    text = sources.extract_text(data)
    assert "must not be redistributed" not in text and "More text" not in text and "The end" not in text
    assert "an additional 0.76 kg weight loss per allele" in text and "15,237 people took part" in text


def test_excerpt_writes_each_quote_once_and_is_deterministic(sources):
    import xml.etree.ElementTree as ET
    a = sources.build_excerpt("s", QUOTES_CUR, FULL.encode(), retrieved="2026-12-05")
    assert a == sources.build_excerpt("s", QUOTES_CUR, FULL.encode(), retrieved="2026-12-05")
    assert [e.text for e in ET.fromstring(a).iter("excerpt")].count("an additional 0.76 kg weight loss per allele") == 1


def test_excerpt_is_refused_when_a_quote_is_not_in_the_upstream_text(sources):
    bad = copy.deepcopy(QUOTES_CUR)
    bad["variants"][0]["again"]["quote"] = "a sentence the paper never printed"
    with pytest.raises(ValueError, match="never printed"):
        sources.build_excerpt("s", bad, FULL.encode(), retrieved="2026-12-05")


def test_the_claims_still_verify_against_their_own_excerpt(sources):
    data = sources.build_excerpt("s", QUOTES_CUR, FULL.encode(), retrieved="2026-12-05")
    out = sources.verify_curation(QUOTES_CUR, {"s": sources.extract_text(data)})
    assert out["withheld"] == []


def test_excerpt_needs_the_provenance_fields(sources):
    meta = {"s": {"licence": "CC BY-NC-ND 4.0", "citation": "A paper"}}
    with pytest.raises(ValueError, match="doi"):
        sources.build_excerpt("s", dict(QUOTES_CUR, sources=meta), FULL.encode(), retrieved="2026-12-05")
