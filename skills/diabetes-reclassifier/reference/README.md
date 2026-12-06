# Diabetes reference database

Run from the ClawBio root to export the three curated tables and the regional
comparison as JSON and TSV.

```sh
uv run python skills/diabetes-reclassifier/dbr_reference.py --output /tmp/dbr-reference
```

Python consumers can call `dbr_reference.load_reference()`. The data are
independent of the patient scoring and recommendation workflow.

- `clinical_definitions` keeps guideline recommendations and study recruitment
  criteria in source-specific rows. The scope and comparison explain how the
  definitions differ.
- `reported_variants` contains the Qatar Biobank study's known and candidate
  variants, the Kuwait exome study's reported variants, the Emirati study's
  reported findings, and selected ClinVar and ClinGen Evidence Repository
  assertions. The Qatar paper's HGMD, QCI and ClinVar columns retain their
  original labels. The Kuwait and Emirati studies used ACMG/AMP, so their
  variants are outside the non-ACMG comparison. Cohort size and carrier count
  are distinct. Protein spellings and transcript labels follow each source.
- `genetic_risk_scores` includes reported scores and validation results from
  Qatar Biobank and Saudi Arabia alongside studies without Arab or Gulf
  validation documented in the curated sources. Performance is specific to the
  cohort, score and model shown. A documented regional evaluation can have
  limited performance.

Each evidence field retains its quote, URL, licence terms and retrieval date.
The source cells in table excerpts are shown in publication order, with pipes
marking cell boundaries and whitespace normalized. The loader checks each
excerpt's pinned hash and each claim's quote or column. Unreported and
unverified fields carry a reason. Underlying quotes remain subject to the
terms named in each record. The ADA Standards are linked here for context,
withheld from the tables because the article's terms restrict reproduction
and text mining. [ADA Standards and reuse terms](https://pmc.ncbi.nlm.nih.gov/articles/PMC12690183/#copyright-and-license-info)

The reclassification check compares regional calls to published, versioned
MDEP assessments for the same gene, rsID and protein change. Agreement means
the source and panel both support a monogenic association. Disagreement
means the panel classifies a disease-causing assertion differently. A
candidate screen is insufficient for that comparison. The output gives the
published criteria and rationale. Generic ACMG/AMP assessments and other
unresolved calls are withheld where the saved evidence cannot substantiate
criterion-level findings for the allele and disease. Refuted gene–disease
relationships are flagged at the gene level. [ACMG/AMP framework](https://pmc.ncbi.nlm.nih.gov/articles/PMC4544753/) · [ClinGen gene–disease validity](https://search.clinicalgenome.org/kb/conditions/MONDO%3A0015967)

ClawBio is a research and educational tool. It is not a medical device and does
not provide clinical diagnoses. Consult a healthcare professional before
making any medical decisions.
