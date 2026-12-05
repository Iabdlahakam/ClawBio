"""The shipped curation: every number is found verbatim in the saved excerpt of the paper, and the facts below were typed in by hand
from the open-access text (Nature 2026 PMC13190316; Dawed 2023 abstract), not read back out of the code."""

import json
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
RSIDS = ["rs10305420", "rs1800437", "rs11760106", "rs9357296", "rs6923761", "rs140226575"]


def by_rsid(verified):
    return {v["rsid"]: v for v in verified["variants"]}


def test_every_shipped_claim_resolves_in_the_saved_source(verified):
    assert verified["withheld"] == [], verified["withheld"]


def test_the_six_requested_variants_are_curated(verified):
    assert sorted(by_rsid(verified)) == sorted(RSIDS)


def test_saved_sources_are_pinned_and_licensed(sources):
    cur = sources.load_curation()
    for sid, s in cur["sources"].items():
        assert len(s["sha256"]) == 64 and s["file"] and s["fetch_url"] and s["licence"] and s["citation"]
    assert "BY-NC-ND" in cur["sources"]["nature2026"]["licence"]
    assert "excerpt" in cur["sources"]["nature2026"]["licence"].lower()
    assert cur["sources"]["dawed2023"]["text_read"].lower().startswith("abstract only")


def val(c):
    assert c["verified"], c
    return c["value"]


def test_rs10305420_matches_the_paper(verified):
    v = by_rsid(verified)["rs10305420"]
    e = v["effect"]
    assert val(e["value"]) == -0.76 and val(e["ci_low"]) == -1.27 and val(e["ci_high"]) == -0.34   # kg per T allele
    assert val(v["n"]) == 15237
    assert val(v["p_value"]) == pytest.approx(2.9e-10)
    assert v["effect_allele"] == "T" and v["ref"] == "C"
    assert v["conflicting"] is True and v["grade"] == "CONFLICTING"
    assert val(e["also_pct_bmi"]) == -0.641


def test_the_percent_bmi_effect_has_no_ci_and_is_not_invented(verified):
    assert by_rsid(verified)["rs10305420"]["effect"]["also_pct_bmi_ci"] is None


def test_side_effect_odds_ratios_match_the_paper_and_carry_no_ci(verified):
    b = by_rsid(verified)
    assert val(b["rs11760106"]["effect"]["value"]) == 1.57 and b["rs11760106"]["effect_allele"] == "T"
    assert val(b["rs9357296"]["effect"]["value"]) == 1.36 and b["rs9357296"]["effect_allele"] == "G"
    assert val(b["rs1800437"]["effect"]["value"]) == 1.83 and b["rs1800437"]["effect_allele"] == "C"
    for r in ("rs11760106", "rs9357296", "rs1800437"):
        assert b[r]["effect"]["ci_low"] is None and b[r]["effect"]["ci_high"] is None, \
            "the open text prints no per-SNP CI for the side-effect ORs; none may be invented"
        assert b[r]["n"] is None
    assert b["rs1800437"]["drug_scope"] == ["tirzepatide"]
    assert b["rs11760106"]["outcome_kind"] == "vomiting" and b["rs9357296"]["outcome_kind"] == "nausea"


def test_hba1c_variants_match_the_abstract(verified):
    b = by_rsid(verified)
    g = b["rs6923761"]
    assert val(g["effect"]["value"]) == 0.08 and val(g["effect"]["ci_low"]) == 0.04 and val(g["effect"]["ci_high"]) == 0.12
    assert g["effect_allele"] == "A" and g["requires_t2d"] is True
    assert val(g["n"]) == 4571
    a = b["rs140226575"]
    assert val(a["effect"]["value"]) == -0.25            # greater reduction per methionine
    assert a["effect"]["ci_low"] is None                 # the abstract prints an SE (0.06), not a CI: no CI is derived
    assert val(a["effect"]["se"]) == 0.06
    assert a["effect_allele"] == "A"


def test_grades(verified):
    b = by_rsid(verified)
    assert b["rs1800437"]["grade"] == "GWAS_SIGNIFICANT"
    assert b["rs11760106"]["grade"] == "GWAS_SIGNIFICANT"
    assert b["rs9357296"]["grade"] == "GWAS_SIGNIFICANT"
    assert b["rs6923761"]["grade"] == "SINGLE_STUDY"
    assert b["rs140226575"]["grade"] == "SINGLE_STUDY"


def test_transfer_evidence(verified):
    b = by_rsid(verified)
    assert b["rs10305420"]["discovery_super_pops"] == ["EUR"]
    for sp in ("AMR", "AFR", "EAS", "SAS", "MID"):
        assert b["rs10305420"]["transfer"][sp]["level"] == "directional"      # "directionally consistent", not significant
    assert b["rs1800437"]["transfer"]["AMR"]["level"] == "directional"
    assert "AFR" not in b["rs1800437"]["transfer"]
    assert b["rs140226575"]["transfer"]["AMR"]["level"] == "similar_effect"
    assert b["rs11760106"]["transfer"] == {}


def test_the_dawed_variants_are_marked_class_level_evidence(verified):
    for r in ("rs6923761", "rs140226575"):
        assert by_rsid(verified)[r]["drug_scope"] is None and by_rsid(verified)[r]["drug_class_only"] is True


def test_proxy_r2_values_are_the_papers_and_unsigned(verified):
    pairs = {(p["a"], p["b"]): p for p in verified["ld_pairs"]}
    assert val(pairs[("rs10305420", "rs11760106")]["r2"]) == 0.57
    assert val(pairs[("rs10305420", "rs9357296")]["r2"]) == 0.75
    assert all(p["orientation"] is None for p in pairs.values()), "published r2 carries no allele phase"


def test_clinical_predictors_are_quoted_and_larger_than_genetics(verified):
    ng = {x["factor"]: x for x in verified["non_genetic"]}
    assert {"age", "sex", "drug", "t2d", "bmi"} <= set(ng)
    assert all(x["quote"]["verified"] for x in ng.values())
    assert verified["genetics_vs_rest"] and all(x["quote"]["verified"] for x in verified["genetics_vs_rest"])


def test_tampering_with_a_saved_source_is_refused(sources, tmp_path):
    cur = sources.load_curation()
    src = SKILL / "curation" / "sources" / cur["sources"]["nature2026"]["file"].split("/")[-1]
    (tmp_path / src.name).write_bytes(src.read_bytes() + b" ")
    cur["sources"] = {k: dict(v, file=v["file"]) for k, v in cur["sources"].items()}
    with pytest.raises(sources.SourceIntegrityError):
        sources.load_source_texts(cur, tmp_path)


def test_a_changed_number_in_the_curation_is_withheld(sources):
    cur = sources.load_curation()
    texts = sources.load_source_texts(cur)
    for v in cur["variants"]:
        if v["rsid"] == "rs10305420":
            v["effect"]["value"]["value"] = -0.67
            v["effect"]["ci_high"]["quote"] = v["effect"]["ci_high"]["quote"].replace("0.34", "0.43")
    out = sources.verify_curation(cur, texts)
    reasons = {w["path"].split("variants[")[1].split("]", 1)[1]: w["reason"] for w in out["withheld"]}
    assert reasons[".effect.value"] == "value_disagrees_with_token"
    assert reasons[".effect.ci_high"] == "quote_not_found"


# --- redistribution: the repo is MIT, so no source text is shipped beyond the sentences that back a curated value ------

def _quotes(node, sid, found):
    if isinstance(node, dict):
        if "quote" in node and node.get("source") == sid:
            found.add(node["quote"])
        for k, v in node.items():
            if k != "sources":
                _quotes(v, sid, found)
    elif isinstance(node, list):
        for v in node:
            _quotes(v, sid, found)
    return found


def test_saved_sources_are_excerpts_of_exactly_the_quoted_sentences(sources):
    import xml.etree.ElementTree as ET
    cur = sources.load_curation()
    for sid, meta in cur["sources"].items():
        root = ET.fromstring((sources.SOURCES_DIR / meta["file"]).read_bytes())
        assert root.tag == "excerpts", f"{meta['file']} is not an excerpt file"
        for attr in ("doi", "retrieved", "licence"):
            assert root.get(attr), f"{meta['file']}: missing {attr}"
        assert root.get("pmcid") or root.get("pmid"), f"{meta['file']}: needs a PMC or PubMed id"
        kept = {sources.normalise(e.text) for e in root.iter("excerpt")}
        wanted = {sources.normalise(q) for q in _quotes(cur, sid, set())}
        assert kept == wanted, f"{meta['file']} holds text that backs no curated value, or lacks a quote"
        assert len(sources.extract_text((sources.SOURCES_DIR / meta["file"]).read_bytes())) < 30_000


def test_the_sources_folder_holds_only_the_excerpts_and_the_notice(sources):
    cur = sources.load_curation()
    assert {p.name for p in sources.SOURCES_DIR.iterdir()} == {m["file"] for m in cur["sources"].values()} | {"NOTICE.md"}


def test_each_source_carries_its_licence_and_the_hash_of_the_upstream_text(sources):
    for sid, s in sources.load_curation()["sources"].items():
        assert len(s["upstream_sha256"]) == 64 and s["upstream_sha256"] != s["sha256"]
        assert s["doi"] and (s.get("pmcid") or s.get("pmid")) and s["retrieved"] == "2026-12-05"
