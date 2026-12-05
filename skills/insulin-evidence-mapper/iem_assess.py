"""iem_assess.py: variable mapping, participant counting and verdicts. Pure logic, no I/O.

A dataset is judged only from what GEO and PubMed actually say. Rules that
hold everywhere in this module:

* A value counts only if it is an individual, numeric measurement with a usable
  unit. Group summaries (mean +/- SD, ranges), censored values and category
  labels never count.
* A diagnosis or an insulin-resistant/-sensitive category is never a measured
  insulin sensitivity.
* Participants are counted from subject identifiers, never from samples,
  biopsies or nuclei. Without a subject identifier the participant count is
  unknown (None) and the dataset cannot be READY.
* Units are never inferred from magnitude.
* Every check carries a source link and a reason another researcher can verify.
"""

from __future__ import annotations

import re
from collections import defaultdict

READY = "READY_TO_ANALYZE"
MISSING = "MISSING_INFORMATION"
DIFFERENT = "DIFFERENT_QUESTION"

# Every variable this module can read. Which of them an analysis needs comes from indices.json (iem_indices),
# plus the reference outcome: the clamp outcome, or FSIVGTT Si for the secondary reference.
VARIABLES = ("bmi", "triglycerides", "hdl_cholesterol", "fasting_glucose", "fasting_insulin",
             "clamp_outcome", "fsivgtt_si")
LABELS = {"bmi": "BMI", "triglycerides": "triglycerides", "hdl_cholesterol": "HDL cholesterol",
          "fasting_glucose": "fasting glucose", "fasting_insulin": "fasting insulin",
          "clamp_outcome": "clamp outcome", "fsivgtt_si": "FSIVGTT Si (not a clamp outcome)"}
REFERENCE_OUTCOME = {"clamp": "clamp_outcome", "fsivgtt": "fsivgtt_si"}
_NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}

# --------------------------------------------------------------------------- key classification
_RULES: list[tuple[str, re.Pattern]] = [
    ("subject_id", re.compile(r"^(subject|patient|participant|donor|individual|person|volunteer|case)"
                              r"( id| identifier| number| no| code| name)?$")),
    ("fsivgtt_si", re.compile(r"^si$|\bsi\b|fsivgtt|minimal model")),
    ("other_is_index", re.compile(r"\bhoma\b|homa ?ir|quicki|matsuda|\bisi\b|insulin sensitivity index|adipo ?ir|"
                                  r"stumvoll|gutt|avignon|belfiore|\bspise\b|cederholm")),
    ("timepoint_or_condition", re.compile(r"clamp status|time ?point|\bvisit\b|\btreatment\b|\bagent\b|\bgroup\b|"
                                          r"\bcondition\b|intervention|biopsy (time|timing)|^timing$|\bphase\b")),
    ("clamp_outcome", re.compile(r"\bm[\s-]?value\b|\bgir\b|glucose infusion rate|glucose disposal|\bgdr\b|"
                                 r"glucose (disappearance|uptake)|\brd\b|\bm ?/ ?i\b|insulin[\s-]stimulated glucose")),
    ("bmi", re.compile(r"^bmi\b|body mass index")),
    ("triglycerides", re.compile(r"triglycerid|triacylglycerol|\btgs?\b")),
    ("hdl_cholesterol", re.compile(r"(?<!non )(?<!non-)\bhdl\b")),
    ("fasting_glucose", re.compile(r"^(?:fasting |fpg |plasma |serum |blood )*glucose$|\bfpg\b|\bfbg\b|"
                                   r"fasting (?:plasma |blood |serum )?glucose")),
    ("fasting_insulin", re.compile(r"^(?:fasting |plasma |serum )*insulin$|\bfasting (?:plasma |serum )?insulin\b|\bi0\b")),
    ("diagnosis_label", re.compile(r"insulin resist|insulin sensitiv|\bir\b|diabet|\bt2d|disease|diagnos|"
                                   r"glucose tolerance|\bngt\b|metabolic syndrome|obes|health status|phenotype")),
]


def _norm_key(key: str) -> str:
    k = re.sub(r"\([^)]*\)", " ", key.lower())
    k = re.sub(r"[_\-]+", " ", k)
    k = re.sub(r"\bhdl c\b", "hdl", k)
    return re.sub(r"\s+", " ", k).strip()


def classify_key(key: str) -> str | None:
    """Map a GEO 'characteristics' key to a canonical variable, or None."""
    k = _norm_key(key)
    if not k:
        return None
    if re.search(r"non ?hdl|\bldl\b", k):
        return None
    for name, rx in _RULES:
        if rx.search(k):
            return name
    return None


# --------------------------------------------------------------------------- value parsing
_NUM = re.compile(r"^\s*([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)\s*(.*)$")
_GROUP = re.compile(r"±|\+/-|\+-|\bmean\b|\bmedian\b|\baverage\b|\bavg\b|\bsd\b|\bsem\b|\biqr\b|\bn ?= ?\d|"
                    r"^\s*\d+(?:\.\d+)?\s*(?:-|–|—|to)\s*\d", re.I)
_MISSING = {"", "na", "n/a", "nd", "none", "null", "-", "unknown", "not available", "missing", "nan"}
_UNITLIKE = re.compile(r"^[A-Za-zµμ%][A-Za-zµμ%/\^\d²\s\.\*\-]*$")
_UNIT_SETS = {
    "bmi": {"kg/m2"},
    "triglycerides": {"mg/dl", "mmol/l"},
    "hdl_cholesterol": {"mg/dl", "mmol/l"},
    "fasting_glucose": {"mg/dl", "mmol/l"},
    "fasting_insulin": {"uu/ml", "uiu/ml", "miu/l", "mu/l", "pmol/l"},
}


def _norm_unit(u: str) -> str:
    u = u.strip().lower().replace("²", "2").replace("^", "").replace("µ", "u").replace("μ", "u")
    u = re.sub(r"\s+", "", u)
    return {"mg/dl": "mg/dl", "mmol/l": "mmol/l", "kg/m2": "kg/m2"}.get(u, u)


def parse_measurement(canonical: str, key: str, raw: str) -> dict:
    """Parse one sample value. status is one of: ok, unit_missing, unit_unrecognised,
    group_summary, censored, non_numeric, missing. number is None unless a single
    individual numeric value was read."""
    res = {"number": None, "unit": None, "unit_source": None, "status": "missing", "raw": raw}
    s = (raw or "").strip()
    if s.lower() in _MISSING:
        return res
    if _GROUP.search(s):
        res["status"] = "group_summary"
        return res
    if s[0] in "<>≤≥" or s.startswith(("<=", ">=")):
        res["status"] = "censored"
        return res
    m = _NUM.match(s)
    if not m:
        res["status"] = "non_numeric"
        return res
    rest = m.group(2).strip()
    if rest and not _UNITLIKE.match(rest):
        res["status"] = "non_numeric"
        return res
    res["number"] = float(m.group(1))
    unit, src = None, None
    if rest:
        unit, src = _norm_unit(rest), "value"
    else:
        if canonical == "fsivgtt_si":  # Si units nest brackets: "Si (10-4 min-1/(uU/ml))"
            km = re.search(r"\((.*)\)", key)
            if km and "min" in km.group(1).lower():
                unit, src = _norm_unit(km.group(1)), "key"
        else:
            km = re.search(r"\(([^)]*)\)", key)
            if km and _UNITLIKE.match(km.group(1).strip()):
                unit, src = _norm_unit(km.group(1)), "key"
    if unit is None and canonical == "bmi":
        unit, src = "kg/m2", "implicit"  # BMI is defined as kg/m2
    res["unit"], res["unit_source"] = unit, src
    if unit is None:
        res["status"] = "unit_missing"
    elif canonical == "clamp_outcome":
        res["status"] = "ok" if "/min" in unit else "unit_unrecognised"
    elif canonical == "fsivgtt_si":
        res["status"] = "ok" if "min" in unit else "unit_unrecognised"
    elif unit in _UNIT_SETS.get(canonical, {unit}):
        res["status"] = "ok"
    else:
        res["status"] = "unit_unrecognised"
    return res


# --------------------------------------------------------------------------- text evidence
_SEP = r"[\s\-–,/]*"
_MEASURE_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("clamp", re.compile(
        rf"(?:hyper)?insulin[ae]{{1,2}}mic{_SEP}(?:and{_SEP})?(?:eugly\w*{_SEP})?(?:glucose\s+)?clamp(?:s|ed|ing)?|"
        rf"eugly\w*{_SEP}(?:hyperinsulin\w*{_SEP})?(?:glucose\s+)?clamp(?:s|ed|ing)?|"
        r"\binsulin\s+clamp|\bglucose\s+clamp", re.I)),
    ("ivgtt", re.compile(r"fsivgtt|frequently[\s-]sampled intravenous|minimal model", re.I)),
    ("ogtt_index", re.compile(r"matsuda|cederholm|stumvoll|gutt index|\bisi\b|"
                              r"oral glucose tolerance test[^.]{0,60}\bindex", re.I)),
    ("quicki", re.compile(r"quicki|quantitative insulin sensitivity check", re.I)),
    ("homa", re.compile(r"\bhoma\b|homa[\s-]?ir|homeostat\w+ model assessment", re.I)),
    ("spise", re.compile(r"\bspise\b|single[\s-]point insulin sensitivity estimator", re.I)),
    ("diagnosis_only", re.compile(r"type 2 diabet|\bt2d\w*|diabetic|prediabet|impaired glucose tolerance|"
                                  r"metabolic syndrome", re.I)),
    ("ir_label", re.compile(r"insulin[\s-]resistan\w+|insulin[\s-]sensitiv\w+", re.I)),
]
_PRECEDENCE = ["clamp", "ivgtt", "ogtt_index", "quicki", "homa", "spise", "diagnosis_only", "ir_label"]
_SURROGATE = {"ivgtt", "ogtt_index", "quicki", "homa", "spise"}
_KIND_NAME = {"clamp": "hyperinsulinemic-euglycemic clamp", "ivgtt": "IVGTT / minimal model",
              "ogtt_index": "OGTT-derived index", "quicki": "QUICKI", "homa": "HOMA-IR",
              "spise": "SPISE", "diagnosis_only": "diagnosis only", "ir_label": "insulin-resistant/-sensitive label"}
_SI_OUTCOME = re.compile(r"\bSi\b|\bS\s?\(\s?I\s?\)|minimal[\s-]model[^.]{0,40}insulin sensitivity")  # case-sensitive: "SI units" is not Si
_OUTCOMES: list[tuple[str, re.Pattern]] = [
    ("M-value", re.compile(r"\bm[\s-]?value\b", re.I)),
    ("glucose infusion rate", re.compile(r"glucose infusion rate|\bgir\b", re.I)),
    ("glucose disposal rate", re.compile(r"glucose disposal rate|\bgdr\b", re.I)),
    ("Rd (rate of glucose disappearance)", re.compile(r"rate of (?:glucose )?disappearance|glucose rd\b|\brd\b", re.I)),
    ("M/I", re.compile(r"\bm\s?/\s?i\b", re.I)),
    ("insulin-stimulated glucose disposal", re.compile(r"insulin[\s-]stimulated glucose (?:disposal|uptake|utili[sz]ation)", re.I)),
]
_FASTING = re.compile(r"\bfast(?:ed|ing)?\b|overnight fast|post[\s-]?prandial|non[\s-]?fasting|\bfed state\b", re.I)
_INFUSION = re.compile(r"\d+(?:\.\d+)?\s*(?:mu|miu|uiu|µu|μu|pmol|uu)\s*/\s*(?:m2|m²|kg)?\s*/?\s*(?:kg\s*/\s*)?min", re.I)
_SINGLE_UNIT = re.compile(r"single[\s-]?(?:nucle|cell)|\bsn?rna[\s-]?seq|\bscrna|\b10x\b|nuclei", re.I)
_POOL = re.compile(r"(?<![a-z])pool(?:ed|s)?(?![a-z])", re.I)  # \b would miss "pooled_sample"
_TABLE_HINT = re.compile(r"clinical|pheno|metadata|patient|subject|demograph|sample[_\-]?info|annotation|\.xlsx?$|\.csv|\.tsv|\.txt",
                         re.I)


def _snippet(text: str, m: re.Match, width: int = 70) -> str:
    a, b = max(0, m.start() - width), min(len(text), m.end() + width)
    return re.sub(r"\s+", " ", text[a:b]).strip()


def _first(texts, rx):
    for label, url, text in texts:
        m = rx.search(text or "")
        if m:
            return {"source": label, "source_url": url, "quote": _snippet(text, m)}
    return None


def detect_measures(texts) -> list[dict]:
    """Find insulin-sensitivity measures named in (label, url, text) triples, one hit per (kind, source)."""
    out = []
    for kind, rx in _MEASURE_PATTERNS:
        for label, url, text in texts:
            m = rx.search(text or "")
            if m:
                out.append({"kind": kind, "name": _KIND_NAME[kind], "source": label, "source_url": url,
                            "quote": _snippet(text, m)})
    return out


def detect_clamp_outcomes(texts) -> list[dict]:
    out = []
    for name, rx in _OUTCOMES:
        hit = _first(texts, rx)
        if hit:
            out.append({"name": name, **hit})
    return out


# --------------------------------------------------------------------------- curation
_CURATION_FIELDS = {"fasting_documented", "clamp_protocol_documented"}


def validate_curation(obj: dict) -> dict:
    """Manual attestations from the full text. Each needs a source link and a verbatim quote."""
    if not isinstance(obj, dict):
        raise ValueError("curation must be a JSON object keyed by GEO accession")
    for acc, fields in obj.items():
        if not isinstance(fields, dict):
            raise ValueError(f"{acc}: expected an object of attestations")
        for name, att in fields.items():
            if name not in _CURATION_FIELDS:
                raise ValueError(f"{acc}: unknown attestation '{name}' (allowed: {sorted(_CURATION_FIELDS)})")
            if not isinstance(att, dict) or not str(att.get("source", "")).strip() or not str(att.get("quote", "")).strip():
                raise ValueError(f"{acc}.{name}: needs both a 'source' link and a verbatim 'quote'")
    return obj


# --------------------------------------------------------------------------- profile
def _usable_subject(v: str) -> bool:
    return v.strip().lower() not in _MISSING


def _sample_text_fields(sm: dict) -> list[str]:
    return [sm.get("title", ""), sm.get("source_name", ""), sm.get("description", "")]


def profile_dataset(paper: dict, ds: dict, curation: dict | None = None,
                    need: tuple[str, ...] = ("clamp_outcome",)) -> dict:
    """Profile one (paper, series) pair. `need` are the variables an analysis requires on the same participants."""
    gds, series = ds.get("gds", {}), ds.get("series", {})
    samples = ds.get("samples", [])
    geo_url = ds["url"]
    soft_url = ds.get("soft_url") or geo_url
    n_linked = int(paper.get("n_linked_datasets", 1))
    cur = (curation or {}).get(ds["accession"], {})

    # ---- text sources (GEO first, paper second) -------------------------------------------
    geo_texts: list[tuple[str, str, str]] = []
    for label, val in (("GEO series title", series.get("title") or gds.get("title", "")),
                       ("GEO series summary", " ".join(series.get("summary", [])) or gds.get("summary", "")),
                       ("GEO series overall design", " ".join(series.get("overall_design", [])))):
        if val:
            geo_texts.append((label, geo_url, val))
    seen = set()
    for sm in samples:
        for t in [*sm.get("protocols", []), sm.get("description", "")]:
            if t and t not in seen:
                seen.add(t)
                geo_texts.append((f"GEO sample record {sm['accession']}", soft_url, t))
    paper_texts = []
    if paper.get("abstract"):
        paper_texts.append(("PubMed abstract", paper.get("url", geo_url), paper["abstract"]))
    char_texts = []
    for sm in samples:
        for k, v in sm.get("characteristics", []):
            t = f"{k}: {v}"
            if t not in seen:
                seen.add(t)
                char_texts.append((f"GEO sample record {sm['accession']}", soft_url, t))

    # ---- measure of insulin sensitivity ----------------------------------------------------
    geo_m = detect_measures(geo_texts)
    paper_m = detect_measures(paper_texts)
    kinds_geo = {m["kind"] for m in geo_m}
    kinds_all = kinds_geo | {m["kind"] for m in paper_m}
    primary = next((k for k in _PRECEDENCE if k in kinds_all), None)
    clamp_hits = [m for m in geo_m + paper_m if m["kind"] == "clamp"]
    outcome_hits = detect_clamp_outcomes(geo_texts + paper_texts)
    ivgtt_hits = [m for m in geo_m + paper_m if m["kind"] == "ivgtt"]
    si_hit = _first(geo_texts + paper_texts, _SI_OUTCOME)
    measure = {"primary_kind": primary, "primary_name": _KIND_NAME.get(primary, "not stated"),
               "kinds_in_geo": sorted(kinds_geo), "kinds_in_paper": sorted({m["kind"] for m in paper_m}),
               "clamp_evidence": clamp_hits[0] if clamp_hits else None,
               "clamp_in_geo": "clamp" in kinds_geo,
               "clamp_in_paper_only": bool(clamp_hits) and "clamp" not in kinds_geo,
               "surrogate_evidence": next((m for m in geo_m + paper_m if m["kind"] in _SURROGATE), None),
               "label_evidence": next((m for m in geo_m + paper_m if m["kind"] in {"diagnosis_only", "ir_label"}), None),
               "named_outcomes": [o["name"] for o in outcome_hits], "named_outcome_evidence": outcome_hits,
               "ivgtt_evidence": ivgtt_hits[0] if ivgtt_hits else None, "ivgtt_in_geo": "ivgtt" in kinds_geo,
               "si_outcome_evidence": si_hit}

    # ---- samples, pooling, subjects --------------------------------------------------------
    pooled = [sm for sm in samples if any(_POOL.search(t or "") for t in _sample_text_fields(sm))]
    pooled_acc = {sm["accession"] for sm in pooled}
    included = [sm for sm in samples if sm["accession"] not in pooled_acc]
    single_text = " ".join([series.get("title", ""), *series.get("summary", []), *series.get("overall_design", [])]
                           + [sm.get("title", "") + " " + sm.get("library_strategy", "") for sm in included[:50]])
    unit_of_obs = "nucleus_or_cell" if _SINGLE_UNIT.search(single_text) else "biopsy_or_sample"

    parsed: list[dict] = []  # one entry per included sample
    for sm in included:
        row = {"gsm": sm["accession"], "subject": None, "vars": {}, "other": defaultdict(list)}
        for k, v in sm.get("characteristics", []):
            c = classify_key(k)
            if c == "subject_id" and row["subject"] is None and _usable_subject(v):
                row["subject"] = v.strip()
            elif c in VARIABLES:
                pm = parse_measurement(c, k, v)
                pm["key"] = k
                prev = row["vars"].get(c)
                if prev is None or (prev["status"] != "ok" and pm["status"] == "ok"):
                    row["vars"][c] = pm
            elif c:
                row["other"][c].append((k, v))
        parsed.append(row)

    subject_key_present = any(r["subject"] is not None for r in parsed)
    all_have_subject = bool(parsed) and all(r["subject"] is not None for r in parsed)
    n_participants = len({r["subject"] for r in parsed}) if all_have_subject else None
    for r in parsed:
        r["pid"] = r["subject"] if all_have_subject else r["gsm"]

    variables: dict[str, dict] = {}
    for name in VARIABLES:
        present = [r for r in parsed if name in r["vars"]]
        usable = [r for r in present if r["vars"][name]["status"] == "ok"]
        counts = defaultdict(int)
        for r in present:
            counts[r["vars"][name]["status"]] += 1
        first = (usable or present or [None])[0]
        variables[name] = {
            "n_samples": len(present), "n_usable_samples": len(usable),
            "n_participants": len({r["pid"] for r in usable}) if all_have_subject else (0 if not usable else None),
            "group_summary_rejected": counts["group_summary"], "unit_missing": counts["unit_missing"],
            "unit_unrecognised": counts["unit_unrecognised"],
            "censored_or_non_numeric": counts["censored"] + counts["non_numeric"] + counts["missing"],
            "units": sorted({r["vars"][name]["unit"] for r in usable if r["vars"][name]["unit"]}),
            "key_names": sorted({r["vars"][name]["key"] for r in present}),
            "example": (f"{first['gsm']}: {first['vars'][name]['key']}: {first['vars'][name]['raw']}" if first else None),
        }
    diag_vals = defaultdict(set)
    for r in parsed:
        for k, v in r["other"].get("diagnosis_label", []):
            diag_vals[k].add(v)
    variables["diagnosis_label"] = {
        "n_samples": sum(1 for r in parsed if r["other"].get("diagnosis_label")),
        "key_names": sorted(diag_vals), "values": sorted({v for vs in diag_vals.values() for v in vs})[:6]}
    other_is = sorted({k for r in parsed for k, _ in r["other"].get("other_is_index", [])})
    cond_keys = sorted({k for r in parsed for k, _ in r["other"].get("timepoint_or_condition", [])})

    # ---- linkage: complete participants, time-varying values --------------------------------
    by_pid: dict[str, list[dict]] = defaultdict(list)
    for r in parsed:
        by_pid[r["pid"]].append(r)
    complete_pids = [p for p, rs in by_pid.items()
                     if all(any(r["vars"].get(v, {}).get("status") == "ok" for r in rs) for v in need)]
    complete_samples = sum(1 for r in parsed if all(r["vars"].get(v, {}).get("status") == "ok" for v in need))
    time_varying = set()
    if all_have_subject:
        for v in need:
            for rs in by_pid.values():
                vals = {round(r["vars"][v]["number"], 6) for r in rs if r["vars"].get(v, {}).get("status") == "ok"}
                if len(vals) > 1:
                    time_varying.add(v)

    # ---- sampling conditions ------------------------------------------------------------------
    def accepted_evidence(rx, curation_key):
        att = cur.get(curation_key)
        if att:
            return {"source": "curated from full text", "source_url": att["source"], "quote": att["quote"], "curated": True}
        hit = _first(geo_texts + char_texts, rx)
        if hit:
            return hit
        if paper_texts and n_linked <= 1:
            hit = _first(paper_texts, rx)
            if hit:
                return hit
        return None

    fasting = accepted_evidence(_FASTING, "fasting_documented")
    clamp_protocol = accepted_evidence(_INFUSION, "clamp_protocol_documented")
    fasting_paper_only = bool(_first(paper_texts, _FASTING)) and not fasting
    protocol_paper_only = bool(_first(paper_texts, _INFUSION)) and not clamp_protocol

    taxon = gds.get("taxon", "") or ""
    organisms = sorted({sm.get("organism", "") for sm in samples if sm.get("organism")})
    cell_line = any(classify_key_raw_cell_line(k) for sm in samples for k, _ in sm.get("characteristics", []))
    suppl = [u.rsplit("/", 1)[-1] for u in series.get("supplementary_files", []) if u]
    suppl_hint = [f for f in suppl if not re.search(r"_RAW\.tar$|\.CEL(\.gz)?$", f)] or suppl

    declared = int(gds.get("n_samples") or 0)
    return {
        "accession": ds["accession"], "url": geo_url, "soft_url": ds.get("soft_url"),
        "title": series.get("title") or gds.get("title", ""), "taxon": taxon, "organisms": organisms,
        "gdstype": gds.get("gdstype", ""), "cell_line": cell_line,
        "samples_inspected": bool(samples), "n_samples": len(samples) if samples else declared,
        "n_samples_declared": declared, "pooled_samples": len(pooled),
        "n_participants": n_participants, "subject_id_present": subject_key_present,
        "subject_id_complete": all_have_subject,
        "repeated_measures": bool(n_participants is not None and len(included) > n_participants),
        "unit_of_observation": unit_of_obs, "variables": variables,
        "other_is_index_keys": other_is, "condition_keys": cond_keys,
        "complete_participants": len(complete_pids) if all_have_subject else 0,
        "complete_samples": complete_samples,
        "need": list(need),
        "time_varying_variables": sorted(time_varying),
        "measure": measure, "fasting": fasting, "clamp_protocol": clamp_protocol,
        "fasting_paper_only": fasting_paper_only, "protocol_paper_only": protocol_paper_only,
        "supplementary_files": suppl, "supplementary_hint": suppl_hint[:6],
        "soft_status": ds.get("soft_status", "downloaded" if samples else "unavailable"),
        "n_linked_datasets_for_paper": n_linked,
    }


def classify_key_raw_cell_line(key: str) -> bool:
    return bool(re.fullmatch(r"cell[\s_\-]?line", key.strip().lower()))


# --------------------------------------------------------------------------- checks
def _c(name, status, detail, url, quote=""):
    return {"name": name, "status": status, "detail": detail, "source_url": url, "quote": quote}


def _check_human(p):
    url = p["url"]
    tax = p["taxon"]
    if not tax and not p["organisms"]:
        return _c("human_participants", "unknown", "GEO does not state the organism.", url)
    nonhuman = tax and "homo sapiens" not in tax.lower()
    if nonhuman:
        return _c("human_participants", "fail", f"GEO organism is '{tax}', not human participants.", url, tax)
    if p["cell_line"]:
        return _c("human_participants", "fail", "Samples carry a 'cell line' field: in-vitro material, not participants.",
                  p["soft_url"] or url)
    return _c("human_participants", "pass", f"GEO organism is '{tax or ', '.join(p['organisms'])}'.", url, tax)


def _check_measure(p):
    m, url = p["measure"], p["url"]
    ev = m["clamp_evidence"]
    if ev and m["clamp_in_geo"]:
        return _c("measure_is_clamp", "pass", f"A hyperinsulinemic-euglycemic clamp is described in {ev['source']}.",
                  ev["source_url"], ev["quote"])
    if ev:  # paper abstract only
        if p["n_linked_datasets_for_paper"] > 1:
            return _c("measure_is_clamp", "unknown",
                      f"The clamp is described only in the PubMed abstract, and that paper links "
                      f"{p['n_linked_datasets_for_paper']} GEO datasets, so the abstract may describe a different dataset. "
                      "Confirm in the GEO record or full text.", ev["source_url"], ev["quote"])
        return _c("measure_is_clamp", "pass", "A clamp is described in the PubMed abstract (the paper's only linked dataset).",
                  ev["source_url"], ev["quote"])
    s = m["surrogate_evidence"]
    if s:
        return _c("measure_is_clamp", "fail",
                  f"Insulin sensitivity here is {s['name']}, a surrogate, not a clamp: this dataset answers a different question.",
                  s["source_url"], s["quote"])
    lab = m["label_evidence"]
    if lab:
        return _c("measure_is_clamp", "fail",
                  "Only a diagnosis or insulin-resistant/-sensitive label is mentioned, with no measured insulin sensitivity; "
                  "a label is not a measurement.", lab["source_url"], lab["quote"])
    return _c("measure_is_clamp", "unknown",
              "No insulin-sensitivity measure is stated in the GEO fields or the PubMed abstract. Check the full text.",
              url)


def _check_outcome_named(p):
    m = p["measure"]
    if m["named_outcomes"]:
        ev = m["named_outcome_evidence"][0]
        return _c("clamp_outcome_named", "pass", f"Named clamp outcome(s): {', '.join(m['named_outcomes'])}.",
                  ev["source_url"], ev["quote"])
    key = p["variables"]["clamp_outcome"]["key_names"]
    if key:
        return _c("clamp_outcome_named", "pass", f"The sample field '{key[0]}' names the clamp outcome.",
                  p["soft_url"] or p["url"], p["variables"]["clamp_outcome"]["example"] or "")
    return _c("clamp_outcome_named", "unknown",
              "No named clamp outcome (M-value, glucose infusion rate, glucose disposal rate, Rd, M/I) is stated "
              "in the GEO fields or the abstract.", p["url"])


def _check_variable(p, name):
    v = p["variables"][name]
    url = p["soft_url"] or p["url"]
    label = LABELS[name]
    sup = ""
    if p["supplementary_hint"]:
        sup = (" Supplementary files exist (listed, not inspected, not counted): "
               + ", ".join(p["supplementary_hint"]) + ".")
    if not p["samples_inspected"]:
        return _c(name, "unknown", f"Sample annotations could not be downloaded, so {label} cannot be checked.", p["url"])
    if v["n_usable_samples"] > 0:
        n = v["n_participants"]
        who = f"{n} participant(s)" if n is not None else f"{v['n_usable_samples']} sample(s) (participants unknown)"
        return _c(name, "pass", f"{who} have an individual numeric {label}; units {', '.join(v['units']) or 'n/a'}.",
                  url, v["example"] or "")
    if v["n_samples"] == 0:
        extra = ""
        if name == "clamp_outcome":
            d = p["variables"]["diagnosis_label"]
            if d["n_samples"]:
                extra = (f" Only a categorical label is available ({', '.join(d['key_names'])}: "
                         f"{', '.join(d['values'])}); a label is not a measured clamp outcome.")
            elif p["other_is_index_keys"]:
                extra = f" Only other indices are present ({', '.join(p['other_is_index_keys'])}); they are not a clamp outcome."
        return _c(name, "fail", f"No sample field maps to {label} in the GEO sample annotations.{extra}{sup}", url)
    bits = []
    if v["group_summary_rejected"]:
        bits.append(f"{v['group_summary_rejected']} value(s) are group summaries (mean±SD, median, ranges), not individual measurements")
    if v["unit_missing"]:
        bits.append(f"{v['unit_missing']} value(s) have no unit stated")
    if v["unit_unrecognised"]:
        bits.append(f"{v['unit_unrecognised']} value(s) have an unrecognised unit")
    if v["censored_or_non_numeric"]:
        bits.append(f"{v['censored_or_non_numeric']} value(s) are censored, missing or non-numeric")
    return _c(name, "fail", f"{label} is present but unusable: " + "; ".join(bits) + ".", url, v["example"] or "")


def _check_linkage(p, min_n):
    who = f"all {_NUMBER_WORDS.get(len(p['need']), len(p['need']))} variables"
    url = p["soft_url"] or p["url"]
    if not p["samples_inspected"]:
        return _c("same_participant_linkage", "unknown", "Sample annotations are unavailable.", p["url"])
    if p["pooled_samples"]:
        pool = f" {p['pooled_samples']} pooled sample(s) were excluded."
    else:
        pool = ""
    if not p["subject_id_complete"]:
        return _c("same_participant_linkage", "unknown",
                  "No subject identifier on every sample, so GEO does not show whether samples are distinct participants "
                  f"(unit of observation: {p['unit_of_observation']}; {p['complete_samples']} sample(s) carry all variables "
                  f"in one record).{pool} Participants are never inferred from samples.", url)
    n = p["complete_participants"]
    if n >= min_n:
        return _c("same_participant_linkage", "pass",
                  f"{n} of {p['n_participants']} participants have {who} linked through the same subject identifier "
                  f"(counted by subject, not by the {p['n_samples']} samples).{pool}", url)
    return _c("same_participant_linkage", "fail",
              f"Only {n} of {p['n_participants']} participants have {who} linked (minimum {min_n}); "
              f"{p['n_samples']} samples were counted by subject, not by sample.{pool}", url)


def _check_units(p, names):
    url = p["soft_url"] or p["url"]
    bad, absent = [], []
    for n in names:
        v = p["variables"][n]
        if v["n_usable_samples"] == 0:
            absent.append(LABELS[n])
        elif v["unit_missing"] or v["unit_unrecognised"]:
            bad.append(LABELS[n])
    probs = [n for n in names if p["variables"][n]["unit_missing"] or p["variables"][n]["unit_unrecognised"]]
    if probs:
        return _c("units", "fail", "Units missing or unrecognised for: " + ", ".join(LABELS[n] for n in probs)
                  + ". Units are never inferred from magnitude.", url)
    if absent:
        return _c("units", "unknown", "Units cannot be assessed; no usable values for: " + ", ".join(absent) + ".", url)
    desc = "; ".join(f"{LABELS[n]} {'/'.join(p['variables'][n]['units'])}" for n in names)
    return _c("units", "pass", f"Units documented and recognised: {desc}.", url)


def _check_sampling(p, need_fasting=True, need_clamp_protocol=True):
    parts, status = [], "pass"
    url = p["url"]
    quote = ""
    if need_fasting:
        if p["fasting"]:
            parts.append("fasting status documented")
            url, quote = p["fasting"]["source_url"], p["fasting"]["quote"]
        else:
            status = "unknown"
            parts.append("fasting status of the blood draw not found in GEO fields"
                         + (" (only in a multi-dataset paper's abstract)" if p["fasting_paper_only"] else ""))
    if not need_clamp_protocol:
        pass
    elif p["clamp_protocol"]:
        parts.append("clamp insulin infusion rate documented")
        if not quote:
            url, quote = p["clamp_protocol"]["source_url"], p["clamp_protocol"]["quote"]
    else:
        status = "unknown"
        parts.append("clamp insulin infusion rate not found in GEO fields"
                     + (" (only in a multi-dataset paper's abstract)" if p["protocol_paper_only"] else ""))
    detail = "; ".join(parts) + "."
    if status != "pass":
        detail += " Read the full text and, if documented there, supply it with --curation (source link + verbatim quote)."
    return _c("sampling_conditions", status, detail, url, quote)


def _check_repeated(p):
    url = p["soft_url"] or p["url"]
    if not p["samples_inspected"] or not p["subject_id_complete"]:
        return _c("repeated_measures", "unknown", "Cannot be evaluated without per-sample subject identifiers.", url)
    if not p["time_varying_variables"]:
        extra = (f" {p['n_samples']} samples come from {p['n_participants']} participants; analyses must use one value per participant."
                 if p["repeated_measures"] else "")
        return _c("repeated_measures", "pass", "No variable differs between samples of the same participant." + extra, url)
    if p["condition_keys"]:
        return _c("repeated_measures", "pass",
                  f"{', '.join(p['time_varying_variables'])} differ between samples of a participant; the sample field(s) "
                  f"{', '.join(p['condition_keys'])} identify the condition. The analysis must fix one condition per participant.",
                  url)
    return _c("repeated_measures", "fail",
              f"{', '.join(p['time_varying_variables'])} differ between samples of the same participant and no timepoint or "
              "condition field says which is which.", url)


def _check_measure_fsivgtt(p):
    """The secondary reference. An FSIVGTT/minimal-model Si is never a clamp, and a clamp is not an FSIVGTT."""
    m, url = p["measure"], p["url"]
    ev = m["ivgtt_evidence"]
    note = "SECONDARY reference: FSIVGTT / minimal-model Si is not a clamp."
    if ev and m["ivgtt_in_geo"]:
        return _c("measure_is_fsivgtt", "pass", f"An FSIVGTT / minimal-model design is described in {ev['source']}. {note}",
                  ev["source_url"], ev["quote"])
    if ev:
        if p["n_linked_datasets_for_paper"] > 1:
            return _c("measure_is_fsivgtt", "unknown",
                      f"The FSIVGTT is described only in the PubMed abstract, and that paper links "
                      f"{p['n_linked_datasets_for_paper']} GEO datasets, so the abstract may describe a different dataset. "
                      "Confirm in the GEO record or full text.", ev["source_url"], ev["quote"])
        return _c("measure_is_fsivgtt", "pass",
                  f"An FSIVGTT / minimal-model design is described in the PubMed abstract (the paper's only linked dataset). {note}",
                  ev["source_url"], ev["quote"])
    c = m["clamp_evidence"]
    if c:
        return _c("measure_is_fsivgtt", "fail",
                  "Insulin sensitivity here comes from a clamp, not an FSIVGTT: this dataset answers a different question "
                  "(use the -vs-clamp analysis).", c["source_url"], c["quote"])
    s = m["surrogate_evidence"]
    if s:
        return _c("measure_is_fsivgtt", "fail",
                  f"Insulin sensitivity here is {s['name']}, not an FSIVGTT: this dataset answers a different question.",
                  s["source_url"], s["quote"])
    lab = m["label_evidence"]
    if lab:
        return _c("measure_is_fsivgtt", "fail", "Only a diagnosis or insulin-resistant/-sensitive label is mentioned, "
                  "with no measured insulin sensitivity; a label is not a measurement.", lab["source_url"], lab["quote"])
    return _c("measure_is_fsivgtt", "unknown",
              "No insulin-sensitivity measure is stated in the GEO fields or the PubMed abstract. Check the full text.", url)


def _check_si_named(p):
    ev = p["measure"]["si_outcome_evidence"]
    if ev:
        return _c("fsivgtt_si_named", "pass", "FSIVGTT Si (minimal-model insulin sensitivity) is named.",
                  ev["source_url"], ev["quote"])
    key = p["variables"]["fsivgtt_si"]["key_names"]
    if key:
        return _c("fsivgtt_si_named", "pass", f"The sample field '{key[0]}' names FSIVGTT Si.",
                  p["soft_url"] or p["url"], p["variables"]["fsivgtt_si"]["example"] or "")
    return _c("fsivgtt_si_named", "unknown", "No FSIVGTT Si is named in the GEO fields or the abstract.", p["url"])


def _check_unreadable(p, unmapped):
    names = ", ".join(f"{u['symbol']} ({u['name']}: {u['reason']})" for u in unmapped)
    return _c("unreadable_variables", "unknown",
              f"This index also needs variables this skill cannot read from GEO sample fields: {names}. "
              "A person must check the source for them; the verdict cannot be ready.", p["soft_url"] or p["url"])


def _verdict(checks):
    sts = {c["name"]: c["status"] for c in checks}
    if sts.get("human_participants") == "fail" or sts.get("measure_is_clamp") == "fail" \
            or sts.get("measure_is_fsivgtt") == "fail":
        return DIFFERENT
    return READY if all(c["status"] == "pass" for c in checks) else MISSING


def _build(p, req_vars, unmapped, ref, min_n):
    if ref == "clamp":
        checks = [_check_human(p), _check_measure(p), _check_outcome_named(p)]
    else:
        checks = [_check_human(p), _check_measure_fsivgtt(p), _check_si_named(p)]
    checks += [_check_variable(p, v) for v in p["need"]]
    if unmapped:
        checks.append(_check_unreadable(p, unmapped))
    checks += [_check_linkage(p, min_n), _check_units(p, tuple(p["need"])),
               _check_sampling(p, need_clamp_protocol=(ref == "clamp")), _check_repeated(p)]
    return checks


def assess_all(paper: dict, ds: dict, analyses: list[str], min_participants: int = 3,
               curation: dict | None = None, indices: dict | None = None) -> dict:
    """Judge each analysis `<index>-vs-clamp` / `<index>-vs-fsivgtt`. Required variables come from `indices`
    (insulin-index-review's indices.json; loaded by iem_indices.default_indices() when not given)."""
    iem_indices = _indices_module()
    if indices is None:
        indices, _ = iem_indices.default_indices()
    parsed = [(a, *iem_indices.parse_analysis(a, indices)) for a in analyses]  # raises ValueError first
    if curation:
        validate_curation(curation)
    verdicts, first = [], None
    for a, index, ref in parsed:
        req = iem_indices.requirements(index)
        need = tuple(req["mapped"]) + (REFERENCE_OUTCOME[ref],)
        p = profile_dataset(paper, ds, curation, need)
        first = first or p
        checks = _build(p, req["mapped"], req["unmapped"], ref, min_participants)
        v = _verdict(checks)
        reasons = [f"{c['name']}: {c['detail']}" for c in checks if c["status"] != "pass"] or \
                  [f"{c['name']}: {c['detail']}" for c in checks]
        links = list(dict.fromkeys(c["source_url"] for c in checks if c["source_url"]))
        verdicts.append({"analysis": a, "verdict": v, "checks": checks, "reasons": reasons, "source_links": links,
                         "index_id": index["id"], "index_name": index.get("name", index["id"]), "reference": ref,
                         "reference_label": iem_indices.reference_label(ref), "required": list(need),
                         "unreadable": req["unmapped"], "profile": p})
    return {"profile": first, "verdicts": verdicts}


def _indices_module():
    import importlib.util
    import sys
    from pathlib import Path
    if "iem_indices" not in sys.modules:
        here = Path(__file__).resolve().parent
        spec = importlib.util.spec_from_file_location("iem_indices", here / "iem_indices.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["iem_indices"] = mod
        spec.loader.exec_module(mod)
    return sys.modules["iem_indices"]
