"""iem_omics.py: is molecular data present (platform, n) and is incident-diabetes follow-up documented?

Pure logic over GEO records and repository metadata. Two rules hold throughout:

* "Documented" needs a verbatim quote and a link. Anything the texts do not state is reported as `not_found`
  with a note that this is not evidence the follow-up does not exist.
* A diagnosis ("participants with type 2 diabetes") is not follow-up, and "follow-up" without a diabetes
  outcome is not incident diabetes.

Public surface: omics_flags(paper, ds, n_participants=None), record_flags(record)
"""

from __future__ import annotations

import re

_GEO_OMICS = re.compile(r"expression profiling|methylation profiling|genome binding|non-coding rna profiling|"
                        r"snp genotyping|genome variation|protein profiling|third-party reanalysis", re.I)
_LAYERS: list[tuple[str, re.Pattern]] = [
    ("transcriptome", re.compile(r"expression profiling|rna[\s-]?seq|transcriptom|microarray|single[\s-]?(?:cell|nucle)", re.I)),
    ("epigenome", re.compile(r"methylation|chip[\s-]?seq|atac[\s-]?seq|epigen", re.I)),
    ("genotype", re.compile(r"snp genotyp|genome variation|genotype|\bgwas\b|genome-wide association|exome|whole[\s-]genome sequenc", re.I)),
    ("proteome", re.compile(r"proteom|protein profiling|olink|somascan", re.I)),
    ("metabolome", re.compile(r"metabolom|lipidom", re.I)),
]
_STRONG = re.compile(
    r"incident\s+(?:type\s*2\s+|type\s*ii\s+)?(?:diabetes|t2d|dm)\b|new[\s-]onset\s+(?:type\s*2\s+)?(?:diabetes|t2d)|"
    r"(?:developed|developing|progress\w*|conver\w+|transition\w*)\s+(?:to\s+|into\s+)?(?:type\s*2\s+|type\s*ii\s+)?(?:diabetes|t2d)\b|"
    r"\bconverters?\b", re.I)
_WEAK = re.compile(r"(?:follow[\s-]?up|followed)[^.]{0,120}(?:diabetes|t2d)|(?:diabetes|t2d)[^.]{0,120}(?:follow[\s-]?up|followed)", re.I)
_CROSS = re.compile(r"cross[\s-]sectional", re.I)
_KEY = re.compile(r"incident|follow[\s-]?up|convert|progress", re.I)
_NOTE_NOT_FOUND = ("Not found in the GEO fields, design text or abstract checked. This is not evidence that none exists: "
                   "the full text or the cohort's data dictionary may document it.")


def _snip(text: str, m: re.Match, width: int = 80) -> str:
    return re.sub(r"\s+", " ", text[max(0, m.start() - width): m.end() + width]).strip()


def _followup(texts, char_keys, paper_texts, n_linked: int) -> dict:
    """texts/paper_texts: (label, url, text). char_keys: (label, url, 'key: value') from sample fields."""
    def first(rx, srcs):
        for label, url, t in srcs:
            m = rx.search(t or "")
            if m:
                return {"source": label, "source_url": url, "quote": _snip(t, m)}
        return None

    for label, url, t in char_keys:
        key = t.split(":", 1)[0]
        if _KEY.search(key) and re.search(r"diabet|t2d|\bdm\b", key, re.I):
            return {"status": "documented", "source": label, "source_url": url, "quote": t,
                    "note": "A sample field names the outcome; whether every participant has a value was not checked."}
    hit = first(_STRONG, texts)
    if hit:
        return {"status": "documented", **hit, "note": "Stated in the GEO record; the number of participants followed was not checked."}
    p = first(_STRONG, paper_texts)
    if p:
        if n_linked <= 1:
            return {"status": "documented", **p, "note": "Stated in the PubMed abstract (the paper's only linked dataset)."}
        return {"status": "possible_paper_only", **p,
                "note": f"Only in the PubMed abstract and the paper links {n_linked} datasets; it may describe another one. "
                        "Confirm in the GEO record or full text."}
    w = first(_WEAK, texts)
    if w:
        return {"status": "possible", **w, "note": "Follow-up is mentioned near a diabetes term, but no incident-diabetes outcome "
                "is stated. Please confirm in the full text."}
    c = first(_CROSS, texts + paper_texts)
    if c:
        return {"status": "cross_sectional_stated", **c, "note": "The design is described as cross-sectional."}
    return {"status": "not_found", "source": None, "source_url": None, "quote": None, "note": _NOTE_NOT_FOUND}


def omics_flags(paper: dict, ds: dict, n_participants: int | None = None) -> dict:
    gds, series, samples = ds.get("gds", {}), ds.get("series", {}), ds.get("samples", [])
    url = ds["url"]
    dtype = gds.get("gdstype", "") or "; ".join(series.get("types", []))
    gpl = sorted({f"GPL{x}" for x in re.split(r"[;,\s]+", gds.get("gpl", "") or "") if x.isdigit()}
                 | {p for p in series.get("platform_ids", []) if p}
                 | {sm["platform_id"] for sm in samples if sm.get("platform_id")})
    strategies = sorted({sm["library_strategy"] for sm in samples if sm.get("library_strategy")})
    basis = " ".join([dtype, *strategies, series.get("title", "")])
    layers = [name for name, rx in _LAYERS if rx.search(basis)]
    omics = bool(_GEO_OMICS.search(dtype)) or bool(strategies)
    if not omics:
        layers = []
    texts = []
    for label, val in (("GEO series title", series.get("title") or gds.get("title", "")),
                       ("GEO series summary", " ".join(series.get("summary", [])) or gds.get("summary", "")),
                       ("GEO series overall design", " ".join(series.get("overall_design", [])))):
        if val:
            texts.append((label, url, val))
    seen = set()
    for sm in samples:
        for t in [*sm.get("protocols", []), sm.get("description", "")]:
            if t and t not in seen:
                seen.add(t)
                texts.append((f"GEO sample record {sm['accession']}", ds.get("soft_url") or url, t))
    char = []
    for sm in samples:
        for k, v in sm.get("characteristics", []):
            t = f"{k}: {v}"
            if k not in seen:
                seen.add(k)
                char.append((f"GEO sample record {sm['accession']}", ds.get("soft_url") or url, t))
    paper_texts = [("PubMed abstract", paper.get("url", url), paper["abstract"])] if paper.get("abstract") else []
    n_samples = len(samples) if samples else int(gds.get("n_samples") or 0)
    declared = int(gds.get("n_samples") or 0)
    return {"omics_present": omics, "layers": layers,
            "platform": {"data_type": dtype or None, "gpl": gpl, "library_strategy": strategies, "source_url": url},
            "n_samples": declared or n_samples, "n_participants": n_participants,
            "incident_diabetes_followup": _followup(texts, char, paper_texts, int(paper.get("n_linked_datasets", 1)))}


def record_flags(rec: dict) -> dict:
    """Flags for a repository record, from its metadata only (no files were opened to produce them)."""
    text = " ".join([rec.get("title", ""), rec.get("description", ""), *rec.get("molecular_data_types", [])])
    layers = [name for name, rx in _LAYERS if rx.search(text)]
    f = _followup([("repository record", rec.get("url", ""), text)], [], [], 1)
    return {"omics_present": bool(layers), "layers": layers,
            "platform": {"data_type": ", ".join(rec.get("molecular_data_types", [])) or None, "gpl": [],
                         "library_strategy": [], "source_url": rec.get("url", "")},
            "n_samples": None, "n_participants": rec.get("n_participants"), "incident_diabetes_followup": f,
            "basis": "repository metadata only; files not inspected"}
