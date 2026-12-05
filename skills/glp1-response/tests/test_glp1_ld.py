"""LD proxy search. Published r2 values are the paper's own (unsigned, no allele phase), so they can be reported but not used."""

import pytest


def test_published_provider_lists_the_papers_proxies_for_rs10305420(ld, verified):
    prov = ld.PublishedLDProvider(verified)
    found = prov.find_proxies("rs10305420", is_typed=lambda r: r in {"rs9357296", "rs11760106"})
    assert [(p.tag_rsid, p.r2) for p in found] == [("rs9357296", 0.75), ("rs11760106", 0.57)]      # sorted by r2, descending
    assert all(p.effect_allele_on_tag is None for p in found)


def test_only_typed_tags_are_offered(ld, verified):
    prov = ld.PublishedLDProvider(verified)
    assert [p.tag_rsid for p in prov.find_proxies("rs10305420", lambda r: r == "rs11760106")] == ["rs11760106"]
    assert prov.find_proxies("rs10305420", lambda r: False) == []


def test_pairs_work_in_both_directions(ld, verified):
    prov = ld.PublishedLDProvider(verified)
    assert [p.tag_rsid for p in prov.find_proxies("rs9357296", lambda r: r == "rs10305420")] == ["rs10305420"]


def test_no_published_proxy_for_a_variant_the_paper_gives_none_for(ld, verified):
    assert ld.PublishedLDProvider(verified).find_proxies("rs6923761", lambda r: True) == []


def test_1000g_provider_reports_unavailable_when_plink_is_missing(ld, monkeypatch):
    monkeypatch.setattr(ld.shutil, "which", lambda name: None)
    with pytest.raises(ld.LDUnavailable):
        ld.OneKGLDProvider().find_proxies("rs10305420", lambda r: True)


def test_chain_tries_providers_in_order_and_records_which_ran(ld, verified):
    class Down:
        name = "down"
        def find_proxies(self, t, typed):
            raise ld.LDUnavailable("no plink")
    chain = ld.ProviderChain([Down(), ld.PublishedLDProvider(verified)])
    out = chain.find_proxies("rs10305420", lambda r: r == "rs9357296")
    assert [p.tag_rsid for p in out] == ["rs9357296"]
    assert chain.log == [("down", "unavailable: no plink"), ("published", "ok")]
