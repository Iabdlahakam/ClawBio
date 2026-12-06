"""dbr_fetch_pgs.py: maintainer tool. Search the PGS Catalog for type 1 diabetes scores and save the dated fixtures dbr_pgs.py reads.

NETWORK (www.pgscatalog.org, ftp.ebi.ac.uk, rest.ensembl.org, grch37.rest.ensembl.org). Not part of a skill run:

    uv run python skills/diabetes-reclassifier/dbr_fetch_pgs.py --work DIR --date YYYY-MM-DD [--keep PGS000024 PGS000023 ...]

The search, the score metadata and the harmonised-file download use the PGSCatalogClient of the gwas-prs skill. Every score with at most
1,000 variants has its GRCh37 file read (HLA rows, scoreable rows, MHC variants); larger ones are listed but not read. Performance records of
ALL candidates are scanned for a score-distribution metric. The scoring files of the --keep scores are copied unchanged into fixtures/ with
their SHA-256, plus Ensembl alleles for their variants. Downloads are untrusted data and are read as data only.

Public surface: fetch, main
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
ROOT = SKILL_DIR.parent.parent
sys.path.insert(0, str(SKILL_DIR))
import dbr_fetch  # noqa: E402
import dbr_fixtures  # noqa: E402
import dbr_pgs  # noqa: E402

SEARCH_TERM = "type 1 diabetes"
TRAIT_LABEL = "type 1 diabetes mellitus"


def _client(cache: Path):
    spec = importlib.util.spec_from_file_location("gwas_prs_client", ROOT / "skills" / "gwas-prs" / "gwas_prs.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gwas_prs_client"] = mod
    spec.loader.exec_module(mod)
    return mod.PGSCatalogClient(cache_dir=cache, use_cache=False)


def _ensembl(rsids: list[str]) -> dict:
    out: dict = {}
    raw = {}
    for server, tag in (("rest.ensembl.org", "GRCh38"), ("grch37.rest.ensembl.org", "GRCh37")):
        raw[tag] = json.loads(dbr_fetch.get(f"https://{server}/variation/human", data=json.dumps({"ids": rsids}).encode(),
                                            headers={"Content-Type": "application/json", "Accept": "application/json"}, timeout=240))
    for rs in rsids:
        entry = {}
        for tag in ("GRCh37", "GRCh38"):
            maps = [m for m in raw[tag][rs]["mappings"] if m["coord_system"] == "chromosome" and "_" not in m["seq_region_name"]]
            if len(maps) != 1:
                raise SystemExit(f"{rs} {tag}: {len(maps)} primary-assembly mappings, nothing written")
            m = maps[0]
            entry[tag] = {"chrom": m["seq_region_name"], "pos": m["start"], "allele_string": m["allele_string"], "strand": m["strand"]}
        out[rs] = entry
    return out


def fetch(work: Path, date: str, keep: list[str], fixtures: Path) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    client = _client(work / "cache")
    traits = [t for t in client.search_traits(SEARCH_TERM) if t["label"] == TRAIT_LABEL]
    if len(traits) != 1:
        raise SystemExit(f"expected exactly one trait labelled {TRAIT_LABEL!r}, found {len(traits)}")
    trait = traits[0]
    scores = client.search_scores_by_trait(trait["id"])
    if len(scores) != len(trait["associated_pgs_ids"]):
        raise SystemExit(f"search returned {len(scores)} scores, the trait lists {len(trait['associated_pgs_ids'])}: paging problem, nothing written")
    cands, all_names, n_records, dist = [], set(), 0, set()
    kept_rsids: set[str] = set()
    for meta in sorted(scores, key=lambda s: s["id"]):
        resp = client._request("performance/search", {"pgs_id": meta["id"], "limit": 100})
        if resp.get("next"):
            raise SystemExit(f"{meta['id']}: performance results are paged beyond 100, nothing written")
        perf = resp["results"]
        summary = None
        files = None
        if meta["variants_number"] <= dbr_pgs.MAX_INSPECT_VARIANTS:
            paths = {b: client.download_scoring_file(meta["id"], b) for b in ("GRCh37", "GRCh38")}
            import gzip
            sf = dbr_pgs.parse_scoring_text(gzip.open(paths["GRCh37"], "rt", encoding="utf-8").read())
            summary = dbr_pgs.summarise_scoring(sf)
            if meta["id"] in keep:
                files = {}
                for b, p in paths.items():
                    name = f"pgs_scoring_{meta['id']}_hmPOS_{b}_{date}.txt.gz"
                    shutil.copyfile(p, fixtures / name)
                    files[b] = {"file": name, "sha256": hashlib.sha256((fixtures / name).read_bytes()).hexdigest(), "url": meta["ftp_harmonized_scoring_files"][b]["positions"]}
                kept_rsids |= {r.rsid for r in sf.rows if r.unscoreable_reason is None}
        c = dbr_pgs.build_candidate(meta, perf, summary, files)
        cands.append(c)
        all_names |= set(c["performance"]["metric_names"])
        n_records += c["performance"]["n_records"]
        dist |= set(c["performance"]["distribution_metrics"])
        time.sleep(0.2)
    fx = {"retrieved": date, "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
          "search_term": SEARCH_TERM, "trait": {"id": trait["id"], "label": trait["label"]}, "n_scores_in_catalogue_for_trait": len(trait["associated_pgs_ids"]),
          "performance_scan": {"n_scores": len(cands), "n_records": n_records, "metric_names": sorted(all_names), "distribution_metrics_found": sorted(dist)},
          "candidates": cands}
    (fixtures / f"pgs_t1d_candidates_{date}.json").write_text(json.dumps(fx, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ens = {"retrieved": date, "source": "Ensembl REST /variation/human (rest.ensembl.org GRCh38; grch37.rest.ensembl.org GRCh37)", "variants": _ensembl(sorted(kept_rsids))}
    (fixtures / f"pgs_ensembl_{date}.json").write_text(json.dumps(ens, indent=1) + "\n", encoding="utf-8")
    return fx


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--work", required=True, type=Path, help="scratch directory for downloads (empty or new)")
    ap.add_argument("--date", required=True)
    ap.add_argument("--keep", nargs="*", default=["PGS000024", "PGS000023", "PGS000021", "PGS004174"])
    ap.add_argument("--fixtures", type=Path, default=dbr_fixtures.FIXTURES_DIR)
    a = ap.parse_args(argv)
    fx = fetch(a.work, a.date, a.keep, a.fixtures)
    sel = dbr_pgs.select_candidate(fx["candidates"])
    print(f"{len(fx['candidates'])} scores; chosen by the rules: {sel['chosen']}; distribution metrics found: {fx['performance_scan']['distribution_metrics_found']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
