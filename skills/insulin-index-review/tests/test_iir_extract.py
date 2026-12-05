"""Tests for iir_extract: verbatim-quote checks and candidate-sentence extraction."""

import pytest
from hypothesis import given, settings, strategies as st

# The sentence below is copied from the PubMed record for PMID 10902785 (Katz 2000), retrieved 2026-12-05.
KATZ = ('We defined a quantitative insulin sensitivity check index (QUICKI = 1/[log(I(0)) + log(G(0))]) '
        'that has substantially better correlation with SI(Clamp) (r = 0.78) than the correlation we observed '
        'between SI(MM) and SI(Clamp).')


def test_quote_in_text_ignores_whitespace_only(extract):
    assert extract.quote_in_text("QUICKI = 1/[log(I(0))   +\n log(G(0))]", KATZ)


def test_quote_in_text_is_case_and_symbol_sensitive(extract):
    assert not extract.quote_in_text("quicki = 1/[log(I(0)) + log(G(0))]", KATZ)
    assert not extract.quote_in_text("QUICKI = 1/[log(I(0)) - log(G(0))]", KATZ)


def test_quote_in_text_rejects_empty_and_short(extract):
    assert not extract.quote_in_text("", KATZ)
    assert not extract.quote_in_text("   ", KATZ)
    assert not extract.quote_in_text("r", KATZ)  # one character matches anywhere and proves nothing


@settings(deadline=None)
@given(st.text(alphabet="abcdefghij .,()[]=+-/", min_size=8, max_size=60))
def test_any_substring_of_the_text_verifies(extract, s):
    text = "alpha " + s + " omega"
    assert extract.quote_in_text(s.strip(), text) or len(extract.norm(s)) < 8


@settings(deadline=None)
@given(st.text(alphabet="abcdefghij ", min_size=12, max_size=40), st.text(alphabet="abcdefghij ", min_size=12, max_size=40))
def test_a_quote_not_in_the_text_never_verifies(extract, quote, text):
    q, t = extract.norm(quote), extract.norm(text)
    assert extract.quote_in_text(quote, text) == (len(q) >= 8 and q in t)


def test_sentences_split_without_breaking_decimals_or_abbreviations(extract):
    text = "Correlation was r = 0.78 (P < 0.001). We used a 75-g OGTT, i.e. a 2-h test. Done."
    got = extract.sentences(text)
    assert got[0].endswith("0.001).")
    assert any("i.e." in s and s.endswith("test.") for s in got)
    assert got[-1] == "Done."


def test_parse_stats_reads_r_rho_auc_only_from_the_quote(extract):
    got = extract.parse_stats("METS-IR demonstrated the better correlation with the MFFM (ρ = -0.622, P < 0.001) "
                              "and diagnostic performance (AUC: 0.84, 95% CI: 0.78-0.90)")
    assert {"name": "rho", "value": -0.622} in got
    assert {"name": "AUC", "value": 0.84} in got


def test_parse_stats_never_invents_from_nothing(extract):
    assert extract.parse_stats("The groups were compared.") == []
    assert extract.parse_stats("") == []


def test_parse_n_finds_a_sample_size_and_nothing_else(extract):
    assert extract.parse_n("We enrolled 511 Taiwanese individuals for the analysis.") == 511
    assert extract.parse_n("n = 1260") == 1260
    assert extract.parse_n("no counts here") is None


def test_candidates_pick_clamp_and_stat_sentences_from_an_abstract(extract):
    abstract = ("Background text. We compared the index with the euglycemic-hyperinsulinemic clamp in 125 subjects. "
                "It correlated with the M value (r = -0.62). Unrelated closing line.")
    got = extract.candidates(abstract)
    kinds = {c["kind"] for c in got}
    assert {"clamp", "statistic"} <= kinds
    for c in got:
        assert extract.quote_in_text(c["quote"], abstract)  # every candidate is a verbatim sentence
        assert c["scope"] == "abstract_only"


def test_candidates_empty_abstract_gives_nothing(extract):
    assert extract.candidates("") == []
    assert extract.candidates(None) == []


def test_find_indices_mentioned_uses_word_boundaries(extract):
    assert "quicki" in extract.find_indices("The QUICKI and Matsuda ISI were computed.")
    assert "matsuda_isi" in extract.find_indices("The QUICKI and Matsuda ISI were computed.")
    assert extract.find_indices("homa-irrelevant text") == []
    assert "homa_ir" in extract.find_indices("HOMA-IR was high")
