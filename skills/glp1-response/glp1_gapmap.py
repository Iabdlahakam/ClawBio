"""glp1_gapmap.py: a sourced evidence-gap table, one row per curated variant, for Arab, Middle Eastern and Gulf populations.

Per variant: the discovery population and n (verbatim quotes), whether any Middle Eastern study of that variant and outcome
exists, the gnomAD Middle Eastern effect-allele frequency, and one of four verdicts. Every claim carries a source link and a
verbatim quote. "No study found" records the exact PubMed query string and the date it was run, and at most 10 queries are
ever sent (one per variant: six of the ten are used).

How "a study exists" is decided (a policy of this skill, not a published criterion):

* Middle Eastern evidence is (a) a retest inside the curated discovery paper that names the Middle Eastern group, and (b) a
  PubMed record whose title or abstract names the variant (by rsID or protein change; the gene alone does not count) AND a
  Middle Eastern or Gulf population term AND a GLP-1 drug term AND an outcome term of the variant. The quote is a sentence of
  that record, verbatim.
* Verdict: no evidence = "no data in this population"; else the variant's own evidence grade CONFLICTING, or retests that
  disagree in direction = "conflicting"; else one independent item = "small single study"; two or more = "adequately studied".
  The verdict counts studies. It does not weigh their size or quality, and PubMed items carry no extracted direction.
* "No study found" means no qualifying record in a PubMed title/abstract search on that date. A study that names the variant
  only in its full text is invisible to it, and the statement says so.

Searches are run by a maintainer command and saved as a dated fixture; a report reads that fixture, so it is offline and
byte-reproducible. `--verify-live` re-fetches the qualifying records and re-resolves each quote (a fetch, not a query).

Public surface: build_query, run_searches, build_gap_map, verdict, screen_record, record_text, verify_quotes_live,
load_search_fixture, write_csv, parse_esearch, parse_efetch, pubmed_esearch, pubmed_efetch, QueryBudget, QueryBudgetExceeded,
MAX_QUERIES, VERDICTS, POLICY
"""

from __future__ import annotations

import argparse
import csv
import datetime
import io
import json
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable

import glp1_popgen
from glp1_sources import FIXTURES_DIR, claim_value, http_fetch, normalise

MAX_QUERIES = 10
DEFAULT_RETMAX = 20
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TOOL = "clawbio-glp1-response"
VERDICTS = ("no data in this population", "small single study", "conflicting", "adequately studied")
ADEQUATE_MIN = 2                                      # independent items for "adequately studied" (policy, stated in the output)
FACETS = ("variant_named", "population_term", "glp1_term", "outcome_term")

POLICY = [
    "Middle Eastern evidence is a retest inside the curated discovery paper that names the Middle Eastern group, or a PubMed "
    "record whose title or abstract names the variant (rsID or protein change; the gene alone does not count), a Middle "
    "Eastern or Gulf population term, a GLP-1 drug term and an outcome term. These rules are this skill's policy, not a "
    "published criterion.",
    "Verdict: no evidence = no data in this population. Otherwise, conflicting if the variant's own evidence grade is "
    "CONFLICTING in the source or the retests disagree in direction. Otherwise one independent item = small single study, "
    "two or more = adequately studied. The verdict counts studies; it does not weigh their size or quality.",
    "'No study found' means no qualifying record in a PubMed title/abstract search on the date shown. A study that names the "
    "variant only in its full text, or only by gene, would not be found.",
    "At most 10 PubMed queries are sent in total (one per variant). Each query string and the date it was run are recorded.",
]

_POP_BLOCK = ("(Arab*[tiab] OR \"Middle East\"[tiab] OR \"Middle Eastern\"[tiab] OR Gulf[tiab] OR Saudi[tiab] OR Emirati[tiab] OR "
              "Qatari[tiab] OR Kuwaiti[tiab] OR Bahraini[tiab] OR Omani[tiab] OR Yemeni[tiab] OR Iraqi[tiab] OR Jordanian[tiab] OR "
              "Lebanese[tiab] OR Egyptian[tiab] OR Iranian[tiab])")
_DRUG_BLOCK = ("(GLP-1[tiab] OR GLP1[tiab] OR semaglutide[tiab] OR tirzepatide[tiab] OR liraglutide[tiab] OR dulaglutide[tiab] OR "
               "exenatide[tiab] OR \"glucagon-like peptide\"[tiab])")

_ME_RE = re.compile(r"(?<![\w])(?:Arab(?:s|ic|ian|ians)?|Middle[ -]East(?:ern)?|Gulf|Saudis?|Emirat(?:i|is|es)|United Arab Emirates|"
                    r"Qatar(?:i|is)?|Kuwait(?:i|is)?|Bahrain(?:i|is)?|Oman(?:i|is)?|Yemen(?:i|is)?|Iraq(?:i|is)?|Jordan(?:ian|ians)?|"
                    r"Leban(?:on|ese)|Egypt(?:ian|ians)?|Iran(?:ian|ians)?|Palestin(?:e|ian|ians)|MENA)(?![\w])", re.I)
_GLP1_RE = re.compile(r"(?<![\w])GLP-?1(?![\w])|glucagon-like peptide|semaglutide|tirzepatide|liraglutide|dulaglutide|exenatide|"
                      r"lixisenatide|incretin", re.I)
_OUTCOME_RE = {
    "weight": re.compile(r"weight|(?<![\w])BMI(?![\w])|body mass|obes|adipos", re.I),
    "hba1c": re.compile(r"HbA\(?1c\)?|(?<![\w])A1c|glycat|glycosylat|glyc[a]?emi|h[a]?emoglobin A1c", re.I),
    "nausea": re.compile(r"nausea|gastrointestinal|(?<![\w])GI(?![\w])", re.I),
    "vomiting": re.compile(r"vomit|emesis|gastrointestinal", re.I),
}
_AA = {"Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C", "Gln": "Q", "Glu": "E", "Gly": "G", "His": "H", "Ile": "I",
       "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P", "Ser": "S", "Thr": "T", "Trp": "W", "Tyr": "Y", "Val": "V"}
_PROT = re.compile(r"p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})")
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")


class QueryBudgetExceeded(RuntimeError):
    """More than MAX_QUERIES PubMed queries were asked for."""


class QueryBudget:
    def __init__(self, maximum: int = MAX_QUERIES):
        self.maximum, self.used = maximum, 0

    def spend(self) -> None:
        if self.used >= self.maximum:
            raise QueryBudgetExceeded(f"PubMed query budget of {self.maximum} is spent")
        self.used += 1


# --- query and screening --------------------------------------------------------------------------------------------------------

def _protein_change(variant: dict) -> tuple[str, str] | None:
    m = _PROT.search(variant.get("consequence", ""))
    if not m or m.group(1) not in _AA or m.group(3) not in _AA:
        return None
    three = f"{m.group(1)}{m.group(2)}{m.group(3)}"
    return three, f"{_AA[m.group(1)]}{m.group(2)}{_AA[m.group(3)]}"


def build_query(variant: dict) -> str:
    terms = [f'"{variant["rsid"]}"[tiab]', f'{variant["gene"].split()[0]}[tiab]']
    prot = _protein_change(variant)
    if prot:
        terms.append(f"{prot[0]}[tiab]")
    return f"({' OR '.join(terms)}) AND {_POP_BLOCK} AND {_DRUG_BLOCK}"


def record_text(rec: dict) -> str:
    return f"{rec.get('title') or ''} {rec.get('abstract') or ''}".strip()


def _variant_named(text: str, variant: dict) -> bool:
    if re.search(rf"(?<![\w]){re.escape(variant['rsid'])}(?![\w])", text, re.I):
        return True
    prot = _protein_change(variant)
    if not prot:
        return False
    return bool(re.search(rf"(?<![\w]){prot[0]}(?![\w])", text, re.I) or re.search(rf"(?<![\w]){prot[1]}(?![\w])", text))


def _facets(text: str, variant: dict) -> dict:
    return {"variant_named": _variant_named(text, variant), "population_term": bool(_ME_RE.search(text)),
            "glp1_term": bool(_GLP1_RE.search(text)), "outcome_term": bool(_OUTCOME_RE[variant["outcome_kind"]].search(text))}


def screen_record(rec: dict, variant: dict) -> dict:
    """The four facets over the whole title+abstract; a record qualifies only if all four hold.

    Two verbatim sentences back a hit: `quote` names the Middle Eastern or Gulf population; `variant_quote` names the variant
    (None when the same sentence does both). Each is the sentence with the most facets, earliest on a tie, abstract before
    title. `sentences` is always computed so a near miss can be shown; `quote` and `variant_quote` are set only on a hit.
    """
    text = normalise(record_text(rec))
    facets = _facets(text, variant)
    sentences = [s for part in (rec.get("abstract") or "", rec.get("title") or "") for s in _SENT.split(normalise(part)) if s]
    score = lambda s: sum(_facets(s, variant).values())
    pop = [s for s in sentences if _ME_RE.search(s)]
    var = [s for s in sentences if _variant_named(s, variant)]
    pop_s = max(pop, key=score) if pop else None                     # max keeps the earliest of equal scores
    var_s = max(var, key=score) if var else None
    var_s = None if var_s == pop_s else var_s
    qualifies = all(facets.values()) and pop_s is not None
    return dict(facets, qualifies=qualifies, quote=pop_s if qualifies else None, variant_quote=var_s if qualifies else None,
                sentences={"population": pop_s, "variant": var_s})


# --- running the searches (injected searcher and fetcher; the live ones are below) ---------------------------------------------------

def run_searches(variants: list[dict], searcher: Callable[[str], dict], fetcher: Callable[[list[str]], dict], run_date: str,
                 budget: QueryBudget | None = None, retmax: int = DEFAULT_RETMAX) -> dict:
    budget = budget or QueryBudget()
    searches = {}
    for v in variants:
        budget.spend()                                         # before the request: the eleventh query is never sent
        query = build_query(v)
        res = searcher(query)
        pmids = list(res["pmids"])[:retmax]
        fetched = fetcher(pmids) if pmids else {}
        records = []
        for pmid in pmids:
            rec = fetched.get(pmid)
            if rec is None:
                records.append({"pmid": pmid, "screen": {"fetched": False}, "qualifies": False})
                continue
            s = screen_record(rec, v)
            entry = {"pmid": pmid, "screen": {k: s[k] for k in FACETS}, "qualifies": s["qualifies"]}
            if s["qualifies"]:                                  # only a hit keeps text: title, DOI and its verbatim sentences
                entry.update(doi=rec.get("doi"), title=normalise(rec.get("title") or ""), quote=s["quote"], variant_quote=s["variant_quote"])
            elif s["variant_named"] and s["population_term"]:  # a near miss: shown beside the map, never counted
                entry.update(related=True, doi=rec.get("doi"), title=normalise(rec.get("title") or ""),
                             quote=s["sentences"]["population"], variant_quote=s["sentences"]["variant"])
            records.append(entry)
        searches[v["rsid"]] = {"query": query, "run_date": run_date, "count": res["count"], "examined": pmids,
                               "complete": res["count"] <= len(pmids), "records": records}
    return {"database": "PubMed (NCBI E-utilities esearch and efetch)", "run_date": run_date, "max_queries": MAX_QUERIES,
            "queries_run": budget.used, "retmax": retmax, "policy": POLICY, "searches": searches}


def verify_quotes_live(search_fx: dict, fetcher: Callable[[list[str]], dict]) -> dict:
    """Re-fetch every qualifying record and re-resolve its quote. A fetch, not a search query: the budget is untouched."""
    wanted = [(rsid, r) for rsid, e in search_fx["searches"].items() for r in e["records"] if r["qualifies"] or r.get("related")]
    fetched = fetcher(sorted({r["pmid"] for _, r in wanted})) if wanted else {}
    failed = []
    for rsid, r in wanted:
        rec = fetched.get(r["pmid"])
        if rec is None:
            failed.append({"rsid": rsid, "pmid": r["pmid"], "reason": "record_not_fetched"})
        elif any(q and normalise(q) not in normalise(record_text(rec)) for q in (r.get("quote"), r.get("variant_quote"))):
            failed.append({"rsid": rsid, "pmid": r["pmid"], "reason": "quote_not_found"})
    return {"checked": len(wanted), "failed": failed}


def load_search_fixture(path: Path | None = None) -> dict:
    if path is None:
        found = sorted(FIXTURES_DIR.glob("pubmed_gap_search_*.json"))
        if not found:
            raise FileNotFoundError("no fixtures/pubmed_gap_search_<date>.json: run `glp1_gapmap.py --search-pubmed` once (network)")
        path = found[-1]
    return json.loads(Path(path).read_text(encoding="utf-8"))


# --- verdict ---------------------------------------------------------------------------------------------------------------------------

def verdict(conflicting: bool, items: list[dict]) -> tuple[str, str]:
    if not items:
        return VERDICTS[0], "no Middle Eastern study found"
    directions = {i["consistent"] for i in items if i.get("consistent") is not None}
    unassessed = sum(1 for i in items if i.get("consistent") is None)
    note = f"; direction not assessed for {unassessed} item(s): read the quotes" if unassessed else ""
    if conflicting:
        return VERDICTS[2], "the variant's own evidence grade is CONFLICTING in the source" + note
    if directions == {True, False}:
        return VERDICTS[2], "retests in this population disagree in direction" + note
    if len(items) >= ADEQUATE_MIN:
        return VERDICTS[3], f"{len(items)} independent items (policy: {ADEQUATE_MIN} or more); size and quality are not weighed" + note
    return VERDICTS[1], "1 independent item" + note


# --- the map -----------------------------------------------------------------------------------------------------------------------------

def _statement(rsid: str, e: dict, qualifying: list[dict], related: list[dict]) -> str:
    rel = (f" {len(related)} related record(s) (PMID {', '.join(r['pmid'] for r in related)}) name the variant and a Middle Eastern or "
           "Gulf population term but lack another required facet: they are listed below and not counted.") if related else ""
    if qualifying:
        return (f"{len(qualifying)} qualifying PubMed record(s): PMID {', '.join(r['pmid'] for r in qualifying)}. "
                f"Query run {e['run_date']}: {e['query']}{rel}")
    part = f"{e['count']} records matched"
    if not e["complete"]:
        part += f"; only {len(e['examined'])} were examined, not all matched records were read"
    return (f"No qualifying PubMed record found. Query run {e['run_date']}: {e['query']} ({part}). A qualifying record names {rsid} "
            "(or its protein change), a Middle Eastern or Gulf population term, a GLP-1 drug term and an outcome term in its title "
            "or abstract. A study that names the variant only in its full text, or only by gene, would not be found." + rel)


def build_gap_map(verified: dict, gnomad_fx: dict, search_fx: dict) -> dict:
    if search_fx["queries_run"] > MAX_QUERIES:
        raise ValueError(f"the search fixture records {search_fx['queries_run']} queries; the limit is {MAX_QUERIES}")
    rows = []
    sources = verified["sources"]
    for v in verified["variants"]:
        rsid = v["rsid"]
        e = search_fx["searches"].get(rsid)
        if e is None:
            raise ValueError(f"the search fixture has no search for {rsid}: run `glp1_gapmap.py --search-pubmed`")
        if e["query"] != build_query(v):
            raise ValueError(f"{rsid}: the recorded query differs from the one this version builds; re-run the search")
        url = sources[v["source"]]["url"]
        items = []
        tr = v.get("transfer", {}).get("MID")
        if tr and tr["quote"].get("verified"):
            dq = v.get("discovery_quote") or {}
            named = dq.get("verified") and "Middle Eastern" in dq.get("quote", "")
            items.append({"kind": "curated_retest", "label": f"retest of {rsid} in the discovery paper ({sources[v['source']]['citation'].split('.')[0]})",
                          "level": tr["level"], "consistent": True if tr["level"] in ("similar_effect", "directional") else None,
                          "quote": dq["quote"] if named else tr["quote"]["quote"], "source": v["source"], "link": url})
        qualifying = [r for r in e["records"] if r["qualifies"]]
        related = [{"pmid": r["pmid"], "title": r["title"], "doi": r.get("doi"), "link": f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/",
                    "quote": r["quote"], "variant_quote": r.get("variant_quote"), "missing": [k for k in FACETS if not r["screen"][k]]}
                   for r in e["records"] if r.get("related")]
        for r in qualifying:
            items.append({"kind": "pubmed", "label": r["title"], "pmid": r["pmid"], "doi": r.get("doi"), "level": None,
                          "consistent": None, "quote": r["quote"], "variant_quote": r.get("variant_quote"), "source": "pubmed", "link": f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"})
        n_claim = v.get("n")
        n = claim_value(n_claim)
        n_note = "" if n is not None else ("withheld: its quote did not resolve" if n_claim else "not printed in the open text read")
        dq = v.get("discovery_quote") or {}
        c = glp1_popgen.effect_counts(gnomad_fx, v, "mid")
        gnomad = None
        if c:
            raw = gnomad_fx["variants"][rsid][c["source"]]["populations"]["mid"]
            gnomad = {"source": c["source"], "effect_af": c["ac"] / c["an"], "effect_ac": c["ac"], "alt_ac": c["ac_alt"], "an": c["an"],
                      "quote": f"{gnomad_fx['dataset']} {c['source']}.populations.mid = {json.dumps(raw)}",
                      "link": f"https://gnomad.broadinstitute.org/variant/{v['gnomad_variant_id']}?dataset={gnomad_fx['dataset']}"}
        cf = v.get("conflict")
        verdict_, reason = verdict(bool(v.get("conflicting")), items)
        rows.append({
            "rsid": rsid, "gene": v["gene"], "outcome": v["outcome_label"], "outcome_kind": v["outcome_kind"], "effect_allele": v["effect_allele"],
            "discovery": {"label": v["discovery_label"], "super_pops": v["discovery_super_pops"], "n": n,
                          "n_quote": n_claim["quote"] if n is not None else None, "n_note": n_note,
                          "quote": dq["quote"] if dq.get("verified") else None, "source": v["source"], "source_url": url},
            "gnomad_mid": gnomad, "me_evidence": items, "arab_me_gulf_study_exists": bool(items),
            "pubmed": {"query": e["query"], "run_date": e["run_date"], "count": e["count"], "examined": len(e["examined"]),
                       "complete": e["complete"], "qualifying": len(qualifying), "statement": _statement(rsid, e, qualifying, related)},
            "related_not_counted": related,
            "conflict": {"quote": cf["quote"], "source": cf["source"], "source_url": url} if cf and cf.get("verified") else None,
            "verdict": verdict_, "verdict_reason": reason})
    return {"rows": rows, "run_date": search_fx["run_date"], "queries_used": search_fx["queries_run"], "max_queries": MAX_QUERIES,
            "database": search_fx["database"], "policy": POLICY}


CSV_COLUMNS = ["rsid", "gene", "outcome", "effect_allele", "discovery_population", "discovery_ancestry_codes", "discovery_n",
               "discovery_n_quote", "discovery_population_quote", "discovery_source_url", "arab_me_gulf_study_exists",
               "me_evidence_count", "me_evidence_summary", "me_evidence_quotes", "me_evidence_links", "pubmed_query",
               "pubmed_query_date", "pubmed_records_matched", "pubmed_records_examined", "pubmed_qualifying", "pubmed_statement",
               "gnomad_mid_effect_allele_frequency", "gnomad_mid_alt_allele_count", "gnomad_mid_allele_number", "gnomad_mid_source",
               "gnomad_mid_quote", "gnomad_link", "conflict_quote", "conflict_source_url", "related_records_not_counted", "verdict",
               "verdict_reason"]
_SEP = " || "


def write_csv(gap: dict, path: Path) -> None:
    from clawbio.common.textio import write_text_lf_atomic
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for r in gap["rows"]:
        d, g, p, cf = r["discovery"], r["gnomad_mid"], r["pubmed"], r["conflict"]
        ev = r["me_evidence"]
        w.writerow([r["rsid"], r["gene"], r["outcome"], r["effect_allele"], d["label"], "/".join(d["super_pops"]),
                    d["n"] if d["n"] is not None else d["n_note"], d["n_quote"] or "", d["quote"] or "", d["source_url"],
                    "yes" if r["arab_me_gulf_study_exists"] else "no", len(ev),
                    _SEP.join(f"{i['kind']}: {i['label']}" + (f" [{i['level']}]" if i.get("level") else "") for i in ev),
                    _SEP.join(q for i in ev for q in (i["quote"], i.get("variant_quote")) if q), _SEP.join(i["link"] for i in ev),
                    p["query"], p["run_date"], p["count"], p["examined"], p["qualifying"], p["statement"],
                    f"{g['effect_af']:.6f}" if g else "", g["alt_ac"] if g else "", g["an"] if g else "", g["source"] if g else "",
                    g["quote"] if g else "", g["link"] if g else "", cf["quote"] if cf else "", cf["source_url"] if cf else "",
                    _SEP.join(f"PMID {x['pmid']} [lacks {', '.join(x['missing'])}] {x['quote'] or ''}" + (f" / {x['variant_quote']}" if x["variant_quote"] else "")
                              for x in r["related_not_counted"]), r["verdict"], r["verdict_reason"]])
    write_text_lf_atomic(Path(path), buf.getvalue())


# --- the two NCBI responses and the live wrappers (never called by a test) ------------------------------------------------------------------

def parse_esearch(raw: bytes) -> dict:
    res = json.loads(raw)["esearchresult"]
    return {"count": int(res["count"]), "pmids": [str(x) for x in res.get("idlist", [])]}


def parse_efetch(raw: bytes) -> dict[str, dict]:
    out = {}
    for art in ET.fromstring(raw).iter("PubmedArticle"):
        pmid = (art.findtext("./MedlineCitation/PMID") or "").strip()
        title = normalise("".join(art.find("./MedlineCitation/Article/ArticleTitle").itertext())) if art.find("./MedlineCitation/Article/ArticleTitle") is not None else ""
        parts = []
        for t in art.findall("./MedlineCitation/Article/Abstract/AbstractText"):
            text = normalise("".join(t.itertext()))
            parts.append(f"{t.get('Label')}: {text}" if t.get("Label") else text)
        doi = next((normalise(a.text or "") for a in art.findall("./PubmedData/ArticleIdList/ArticleId") if a.get("IdType") == "doi"), None)
        out[pmid] = {"pmid": pmid, "title": title, "abstract": " ".join(parts), "doi": doi}
    return out


def pubmed_esearch(query: str, retmax: int = DEFAULT_RETMAX) -> dict:
    time.sleep(0.4)                                            # NCBI allows 3 requests per second without a key
    qs = urllib.parse.urlencode({"db": "pubmed", "term": query, "retmax": retmax, "retmode": "json", "tool": TOOL})
    return parse_esearch(http_fetch(f"{EUTILS}/esearch.fcgi?{qs}"))


def pubmed_efetch(pmids: list[str]) -> dict[str, dict]:
    if not pmids:
        return {}
    time.sleep(0.4)
    qs = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(pmids), "retmode": "xml", "tool": TOOL})
    return parse_efetch(http_fetch(f"{EUTILS}/efetch.fcgi?{qs}"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Maintainer command: run the evidence-gap PubMed searches once and save them as a dated fixture.")
    ap.add_argument("--search-pubmed", action="store_true", help="send the queries (network; at most 10) and write the fixture")
    ap.add_argument("--date", default=None, help="run date to record (default: today)")
    args = ap.parse_args(argv)
    if not args.search_pubmed:
        ap.error("nothing to do: pass --search-pubmed")
    import glp1_sources
    date = args.date or datetime.date.today().isoformat()
    path = FIXTURES_DIR / f"pubmed_gap_search_{date}.json"
    if path.exists():
        print(f"error: {path.name} already exists and a pinned fixture is never overwritten", file=sys.stderr)
        return 1
    verified = glp1_sources.load_verified()
    fx = run_searches(verified["variants"], pubmed_esearch, pubmed_efetch, date)
    path.write_text(json.dumps(fx, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {path.name}: {fx['queries_run']} queries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
