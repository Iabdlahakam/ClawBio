"""iir_build.py: turn curated extractions into verified evidence rows, indices.json entries and omics records.

The one rule everything here enforces: a value is only reported as verified when its quote is found verbatim in
the saved or freshly fetched record it cites. A formula whose quote fails verification is withheld from the
machine-readable output; it is never repaired, guessed or taken from memory.

Public surface:
    CSV_COLUMNS, load_curated, load_formulas, resolve_sources, verify
    evidence_rows, build_indices, build_omics, candidate_rows
    validate_curation, merge_curation
"""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
CURATED_PATH = _HERE / "data" / "curated_extractions.json"

CSV_COLUMNS = [
    "record_type", "index_id", "index_name", "omics_layer", "pmid", "paper_title", "field", "value", "units",
    "source_id", "source_url", "quote", "scope", "quote_verified", "extraction", "platform", "cost_tier", "notes",
]
ALLOWED_TIERS = {"anthropometric", "fasting_routine_lab", "insulin", "ogtt", "omics", "not_determined"}


def _sibling(name: str):
    mod = sys.modules.get(name)
    if mod is not None:
        return mod
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_formulas():
    return _sibling("iir_formulas")


def _extract():
    return _sibling("iir_extract")


def load_curated(path: Path | None = None) -> dict:
    return json.loads(Path(path or CURATED_PATH).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- sources
def resolve_sources(curated: dict, source) -> dict[str, dict]:
    """Fetch the text each curated source key points at: abstract text for pubmed:, full text for pmc:.

    A source that cannot be fetched gets empty text, so every quote that cites it fails verification.
    """
    pmids = [k.split(":", 1)[1] for k in curated["sources"] if k.startswith("pubmed:")]
    records = source.fetch_records(pmids) if pmids else {}
    out: dict[str, dict] = {}
    for key, meta in curated["sources"].items():
        kind, ident = key.split(":", 1)
        if kind == "pubmed":
            rec = records.get(ident)
            out[key] = {"text": rec["abstract"] if rec else "", "url": meta["url"], "kind": meta["kind"],
                        "pmid": ident, "title": (rec or {}).get("title") or meta.get("title", "")}
        else:
            text = source.pmc_text(ident) or ""
            out[key] = {"text": text, "url": meta["url"], "kind": meta["kind"], "pmid": meta.get("pmid"),
                        "title": meta.get("title", "")}
    return out


def _scope(source_id: str) -> str:
    return "abstract_only" if source_id.startswith("pubmed:") else "pmc_fulltext"


# --------------------------------------------------------------------------- verification
def _number_in_quote(value, quote: str) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return True  # text values are checked by the quote test only
    q = quote.replace(",", "")
    return f"{abs(value):g}" in q or str(abs(value)) in q


def _verified(field: dict | None, texts: dict) -> bool:
    """True when the field claims nothing, or its quote is verbatim in the cited text."""
    if field is None or field.get("value") is None:
        return True
    src = texts.get(field.get("source"))
    return bool(src) and _extract().quote_in_text(field.get("quote"), src["text"])


def _iter_entry_fields(entry: dict):
    """Yield (path, field) for every extracted field of an index or omics entry."""
    fm = entry.get("formula") or {}
    for k in ("text", "original_paper_text", "unit_field"):
        if fm.get(k):
            yield f"formula.{k}", fm[k]
    if entry.get("index_rationale"):
        yield "index_rationale", entry["index_rationale"]
    if (entry.get("key_prior_work") or {}).get("reason"):
        yield "key_prior_work.reason", entry["key_prior_work"]["reason"]
    for v in entry.get("variables", []):
        for k in ("unit", "rationale", "predictor_evidence"):
            if v.get(k):
                yield f"variable.{v['symbol']}.{k}", v[k]
    for i, val in enumerate(entry.get("validations", [])):
        for k in ("comparator", "clamp_outcome", "population", "n"):
            if val.get(k):
                yield f"validation[{val['paper']}].{k}", val[k]
        for s in val.get("statistics", []):
            yield f"validation[{val['paper']}].stat.{s['name']}", s
    for k in ("markers", "platform", "clamp_outcome", "population", "n"):
        if entry.get(k):
            yield k, entry[k]
    for s in entry.get("performance", []):
        yield f"performance.{s['name']}", s


def verify(curated: dict, texts: dict) -> list[str]:
    """Every problem found: quotes missing from their source, unknown sources, bad tiers, unknown expressions."""
    problems: list[str] = []
    formulas = load_formulas()
    for kind in ("indices", "omics"):
        for e in curated.get(kind, []):
            eid = e["id"]
            for path, f in _iter_entry_fields(e):
                if f.get("value") is None:
                    if f.get("source") not in curated["sources"]:
                        problems.append(f"{eid}: {path}: unknown source {f.get('source')!r}")
                    continue
                if f.get("source") not in curated["sources"]:
                    problems.append(f"{eid}: {path}: unknown source {f.get('source')!r}")
                elif not _verified(f, texts):
                    problems.append(f"{eid}: {path}: quote not found verbatim in {f['source']}")
                elif not f.get("derived_from_quote") and not _number_in_quote(f["value"], f["quote"]) \
                        and (path.endswith(".n") or ".stat." in path or path.startswith("performance.")):
                    problems.append(f"{eid}: {path}: number {f['value']!r} does not appear in its quote")
            for v in e.get("variables", []):
                if v.get("cost_tier") not in ALLOWED_TIERS:
                    problems.append(f"{eid}: variable {v['symbol']}: unknown cost tier {v.get('cost_tier')!r}")
            xid = (e.get("formula") or {}).get("expression_id")
            if xid and xid not in formulas.EXPRESSIONS:
                problems.append(f"{eid}: formula: unknown expression_id {xid!r}")
    return problems


# --------------------------------------------------------------------------- rows
def _pmid_of(source_id: str, texts: dict) -> str:
    return str((texts.get(source_id) or {}).get("pmid") or "")


def _row(record_type: str, entry: dict, field_name: str, f: dict | None, texts: dict, *, value=None, units="",
         extra_notes: str = "", cost_tier: str = "", platform: str = "") -> dict:
    f = f or {}
    src = f.get("source", "")
    meta = texts.get(src) or {}
    claimed = f.get("value") if value is None else value
    notes = []
    if f.get("status"):
        notes.append(f.get("status"))
        if f.get("searched"):
            notes.append(f"searched: {f['searched']}")
    if f.get("derived_from_quote"):
        notes.append("derived: sum of the group sizes printed in the quote")
    if extra_notes:
        notes.append(extra_notes)
    return {
        "record_type": record_type,
        "index_id": entry["id"] if record_type == "index" else "",
        "index_name": entry.get("name", entry["id"]),
        "omics_layer": entry.get("layer", "") if record_type == "omics" else "",
        "pmid": _pmid_of(src, texts) if src else "",
        "paper_title": meta.get("title", ""),
        "field": field_name,
        "value": "" if claimed is None else claimed,
        "units": f.get("units", units) or "",
        "source_id": src,
        "source_url": meta.get("url") or "",
        "quote": f.get("quote", "") if claimed is not None else "",
        "scope": _scope(src) if src else "",
        "quote_verified": _verified(f, texts) if f else False,
        "extraction": "curated",
        "platform": platform,
        "cost_tier": cost_tier,
        "notes": "; ".join(n for n in notes if n),
    }


def evidence_rows(curated: dict, texts: dict) -> list[dict]:
    """Long-form evidence table: one row per extracted value, each with its link, quote and scope."""
    rows: list[dict] = []
    for e in curated.get("indices", []):
        fm = e["formula"]
        note = fm.get("transcription_note") or ""
        if fm["status"] == "partial":
            note = ("partial formula: " + note).strip()
        if fm.get("source_is_original_paper") is False:
            note = (note + " Quoted from a secondary source, not the original paper.").strip()
        rows.append(_row("index", e, "formula", fm["text"], texts, extra_notes=note))
        if fm.get("original_paper_text"):
            rows.append(_row("index", e, "formula_original_abstract_text", fm["original_paper_text"], texts))
        if fm.get("unit_field"):
            rows.append(_row("index", e, "formula_units", fm["unit_field"], texts))
        if e.get("index_rationale"):
            rows.append(_row("index", e, "index_rationale", e["index_rationale"], texts))
        for v in e.get("variables", []):
            tier = v["cost_tier"]
            rows.append(_row("index", e, f"variable:{v['symbol']}:unit", v["unit"], texts, cost_tier=tier,
                             extra_notes=f"variable: {v['name']}"))
            rows.append(_row("index", e, f"variable:{v['symbol']}:rationale", v["rationale"], texts, cost_tier=tier))
            if v.get("predictor_evidence"):
                rows.append(_row("index", e, f"variable:{v['symbol']}:listed_as_predictor", v["predictor_evidence"],
                                 texts, cost_tier=tier))
        for val in e.get("validations", []):
            tag = f"validation[{val['paper'].split(':')[1]}]"
            flag = "" if val["clamp_validated"] else "NOT validated against the clamp: comparator is not a clamp"
            rows.append(_row("index", e, f"{tag}:comparator", val["comparator"], texts, extra_notes=flag))
            rows.append(_row("index", e, f"{tag}:clamp_outcome", val["clamp_outcome"], texts))
            rows.append(_row("index", e, f"{tag}:population", val["population"], texts))
            rows.append(_row("index", e, f"{tag}:n", val["n"], texts))
            for s in val["statistics"]:
                rows.append(_row("index", e, f"{tag}:stat:{s['name']}", s, texts))
    for o in curated.get("omics", []):
        plat = (o.get("platform") or {}).get("value") or ""
        common = {"cost_tier": "omics", "platform": plat}
        rows.append(_row("omics", o, "markers", o["markers"], texts, **common))
        rows.append(_row("omics", o, "platform", o["platform"], texts, **common))
        if o.get("clamp_outcome"):
            rows.append(_row("omics", o, "clamp_outcome", o["clamp_outcome"], texts, **common))
        else:
            rows.append(_row("omics", o, "clamp_outcome", {"value": None, "status": "not_applicable", "source": o["paper"]},
                             texts, extra_notes=f"outcome type: {o['outcome_type']}", **common))
        rows.append(_row("omics", o, "population", o["population"], texts, **common))
        rows.append(_row("omics", o, "n", o["n"], texts, **common))
        for s in o.get("performance", []):
            rows.append(_row("omics", o, f"performance:{s['name']}", s, texts, **common))
    return rows


def candidate_rows(records: dict[str, dict], skip_pmids: set[str]) -> list[dict]:
    """Unreviewed sentences from abstracts of papers outside the curated set. No index is assigned."""
    ex = _extract()
    rows: list[dict] = []
    for pmid in sorted(records):
        if pmid in skip_pmids:
            continue
        rec = records[pmid]
        named = ", ".join(ex.find_indices(f"{rec['title']} {rec['abstract']}"))
        for c in ex.candidates(rec["abstract"]):
            rows.append({
                "record_type": "candidate", "index_id": "", "index_name": "", "omics_layer": "", "pmid": pmid,
                "paper_title": rec["title"], "field": f"candidate_{c['kind']}_sentence", "value": c["quote"],
                "units": "", "source_id": f"pubmed:{pmid}", "source_url": rec["url"], "quote": c["quote"],
                "scope": "abstract_only", "quote_verified": ex.quote_in_text(c["quote"], rec["abstract"]),
                "extraction": "auto_candidate_unreviewed", "platform": "", "cost_tier": "",
                "notes": "unreviewed sentence copied from the abstract; no index or value was assigned"
                         + (f"; index names mentioned: {named}" if named else ""),
            })
    return rows


# --------------------------------------------------------------------------- indices.json
def _plain(f: dict | None, texts: dict) -> dict:
    """Output form of a field: value, units, source link, quote, scope, verification flag."""
    f = f or {"value": None, "status": "not_stated_in_source"}
    src = f.get("source")
    meta = texts.get(src) or {}
    out = {"value": f.get("value"), "source": src, "source_url": meta.get("url"),
           "scope": _scope(src) if src else None}
    if f.get("value") is None:
        out["status"] = f.get("status", "not_stated_in_source")
        if f.get("searched"):
            out["searched"] = f["searched"]
    else:
        out["quote"] = f.get("quote")
        out["quote_verified"] = _verified(f, texts)
        if f.get("units"):
            out["units"] = f["units"]
        if f.get("derived_from_quote"):
            out["derived_from_quote"] = True
    return out


def _formula_block(e: dict, texts: dict) -> dict:
    fm = e["formula"]
    text = fm.get("text") or {}
    ok = _verified(text, texts)
    if text.get("value") is None:
        status = "not_in_source"
    elif not ok:
        status = "unverified"
    else:
        status = fm["status"]
    expr = None
    if status == "extracted" and fm.get("expression_id"):
        expr = load_formulas().EXPRESSIONS[fm["expression_id"]]
    unit = fm.get("unit_field") or {}
    src = text.get("source")
    return {
        "status": status,
        "expression": expr,
        "expression_id": fm.get("expression_id") if expr else None,
        "text": text.get("value") if status in ("extracted", "partial") else None,
        "source": src,
        "source_url": (texts.get(src) or {}).get("url") if src else None,
        "source_quote": text.get("quote") if status in ("extracted", "partial", "unverified") else None,
        "scope": _scope(src) if src else None,
        "source_is_original_paper": fm.get("source_is_original_paper"),
        "transcription_note": fm.get("transcription_note"),
        "unit_value": unit.get("value"),
        "unit_quote": unit.get("quote"),
        "unit_source": unit.get("source"),
        "unit_quote_verified": _verified(unit, texts) if unit.get("value") is not None else None,
    }


def _key_prior(e: dict, texts: dict) -> dict | None:
    """The key-prior-work mark of an entry: its quoted, verified reason and the statement that the mark is ours."""
    kp = e.get("key_prior_work")
    if not kp or not kp.get("flag"):
        return None
    return {"flag": True, "reason": _plain(kp.get("reason"), texts), "basis": kp.get("basis", "")}


def build_indices(curated: dict, texts: dict) -> list[dict]:
    out = []
    basis = curated.get("cost_tier_basis", "")
    for e in curated.get("indices", []):
        validations = []
        for v in e.get("validations", []):
            validations.append({
                "paper": v["paper"], "pmid": _pmid_of(v["paper"], texts), "title": (texts.get(v["paper"]) or {}).get("title", ""),
                "comparator": (v["comparator"] or {}).get("value"),
                "comparator_evidence": _plain(v["comparator"], texts),
                "clamp_validated": v["clamp_validated"],
                "clamp_outcome": _plain(v["clamp_outcome"], texts),
                "population": _plain(v["population"], texts),
                "n": _plain(v["n"], texts),
                "statistics": [{"name": s["name"], "value": s["value"], "source": s["source"],
                                "source_url": (texts.get(s["source"]) or {}).get("url"), "quote": s["quote"],
                                "quote_verified": _verified(s, texts), "scope": _scope(s["source"])}
                               for s in v.get("statistics", [])],
            })
        out.append({
            "id": e["id"], "name": e["name"], "category": e["category"], "original_paper": e.get("original_paper"),
            "formula": _formula_block(e, texts),
            "variables": [{"symbol": v["symbol"], "name": v["name"], "cost_tier": v["cost_tier"],
                           "unit": _plain(v["unit"], texts), "rationale": _plain(v["rationale"], texts),
                           **({"listed_as_predictor": _plain(v["predictor_evidence"], texts)} if v.get("predictor_evidence") else {})}
                          for v in e.get("variables", [])],
            "index_rationale": _plain(e["index_rationale"], texts) if e.get("index_rationale") else None,
            "cost_tier_basis": basis,
            "key_prior_work": _key_prior(e, texts),
            "validations": validations,
            "clamp_validated": any(v["clamp_validated"] for v in e.get("validations", [])),
        })
    return out


def build_omics(curated: dict, texts: dict) -> list[dict]:
    out = []
    for o in curated.get("omics", []):
        src = o["paper"]
        out.append({
            "id": o["id"], "layer": o["layer"], "pmid": o["pmid"], "paper": src,
            "title": (texts.get(src) or {}).get("title", ""), "paper_url": (texts.get(src) or {}).get("url"),
            "outcome_type": o["outcome_type"], "cost_tier": "omics", "key_prior_work": _key_prior(o, texts),
            "markers": _plain(o["markers"], texts), "platform": _plain(o["platform"], texts),
            "clamp_outcome": _plain(o["clamp_outcome"], texts) if o.get("clamp_outcome") else None,
            "population": _plain(o["population"], texts), "n": _plain(o["n"], texts),
            "performance": [{"name": s["name"], "value": s["value"], "source": s["source"],
                             "source_url": (texts.get(s["source"]) or {}).get("url"), "quote": s["quote"],
                             "quote_verified": _verified(s, texts), "scope": _scope(s["source"])}
                            for s in o.get("performance", [])],
        })
    return out


# --------------------------------------------------------------------------- user curation
def validate_curation(obj) -> dict:
    """A --curation file adds entries in the same shape as the shipped file. Every claimed value needs a
    source and a quote; whether the quote is really in the source is checked later against the fetched record."""
    if not isinstance(obj, dict):
        raise ValueError("the curation file must hold a JSON object")
    for key in ("indices", "omics"):
        if key in obj and not isinstance(obj[key], list):
            raise ValueError(f"'{key}' must be a list")
    for kind in ("indices", "omics"):
        for e in obj.get(kind, []):
            if not isinstance(e, dict) or "id" not in e:
                raise ValueError(f"every {kind[:-1]} entry needs an 'id'")
            for path, f in _iter_entry_fields(e):
                if f.get("value") is not None and (not f.get("source") or not f.get("quote")):
                    raise ValueError(f"{e['id']}: {path}: a value needs both 'source' and a verbatim 'quote'")
            kp = e.get("key_prior_work")
            if kp is not None:
                if not isinstance(kp, dict) or not isinstance(kp.get("flag"), bool):
                    raise ValueError(f"{e['id']}: key_prior_work needs a true/false 'flag'")
                if kp["flag"] and (kp.get("reason") or {}).get("value") is None:
                    raise ValueError(f"{e['id']}: key_prior_work needs a 'reason' with a source and a verbatim quote")
    return obj


def merge_curation(base: dict, extra: dict) -> dict:
    merged = copy.deepcopy(base)
    have = {e["id"] for e in merged["indices"]} | {e["id"] for e in merged["omics"]}
    for kind in ("indices", "omics"):
        for e in extra.get(kind, []):
            if e["id"] in have:
                raise ValueError(f"curation entry id {e['id']!r} already exists in the shipped data")
            merged[kind].append(e)
            have.add(e["id"])
    for key, meta in extra.get("sources", {}).items():
        if key in merged["sources"] and merged["sources"][key]["url"] != meta.get("url"):
            raise ValueError(f"curation source {key!r} conflicts with the shipped source")
        merged["sources"].setdefault(key, meta)
    return merged
