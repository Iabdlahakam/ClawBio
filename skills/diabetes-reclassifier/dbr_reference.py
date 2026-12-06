"""Validate and export the offline diabetes reference tables and literature audit."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / "reference"
TABLES = ("clinical_definitions", "reported_variants", "genetic_risk_scores")
REGIONAL = {"qatar_mody", "kuwait_mody", "emirati_gdm"}
MDEP = {"GCK", "HNF1A", "HNF4A"}
# Compare the direction of the published assertions without equating frameworks.
SUPPORTS_CAUSALITY = {"DM", "DM?", "Pathogenic", "Likely pathogenic", "Likely Pathogenic"}

_spec = importlib.util.spec_from_file_location("dbr_reference_sources", ROOT / "dbr_sources.py")
_sources = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sources)


def resolve_fields(fields: dict, sources: dict, texts: dict) -> tuple[dict, dict, dict]:
    """Resolve printed field values against pinned excerpts, with a reason for each omission."""
    values, evidence, withheld = {}, {}, {}
    for field, claim in fields.items():
        value = claim.get("value")
        if value is None:
            values[field] = None
            withheld[field] = claim["reason"]
            continue
        source = sources[claim["source"]]
        quote = _sources.normalise(claim["quote"])
        token = _sources.normalise(value)
        escaped = re.escape(token)
        pattern = rf"(?<![\w.,]){escaped}(?!\w|[.,]\d|\?)"
        # A field may be a table cell or an exact excerpt of continuous text.
        if "column" in claim:
            cells = [cell.strip() for cell in quote.split("|")]
            column = claim["column"]
            matches = 0 <= column < len(cells) and token == cells[column]
        else:
            matches = re.search(pattern, quote) is not None
        reason = _sources.verify_claim(claim, texts)
        if not quote or not token or not matches:
            reason = "value_not_in_quote"
        if reason:
            values[field] = None
            withheld[field] = reason
            continue
        values[field] = value
        evidence[field] = {
            "quote": claim["quote"], "source_url": source["url"],
            "licence": source["licence"], "retrieved": source["retrieved"],
            "licence_url": source.get("licence_url"),
        }
    return values, evidence, withheld


def _allele_key(variant: dict) -> tuple:
    # The source spelling stays intact. Ignore case only when comparing protein labels.
    protein = variant.get("protein") or ""
    return variant.get("gene"), variant.get("rsid"), protein.casefold()


def reclassification_check(variants: list[dict]) -> list[dict]:
    """Compare verified regional assertions with matching published expert evaluations."""
    expert_by_allele = {}
    for variant in variants:
        if variant["source"] == "clingen_ere" and variant.get("rsid"):
            key = _allele_key(variant)
            expert_by_allele.setdefault(key, []).append(variant)

    reviews = []
    for variant in variants:
        if variant["source"] not in REGIONAL or variant["framework"] == "ACMG/AMP":
            continue
        original = variant.get("classification")
        gene = variant.get("gene")
        key = _allele_key(variant)
        matches = expert_by_allele.get(key, []) if all(key) else []
        expert = matches[0] if len(matches) == 1 else {}
        classification = expert.get("classification")
        criteria = expert.get("criteria")
        rationale = expert.get("rationale")
        reason = (
            "No complete, uniquely matched expert assertion or independently verified "
            "criterion-level evidence for this allele and disease."
        )
        if gene in {"BLK", "KLF11", "APPL1", "PAX4"}:
            reason = "The MODY gene–disease relationship is refuted in the saved ClinGen curation."
        review = {
            "variant_id": variant["id"],
            "original_classification": original,
            "original_framework": variant["framework"],
            "framework": "ClinGen MDEP" if gene in MDEP else "ACMG/AMP",
            "classification": None, "criteria": None,
            "agreement": "withheld", "reason": reason, "evidence": {},
        }
        if gene in MDEP and classification and criteria and rationale:
            agreement = "withheld"
            reason = rationale
            if original in SUPPORTS_CAUSALITY:
                if classification in SUPPORTS_CAUSALITY:
                    agreement = "agreement"
                elif classification in {"Benign", "Likely benign", "Likely Benign", "Uncertain Significance"}:
                    agreement = "disagreement"
            else:
                reason += " The original candidate label does not make a comparable clinical assertion."
            review.update(
                classification=classification, criteria=criteria, agreement=agreement, reason=reason,
                evidence={field: expert["evidence"][field] for field in ("classification", "criteria", "rationale")},
            )
        reviews.append(review)
    return reviews


def load_reference(directory: Path = REFERENCE) -> dict:
    """Load the three tables, verify provenance and add an evidence-matched literature audit."""
    data = json.loads((directory / "curation.json").read_text(encoding="utf-8"))
    sources = data["sources"]
    texts = _sources.load_source_texts(data, directory / "sources")
    database = {table: [] for table in TABLES}
    database["withheld"] = []
    for table in TABLES:
        seen = set()
        for row in data[table]:
            row_id = row["id"]
            if row_id in seen:
                raise ValueError(f"Duplicate reference record: {table}/{row_id}")
            seen.add(row_id)
            values, evidence, omissions = resolve_fields(row["fields"], sources, texts)
            database[table].append({
                **{key: value for key, value in row.items() if key != "fields"},
                **values, "evidence": evidence, "omissions": omissions,
            })
            for field, reason in omissions.items():
                if row["fields"][field].get("value") is not None:
                    database["withheld"].append({
                        "table": table, "id": row_id, "field": field, "reason": reason,
                    })
    database["reclassification_check"] = reclassification_check(database["reported_variants"])
    return database


def export_reference(output: Path) -> None:
    """Write a canonical JSON export and queryable TSVs with nested provenance as JSON."""
    database = load_reference()
    output.mkdir(parents=True, exist_ok=True)
    (output / "reference.json").write_text(
        json.dumps(database, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    for table in (*TABLES, "reclassification_check"):
        rows = database[table]
        columns = list(dict.fromkeys(field for row in rows for field in row))
        with (output / f"{table}.tsv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t")
            writer.writeheader()
            for row in rows:
                writer.writerow({
                    key: json.dumps(value, ensure_ascii=False) if isinstance(value, dict) else value
                    for key, value in row.items()
                })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    export_reference(parser.parse_args().output)


if __name__ == "__main__":
    main()
