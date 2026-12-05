"""glp1_sources.py: load the curated variants and prove every number against a saved excerpt of its source paper.

A numeric claim is {value, token, quote, source[, sign_word]}. It passes only if

  1. the quote is found, word for word, in the saved source text (whitespace is the only thing normalised),
  2. the printed token is inside that quote,
  3. the token parses to the claimed value (a negative value with an unsigned token needs a sign_word that is in the quote).

A claim that fails is withheld: its value becomes None and it is listed in `withheld`. Nothing is repaired, and nothing is
recalled from memory. The same code runs on the saved excerpts (tests, every run) and on live fetches (--verify-live).

Saved sources are EXCERPT files, not paper copies: the repo is MIT and the papers are not (Nature 2026 is CC BY-NC-ND), so only
the sentences that back a curated value are redistributed, with the DOI, PMC or PubMed id, retrieval date and licence line.
`build_excerpt` writes one and refuses if any quote is missing from the upstream text. The upstream hash is kept as a fact
(`upstream_sha256`) so `--verify-live` can still report drift without shipping the text.

Public surface: load_curation, load_source_texts, fetch_source_texts, drift_report, build_excerpt, quotes_for, verify_claim,
verify_curation, finalise, load_verified, load_coordinates, evidence_grade, claim_value, parse_number, normalise, extract_text
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable

SKILL_DIR = Path(__file__).resolve().parent
CURATION_DIR = SKILL_DIR / "curation"
SOURCES_DIR = CURATION_DIR / "sources"
FIXTURES_DIR = SKILL_DIR / "fixtures"
DEFAULT_CURATION = CURATION_DIR / "variants.json"
COORD_FIXTURE = FIXTURES_DIR / "coordinates_ensembl_2026-12-05.json"

GWAS_SIGNIFICANCE = 5e-8
_SIGNS = "+-−–"
_NUM = re.compile(r"([+\-−–]?)\s*(\d[\d,]*(?:[.·]\d+)?)\s*(?:[×x]\s*10\s*([−–\-]?\d+))?")


class SourceIntegrityError(RuntimeError):
    """A saved excerpt file no longer matches its pinned SHA-256."""


# --- text -----------------------------------------------------------------------------------------------------------

def normalise(text: str) -> str:
    """NFC, non-breaking spaces to spaces, runs of whitespace to one space. Nothing else is touched."""
    text = unicodedata.normalize("NFC", text).replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip()


def extract_text(data: bytes) -> str:
    """All character data of an XML document (JATS full text or a PubMed record), normalised."""
    root = ET.fromstring(data)
    return normalise("".join(root.itertext()))


def parse_number(token: str) -> float:
    """Parse a printed number: 15,237 / U+2212 minus / Lancet middle-dot decimal / 2.9 x 10-10."""
    m = _NUM.fullmatch(token.strip())
    if not m:
        raise ValueError(f"not a printed number: {token!r}")
    sign, mant, exp = m.groups()
    value = float(mant.replace(",", "").replace("·", "."))
    if exp is not None:
        value *= 10 ** int(exp.replace("−", "-").replace("–", "-"))
    return -value if sign and sign in "-−–" else value


# --- claim verification ---------------------------------------------------------------------------------------------

def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def verify_claim(claim: dict, texts: dict[str, str]) -> str | None:
    """None if the claim resolves; otherwise a short reason code."""
    src = texts.get(claim.get("source"))
    if src is None:
        return "source_not_loaded"
    quote = normalise(claim["quote"])
    if quote not in src:
        return "quote_not_found"
    token = normalise(claim["token"])
    if token not in quote:
        return "token_not_in_quote"
    try:
        parsed = parse_number(token)
    except ValueError:
        return "token_unparsable"
    value = claim["value"]
    if token[0] in _SIGNS:
        return None if _close(parsed, value) else "value_disagrees_with_token"
    if not _close(abs(value), parsed):
        return "value_disagrees_with_token"
    if value < 0:
        word = claim.get("sign_word")
        if not word or word.lower() not in quote.lower():
            return "sign_unjustified"
    return None


def verify_quote(entry: dict, texts: dict[str, str]) -> str | None:
    src = texts.get(entry.get("source"))
    if src is None:
        return "source_not_loaded"
    return None if normalise(entry["quote"]) in src else "quote_not_found"


def verify_curation(curation: dict, texts: dict[str, str]) -> dict:
    """Return a deep copy in which every claim is marked verified, or withheld (value None). Never mutates the input."""
    out = copy.deepcopy(curation)
    withheld: list[dict] = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            if "quote" in node and "source" in node:
                reason = verify_claim(node, texts) if "token" in node else verify_quote(node, texts)
                node["verified"] = reason is None
                if reason is not None:
                    node["reason"] = reason
                    if "token" in node:
                        node["value"] = None
                    withheld.append({"path": path, "reason": reason})
                return
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    for key, value in out.items():
        if key in ("sources",):
            continue
        walk(value, key)
    out["withheld"] = withheld
    return out


def claim_value(claim: dict | None) -> Any:
    """The value of a verified claim; None for a missing, null or withheld one."""
    if claim and claim.get("verified"):
        return claim.get("value")
    return None


def evidence_grade(p_value: float | None, conflicting: bool) -> str:
    """CONFLICTING beats everything; GWAS_SIGNIFICANT needs p < 5e-8; otherwise SINGLE_STUDY; no p-value, UNGRADED."""
    if conflicting:
        return "CONFLICTING"
    if p_value is None:
        return "UNGRADED"
    return "GWAS_SIGNIFICANT" if p_value < GWAS_SIGNIFICANCE else "SINGLE_STUDY"


# --- loading --------------------------------------------------------------------------------------------------------

def load_curation(path: Path | None = None) -> dict:
    return json.loads(Path(path or DEFAULT_CURATION).read_text(encoding="utf-8"))


def load_source_texts(curation: dict, base_dir: Path | None = None) -> dict[str, str]:
    """Read each saved excerpt and refuse it if its SHA-256 differs from the pinned one."""
    base = Path(base_dir or SOURCES_DIR)
    texts: dict[str, str] = {}
    for sid, meta in curation.get("sources", {}).items():
        data = (base / meta["file"]).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != meta["sha256"]:
            raise SourceIntegrityError(f"{meta['file']}: sha256 {digest} != pinned {meta['sha256']}")
        texts[sid] = extract_text(data)
    return texts


def http_fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "clawbio-glp1-response"})
    with urllib.request.urlopen(req, timeout=60) as resp:        # noqa: S310 - fixed https endpoints from the curation
        return resp.read()


def fetch_source_texts(curation: dict, fetcher: Callable[[str], bytes] | None = None) -> dict[str, str]:
    """Live copies of every source, for re-verification. No pinning: the point is to see what the source says now."""
    fetch = fetcher or http_fetch
    return {sid: extract_text(fetch(m["fetch_url"])) for sid, m in curation.get("sources", {}).items()}


def drift_report(curation: dict, fetcher: Callable[[str], bytes] | None = None) -> dict[str, str]:
    """Compare what the source serves now with the upstream bytes the excerpt was cut from (hash only; the text is not shipped)."""
    fetch = fetcher or http_fetch
    return {sid: ("unchanged" if hashlib.sha256(fetch(m["fetch_url"])).hexdigest() == m["upstream_sha256"] else "sha256_changed")
            for sid, m in curation.get("sources", {}).items()}


def quotes_for(curation: dict, source_id: str) -> list[str]:
    """Every distinct quote the curation takes from one source, normalised, in the order they appear."""
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            if "quote" in node and node.get("source") == source_id:
                q = normalise(node["quote"])
                if q not in found:
                    found.append(q)
            for k, v in node.items():
                if k != "sources":
                    walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(curation)
    return found


def build_excerpt(source_id: str, curation: dict, upstream: bytes, retrieved: str) -> bytes:
    """The excerpt file for one source: only the quoted sentences, plus DOI, PMC/PubMed id, retrieval date and licence.

    Refuses (ValueError) if a quote is not found in the upstream text or a provenance field is missing, so an excerpt can
    never hold a sentence the paper did not print.
    """
    meta = curation["sources"][source_id]
    for field in ("doi", "licence"):
        if not meta.get(field):
            raise ValueError(f"{source_id}: source metadata is missing {field}")
    if not (meta.get("pmcid") or meta.get("pmid")):
        raise ValueError(f"{source_id}: source metadata needs a pmcid or pmid")
    text = extract_text(upstream)
    missing = [q for q in quotes_for(curation, source_id) if q not in text]
    if missing:
        raise ValueError(f"{source_id}: quote not in the upstream text: {missing[0][:80]!r}")
    root = ET.Element("excerpts", {"source": source_id, "citation": meta.get("citation", ""), "doi": meta["doi"]})
    for key in ("pmcid", "pmid"):
        if meta.get(key):
            root.set(key, meta[key])
    root.set("retrieved", retrieved)
    root.set("licence", meta["licence"])
    root.set("note", "Excerpt only: the sentences that back a curated value. The full text is not redistributed; see the DOI.")
    root.text = "\n"
    for q in quotes_for(curation, source_id):
        e = ET.SubElement(root, "excerpt")
        e.text, e.tail = q, "\n"
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def finalise(verified_curation: dict) -> dict:
    """Flatten a verified curation into what the rest of the skill reads: grade and conflict flag added per variant."""
    out = {k: v for k, v in verified_curation.items() if k != "variants"}
    variants = []
    for v in verified_curation.get("variants", []):
        v = dict(v)
        p = claim_value(v.get("p_value"))
        v["conflicting"] = bool(v.get("conflict"))      # an unverifiable conflict note still counts: the safe direction
        v["grade"] = evidence_grade(p, v["conflicting"])
        v.setdefault("transfer", {})
        variants.append(v)
    out["variants"] = variants
    return out


def load_verified(curation_path: Path | None = None, texts: dict[str, str] | None = None) -> dict:
    cur = load_curation(curation_path)
    texts = texts if texts is not None else load_source_texts(cur)
    return finalise(verify_curation(cur, texts))


def load_coordinates(curation: dict | None = None, fixture: Path | None = None) -> dict[str, dict]:
    """rsid -> {chrom, GRCh37, GRCh38, ref, alt}, checked against the dated Ensembl fixture (refuse on any disagreement)."""
    cur = curation or load_curation()
    fx = json.loads(Path(fixture or COORD_FIXTURE).read_text(encoding="utf-8"))["variants"]
    table: dict[str, dict] = {}
    for v in cur["variants"]:
        rsid, ref, alt = v["rsid"], v["ref"], v["alt"]
        entry = fx[rsid]
        pos: dict[str, int] = {}
        chrom = None
        for build in ("GRCh37", "GRCh38"):
            m = entry[build]
            alleles = m["allele_string"].split("/")
            if alleles[0] != ref or alt not in alleles[1:]:
                raise ValueError(f"{rsid}: curated {ref}/{alt} disagrees with Ensembl {build} {m['allele_string']}")
            if m["strand"] != 1:
                raise ValueError(f"{rsid}: Ensembl {build} mapping is not on the forward strand")
            if chrom is not None and chrom != m["chrom"]:
                raise ValueError(f"{rsid}: chromosome differs between builds")
            chrom, pos[build] = m["chrom"], int(m["pos"])
        gid = v.get("gnomad_variant_id", "")
        if gid and gid != f"{chrom}-{pos['GRCh38']}-{ref}-{alt}":
            raise ValueError(f"{rsid}: gnomAD id {gid} disagrees with GRCh38 coordinates")
        table[rsid] = {"chrom": chrom, "GRCh37": pos["GRCh37"], "GRCh38": pos["GRCh38"], "ref": ref, "alt": alt}
    return table
