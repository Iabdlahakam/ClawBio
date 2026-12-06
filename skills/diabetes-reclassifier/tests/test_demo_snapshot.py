"""Pins the demo's outputs (CI runs `pytest skills/ -m demo_snapshot` on every PR)."""

import pytest
from inline_snapshot import snapshot

from clawbio.common import demo_runner


@pytest.mark.demo_snapshot
def test_demo_output_matches_snapshot(tmp_path):
    assert demo_runner.demo_outputs("diabetes-reclassifier", tmp_path) == snapshot({'dtc_array/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh37",
  "declared_build": "GRCh37",
  "flipped_strand_sites": 0,
  "format": "23andme",
  "input_file": "synthetic_dtc_array.txt",
  "input_sha256": "2bc1d308c85998d2aa66045825a0cd088d14e19624067314db22af83859b82bd",
  "kind": "array",
  "monogenic_build": null,
  "monogenic_notes": [
    "input is genotyping-array text, not sequence data"
  ],
  "n_calls_read": 124,
  "n_no_call": 0,
  "n_vcf_records_kept": 0,
  "notes": [],
  "partition_call_status": {
    "ambiguous_strand": 8,
    "ok": 53
  },
  "positions_verified": true,
  "strand_flipped_t1d": [],
  "t1d_call_status": {
    "ambiguous_strand": 8,
    "ok": 55
  }
}
""", 'dtc_array/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>Confirm islet autoantibody status (measure it, ideally at diagnosis): it is unknown and decides how every genetic result here is read.</p>
<ul><li>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<p>No score: MISSING_DRDQ {&quot;marker&quot;: &quot;rs17843689&quot;, &quot;why&quot;: &quot;not measured&quot;}</p>
<h2>Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score status</td><td>WITHHELD</td></tr><tr><td>Reason</td><td>NO_WEIGHTS_CURATED</td></tr></table>
<p>Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.</p>
<ul><li>&quot;In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P &lt; 0.0001)&quot; (auc_t1d_vs_t2d)</li><li>&quot;The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).&quot; (auc_mody_vs_t1d)</li><li>&quot;A T1D GRS &gt;0.280 (&gt;50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).&quot; (cutoff_t1d)</li><li>&quot;A low T1D GRS (&lt;0.234, &lt;5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).&quot; (cutoff_t2d)</li></ul>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: REFUSED (ARRAY_CANNOT_COVER_CODING_REGIONS).</p>
<p>input is genotyping-array text, not sequence data</p>
<p>No finding is not a negative result here: the screen did not look.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 20.40</td><td>0.00 to 0.23</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 9.93</td><td>0.00 to 0.42</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 7.70</td><td>0.00 to 0.13</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 1.68</td><td>0.00 to 0.08</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>30.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>unknown</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.</li><li>The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'dtc_array/report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

Confirm islet autoantibody status (measure it, ideally at diagnosis): it is unknown and decides how every genetic result here is read.

- "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.

## Type 1 diabetes genetic risk score (GRS2)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)

No score: MISSING_DRDQ {"marker": "rs17843689", "why": "not measured"}

## Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

| Item | Value |
|---|---|
| Score status | WITHHELD |
| Reason | NO_WEIGHTS_CURATED |

Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.

- "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)" (auc_t1d_vs_t2d)
- "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87)." (auc_mody_vs_t1d)
- "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)." (cutoff_t1d)
- "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)." (cutoff_t2d)

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: REFUSED (ARRAY_CANNOT_COVER_CODING_REGIONS).

input is genotyping-array text, not sequence data

No finding is not a negative result here: the screen did not look.

## Partitioned polygenic scores (Udler 2018)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'

| Process | Weighted score | Interval | Share of maximum |
|---|---|---|---|
| Beta-cell | 0.00 | 0.00 to 20.40 | 0.00 to 0.23 |
| Proinsulin | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Obesity | 0.00 | 0.00 to 9.93 | 0.00 to 0.42 |
| Lipodystrophy | 0.00 | 0.00 to 7.70 | 0.00 to 0.13 |
| Liver/lipid | 0.00 | 0.00 to 1.68 | 0.00 to 0.08 |

No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.

Descriptive only. The dominance rule (leader's lowest share above every other process's highest) is this skill's own choice, not a published ranking. A partitioned score is not a treatment indication.

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 30.0 |
| bmi | None |
| autoantibodies | unknown |
| c_peptide | unknown |
| family_history | unknown |
| diabetes_duration_years | None |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.
- The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'dtc_array/reproducibility/checksums.sha256': """\
4de9da6066cf44c03b1cd5a76570ea138da3abfd02847b2c545235a7fbbb1090  report.md
0d6b097b401d71404f2fb277ee43dafcc4fb89663b71b7a3da876fa1e72149d7  report.html
4cbb7a82f844acc3f4be65f023936f601517a840b217212d46c88c3c21d9e7eb  result.json
035d3d37086c0f9a58dccd3fe44120688bff95538dd6ca6621224006132039a6  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
ef421926fab5714146255437e85dea3850fef0ad60883c53245273ea80a95474  tables/partitioned_scores.tsv
""", 'dtc_array/reproducibility/commands.sh': """\
#!/usr/bin/env bash
# Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$(dirname "$SCRIPT_DIR")"
if [ -z "${CLAWBIO_ROOT:-}" ]; then
  for _start in "$SCRIPT_DIR" "$PWD"; do
    _dir="$_start"
    while [ "$_dir" != "/" ] && [ ! -d "$_dir/skills" ]; do _dir="$(dirname "$_dir")"; done
    if [ -d "$_dir/skills" ]; then CLAWBIO_ROOT="$_dir"; break; fi
  done
fi
CLAWBIO_ROOT="${CLAWBIO_ROOT:-}"
if [ ! -d "$CLAWBIO_ROOT/skills" ]; then
  echo "Cannot find the ClawBio checkout (CLAWBIO_ROOT=${CLAWBIO_ROOT:-unset})." >&2
  echo "Run this from inside a ClawBio clone, or set CLAWBIO_ROOT=/path/to/ClawBio." >&2
  exit 1
fi

ORIG_SUMS="$(mktemp)"
cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"

"${PYTHON:-python3}" "$CLAWBIO_ROOT/skills/diabetes-reclassifier/diabetes_reclassifier.py" \\
  --input \\
  "$CLAWBIO_ROOT/skills/diabetes-reclassifier/examples/synthetic_dtc_array.txt" \\
  --output \\
  "$OUTPUT_DIR" \\
  --self-reported-ancestry \\
  EUR

echo "Verifying SHA-256 checksums of the regenerated outputs ..."
( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )
echo "OK: every output reproduced byte for byte"
""", 'dtc_array/reproducibility/environment.yml': """\
name: clawbio-diabetes-reclassifier
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
""", 'dtc_array/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 0,
      "confidence": null,
      "method": "self_report",
      "notes": [
        "Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.",
        "Self-reported ancestry used as a stated fallback."
      ],
      "posterior": null,
      "superpop": "EUR"
    },
    "assay": {
      "reason_code": "ARRAY_CANNOT_COVER_CODING_REGIONS",
      "trace": [
        "input is genotyping-array text, not sequence data"
      ],
      "verdict": "ABSTAIN"
    },
    "fixtures": {
      "clinvar": "2026-12-06",
      "ensembl": "2026-12-06",
      "gnomad": "2026-12-06"
    },
    "monogenic": {
      "excluded_refuted_genes": [],
      "findings": [],
      "genes": [],
      "genes_without_specification": [],
      "notes": [
        "input is genotyping-array text, not sequence data"
      ],
      "reason_code": "ARRAY_CANNOT_COVER_CODING_REGIONS",
      "status": "REFUSED",
      "unclassified_sites": 0
    },
    "partition": {
      "clusters": [
        {
          "hi": 20.404102,
          "id": "beta_cell",
          "known": 0.0,
          "label": "Beta-cell",
          "lo": 0.0,
          "n_variants": 30,
          "share_hi": 0.225436,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "proinsulin",
          "known": 0.0,
          "label": "Proinsulin",
          "lo": 0.0,
          "n_variants": 7,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 9.925485,
          "id": "obesity",
          "known": 0.0,
          "label": "Obesity",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.422827,
          "share_lo": 0.0
        },
        {
          "hi": 7.700984,
          "id": "lipodystrophy",
          "known": 0.0,
          "label": "Lipodystrophy",
          "lo": 0.0,
          "n_variants": 20,
          "share_hi": 0.133296,
          "share_lo": 0.0
        },
        {
          "hi": 1.682952,
          "id": "liver",
          "known": 0.0,
          "label": "Liver/lipid",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.083787,
          "share_lo": 0.0
        }
      ],
      "dominant": null,
      "dominant_label": null,
      "evidence_grade": "PUBLISHED_WEIGHTS_EUROPEAN_DISCOVERY_DESCRIPTIVE_ONLY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'"
        ],
        "verdict": "REPORT"
      },
      "unmeasured": [
        "rs10811661",
        "rs1111875",
        "rs1371135",
        "rs1801282",
        "rs2925979",
        "rs4502156",
        "rs738409",
        "rs7957197",
        "rs9939609"
      ]
    },
    "recommendation": {
      "also_applied": [],
      "context": [],
      "inputs": {
        "age_at_diagnosis": 30.0,
        "autoantibodies": "unknown",
        "bmi": null,
        "c_peptide": "unknown",
        "diabetes_duration_years": null,
        "family_history": "unknown"
      },
      "notes": [
        "The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result."
      ],
      "recommendation": {
        "basis": [
          {
            "claim": "no_autoantibodies",
            "quote": "Absence of islet autoantibodies, especially if checked at diagnosis.",
            "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)",
            "verified": true
          }
        ],
        "design_choice": false,
        "id": "CONFIRM_AUTOANTIBODIES",
        "text": "Confirm islet autoantibody status (measure it, ideally at diagnosis): it is unknown and decides how every genetic result here is read."
      }
    },
    "run_label": "dtc_array",
    "synthetic_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "t1d": {
      "centile": null,
      "evidence_grade": null,
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)"
        ],
        "verdict": "REPORT"
      },
      "score": null,
      "withheld_reason": "No score: MISSING_DRDQ {\\"marker\\": \\"rs17843689\\", \\"why\\": \\"not measured\\"}"
    },
    "t1d_oram": {
      "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "published": {
        "auc_mody_vs_t1d": 0.87,
        "auc_t1d_vs_t2d": 0.88,
        "cutoff_t1d": 0.28,
        "cutoff_t2d": 0.234,
        "n_mody": 805,
        "n_t1d": 1963,
        "n_variants": 30,
        "n_wtccc": 3887
      },
      "quotes": {
        "auc_mody_vs_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "auc_t1d_vs_t2d": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "cutoff_t1d": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "cutoff_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "n_mody": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_variants": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "n_wtccc": "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
      },
      "score": {
        "bracket": null,
        "coverage": null,
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "n_expected": 30,
        "n_observed": 0,
        "reason": "NO_WEIGHTS_CURATED",
        "status": "WITHHELD"
      },
      "sources": {
        "oram_abstract": {
          "citation": "Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "26577414",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/26577414/"
        },
        "patel_abstract": {
          "citation": "Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "27207547",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/27207547/"
        }
      },
      "withheld": []
    },
    "unconfirmed": [
      "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
      "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
      "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
      "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
      "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.",
      "The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "REFUSED",
    "oram_score": "WITHHELD",
    "partition_verdict": "REPORT",
    "recommendation": "CONFIRM_AUTOANTIBODIES",
    "synthetic": true,
    "t1d_verdict": "REPORT"
  },
  "version": "0.1.0"
}
""", 'dtc_array/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'dtc_array/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	20.404102	0.0	0.225436	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	9.925485	0.0	0.422827	5
Lipodystrophy	0.0	0.0	7.700984	0.0	0.133296	20
Liver/lipid	0.0	0.0	1.682952	0.0	0.083787	5
""", 'gck_expert_panel_vcf/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_gck_variant.vcf",
  "input_sha256": "d0d505ebf6b0f374430669b73db192658aefc4b2b23ad8c66763c90f9df3c95e",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 134,
  "n_no_call": 0,
  "n_vcf_records_kept": 134,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "positions_verified": true,
  "strand_flipped_t1d": [],
  "t1d_call_status": {
    "ok": 63
  }
}
""", 'gck_expert_panel_vcf/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.</p>
<ul><li>&quot;Referral to a specialist in monogenic diabetes or an interested clinical genetics unit&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>Other rules that also applied: CONFIRM_MODY_TESTING.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>5.22</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>3.34 to 10.04</td></tr><tr><td>DR-DQ term</td><td>0.00</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>below the 70.2th population centile</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score status</td><td>WITHHELD</td></tr><tr><td>Reason</td><td>NO_WEIGHTS_CURATED</td></tr></table>
<p>Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.</p>
<ul><li>&quot;In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P &lt; 0.0001)&quot; (auc_t1d_vs_t2d)</li><li>&quot;The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).&quot; (auc_mody_vs_t1d)</li><li>&quot;A T1D GRS &gt;0.280 (&gt;50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).&quot; (cutoff_t1d)</li><li>&quot;A low T1D GRS (&lt;0.234, &lt;5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).&quot; (cutoff_t2d)</li></ul>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>4</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>4</td><td>yes</td><td>Definitive</td></tr></table>
<table><tr><th>Gene</th><th>ClinVar</th><th>Classification (expert panel)</th><th>Review status</th><th>Last evaluated</th><th>Zygosity</th></tr><tr><td>GCK</td><td>VCV000016132</td><td>Pathogenic</td><td>reviewed by expert panel</td><td>2026-10-29</td><td>heterozygous</td></tr></table>
<p>Each classification above is the ClinGen Monogenic Diabetes Expert Panel&#x27;s own, returned unchanged. It was not re-derived here.</p>
<p>Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>14.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>parent_and_relatives</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.</li><li>The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'gck_expert_panel_vcf/report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

- "Referral to a specialist in monogenic diabetes or an interested clinical genetics unit" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

Other rules that also applied: CONFIRM_MODY_TESTING.

## Type 1 diabetes genetic risk score (GRS2)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)

| Item | Value |
|---|---|
| Score (measured part) | 5.22 |
| Interval (all unmeasured variants bounded) | 3.34 to 10.04 |
| DR-DQ term | 0.00 |
| Unmeasured or unusable variants | 4 |
| Population centile | below the 70.2th population centile |
| Centile basis | UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated) |
| Evidence grade | PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY |

Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.

## Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

| Item | Value |
|---|---|
| Score status | WITHHELD |
| Reason | NO_WEIGHTS_CURATED |

Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.

- "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)" (auc_t1d_vs_t2d)
- "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87)." (auc_mody_vs_t1d)
- "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)." (cutoff_t1d)
- "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)." (cutoff_t2d)

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 4 | yes | Definitive |
| HNF1A | GN017 v3.1 | 3 | yes | Definitive |
| HNF4A | GN085 v4.0 | 4 | yes | Definitive |

| Gene | ClinVar | Classification (expert panel) | Review status | Last evaluated | Zygosity |
|---|---|---|---|---|---|
| GCK | VCV000016132 | Pathogenic | reviewed by expert panel | 2026-10-29 | heterozygous |

Each classification above is the ClinGen Monogenic Diabetes Expert Panel's own, returned unchanged. It was not re-derived here.

Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'

| Process | Weighted score | Interval | Share of maximum |
|---|---|---|---|
| Beta-cell | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Proinsulin | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Obesity | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Lipodystrophy | 0.00 | 0.00 to 4.21 | 0.00 to 0.07 |
| Liver/lipid | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.

Descriptive only. The dominance rule (leader's lowest share above every other process's highest) is this skill's own choice, not a published ranking. A partitioned score is not a treatment indication.

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 14.0 |
| bmi | None |
| autoantibodies | negative |
| c_peptide | unknown |
| family_history | parent_and_relatives |
| diabetes_duration_years | None |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.
- The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'gck_expert_panel_vcf/reproducibility/checksums.sha256': """\
0c72253e3f2d691f03d78ba3868f88251f1522d50f07a6d20aa28e74b77ad517  report.md
63596a76bcbd7d6571eaaa1089e764f99ef6b88a5796356c0eed0f05c4db5efc  report.html
bad12ebc39e12ef08f75775d576eaf9b704d2d21ff32b8deaf604b84190d4700  result.json
a78790bb3e12a13d157a5a50e98376434868d32a2540ee1e94106720dcd26649  input_qc.json
419a55c03acffa6150b490c4395744cf4ce9bd6e77e9985e8656be1f78e7923e  tables/monogenic_findings.tsv
f2392ac1f134d6be7ecfd339edc7d537a003220bb50621d90ae24210f80415b2  tables/partitioned_scores.tsv
""", 'gck_expert_panel_vcf/reproducibility/commands.sh': """\
#!/usr/bin/env bash
# Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$(dirname "$SCRIPT_DIR")"
if [ -z "${CLAWBIO_ROOT:-}" ]; then
  for _start in "$SCRIPT_DIR" "$PWD"; do
    _dir="$_start"
    while [ "$_dir" != "/" ] && [ ! -d "$_dir/skills" ]; do _dir="$(dirname "$_dir")"; done
    if [ -d "$_dir/skills" ]; then CLAWBIO_ROOT="$_dir"; break; fi
  done
fi
CLAWBIO_ROOT="${CLAWBIO_ROOT:-}"
if [ ! -d "$CLAWBIO_ROOT/skills" ]; then
  echo "Cannot find the ClawBio checkout (CLAWBIO_ROOT=${CLAWBIO_ROOT:-unset})." >&2
  echo "Run this from inside a ClawBio clone, or set CLAWBIO_ROOT=/path/to/ClawBio." >&2
  exit 1
fi

ORIG_SUMS="$(mktemp)"
cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"

"${PYTHON:-python3}" "$CLAWBIO_ROOT/skills/diabetes-reclassifier/diabetes_reclassifier.py" \\
  --input \\
  "$CLAWBIO_ROOT/skills/diabetes-reclassifier/examples/synthetic_gck_variant.vcf" \\
  --output \\
  "$OUTPUT_DIR" \\
  --self-reported-ancestry \\
  EUR

echo "Verifying SHA-256 checksums of the regenerated outputs ..."
( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )
echo "OK: every output reproduced byte for byte"
""", 'gck_expert_panel_vcf/reproducibility/environment.yml': """\
name: clawbio-diabetes-reclassifier
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
""", 'gck_expert_panel_vcf/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 0,
      "confidence": null,
      "method": "self_report",
      "notes": [
        "Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.",
        "Self-reported ancestry used as a stated fallback."
      ],
      "posterior": null,
      "superpop": "EUR"
    },
    "assay": {
      "reason_code": "VARIANT_LEVEL_EVIDENCE",
      "trace": [
        "input is a VCF (sequence data)"
      ],
      "verdict": "REPORT"
    },
    "fixtures": {
      "clinvar": "2026-12-06",
      "ensembl": "2026-12-06",
      "gnomad": "2026-12-06"
    },
    "monogenic": {
      "excluded_refuted_genes": [
        "APPL1",
        "BLK",
        "KLF11",
        "PAX4"
      ],
      "findings": [
        {
          "classification": "Pathogenic",
          "gene": "GCK",
          "grade": "EXPERT_PANEL",
          "last_evaluated": "2026-10-29",
          "review_status": "reviewed by expert panel",
          "spec": {
            "id": "GN086",
            "version": "3.1"
          },
          "submitter": "ClinGen Monogenic Diabetes Variant Curation Expert Panel",
          "title": "NM_000162.5(GCK):c.835G>T (p.Glu279Ter)",
          "vcv": "VCV000016132",
          "zygosity": "heterozygous"
        }
      ],
      "genes": [
        {
          "covered": true,
          "gene": "GCK",
          "records_in_gene": 4,
          "spec": {
            "id": "GN086",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF1A",
          "records_in_gene": 3,
          "spec": {
            "id": "GN017",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF4A",
          "records_in_gene": 4,
          "spec": {
            "id": "GN085",
            "version": "4.0"
          },
          "validity": [
            "Definitive"
          ]
        }
      ],
      "genes_without_specification": [],
      "notes": [],
      "reason_code": null,
      "status": "SCREENED",
      "unclassified_sites": 9
    },
    "partition": {
      "clusters": [
        {
          "hi": 0.0,
          "id": "beta_cell",
          "known": 0.0,
          "label": "Beta-cell",
          "lo": 0.0,
          "n_variants": 30,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "proinsulin",
          "known": 0.0,
          "label": "Proinsulin",
          "lo": 0.0,
          "n_variants": 7,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "obesity",
          "known": 0.0,
          "label": "Obesity",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 4.213905,
          "id": "lipodystrophy",
          "known": 0.0,
          "label": "Lipodystrophy",
          "lo": 0.0,
          "n_variants": 20,
          "share_hi": 0.072939,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "liver",
          "known": 0.0,
          "label": "Liver/lipid",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        }
      ],
      "dominant": null,
      "dominant_label": null,
      "evidence_grade": "PUBLISHED_WEIGHTS_EUROPEAN_DISCOVERY_DESCRIPTIVE_ONLY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'"
        ],
        "verdict": "REPORT"
      },
      "unmeasured": [
        "rs1801282"
      ]
    },
    "recommendation": {
      "also_applied": [
        "CONFIRM_MODY_TESTING"
      ],
      "context": [],
      "inputs": {
        "age_at_diagnosis": 14.0,
        "autoantibodies": "negative",
        "bmi": null,
        "c_peptide": "unknown",
        "diabetes_duration_years": null,
        "family_history": "parent_and_relatives"
      },
      "notes": [],
      "recommendation": {
        "basis": [
          {
            "claim": "referral",
            "quote": "Referral to a specialist in monogenic diabetes or an interested clinical genetics unit",
            "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)",
            "verified": true
          }
        ],
        "design_choice": false,
        "id": "CONFIRM_VARIANT",
        "text": "Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis."
      }
    },
    "run_label": "gck_expert_panel_vcf",
    "synthetic_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "t1d": {
      "centile": {
        "basis": "UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)",
        "lower": null,
        "text": "below the 70.2th population centile",
        "upper": 70.2
      },
      "evidence_grade": "PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)"
        ],
        "verdict": "REPORT"
      },
      "score": {
        "complete": false,
        "drdq": 0.0,
        "hi": 10.04,
        "known": 5.22,
        "lo": 3.34,
        "unmeasured": [
          "rs149663102",
          "rs371250843",
          "rs540653847",
          "rs559242105"
        ]
      }
    },
    "t1d_oram": {
      "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "published": {
        "auc_mody_vs_t1d": 0.87,
        "auc_t1d_vs_t2d": 0.88,
        "cutoff_t1d": 0.28,
        "cutoff_t2d": 0.234,
        "n_mody": 805,
        "n_t1d": 1963,
        "n_variants": 30,
        "n_wtccc": 3887
      },
      "quotes": {
        "auc_mody_vs_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "auc_t1d_vs_t2d": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "cutoff_t1d": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "cutoff_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "n_mody": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_variants": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "n_wtccc": "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
      },
      "score": {
        "bracket": null,
        "coverage": null,
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "n_expected": 30,
        "n_observed": 0,
        "reason": "NO_WEIGHTS_CURATED",
        "status": "WITHHELD"
      },
      "sources": {
        "oram_abstract": {
          "citation": "Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "26577414",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/26577414/"
        },
        "patel_abstract": {
          "citation": "Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "27207547",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/27207547/"
        }
      },
      "withheld": []
    },
    "unconfirmed": [
      "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
      "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
      "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
      "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
      "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.",
      "The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "oram_score": "WITHHELD",
    "partition_verdict": "REPORT",
    "recommendation": "CONFIRM_VARIANT",
    "synthetic": true,
    "t1d_verdict": "REPORT"
  },
  "version": "0.1.0"
}
""", 'gck_expert_panel_vcf/tables/monogenic_findings.tsv': """\
gene	vcv	classification	review_status	last_evaluated	zygosity
GCK	VCV000016132	Pathogenic	reviewed by expert panel	2026-10-29	heterozygous
""", 'gck_expert_panel_vcf/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 'non_european_abstains/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_t1d_high.vcf",
  "input_sha256": "a43552fd8552250ea6f5cb86f462d6efe8d01586a5be677de79b969765d59c6c",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 133,
  "n_no_call": 0,
  "n_vcf_records_kept": 133,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "positions_verified": true,
  "strand_flipped_t1d": [],
  "t1d_call_status": {
    "ok": 63
  }
}
""", 'non_european_abstains/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: AFR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>No further classification test is prioritised by these inputs.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: &#x27;possibly less so in Africans&#x27;; limitation to European cohorts</p>
<p>Abstained: no score is computed or shown.</p>
<h2>Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_VALIDATION. ancestry AFR from self_report; these scores were validated in European cohorts; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;; no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score status</td><td>WITHHELD</td></tr><tr><td>Reason</td><td>NO_WEIGHTS_CURATED</td></tr></table>
<p>Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.</p>
<ul><li>&quot;In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P &lt; 0.0001)&quot; (auc_t1d_vs_t2d)</li><li>&quot;The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).&quot; (auc_mody_vs_t1d)</li><li>&quot;A T1D GRS &gt;0.280 (&gt;50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).&quot; (cutoff_t1d)</li><li>&quot;A low T1D GRS (&lt;0.234, &lt;5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).&quot; (cutoff_t2d)</li></ul>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>4</td><td>yes</td><td>Definitive</td></tr></table>
<p>No variant matched an expert-panel record in the covered genes.</p>
<p>Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: loci and cluster weights come from mostly European data; no evidence for AFR</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>9.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>positive</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.</li><li>The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'non_european_abstains/report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: AFR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

No further classification test is prioritised by these inputs.

## Type 1 diabetes genetic risk score (GRS2)

Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: 'possibly less so in Africans'; limitation to European cohorts

Abstained: no score is computed or shown.

## Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)

Abstained: no score is shown. Reason: FAR_FROM_VALIDATION. ancestry AFR from self_report; these scores were validated in European cohorts; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."; no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access

| Item | Value |
|---|---|
| Score status | WITHHELD |
| Reason | NO_WEIGHTS_CURATED |

Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.

- "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)" (auc_t1d_vs_t2d)
- "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87)." (auc_mody_vs_t1d)
- "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)." (cutoff_t1d)
- "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)." (cutoff_t2d)

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 3 | yes | Definitive |
| HNF1A | GN017 v3.1 | 3 | yes | Definitive |
| HNF4A | GN085 v4.0 | 4 | yes | Definitive |

No variant matched an expert-panel record in the covered genes.

Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: loci and cluster weights come from mostly European data; no evidence for AFR

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 9.0 |
| bmi | None |
| autoantibodies | positive |
| c_peptide | unknown |
| family_history | unknown |
| diabetes_duration_years | None |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.
- The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'non_european_abstains/reproducibility/checksums.sha256': """\
4de84bc89b6c65b9a12c5e037778b38447869d36171fa1d67e6d136733a1549d  report.md
ff7172b7dba3ad2c866e57fa77ff6c7d4fd3c7ca7b76880c40bbfa4fac9e3f30  report.html
ef4ab30397b14d3205dfa04649e80db73ceb3b0b8456bc398b90abd0857c1952  result.json
40a37c3495bb5c2d3476dd411bca6363d69878a624b70367baf63e7b8dc4e3d0  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
""", 'non_european_abstains/reproducibility/commands.sh': """\
#!/usr/bin/env bash
# Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$(dirname "$SCRIPT_DIR")"
if [ -z "${CLAWBIO_ROOT:-}" ]; then
  for _start in "$SCRIPT_DIR" "$PWD"; do
    _dir="$_start"
    while [ "$_dir" != "/" ] && [ ! -d "$_dir/skills" ]; do _dir="$(dirname "$_dir")"; done
    if [ -d "$_dir/skills" ]; then CLAWBIO_ROOT="$_dir"; break; fi
  done
fi
CLAWBIO_ROOT="${CLAWBIO_ROOT:-}"
if [ ! -d "$CLAWBIO_ROOT/skills" ]; then
  echo "Cannot find the ClawBio checkout (CLAWBIO_ROOT=${CLAWBIO_ROOT:-unset})." >&2
  echo "Run this from inside a ClawBio clone, or set CLAWBIO_ROOT=/path/to/ClawBio." >&2
  exit 1
fi

ORIG_SUMS="$(mktemp)"
cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"

"${PYTHON:-python3}" "$CLAWBIO_ROOT/skills/diabetes-reclassifier/diabetes_reclassifier.py" \\
  --input \\
  "$CLAWBIO_ROOT/skills/diabetes-reclassifier/examples/synthetic_t1d_high.vcf" \\
  --output \\
  "$OUTPUT_DIR" \\
  --self-reported-ancestry \\
  AFR

echo "Verifying SHA-256 checksums of the regenerated outputs ..."
( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )
echo "OK: every output reproduced byte for byte"
""", 'non_european_abstains/reproducibility/environment.yml': """\
name: clawbio-diabetes-reclassifier
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
""", 'non_european_abstains/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 0,
      "confidence": null,
      "method": "self_report",
      "notes": [
        "Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.",
        "Self-reported ancestry used as a stated fallback."
      ],
      "posterior": null,
      "superpop": "AFR"
    },
    "assay": {
      "reason_code": "VARIANT_LEVEL_EVIDENCE",
      "trace": [
        "input is a VCF (sequence data)"
      ],
      "verdict": "REPORT"
    },
    "fixtures": {
      "clinvar": "2026-12-06",
      "ensembl": "2026-12-06",
      "gnomad": "2026-12-06"
    },
    "monogenic": {
      "excluded_refuted_genes": [
        "APPL1",
        "BLK",
        "KLF11",
        "PAX4"
      ],
      "findings": [],
      "genes": [
        {
          "covered": true,
          "gene": "GCK",
          "records_in_gene": 3,
          "spec": {
            "id": "GN086",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF1A",
          "records_in_gene": 3,
          "spec": {
            "id": "GN017",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF4A",
          "records_in_gene": 4,
          "spec": {
            "id": "GN085",
            "version": "4.0"
          },
          "validity": [
            "Definitive"
          ]
        }
      ],
      "genes_without_specification": [],
      "notes": [],
      "reason_code": null,
      "status": "SCREENED",
      "unclassified_sites": 9
    },
    "partition": {
      "clusters": null,
      "dominant": null,
      "dominant_label": null,
      "evidence_grade": null,
      "gate": {
        "reason_code": "FAR_FROM_DISCOVERY",
        "trace": [
          "ancestry AFR from self_report",
          "source: loci and cluster weights come from mostly European data; no evidence for AFR"
        ],
        "verdict": "ABSTAIN"
      }
    },
    "recommendation": {
      "also_applied": [],
      "context": [],
      "inputs": {
        "age_at_diagnosis": 9.0,
        "autoantibodies": "positive",
        "bmi": null,
        "c_peptide": "unknown",
        "diabetes_duration_years": null,
        "family_history": "unknown"
      },
      "notes": [],
      "recommendation": {
        "basis": [],
        "design_choice": false,
        "id": "NO_PRIORITY_TEST",
        "text": "No further classification test is prioritised by these inputs."
      }
    },
    "run_label": "non_european_abstains",
    "synthetic_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "t1d": {
      "centile": null,
      "evidence_grade": null,
      "gate": {
        "reason_code": "FAR_FROM_DISCOVERY",
        "trace": [
          "ancestry AFR from self_report",
          "source: 'possibly less so in Africans'; limitation to European cohorts"
        ],
        "verdict": "ABSTAIN"
      },
      "score": null,
      "withheld_reason": "Abstained: no score is computed or shown."
    },
    "t1d_oram": {
      "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
      "gate": {
        "reason_code": "FAR_FROM_VALIDATION",
        "trace": [
          "ancestry AFR from self_report",
          "these scores were validated in European cohorts; verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\"",
          "no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access"
        ],
        "verdict": "ABSTAIN"
      },
      "published": {
        "auc_mody_vs_t1d": 0.87,
        "auc_t1d_vs_t2d": 0.88,
        "cutoff_t1d": 0.28,
        "cutoff_t2d": 0.234,
        "n_mody": 805,
        "n_t1d": 1963,
        "n_variants": 30,
        "n_wtccc": 3887
      },
      "quotes": {
        "auc_mody_vs_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "auc_t1d_vs_t2d": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "cutoff_t1d": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "cutoff_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "n_mody": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_variants": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "n_wtccc": "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
      },
      "score": {
        "bracket": null,
        "coverage": null,
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "n_expected": 30,
        "n_observed": 0,
        "reason": "NO_WEIGHTS_CURATED",
        "status": "WITHHELD"
      },
      "sources": {
        "oram_abstract": {
          "citation": "Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "26577414",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/26577414/"
        },
        "patel_abstract": {
          "citation": "Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "27207547",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/27207547/"
        }
      },
      "withheld": []
    },
    "unconfirmed": [
      "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
      "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
      "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
      "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
      "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.",
      "The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "AFR",
    "monogenic_status": "SCREENED",
    "oram_score": "WITHHELD",
    "partition_verdict": "ABSTAIN",
    "recommendation": "NO_PRIORITY_TEST",
    "synthetic": true,
    "t1d_verdict": "ABSTAIN"
  },
  "version": "0.1.0"
}
""", 'non_european_abstains/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassifier: demo</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<p>Five synthetic genomes, each run end to end. Open each folder for its own report.md and report.html.</p>
<table><tr><th>Scenario</th><th>Type 1 score</th><th>Monogenic screen</th><th>Partitioned</th><th>Confirm next</th></tr><tr><td>t1d_high_vcf</td><td>REPORT</td><td>SCREENED</td><td>REPORT</td><td>REPEAT_AUTOANTIBODIES</td></tr><tr><td>t1d_low_vcf</td><td>REPORT</td><td>SCREENED</td><td>REPORT</td><td>CONFIRM_MODY_TESTING</td></tr><tr><td>gck_expert_panel_vcf</td><td>REPORT</td><td>SCREENED</td><td>REPORT</td><td>CONFIRM_VARIANT</td></tr><tr><td>dtc_array</td><td>REPORT</td><td>REFUSED</td><td>REPORT</td><td>CONFIRM_AUTOANTIBODIES</td></tr><tr><td>non_european_abstains</td><td>ABSTAIN</td><td>SCREENED</td><td>ABSTAIN</td><td>NO_PRIORITY_TEST</td></tr></table>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'report.md': """\
# Diabetes reclassifier: demo

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

Five synthetic genomes, each run end to end. Open each folder for its own report.md and report.html.

| Scenario | Type 1 score | Monogenic screen | Partitioned | Confirm next |
|---|---|---|---|---|
| t1d_high_vcf | REPORT | SCREENED | REPORT | REPEAT_AUTOANTIBODIES |
| t1d_low_vcf | REPORT | SCREENED | REPORT | CONFIRM_MODY_TESTING |
| gck_expert_panel_vcf | REPORT | SCREENED | REPORT | CONFIRM_VARIANT |
| dtc_array | REPORT | REFUSED | REPORT | CONFIRM_AUTOANTIBODIES |
| non_european_abstains | ABSTAIN | SCREENED | ABSTAIN | NO_PRIORITY_TEST |

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'result.json': """\
{
  "data": {
    "runs": [
      "dtc_array",
      "gck_expert_panel_vcf",
      "non_european_abstains",
      "t1d_high_vcf",
      "t1d_low_vcf"
    ]
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "scenarios": [
      "dtc_array",
      "gck_expert_panel_vcf",
      "non_european_abstains",
      "t1d_high_vcf",
      "t1d_low_vcf"
    ]
  },
  "version": "0.1.0"
}
""", 't1d_high_vcf/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_t1d_high.vcf",
  "input_sha256": "a43552fd8552250ea6f5cb86f462d6efe8d01586a5be677de79b969765d59c6c",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 133,
  "n_no_call": 0,
  "n_vcf_records_kept": 133,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "positions_verified": true,
  "strand_flipped_t1d": [],
  "t1d_call_status": {
    "ok": 63
  }
}
""", 't1d_high_vcf/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>Confirm the negative islet autoantibody result (repeat the test): the type 1 genetic score is high, which sits uneasily with a negative result. &#x27;High&#x27; here means the whole score interval is at or above 14.6, the published Table 1 row for the median T1D case; that threshold is a design choice of this skill, not a published cut-off.</p>
<p>This rule is a design choice of the skill, not a published rule.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>37.57</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>35.69 to 42.39</td></tr><tr><td>DR-DQ term</td><td>3.63</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>at or above the 99.9th population centile (the highest published point)</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score status</td><td>WITHHELD</td></tr><tr><td>Reason</td><td>NO_WEIGHTS_CURATED</td></tr></table>
<p>Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.</p>
<ul><li>&quot;In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P &lt; 0.0001)&quot; (auc_t1d_vs_t2d)</li><li>&quot;The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).&quot; (auc_mody_vs_t1d)</li><li>&quot;A T1D GRS &gt;0.280 (&gt;50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).&quot; (cutoff_t1d)</li><li>&quot;A low T1D GRS (&lt;0.234, &lt;5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).&quot; (cutoff_t2d)</li></ul>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>4</td><td>yes</td><td>Definitive</td></tr></table>
<p>No variant matched an expert-panel record in the covered genes.</p>
<p>Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>9.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.</li><li>The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 't1d_high_vcf/report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

Confirm the negative islet autoantibody result (repeat the test): the type 1 genetic score is high, which sits uneasily with a negative result. 'High' here means the whole score interval is at or above 14.6, the published Table 1 row for the median T1D case; that threshold is a design choice of this skill, not a published cut-off.

This rule is a design choice of the skill, not a published rule.

## Type 1 diabetes genetic risk score (GRS2)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)

| Item | Value |
|---|---|
| Score (measured part) | 37.57 |
| Interval (all unmeasured variants bounded) | 35.69 to 42.39 |
| DR-DQ term | 3.63 |
| Unmeasured or unusable variants | 4 |
| Population centile | at or above the 99.9th population centile (the highest published point) |
| Centile basis | UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated) |
| Evidence grade | PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY |

Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.

## Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

| Item | Value |
|---|---|
| Score status | WITHHELD |
| Reason | NO_WEIGHTS_CURATED |

Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.

- "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)" (auc_t1d_vs_t2d)
- "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87)." (auc_mody_vs_t1d)
- "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)." (cutoff_t1d)
- "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)." (cutoff_t2d)

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 3 | yes | Definitive |
| HNF1A | GN017 v3.1 | 3 | yes | Definitive |
| HNF4A | GN085 v4.0 | 4 | yes | Definitive |

No variant matched an expert-panel record in the covered genes.

Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'

| Process | Weighted score | Interval | Share of maximum |
|---|---|---|---|
| Beta-cell | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Proinsulin | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Obesity | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Lipodystrophy | 0.00 | 0.00 to 4.21 | 0.00 to 0.07 |
| Liver/lipid | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.

Descriptive only. The dominance rule (leader's lowest share above every other process's highest) is this skill's own choice, not a published ranking. A partitioned score is not a treatment indication.

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 9.0 |
| bmi | None |
| autoantibodies | negative |
| c_peptide | unknown |
| family_history | unknown |
| diabetes_duration_years | None |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.
- The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_high_vcf/reproducibility/checksums.sha256': """\
7ceeeb933be1074f0545bd26c7d240233f3d015d1c3cb8cf58366f73688a976d  report.md
13accc513f272f6123e3824be6e2f0508ea15823380273b830d47bc2da5f2095  report.html
d5e86843a614982250b695e2177caeee216f5064f32c26c52be3762b99523116  result.json
40a37c3495bb5c2d3476dd411bca6363d69878a624b70367baf63e7b8dc4e3d0  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
f2392ac1f134d6be7ecfd339edc7d537a003220bb50621d90ae24210f80415b2  tables/partitioned_scores.tsv
""", 't1d_high_vcf/reproducibility/commands.sh': """\
#!/usr/bin/env bash
# Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$(dirname "$SCRIPT_DIR")"
if [ -z "${CLAWBIO_ROOT:-}" ]; then
  for _start in "$SCRIPT_DIR" "$PWD"; do
    _dir="$_start"
    while [ "$_dir" != "/" ] && [ ! -d "$_dir/skills" ]; do _dir="$(dirname "$_dir")"; done
    if [ -d "$_dir/skills" ]; then CLAWBIO_ROOT="$_dir"; break; fi
  done
fi
CLAWBIO_ROOT="${CLAWBIO_ROOT:-}"
if [ ! -d "$CLAWBIO_ROOT/skills" ]; then
  echo "Cannot find the ClawBio checkout (CLAWBIO_ROOT=${CLAWBIO_ROOT:-unset})." >&2
  echo "Run this from inside a ClawBio clone, or set CLAWBIO_ROOT=/path/to/ClawBio." >&2
  exit 1
fi

ORIG_SUMS="$(mktemp)"
cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"

"${PYTHON:-python3}" "$CLAWBIO_ROOT/skills/diabetes-reclassifier/diabetes_reclassifier.py" \\
  --input \\
  "$CLAWBIO_ROOT/skills/diabetes-reclassifier/examples/synthetic_t1d_high.vcf" \\
  --output \\
  "$OUTPUT_DIR" \\
  --self-reported-ancestry \\
  EUR

echo "Verifying SHA-256 checksums of the regenerated outputs ..."
( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )
echo "OK: every output reproduced byte for byte"
""", 't1d_high_vcf/reproducibility/environment.yml': """\
name: clawbio-diabetes-reclassifier
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
""", 't1d_high_vcf/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 0,
      "confidence": null,
      "method": "self_report",
      "notes": [
        "Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.",
        "Self-reported ancestry used as a stated fallback."
      ],
      "posterior": null,
      "superpop": "EUR"
    },
    "assay": {
      "reason_code": "VARIANT_LEVEL_EVIDENCE",
      "trace": [
        "input is a VCF (sequence data)"
      ],
      "verdict": "REPORT"
    },
    "fixtures": {
      "clinvar": "2026-12-06",
      "ensembl": "2026-12-06",
      "gnomad": "2026-12-06"
    },
    "monogenic": {
      "excluded_refuted_genes": [
        "APPL1",
        "BLK",
        "KLF11",
        "PAX4"
      ],
      "findings": [],
      "genes": [
        {
          "covered": true,
          "gene": "GCK",
          "records_in_gene": 3,
          "spec": {
            "id": "GN086",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF1A",
          "records_in_gene": 3,
          "spec": {
            "id": "GN017",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF4A",
          "records_in_gene": 4,
          "spec": {
            "id": "GN085",
            "version": "4.0"
          },
          "validity": [
            "Definitive"
          ]
        }
      ],
      "genes_without_specification": [],
      "notes": [],
      "reason_code": null,
      "status": "SCREENED",
      "unclassified_sites": 9
    },
    "partition": {
      "clusters": [
        {
          "hi": 0.0,
          "id": "beta_cell",
          "known": 0.0,
          "label": "Beta-cell",
          "lo": 0.0,
          "n_variants": 30,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "proinsulin",
          "known": 0.0,
          "label": "Proinsulin",
          "lo": 0.0,
          "n_variants": 7,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "obesity",
          "known": 0.0,
          "label": "Obesity",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 4.213905,
          "id": "lipodystrophy",
          "known": 0.0,
          "label": "Lipodystrophy",
          "lo": 0.0,
          "n_variants": 20,
          "share_hi": 0.072939,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "liver",
          "known": 0.0,
          "label": "Liver/lipid",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        }
      ],
      "dominant": null,
      "dominant_label": null,
      "evidence_grade": "PUBLISHED_WEIGHTS_EUROPEAN_DISCOVERY_DESCRIPTIVE_ONLY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'"
        ],
        "verdict": "REPORT"
      },
      "unmeasured": [
        "rs1801282"
      ]
    },
    "recommendation": {
      "also_applied": [],
      "context": [],
      "inputs": {
        "age_at_diagnosis": 9.0,
        "autoantibodies": "negative",
        "bmi": null,
        "c_peptide": "unknown",
        "diabetes_duration_years": null,
        "family_history": "unknown"
      },
      "notes": [],
      "recommendation": {
        "basis": [],
        "design_choice": true,
        "id": "REPEAT_AUTOANTIBODIES",
        "text": "Confirm the negative islet autoantibody result (repeat the test): the type 1 genetic score is high, which sits uneasily with a negative result. 'High' here means the whole score interval is at or above 14.6, the published Table 1 row for the median T1D case; that threshold is a design choice of this skill, not a published cut-off."
      }
    },
    "run_label": "t1d_high_vcf",
    "synthetic_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "t1d": {
      "centile": {
        "basis": "UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)",
        "lower": 99.9,
        "text": "at or above the 99.9th population centile (the highest published point)",
        "upper": null
      },
      "evidence_grade": "PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)"
        ],
        "verdict": "REPORT"
      },
      "score": {
        "complete": false,
        "drdq": 3.63,
        "hi": 42.39,
        "known": 37.57,
        "lo": 35.69,
        "unmeasured": [
          "rs149663102",
          "rs371250843",
          "rs540653847",
          "rs559242105"
        ]
      }
    },
    "t1d_oram": {
      "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "published": {
        "auc_mody_vs_t1d": 0.87,
        "auc_t1d_vs_t2d": 0.88,
        "cutoff_t1d": 0.28,
        "cutoff_t2d": 0.234,
        "n_mody": 805,
        "n_t1d": 1963,
        "n_variants": 30,
        "n_wtccc": 3887
      },
      "quotes": {
        "auc_mody_vs_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "auc_t1d_vs_t2d": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "cutoff_t1d": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "cutoff_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "n_mody": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_variants": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "n_wtccc": "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
      },
      "score": {
        "bracket": null,
        "coverage": null,
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "n_expected": 30,
        "n_observed": 0,
        "reason": "NO_WEIGHTS_CURATED",
        "status": "WITHHELD"
      },
      "sources": {
        "oram_abstract": {
          "citation": "Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "26577414",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/26577414/"
        },
        "patel_abstract": {
          "citation": "Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "27207547",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/27207547/"
        }
      },
      "withheld": []
    },
    "unconfirmed": [
      "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
      "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
      "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
      "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
      "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.",
      "The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "oram_score": "WITHHELD",
    "partition_verdict": "REPORT",
    "recommendation": "REPEAT_AUTOANTIBODIES",
    "synthetic": true,
    "t1d_verdict": "REPORT"
  },
  "version": "0.1.0"
}
""", 't1d_high_vcf/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 't1d_high_vcf/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 't1d_low_vcf/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_t1d_low.vcf",
  "input_sha256": "745af4df68b3f18b5b241f0c4da61b19cb3500145dff6395c2a337a9905d8394",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 133,
  "n_no_call": 0,
  "n_vcf_records_kept": 133,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "positions_verified": true,
  "strand_flipped_t1d": [],
  "t1d_call_status": {
    "ok": 63
  }
}
""", 't1d_low_vcf/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.</p>
<ul><li>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li><li>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>-5.58</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>-7.46 to -0.76</td></tr><tr><td>DR-DQ term</td><td>0.00</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>below the 70.2th population centile</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score status</td><td>WITHHELD</td></tr><tr><td>Reason</td><td>NO_WEIGHTS_CURATED</td></tr></table>
<p>Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.</p>
<ul><li>&quot;In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P &lt; 0.0001)&quot; (auc_t1d_vs_t2d)</li><li>&quot;The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).&quot; (auc_mody_vs_t1d)</li><li>&quot;A T1D GRS &gt;0.280 (&gt;50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).&quot; (cutoff_t1d)</li><li>&quot;A low T1D GRS (&lt;0.234, &lt;5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).&quot; (cutoff_t2d)</li></ul>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>3</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>4</td><td>yes</td><td>Definitive</td></tr></table>
<p>No variant matched an expert-panel record in the covered genes.</p>
<p>Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>24.0</td></tr><tr><td>bmi</td><td>31.0</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>7</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.</li><li>The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 't1d_low_vcf/report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.

- "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))
- "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Type 1 diabetes genetic risk score (GRS2)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)

| Item | Value |
|---|---|
| Score (measured part) | -5.58 |
| Interval (all unmeasured variants bounded) | -7.46 to -0.76 |
| DR-DQ term | 0.00 |
| Unmeasured or unusable variants | 4 |
| Population centile | below the 70.2th population centile |
| Centile basis | UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated) |
| Evidence grade | PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY |

Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.

## Type 1 diabetes genetic risk score, 30 variants (Oram 2016; Patel 2016)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

| Item | Value |
|---|---|
| Score status | WITHHELD |
| Reason | NO_WEIGHTS_CURATED |

Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants). Published T1D-centile cut-offs: above 0.280 (50th centile) indicates T1D, below 0.234 (5th centile) indicates T2D.

- "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)" (auc_t1d_vs_t2d)
- "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87)." (auc_mody_vs_t1d)
- "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity)." (cutoff_t1d)
- "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity)." (cutoff_t2d)

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 3 | yes | Definitive |
| HNF1A | GN017 v3.1 | 3 | yes | Definitive |
| HNF4A | GN085 v4.0 | 4 | yes | Definitive |

No variant matched an expert-panel record in the covered genes.

Variants in these genes with no expert-panel record: 9. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'

| Process | Weighted score | Interval | Share of maximum |
|---|---|---|---|
| Beta-cell | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Proinsulin | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Obesity | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Lipodystrophy | 0.00 | 0.00 to 4.21 | 0.00 to 0.07 |
| Liver/lipid | 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.

Descriptive only. The dominance rule (leader's lowest share above every other process's highest) is this skill's own choice, not a published ranking. A partitioned score is not a treatment indication.

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 24.0 |
| bmi | 31.0 |
| autoantibodies | negative |
| c_peptide | detectable |
| family_history | unknown |
| diabetes_duration_years | 7 |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.
- The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_low_vcf/reproducibility/checksums.sha256': """\
02550cb543ea177a1be32180482bece96c504a1e004ac445ea09403fdeacc9e8  report.md
b497d849e5f24d015ef49821e804ba30db08e2db98cca6e8b185f7ce4dc953a0  report.html
864862ce0a72cfaf5521aaca2d2c5b119ee219fb1a575c24b3d0ecec8ab2928b  result.json
e9a5300beb6db93090e1ae4cf08709a17683adf375b6c7e447533c6204618f79  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
f2392ac1f134d6be7ecfd339edc7d537a003220bb50621d90ae24210f80415b2  tables/partitioned_scores.tsv
""", 't1d_low_vcf/reproducibility/commands.sh': """\
#!/usr/bin/env bash
# Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="$(dirname "$SCRIPT_DIR")"
if [ -z "${CLAWBIO_ROOT:-}" ]; then
  for _start in "$SCRIPT_DIR" "$PWD"; do
    _dir="$_start"
    while [ "$_dir" != "/" ] && [ ! -d "$_dir/skills" ]; do _dir="$(dirname "$_dir")"; done
    if [ -d "$_dir/skills" ]; then CLAWBIO_ROOT="$_dir"; break; fi
  done
fi
CLAWBIO_ROOT="${CLAWBIO_ROOT:-}"
if [ ! -d "$CLAWBIO_ROOT/skills" ]; then
  echo "Cannot find the ClawBio checkout (CLAWBIO_ROOT=${CLAWBIO_ROOT:-unset})." >&2
  echo "Run this from inside a ClawBio clone, or set CLAWBIO_ROOT=/path/to/ClawBio." >&2
  exit 1
fi

ORIG_SUMS="$(mktemp)"
cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"

"${PYTHON:-python3}" "$CLAWBIO_ROOT/skills/diabetes-reclassifier/diabetes_reclassifier.py" \\
  --input \\
  "$CLAWBIO_ROOT/skills/diabetes-reclassifier/examples/synthetic_t1d_low.vcf" \\
  --output \\
  "$OUTPUT_DIR" \\
  --self-reported-ancestry \\
  EUR

echo "Verifying SHA-256 checksums of the regenerated outputs ..."
( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )
echo "OK: every output reproduced byte for byte"
""", 't1d_low_vcf/reproducibility/environment.yml': """\
name: clawbio-diabetes-reclassifier
channels:
  - conda-forge
dependencies:
  - python=3.12
  - pip
""", 't1d_low_vcf/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 0,
      "confidence": null,
      "method": "self_report",
      "notes": [
        "Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.",
        "Self-reported ancestry used as a stated fallback."
      ],
      "posterior": null,
      "superpop": "EUR"
    },
    "assay": {
      "reason_code": "VARIANT_LEVEL_EVIDENCE",
      "trace": [
        "input is a VCF (sequence data)"
      ],
      "verdict": "REPORT"
    },
    "fixtures": {
      "clinvar": "2026-12-06",
      "ensembl": "2026-12-06",
      "gnomad": "2026-12-06"
    },
    "monogenic": {
      "excluded_refuted_genes": [
        "APPL1",
        "BLK",
        "KLF11",
        "PAX4"
      ],
      "findings": [],
      "genes": [
        {
          "covered": true,
          "gene": "GCK",
          "records_in_gene": 3,
          "spec": {
            "id": "GN086",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF1A",
          "records_in_gene": 3,
          "spec": {
            "id": "GN017",
            "version": "3.1"
          },
          "validity": [
            "Definitive"
          ]
        },
        {
          "covered": true,
          "gene": "HNF4A",
          "records_in_gene": 4,
          "spec": {
            "id": "GN085",
            "version": "4.0"
          },
          "validity": [
            "Definitive"
          ]
        }
      ],
      "genes_without_specification": [],
      "notes": [],
      "reason_code": null,
      "status": "SCREENED",
      "unclassified_sites": 9
    },
    "partition": {
      "clusters": [
        {
          "hi": 0.0,
          "id": "beta_cell",
          "known": 0.0,
          "label": "Beta-cell",
          "lo": 0.0,
          "n_variants": 30,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "proinsulin",
          "known": 0.0,
          "label": "Proinsulin",
          "lo": 0.0,
          "n_variants": 7,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "obesity",
          "known": 0.0,
          "label": "Obesity",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        },
        {
          "hi": 4.213905,
          "id": "lipodystrophy",
          "known": 0.0,
          "label": "Lipodystrophy",
          "lo": 0.0,
          "n_variants": 20,
          "share_hi": 0.072939,
          "share_lo": 0.0
        },
        {
          "hi": 0.0,
          "id": "liver",
          "known": 0.0,
          "label": "Liver/lipid",
          "lo": 0.0,
          "n_variants": 5,
          "share_hi": 0.0,
          "share_lo": 0.0
        }
      ],
      "dominant": null,
      "dominant_label": null,
      "evidence_grade": "PUBLISHED_WEIGHTS_EUROPEAN_DISCOVERY_DESCRIPTIVE_ONLY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: loci chosen in DIAGRAMv3 'study populations of mostly European ancestry'"
        ],
        "verdict": "REPORT"
      },
      "unmeasured": [
        "rs1801282"
      ]
    },
    "recommendation": {
      "also_applied": [],
      "context": [
        {
          "claim": "obesity_not_exclusion",
          "quote": "highlighting the importance of considering a monogenic cause even when obesity may be present.",
          "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)",
          "verified": true
        }
      ],
      "inputs": {
        "age_at_diagnosis": 24.0,
        "autoantibodies": "negative",
        "bmi": 31.0,
        "c_peptide": "detectable",
        "diabetes_duration_years": 7,
        "family_history": "unknown"
      },
      "notes": [],
      "recommendation": {
        "basis": [
          {
            "claim": "no_autoantibodies",
            "quote": "Absence of islet autoantibodies, especially if checked at diagnosis.",
            "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)",
            "verified": true
          },
          {
            "claim": "preserved_c_peptide",
            "quote": "Preserved \\u03b2\\u2010cell function, with low insulin requirements and detectable C\\u2010peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)",
            "source": "ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)",
            "verified": true
          }
        ],
        "design_choice": false,
        "id": "CONFIRM_MODY_TESTING",
        "text": "Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario."
      }
    },
    "run_label": "t1d_low_vcf",
    "synthetic_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "t1d": {
      "centile": {
        "basis": "UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)",
        "lower": null,
        "text": "below the 70.2th population centile",
        "upper": 70.2
      },
      "evidence_grade": "PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY",
      "gate": {
        "reason_code": "DISCOVERY_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)"
        ],
        "verdict": "REPORT"
      },
      "score": {
        "complete": false,
        "drdq": 0.0,
        "hi": -0.76,
        "known": -5.58,
        "lo": -7.46,
        "unmeasured": [
          "rs149663102",
          "rs371250843",
          "rs540653847",
          "rs559242105"
        ]
      }
    },
    "t1d_oram": {
      "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "published": {
        "auc_mody_vs_t1d": 0.87,
        "auc_t1d_vs_t2d": 0.88,
        "cutoff_t1d": 0.28,
        "cutoff_t2d": 0.234,
        "n_mody": 805,
        "n_t1d": 1963,
        "n_variants": 30,
        "n_wtccc": 3887
      },
      "quotes": {
        "auc_mody_vs_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "auc_t1d_vs_t2d": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "cutoff_t1d": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "cutoff_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "n_mody": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_t1d": "The T1D-GRS was highly discriminative of proven maturity-onset diabetes of young (MODY) (n = 805) and T1D (n = 1,963) (receiver operating characteristic area under the curve 0.87).",
        "n_variants": "In the WTCCC, the T1D GRS, based on 30 T1D-associated risk variants, was highly discriminative of T1D and T2D (area under the curve [AUC] 0.88 [95% CI 0.87-0.89]; P < 0.0001)",
        "n_wtccc": "We first tested whether the scores could distinguish clinically defined T1D and T2D from the Wellcome Trust Case Control Consortium (WTCCC) (n = 3,887)."
      },
      "score": {
        "bracket": null,
        "coverage": null,
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "n_expected": 30,
        "n_observed": 0,
        "reason": "NO_WEIGHTS_CURATED",
        "status": "WITHHELD"
      },
      "sources": {
        "oram_abstract": {
          "citation": "Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "26577414",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/26577414/"
        },
        "patel_abstract": {
          "citation": "Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9.",
          "licence": "Readers may use this article as long as the work is properly cited, the use is educational and not for profit, and the work is not altered (the ADA licence line printed in the PubMed abstract record).",
          "pmid": "27207547",
          "retrieved": "2026-12-06",
          "url": "https://pubmed.ncbi.nlm.nih.gov/27207547/"
        }
      },
      "withheld": []
    },
    "unconfirmed": [
      "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
      "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
      "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
      "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
      "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted. The 30 weights could not be verified, so that score is withheld; whether the papers validated it in non-European cohorts was not checked.",
      "The Oram coverage threshold (27 of 30 variants) is a design choice of this skill, not a published rule.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "oram_score": "WITHHELD",
    "partition_verdict": "REPORT",
    "recommendation": "CONFIRM_MODY_TESTING",
    "synthetic": true,
    "t1d_verdict": "REPORT"
  },
  "version": "0.1.0"
}
""", 't1d_low_vcf/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 't1d_low_vcf/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
"""})
