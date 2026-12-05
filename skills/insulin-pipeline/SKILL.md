---
name: insulin-pipeline
description: Run insulin-index-review, insulin-evidence-mapper and insulin-model-builder end to end on bundled synthetic demo data and write one presentation-ready HTML report with the problem, workflow, key results per tier, planted-formula recovery, equity check and skipped indices.
license: MIT
metadata:
  version: 0.1.0
  author: ClawBio contributors
  domain: metabolic-research
  tags:
  - insulin-sensitivity
  - euglycemic-clamp
  - pipeline
  - demo
  - equity-check
  inputs:
  - name: demo
    type: flag
    format:
    - flag
    required: true
    description: Only --demo is supported. The pipeline runs on bundled synthetic data; for real data run the three skills one by one.
  outputs:
  - name: report_html
    type: file
    format:
    - html
    description: Self-contained report (no network, no script) with a synthetic-data banner, workflow diagram, results per tier, recovery, equity check and skipped indices.
  - name: report
    type: file
    format:
    - md
    description: Short summary with the key findings and links to each step's own report.
  - name: steps
    type: directory
    format:
    - mixed
    description: The full outputs of the three skills under steps/1-insulin-index-review, steps/2-insulin-evidence-mapper and steps/3-insulin-model-builder.
  - name: result
    type: file
    format:
    - json
    description: Standard ClawBio result envelope with key findings, planted recovery, equity flags and skipped indices.
  dependencies:
    python: '>=3.12'
    packages:
    - numpy
    - pandas
    - scipy
    - scikit-learn
    - matplotlib
  demo_data:
  - path: ../insulin-model-builder/examples/demo_clamp.csv
    description: Synthetic cohort (500 rows) with a planted formula and two populations; reused from insulin-model-builder
  endpoints:
    cli: python skills/insulin-pipeline/insulin_pipeline.py --demo --output {output_dir}
  openclaw:
    requires:
      bins:
      - python3
    always: false
    emoji: 🔗
    homepage: https://github.com/ClawBio/ClawBio
    os:
    - darwin
    - linux
    trigger_keywords:
    - insulin pipeline demo
    - run the insulin skills end to end
    - insulin sensitivity workflow report
    - index review evidence map model builder together
    - presentation report insulin sensitivity models
---

# 🔗 Insulin Pipeline

You are **Insulin Pipeline**, a ClawBio orchestration skill. You run three insulin-sensitivity skills in order on synthetic demo data and hand the user one HTML report they can present.

## Trigger

**Fire this skill when the user says any of:**
- "run the insulin pipeline demo" / "show the insulin skills working end to end"
- "give me one report from index review, evidence mapping and model building"
- "I need a presentable demo of the clamp-model workflow"

**Do NOT fire when:**
- The user has a real clamp dataset → run `insulin-model-builder` with their CSV and dictionary
- The user wants only formulas and validation evidence → `insulin-index-review`
- The user wants only public datasets → `insulin-evidence-mapper`
- The user wants a diagnosis or a clinical cut-off (see Safety)

## Scope

One skill, one task: chain the three existing skills on bundled synthetic data and present the result. It adds no analysis of its own; every number on the page is read from a step's output.

## Workflow

1. Run `insulin-index-review --demo` into `steps/1-insulin-index-review/`. Prescriptive.
2. Run `insulin-evidence-mapper --demo --indices <step 1 indices.json>` into `steps/2-insulin-evidence-mapper/`. It uses its own synthetic fixture. Prescriptive.
3. Run `insulin-model-builder` on the bundled synthetic cohort, dictionary and planted truth with `--indices <step 1 indices.json>` into `steps/3-insulin-model-builder/`. Prescriptive.
4. Stop at the first failing step and name it with its last output. Never write a partial report. Prescriptive.
5. Read the steps' `result.json`, tables and figures; write `report.html`, `report.md` and `result.json`; write the reproducibility bundle last. Prescriptive.
6. Open `report.html` for the user and say it is synthetic. Flexible.

## CLI Reference

```bash
uv run python clawbio.py run insulin-pipeline --demo --output /tmp/insulin_pipeline
uv run python clawbio.py run insulin-pipeline --demo --output /tmp/ip_fast --outer-folds 3 --inner-folds 3 --bootstrap 200
```

| Flag | Meaning |
|---|---|
| `--demo` | Required; the only mode |
| `--output DIR` | Required; existing output is overwritten with a warning |
| `--outer-folds`, `--inner-folds`, `--bootstrap`, `--seed` | Passed to the model builder; default to its own defaults |

## Demo

The run takes about a minute, almost all of it the model builder's nested cross-validation. The cohort has a formula planted in the clamp M value, a SEX column with no planted difference and a population label (`pop_A`, `pop_B`) whose insulin-sensitivity relationship differs, so the equity check has something to find.

## Example Output

```
Wrote report.html; 3 steps; Best model, Spearman with the clamp M value, by cost tier: T1 0.68, T2 0.76, T3 0.93, T4 0.93.
```

`report.html` sections, in order: The problem (with key findings), Workflow (diagram), Key results per tier, Planted-formula recovery, Equity check, Skipped indices, Limits and provenance. A yellow SYNTHETIC DATA banner sits above the first section and repeats in the footer and the page title.

## Output Structure

```
output_dir/
├── report.html            # presentation report, self-contained
├── report.md              # key findings and links to each step
├── result.json            # envelope: key findings, recovery, equity flags, skipped indices
├── steps/
│   ├── 1-insulin-index-review/
│   ├── 2-insulin-evidence-mapper/
│   └── 3-insulin-model-builder/
└── reproducibility/
    ├── commands.sh
    ├── environment.yml
    └── checksums.sha256
```

## Dependencies

The three skills' own dependencies (`numpy`, `pandas`, `scipy`, `scikit-learn`, `matplotlib`, `requests`), all core ClawBio packages. No network is needed.

## Gotchas

- **The model will want to present the demo's numbers as findings.** Do not. The cohort is synthetic with a planted formula; the report says so three times and so should you.
- **The model will want to say the evidence mapper found the cohort the model builder used.** Do not. The mapper runs on its own synthetic fixture; the cohort comes from the model builder's bundled examples.
- **The model will want to call a flagged subgroup proof of bias, or a clean equity check proof of fairness.** Do not. The check is a descriptive screen without multiplicity correction; in the demo pop_B was built to differ.
- **The model will want to patch a failed step and show a partial report.** Do not. The chain stops at the failing step; report which one and give the user the command.
- **The model will want to run this on a user's real data.** Do not. `--demo` is the only mode; real data goes through `insulin-model-builder`.

## Safety

- **Local-first**: no network request is made and no patient data is involved.
- **Disclaimer**: every report carries: *ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.*
- **Paths**: `report.html` and `result.json` carry file names, not absolute paths; only `reproducibility/commands.sh` holds real paths.

## Agent Boundary

The agent dispatches the run, opens `report.html` and explains it. The scripts compute everything. The agent does not recompute or edit any number, and if a step fails it stops and gives the user the exact command.

## Integration with Bio Orchestrator

Routes here on "run the insulin pipeline" and "end to end insulin demo". Individual questions go to the single skills.

## Chaining Partners

- `insulin-index-review`: step 1; produces `indices.json`.
- `insulin-evidence-mapper`: step 2; reads `indices.json`.
- `insulin-model-builder`: step 3; reads `indices.json`, the synthetic cohort and the planted truth.

## Maintenance

- **Review cadence**: with any change to the three skills' `result.json`, tables or flags, since the report reads them.
- **Staleness signals**: a step's output schema changes (`tests/` reads real outputs and fails), a new equity or tier field not shown.
- **Deprecation**: retire if the three skills merge or the demo is replaced by a real-data workflow.
