"""glp1_ld.py: LD proxies for a variant that is not on the array.

A proxy is never imputed silently. It is listed with its tag SNP and r2, and it is USED only if all of these hold:
  * r2 >= the floor (default 0.8),
  * the provider knows which allele of the tag travels with the effect allele (`effect_allele_on_tag`; r2 alone is unsigned),
  * the tag's own call resolves against its reference alleles.
Otherwise it is reported with the reason it was not used.

Providers:
  PublishedLDProvider  the r2 values printed in the source paper (verified quotes). Unsigned, so never usable.
  OneKGLDProvider      chains to ld-1000g-region-compute (1000 Genomes Phase 3, GRCh38, needs plink and the typed-SNP
                       candidate list). Reports r2 only, so its proxies are reported but not usable until phase is added.
  ProviderChain        tries providers in order, records which ran and which were unavailable.

Public surface: Proxy, PublishedLDProvider, OneKGLDProvider, ProviderChain, LDUnavailable
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from typing import Callable

from glp1_sources import claim_value


class LDUnavailable(RuntimeError):
    """The provider cannot run here (missing binary, no network, no candidates)."""


@dataclass(frozen=True)
class Proxy:
    tag_rsid: str
    tag_ref: str | None
    tag_alt: str | None
    r2: float
    population: str
    effect_allele_on_tag: str | None
    source: str


class PublishedLDProvider:
    name = "published"

    def __init__(self, verified: dict):
        self._pairs = [p for p in verified.get("ld_pairs", []) if claim_value(p.get("r2")) is not None]
        self._alleles = {v["rsid"]: (v["ref"], v["alt"]) for v in verified["variants"]}

    def find_proxies(self, target: str, is_typed: Callable[[str], bool]) -> list[Proxy]:
        out = []
        for p in self._pairs:
            if p["a"] == target:
                tag, ref, alt = p["b"], p.get("b_ref"), p.get("b_alt")
            elif p["b"] == target:
                tag = p["a"]
                ref, alt = self._alleles.get(tag, (None, None))
            else:
                continue
            if not is_typed(tag):
                continue
            out.append(Proxy(tag, ref, alt, claim_value(p["r2"]), p["population"], p.get("orientation"),
                             "published r2 (verified quote in the source paper)"))
        return sorted(out, key=lambda x: -x.r2)


class OneKGLDProvider:
    name = "1000g"

    def __init__(self, candidates_fn: Callable[[str], list[str]] | None = None, client_factory=None, super_pop: str = "EUR",
                 window_bp: int = 100_000):
        self._candidates_fn = candidates_fn
        self._client_factory = client_factory
        self._super_pop = super_pop
        self._window = window_bp

    def find_proxies(self, target: str, is_typed: Callable[[str], bool]) -> list[Proxy]:
        if self._client_factory is None and shutil.which("plink") is None:
            raise LDUnavailable("plink 1.9 is not on PATH (needed by ld-1000g-region-compute)")
        if self._candidates_fn is None:
            raise LDUnavailable("no typed-SNP candidate list was supplied for the window around the target")
        candidates = self._candidates_fn(target)       # chr_pos_ref_alt ids, GRCh38, of SNPs typed on the array
        if not candidates:
            return []
        client = self._client_factory() if self._client_factory else self._default_client()
        lead = candidates[0]
        pairs = client.r2_with_lead(lead=lead, partners=candidates[1:], chromosome=lead.split("_")[0], window_bp=self._window)
        out = []
        for p in pairs:
            chrom, pos, ref, alt = p.partner_variant_id.split("_")
            out.append(Proxy(f"{chrom}:{pos}", ref, alt, float(p.r2), f"1000G {self._super_pop}", None, "ld-1000g-region-compute"))
        return sorted(out, key=lambda x: -x.r2)

    def _default_client(self):
        import importlib.util
        import sys
        from pathlib import Path
        path = Path(__file__).resolve().parent.parent / "ld-1000g-region-compute" / "ondemand_client.py"
        spec = importlib.util.spec_from_file_location("glp1_chain_ld_client", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["glp1_chain_ld_client"] = mod
        spec.loader.exec_module(mod)
        return mod.OnDemand1000GLDClient(super_pop=self._super_pop)


class ProviderChain:
    def __init__(self, providers: list):
        self.providers = providers
        self.log: list[tuple[str, str]] = []

    def find_proxies(self, target: str, is_typed: Callable[[str], bool]) -> list[Proxy]:
        found: dict[str, Proxy] = {}
        for prov in self.providers:
            try:
                got = prov.find_proxies(target, is_typed)
            except LDUnavailable as exc:
                self.log.append((prov.name, f"unavailable: {exc}"))
                continue
            self.log.append((prov.name, "ok"))
            for p in got:
                if p.tag_rsid not in found or p.r2 > found[p.tag_rsid].r2:
                    found[p.tag_rsid] = p
        return sorted(found.values(), key=lambda x: -x.r2)
