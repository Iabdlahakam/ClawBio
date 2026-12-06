"""dbr_sources.py: load the curated claims and prove every number against a saved excerpt of its source.

A claim is one of three shapes, and each passes only if its quote is found WORD FOR WORD in the saved excerpt (whitespace is
the only thing normalised):

  number claim   {value, token, quote, source[, sign_word]}: the printed token is inside the quote as a standalone number and
                 parses to the value (a negative value with an unsigned token needs a sign_word that is in the quote).
  row claim      {values, quote, source, table}: one table row. The source's `tables[table]` schema says which whitespace
                 token of the row is which column, counted from the right or the left, so a number copied from the WRONG
                 column (the odds ratio given as the beta) is refused, not just a number that is absent.
  quote claim    {quote, source}: a sentence that must exist.

A claim that fails is withheld: its value becomes None and it is listed in `withheld`. Nothing is repaired and nothing is
recalled from memory. Saved sources are EXCERPT files: only the lines that back a curated value, under `# ` provenance
header lines that are never evidence. Each file's SHA-256 is pinned in the curation.

Public surface: normalise, parse_number, read_excerpt, verify_claim, verify_curation, claim_value, load_curation,
load_source_texts, load_verified, SourceIntegrityError
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent
CURATION_DIR = SKILL_DIR / "curation"
SOURCES_DIR = CURATION_DIR / "sources"
DEFAULT_CURATION = CURATION_DIR / "curation.json"

_SIGNS = "+-−–"
_NUM = re.compile(r"([+\-−–]?)\s*(\d[\d,]*(?:[.·]\d+)?(?:[eE][+\-]?\d+)?)\s*(?:[×x]\s*10\s*([−–\-]?\d+))?")


class SourceIntegrityError(RuntimeError):
    """A saved excerpt file no longer matches its pinned SHA-256."""


def normalise(text: str) -> str:
    """NFC, non-breaking spaces to spaces, runs of whitespace to one space. Nothing else is touched."""
    text = unicodedata.normalize("NFC", text).replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip()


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


def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def read_excerpt(path: Path) -> str:
    """The evidence in an excerpt file: every line that is not a `# ` provenance header, normalised."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return normalise("\n".join(ln for ln in lines if not ln.startswith("# ")))


def _standalone(token: str, quote: str) -> bool:
    return re.search(r"(?<![\d.,])" + re.escape(token) + r"(?![\d]|[.,]\d)", quote) is not None


def _verify_number(claim: dict, quote: str) -> str | None:
    token = normalise(claim["token"])
    if token not in quote:
        return "token_not_in_quote"
    if not _standalone(token, quote):
        return "token_not_standalone"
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


def _verify_row(claim: dict, quote: str, meta: dict) -> str | None:
    schema = (meta.get("tables") or {}).get(claim["table"])
    if schema is None:
        return "table_schema_missing"
    tokens = quote.split(" ")
    for field, expected in claim["values"].items():
        if "from_right" in schema and field in schema["from_right"]:
            i = len(tokens) - schema["from_right"][field]
        elif "from_left" in schema and field in schema["from_left"]:
            i = schema["from_left"][field]
        else:
            return "column_not_in_schema"
        if not 0 <= i < len(tokens):
            return "column_mismatch"
        tok = tokens[i]
        if isinstance(expected, str):
            if tok != expected:
                return "column_mismatch"
        else:
            try:
                if not _close(parse_number(tok), float(expected)):
                    return "column_mismatch"
            except ValueError:
                return "column_mismatch"
    return None


def verify_claim(claim: dict, texts: dict[str, str], sources_meta: dict | None = None) -> str | None:
    """None if the claim resolves; otherwise a short reason code."""
    src = texts.get(claim.get("source"))
    if src is None:
        return "source_not_loaded"
    quote = normalise(claim["quote"])
    if quote not in src:
        return "quote_not_found"
    if "table" in claim:
        return _verify_row(claim, quote, (sources_meta or {}).get(claim["source"], {}))
    if "token" in claim:
        return _verify_number(claim, quote)
    return None


def _claim_nodes(node: Any, path: str):
    """Yield (path, claim) for every dict that carries a quote and a source."""
    if isinstance(node, dict):
        if "quote" in node and "source" in node:
            yield path, node
            return
        for k, v in node.items():
            yield from _claim_nodes(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _claim_nodes(v, f"{path}[{i}]")


def verify_curation(curation: dict, texts: dict[str, str], sources_meta: dict | None = None) -> dict:
    """A deep copy in which every claim is marked verified, or withheld (value None). Never mutates the input."""
    out = copy.deepcopy(curation)
    meta = sources_meta if sources_meta is not None else out.get("sources", {})
    withheld: list[dict] = []
    for key, value in out.items():
        if key == "sources":
            continue
        for path, claim in _claim_nodes(value, key):
            reason = verify_claim(claim, texts, meta)
            claim["verified"] = reason is None
            if reason is not None:
                claim["reason"] = reason
                for field in ("value", "values"):
                    if field in claim:
                        claim[field] = None
                withheld.append({"path": path, "reason": reason})
    out["withheld"] = withheld
    return out


def claim_value(claim: dict | None, field: str = "value") -> Any:
    """The value of a verified claim; None for a missing, null or withheld one."""
    if claim and claim.get("verified"):
        return claim.get(field)
    return None


def load_curation(path: Path | None = None) -> dict:
    return json.loads(Path(path or DEFAULT_CURATION).read_text(encoding="utf-8"))


def load_source_texts(curation: dict, base_dir: Path | None = None) -> dict[str, str]:
    """Read each saved excerpt and refuse it if its SHA-256 differs from the pinned one."""
    base = Path(base_dir or SOURCES_DIR)
    texts: dict[str, str] = {}
    for sid, meta in curation.get("sources", {}).items():
        path = base / meta["file"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != meta["sha256"]:
            raise SourceIntegrityError(f"{meta['file']}: sha256 {digest} != pinned {meta['sha256']}")
        texts[sid] = read_excerpt(path)
    return texts


def load_verified(curation_path: Path | None = None, texts: dict[str, str] | None = None) -> dict:
    cur = load_curation(curation_path)
    texts = texts if texts is not None else load_source_texts(cur)
    return verify_curation(cur, texts)
