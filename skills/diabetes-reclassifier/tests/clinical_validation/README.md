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

The observed mismatches are reported as expected failures with field-level
details. Each test first checks that the differences are exactly the ones
documented. Any additional, changed, or resolved mismatch fails the test for
review. The tool was evaluated as shipped.

| Synthetic case | What matched | What differed from the author's expectation |
|---|---|---|
| GCK-MODY | Returned the pathogenic GCK expert-panel record and recommended accredited-lab confirmation. The report contained no treatment intensification. | No GCK-MODY diagnosis, prognosis, pregnancy-specific management statement, or cascade-testing offer. |
| HNF1A-MODY | Returned the pathogenic HNF1A expert-panel record and recommended accredited-lab confirmation. | No HNF1A-MODY diagnosis, sulfonylurea-sensitivity statement, supervised transition advice, or microvascular surveillance. |
| Type 1 | Reported high GRS2, no monogenic match, and no prioritised follow-up test. | No type 1 diagnosis or explicit statement that monogenic testing was unindicated. It ran the VCF monogenic screen. |
| Type 2 | Reported low GRS2, no monogenic match, and no prioritised follow-up test. | No type 2 diagnosis or explicit statement that monogenic testing was unindicated. It ran the VCF monogenic screen. |
| Qatari, ambiguous | Both polygenic gates abstained. The HNF1A site remained unclassified, with no diabetes diagnosis or treatment change. The tool suggested confirmatory molecular testing for MODY. | No accredited-lab referral, family segregation study, or explicit statement that regional frequency evidence was insufficient. |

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
