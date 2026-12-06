"""dbr_clinical.py: routine clinical data in, ONE prioritised "what to confirm next" out. Never a medicine decision.

The rules are few and each is traceable. A rule that rests on a source sentence needs that sentence verified (a withheld quote
means the rule does not fire and says so). Where no source states a rule, it is marked `design_choice: true`.

  1 CONFIRM_VARIANT                      an expert-panel Pathogenic or Likely pathogenic finding in a screened gene (specific, concrete)
  2 CONFIRM_MONOGENIC_TESTING_NEONATAL   diagnosis before 6 months: ISPAD, "regardless of islet autoantibody status"
  3 CONFIRM_MODY_TESTING                 antibody negative with a family history in a parent and that parent's first-degree relatives
                                         (ISPAD MODY scenario), or antibody negative with detectable C-peptide 5 or more years after
                                         diagnosis (ISPAD)
  4 CONFIRM_AUTOANTIBODIES               islet autoantibody status unknown: it decides how every genetic result is read (ISPAD lists
                                         their absence among the signs that should prompt a monogenic question)
  5 REPEAT_AUTOANTIBODIES                a negative antibody result beside a high type 1 genetic score (design choice: the threshold is
                                         the published Table 1 row for the median T1D case, 14.60, not a published cut-off)
  6 NO_PRIORITY_TEST                     none of the above

Body mass index is shown and never suppresses a rule: ISPAD says a monogenic cause is to be considered "even when obesity may
be present". Nothing here advises starting, stopping or changing a medicine, and a test enforces that on every recommendation.

Public surface: Clinical, recommend, high_grs2_threshold, RULE_ORDER
"""

from __future__ import annotations

import math
from dataclasses import dataclass

AB = ("positive", "negative", "unknown")
CP = ("detectable", "undetectable", "unknown")
FH = ("parent_and_relatives", "none", "unknown")
RULE_ORDER = ["CONFIRM_VARIANT", "CONFIRM_MONOGENIC_TESTING_NEONATAL", "CONFIRM_MODY_TESTING", "CONFIRM_AUTOANTIBODIES", "REPEAT_AUTOANTIBODIES", "NO_PRIORITY_TEST"]


@dataclass
class Clinical:
    age_at_diagnosis: float | None = None          # years
    bmi: float | None = None
    autoantibodies: str = "unknown"
    c_peptide: str = "unknown"
    family_history: str = "unknown"                # parent_and_relatives: diabetes in a parent and that parent's first-degree relatives
    diabetes_duration_years: float | None = None

    insulin_resistance_pattern: bool = False    # clinician-supplied phenotype, not inferred from BMI

    def __post_init__(self):
        for name, allowed in (("autoantibodies", AB), ("c_peptide", CP), ("family_history", FH)):
            if getattr(self, name) not in allowed:
                raise ValueError(f"{name} must be one of {allowed}")
        for name, lo, hi in (("age_at_diagnosis", 0, 120), ("bmi", 8, 100), ("diabetes_duration_years", 0, 120)):
            v = getattr(self, name)
            if v is not None and (not isinstance(v, (int, float)) or math.isnan(v) or not lo <= v <= hi):
                raise ValueError(f"{name} must be a number between {lo} and {hi}")


def _basis(verified: dict, *keys: str) -> list[dict]:
    out = []
    for k in keys:
        claim = verified["clinical"].get(k)
        out.append({"claim": k, "quote": claim["quote"] if claim else "", "verified": bool(claim and claim.get("verified")), "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)"})
    return out


def high_grs2_threshold(verified: dict) -> float | None:
    """GRS2 of the published Table 1 row at the 50th centile of T1D cases (population centile 96.8)."""
    for g in verified["t1d"]["centile_grid"]:
        if g.get("verified") and g["values"]["t1d_centile"] == 50:
            return g["values"]["grs2"]
    return None


def recommend(c: Clinical, mono: dict, t1d: dict, verified: dict) -> dict:
    """`mono`: dbr_monogenic.screen result. `t1d`: {"verdict": REPORT|RAW_ONLY|ABSTAIN, "lo": lower bound of the GRS2 interval or None}."""
    notes: list[str] = []
    rules: dict[str, dict] = {}

    def add(rule_id: str, text: str, keys: tuple[str, ...], design: bool = False) -> None:
        if rule_id == "CONFIRM_MODY_TESTING" and mono.get("status") == "NOT_INDICATED":
            return
        basis = _basis(verified, *keys)
        if basis and not all(b["verified"] for b in basis):
            notes.append(f"Rule {rule_id} not applied: a source sentence it rests on was withheld (could not be found verbatim).")
            return
        rules[rule_id] = {"id": rule_id, "text": text, "basis": basis, "design_choice": design}

    if mono.get("status") != "SCREENED":
        notes.append("The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.")
    positive = [f for f in mono.get("findings", []) if f["classification"] in ("Pathogenic", "Likely pathogenic")]
    if positive:
        g = ", ".join(sorted({f["gene"] for f in positive}))
        add("CONFIRM_VARIANT", f"Confirm the expert-panel variant in {g} with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. "
            "A ClinVar assertion read from a research file is not a diagnosis.", ("referral",))
    if c.age_at_diagnosis is not None and c.age_at_diagnosis < 0.5:
        add("CONFIRM_MONOGENIC_TESTING_NEONATAL", "Arrange molecular genetic testing for a monogenic cause: diabetes was diagnosed before 6 months of age.", ("neonatal",))
    if c.autoantibodies == "negative" and (
            c.family_history == "parent_and_relatives"
            or (c.c_peptide == "detectable" and c.diabetes_duration_years is not None and c.diabetes_duration_years >= 5)):
        keys = ("mody_scenario", "no_autoantibodies") if c.family_history == "parent_and_relatives" else ("no_autoantibodies", "preserved_c_peptide")
        add("CONFIRM_MODY_TESTING", "Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.", keys)
    if c.autoantibodies == "unknown":
        add("CONFIRM_AUTOANTIBODIES", "Confirm islet autoantibody status (measure it, ideally at diagnosis): it is unknown and decides how every genetic result here is read.", ("no_autoantibodies",))
    thr = high_grs2_threshold(verified)
    if (c.autoantibodies == "negative" and t1d.get("verdict") == "REPORT" and t1d.get("lo") is not None and thr is not None and t1d["lo"] >= thr):
        add("REPEAT_AUTOANTIBODIES", "Confirm the negative islet autoantibody result (repeat the test): the type 1 genetic score is high, which sits uneasily with a negative result. "
            f"'High' here means the whole score interval is at or above {thr}, the published Table 1 row for the median T1D case; that threshold is a design choice of this skill, not a published cut-off.", (), design=True)
    rules["NO_PRIORITY_TEST"] = {"id": "NO_PRIORITY_TEST", "text": "No further classification test is prioritised by these inputs.", "basis": [], "design_choice": False}
    fired = [r for r in RULE_ORDER if r in rules]
    top = rules[fired[0]]
    context = []
    if c.bmi is not None:
        context = _basis(verified, "obesity_not_exclusion")
    return {"recommendation": top, "also_applied": [r for r in fired[1:] if r != "NO_PRIORITY_TEST"], "notes": notes, "context": context,
            "inputs": {k: v for k, v in c.__dict__.items()}}
