"""dbr_shields.py: the Shields 2012 MODY probability model as PUBLISHED EVIDENCE only. No probability is computed here.

Source: Shields et al., Diabetologia 2012;55:1265-1272 (doi:10.1007/s00125-011-2418-8), open access, CC BY-NC. Curated as an excerpt, every
number inside a verbatim quote pinned by SHA-256 (curation/shields2012.json, curation/sources/shields2012_excerpt.txt).

What the paper prints and what it does not: Table 1 gives the beta coefficients, standard errors, ORs and CIs of both models (type 2
diabetes vs MODY, type 1 diabetes vs MODY); Table 2 gives sensitivity, specificity, LR+ and PPV per probability cut-off. The INTERCEPT is
not printed anywhere in the text, so the probability the online calculator returns cannot be reproduced exactly from open sources.
`probability` therefore refuses; nothing here derives, fits or assumes an intercept.

Public surface: load_verified, table1, table2, thresholds, limitation, status, probability, NotComputable, CURATION, SOURCES
"""

from __future__ import annotations

import re

import dbr_sources

CURATION = dbr_sources.CURATION_DIR / "shields2012.json"
SOURCES = dbr_sources.SOURCES_DIR / "shields2012_excerpt.txt"


class NotComputable(RuntimeError):
    """The paper does not print the intercept, so the probability cannot be computed."""


def load_verified() -> dict:
    return dbr_sources.load_verified(CURATION)


def _ok(claim: dict) -> bool:
    return bool(claim and claim.get("verified"))


def table1(v: dict) -> dict[str, list[dict]]:
    """Beta, SE, z, p (as printed), OR per predictor for both models. A withheld row is left out, never filled."""
    out = {}
    for model in ("t2d_vs_mody", "t1d_vs_mody"):
        out[model] = [{"label": r["label"], **r["values"], "quote": r["quote"]} for r in v["table1"][model] if _ok(r)]
    return out


def _cells(quote: str, n: int = 9) -> list[str]:
    return quote.split()[-n:]


def table2(v: dict) -> dict:
    """Sensitivity, specificity (%), LR+ and PPV (%) per cut-off, parsed from the verified printed rows."""
    t = v["table2"]
    if not all(_ok(t[k]) for k in ("cutoffs",)):
        return {"cutoffs": [], "t2d_vs_mody": {}, "t1d_vs_mody": {}}
    cuts = [int(x) for x in t["cutoffs"]["quote"].split()]
    out: dict = {"cutoffs": cuts}
    for model in ("t2d_vs_mody", "t1d_vs_mody"):
        m = t[model]
        if not all(_ok(m[k]) for k in ("sens_spec", "lr_plus", "ppv")):
            out[model] = {}
            continue
        ss = [c.split("/") for c in _cells(m["sens_spec"]["quote"])]
        lr = re.findall(r"(\d+(?:\.\d+)?) \(", m["lr_plus"]["quote"])
        ppv = _cells(m["ppv"]["quote"])
        assert len(ss) == len(lr) == len(ppv) == len(cuts)
        out[model] = {c: {"sensitivity": float(s[0]), "specificity": float(s[1]), "lr_plus": float(l), "ppv": float(p)}
                      for c, s, l, p in zip(cuts, ss, lr, ppv)}
        for rows in out[model].values():
            for k, x in rows.items():
                rows[k] = int(x) if x == int(x) and k in ("sensitivity", "specificity") else x
    return out


def thresholds(v: dict) -> dict | None:
    c = v["thresholds"]
    return {"non_insulin_treated_pct": c["non_insulin_treated_pct"], "insulin_treated_pct": c["insulin_treated_pct"], "quote": c["quote"]} if _ok(c) else None


def limitation(v: dict) -> dict | None:
    c = v["limitation"]
    return {"quote": c["quote"]} if _ok(c) else None


def status(v: dict) -> dict:
    i = v["intercept"]
    return {"computable": False, "intercept_printed": bool(i["printed"]),
            "statement": ("MODY probability cannot be computed exactly: the paper prints the beta coefficients but not the intercept, and no intercept is derived or assumed here. "
                          + i["search"])}


def probability(v: dict, **_inputs) -> float:
    raise NotComputable(status(v)["statement"])
