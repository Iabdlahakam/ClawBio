# Synthetic clinical validation

These five cases are author-supplied vignettes paired with artificial genotypes.
Each test records the author's clinical reasoning and hard-codes the expected
clinical output. Only the supported inputs under `clinical` and the ancestry
flag are passed to the tool. The rest of each vignette stays in its JSON file
as clinical context for the benchmark.

Run from the ClawBio root.

```sh
uv run pytest skills/diabetes-reclassifier/tests/test_dbr_clinical_validation.py -q -rx
```

At initial validation all cases had documented mismatches. After conditional
synthesis and triage were added, all five matched the author's benchmark using
conditional patterns and published context. These results do not establish
diagnostic performance or clinical utility. The test harness still records any
explicitly documented remaining mismatch as an expected failure. It fails if the
observed mismatch differs from that record.

| Synthetic case | Result after the change |
|---|---|
| GCK-MODY | Pathogenic GCK finding and accredited-lab confirmation. Conditional pattern and verified treatment, prognosis, pregnancy, and cascade-testing context. |
| HNF1A-MODY | Pathogenic HNF1A finding and accredited-lab confirmation. Conditional pattern and verified context on sulfonylurea sensitivity, specialist-supported transition and microvascular surveillance. No individual treatment direction. |
| Type 1 | Conditional type 1 pattern, high calibrated GRS2, and no monogenic screening by default. |
| Type 2 | Conditional type 2 pattern, low calibrated GRS2, and no monogenic screening by default. The original insulin-resistance findings are represented by the new clinical input flag. |
| Qatari, ambiguous | Both score gates abstain and the HNF1A finding stays unclassified. The report names accredited-lab confirmation, explains what family segregation can contribute, and explicitly flags insufficient regional frequency evidence. |

The common-diabetes fixtures use synthetic EUR ancestry because the author
did not specify ancestry and the high/low GRS2 verdicts require calibration.
The pathogenic exemplar alleles come from the pinned expert-panel ClinVar
fixture. [GCK p.Thr228Met](https://www.ncbi.nlm.nih.gov/clinvar/variation/16134/) ·
[HNF1A p.Arg272His](https://www.ncbi.nlm.nih.gov/clinvar/variation/14931/)

The Qatari case uses a synthetic alternate at the HNF1A coding site. This
exercises the unmatched-allele path in the pinned fixture. The missing external
evidence is a stipulation of the vignette. This benchmark measures how the
tool handles the case under its current gate and does not establish the
alternate's frequency, clinical classification, or prevalence.
