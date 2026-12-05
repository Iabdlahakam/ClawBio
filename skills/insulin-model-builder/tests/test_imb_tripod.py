"""TRIPOD+AI checklist: every item of the 2024 statement is present and carries an honest status."""

import importlib.util
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def load(name):
    path = SKILL_DIR / f"{name}.py"
    cached = sys.modules.get(name)
    if cached is not None and getattr(cached, "__file__", "") == str(path):
        return cached
    sys.path.insert(0, str(SKILL_DIR.parent.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
import pytest

ITEMS = ["1", "2", "3a", "3b", "3c", "4", "5a", "5b", "6a", "6b", "6c", "7", "8a", "8b", "8c", "9a", "9b", "9c", "10", "11",
         "12a", "12b", "12c", "12d", "12e", "12f", "12g", "13", "14", "15", "16", "17", "18a", "18b", "18c", "18d", "18e",
         "18f", "19", "20a", "20b", "20c", "21", "22", "23a", "23b", "24", "25", "26", "27a", "27b", "27c"]


def _ctx(**over):
    ctx = {"synthetic": True, "n_participants": 480, "n_events": 120, "tiers": [1, 2, 3, 4], "has_groups": False,
           "outer_folds": 5, "inner_folds": 3, "n_boot": 500, "ir_rule": "M < 5 mg/kg/min", "skipped_indices": 5,
           "comparators": 8, "methods": ["elastic_net", "symbolic", "gradient_boosting"]}
    ctx.update(over)
    return ctx


def test_every_item_of_the_statement_is_listed_once_in_order(tripod):
    rows = tripod.checklist(_ctx())
    assert [r["item"] for r in rows] == ITEMS
    assert len(ITEMS) == 52


def test_statuses_are_from_a_closed_set_and_addressed_items_point_at_the_report(tripod):
    for r in tripod.checklist(_ctx()):
        assert r["status"] in {"addressed", "partly", "authors_to_complete", "not_applicable"}
        assert r["topic"] and r["requirement"]
        if r["status"] in ("addressed", "partly"):
            assert r["where"], r["item"]


def test_items_the_tool_cannot_know_are_left_to_the_authors(tripod):
    by = {r["item"]: r for r in tripod.checklist(_ctx())}
    for item in ("1", "2", "5b", "6a", "6b", "17", "18a", "18b", "18c", "18d", "18e", "19"):
        assert by[item]["status"] == "authors_to_complete", item
    assert by["12c"]["status"] == "addressed" and by["22"]["status"] == "addressed"
    assert by["14"]["status"] != "addressed"          # no fairness analysis is run
    assert by["13"]["status"] == "not_applicable"     # M is a continuous outcome; no class-imbalance method is used


def test_synthetic_runs_cannot_claim_clinical_items(tripod):
    by = {r["item"]: r for r in tripod.checklist(_ctx(synthetic=True))}
    assert "synthetic" in by["5a"]["note"].lower()
    by_real = {r["item"]: r for r in tripod.checklist(_ctx(synthetic=False))}
    assert by_real["5a"]["status"] == "authors_to_complete"


def test_markdown_rendering_lists_every_item_and_cites_the_source(tripod):
    md = tripod.render_markdown(tripod.checklist(_ctx()), _ctx())
    for it in ITEMS:
        assert f"| {it} |" in md
    assert "10.1136/bmj-2023-078378" in md and "Collins" in md
    assert "does not provide clinical diagnoses" in md
    assert "paraphrase" in md.lower()
