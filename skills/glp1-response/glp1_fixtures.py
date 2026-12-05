"""glp1_fixtures.py: dated, pinned reference data (gnomAD allele counts by variant ID, Ensembl coordinates).

The fixtures are fetched ONCE and committed. A later re-fetch is a comparison, never an update: if upstream now disagrees,
`assert_refetch_matches` raises ProvenanceMismatch naming the variant and population, and nothing on disk changes. To move a
fixture on purpose, fetch to a new dated file and review the diff by hand.

CLI (maintainers only; both refuse to overwrite an existing fixture):
  python glp1_fixtures.py --fetch-gnomad       # needs network
  python glp1_fixtures.py --fetch-coordinates  # needs network
  python glp1_fixtures.py --check-live         # re-fetch gnomAD and compare with the pinned file; exit 1 on disagreement

Public surface: load_gnomad, allele_freq, normalise_variant, fetch_gnomad, refetch_and_compare, assert_refetch_matches,
ProvenanceMismatch, gnomad_http_fetcher
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path
from typing import Callable

SKILL_DIR = Path(__file__).resolve().parent
FIXTURES_DIR = SKILL_DIR / "fixtures"
GNOMAD_API = "https://gnomad.broadinstitute.org/api"
GNOMAD_DATASET = "gnomad_r4"
GNOMAD_FIXTURE = FIXTURES_DIR / "gnomad_r4_2026-12-05.json"
COORD_FIXTURE = FIXTURES_DIR / "coordinates_ensembl_2026-12-05.json"
FIXTURE_DATE = "2026-12-05"

# gnomAD v4 genetic ancestry groups, Middle Eastern ("mid") included. The API also serves sex strata (afr_XX, XX), 1000 Genomes
# and HGDP sub-populations (1kg:*, hgdp:*): only these ten broad groups are kept, by whitelist.
POP_LABELS = {"nfe": "European (non-Finnish)", "fin": "European (Finnish)", "mid": "Middle Eastern", "sas": "South Asian",
              "eas": "East Asian", "afr": "African/African American", "amr": "Admixed American", "asj": "Ashkenazi Jewish",
              "ami": "Amish", "remaining": "Remaining"}

_QUERY = ("query($v:String!){variant(variantId:$v,dataset:%s){variantId rsids reference_genome "
          "genome{ac an populations{id ac an homozygote_count}} exome{ac an populations{id ac an homozygote_count}}}}" % GNOMAD_DATASET)


class ProvenanceMismatch(AssertionError):
    """A re-fetch disagrees with the pinned fixture."""


def gnomad_http_fetcher(variant_id: str) -> dict | None:
    body = json.dumps({"query": _QUERY, "variables": {"v": variant_id}}).encode()
    req = urllib.request.Request(GNOMAD_API, data=body, headers={"Content-Type": "application/json", "User-Agent": "clawbio-glp1-response"})
    with urllib.request.urlopen(req, timeout=60) as resp:        # noqa: S310 - fixed https endpoint
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(f"gnomAD API error for {variant_id}: {payload['errors']}")
    return payload["data"]["variant"]


GROUPS = frozenset(POP_LABELS)


def _normalise_source(src: dict | None) -> dict | None:
    if src is None:
        return None
    pops = {p["id"]: {"ac": int(p["ac"]), "an": int(p["an"]), "hom": int(p["homozygote_count"])}
            for p in src["populations"] if p["id"] in GROUPS}
    return {"ac": int(src["ac"]), "an": int(src["an"]), "populations": dict(sorted(pops.items()))}


def normalise_variant(payload: dict) -> dict:
    return {"variant_id": payload["variantId"], "rsids": sorted(payload["rsids"]),
            "genome": _normalise_source(payload.get("genome")), "exome": _normalise_source(payload.get("exome"))}


def fetch_gnomad(variants: dict[str, str], fetcher: Callable[[str], dict | None] = gnomad_http_fetcher, fetched: str = FIXTURE_DATE) -> dict:
    out = {"dataset": GNOMAD_DATASET, "reference_genome": "GRCh38", "api": GNOMAD_API, "fetched": fetched,
           "note": "Allele counts (ac) and numbers (an) by genetic ancestry group, genomes and exomes kept apart. "
                   "Allele frequency here is a population fact, not a measure of drug response.",
           "variants": {}}
    for rsid, vid in variants.items():
        payload = fetcher(vid)
        if payload is None:
            raise RuntimeError(f"gnomAD has no record of {vid} ({rsid})")
        if rsid not in payload["rsids"]:
            raise RuntimeError(f"gnomAD {vid} carries rsids {payload['rsids']}, not {rsid}")
        out["variants"][rsid] = normalise_variant(payload)
    return out


def load_gnomad(path: Path | None = None) -> dict:
    return json.loads(Path(path or GNOMAD_FIXTURE).read_text(encoding="utf-8"))


def allele_freq(fixture: dict, rsid: str, pop: str, source: str = "genome") -> float | None:
    """ac/an for one group; None if the variant was not seen in that source (never 0.0 by default)."""
    block = fixture["variants"][rsid].get(source)
    if not block or pop not in block["populations"]:
        return None
    c = block["populations"][pop]
    return c["ac"] / c["an"] if c["an"] else None


def _diff(pinned: dict, fresh: dict, rsid: str) -> list[str]:
    msgs = []
    for src in ("genome", "exome"):
        a, b = pinned.get(src), fresh.get(src)
        if (a is None) != (b is None):
            msgs.append(f"{rsid} {src}: present in one copy only")
            continue
        if a is None:
            continue
        for pop in sorted(set(a["populations"]) | set(b["populations"])):
            pa, pb = a["populations"].get(pop), b["populations"].get(pop)
            if pa != pb:
                msgs.append(f"{rsid} {src} {pop}: pinned {pa} != live {pb}")
    if pinned["rsids"] != fresh["rsids"]:
        msgs.append(f"{rsid}: rsids pinned {pinned['rsids']} != live {fresh['rsids']}")
    return msgs


def refetch_and_compare(pinned: dict, fetcher: Callable[[str], dict | None]) -> list[str]:
    msgs: list[str] = []
    for rsid, entry in pinned["variants"].items():
        payload = fetcher(entry["variant_id"])
        if payload is None:
            msgs.append(f"{rsid} {entry['variant_id']}: no longer served upstream")
            continue
        msgs.extend(_diff(entry, normalise_variant(payload), rsid))
    return msgs


def assert_refetch_matches(pinned: dict, fetcher: Callable[[str], dict | None]) -> None:
    msgs = refetch_and_compare(pinned, fetcher)
    if msgs:
        raise ProvenanceMismatch("gnomAD re-fetch disagrees with the pinned fixture; nothing was updated:\n  " + "\n  ".join(msgs))


# --- Ensembl coordinates -----------------------------------------------------------------------------------------------

_ENSEMBL = {"GRCh38": "https://rest.ensembl.org", "GRCh37": "https://grch37.rest.ensembl.org"}


def fetch_coordinates(rsids: list[str], fetched: str = FIXTURE_DATE) -> dict:
    out = {"fetched": fetched, "source": "Ensembl REST /variation/human (GRCh37 and GRCh38 servers)", "variants": {}}
    for rsid in rsids:
        entry = {}
        for build, host in _ENSEMBL.items():
            req = urllib.request.Request(f"{host}/variation/human/{rsid}?content-type=application/json", headers={"User-Agent": "clawbio-glp1-response"})
            with urllib.request.urlopen(req, timeout=60) as resp:     # noqa: S310
                data = json.load(resp)
            maps = [m for m in data["mappings"] if m["assembly_name"] == build and m["seq_region_name"] in [str(i) for i in range(1, 23)] + ["X"]]
            if len(maps) != 1:
                raise RuntimeError(f"{rsid} {build}: expected one primary-assembly mapping, got {len(maps)}")
            m = maps[0]
            entry[build] = {"chrom": m["seq_region_name"], "pos": m["start"], "allele_string": m["allele_string"], "strand": m["strand"]}
        out["variants"][rsid] = entry
    return out


def _write_new(path: Path, obj: dict) -> None:
    if path.exists():
        raise FileExistsError(f"{path.name} is a pinned fixture; refusing to overwrite. Fetch to a new dated file and review the diff.")
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--fetch-gnomad", action="store_true")
    g.add_argument("--fetch-coordinates", action="store_true")
    g.add_argument("--check-live", action="store_true")
    args = ap.parse_args(argv)
    sys.path.insert(0, str(SKILL_DIR))
    import glp1_sources
    cur = glp1_sources.load_curation()
    if args.fetch_gnomad:
        _write_new(GNOMAD_FIXTURE, fetch_gnomad({v["rsid"]: v["gnomad_variant_id"] for v in cur["variants"]}))
    elif args.fetch_coordinates:
        _write_new(COORD_FIXTURE, fetch_coordinates([v["rsid"] for v in cur["variants"]]))
    else:
        try:
            assert_refetch_matches(load_gnomad(), gnomad_http_fetcher)
        except ProvenanceMismatch as exc:
            print(exc, file=sys.stderr)
            return 1
        print("gnomAD re-fetch matches the pinned fixture")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
