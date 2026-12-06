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
  "input_sha256": "6740a7e31c22409eda454c8e09a14d8312f0211e150a3359248d50ef1e7e52ac",
  "kind": "array",
  "monogenic_build": null,
  "monogenic_notes": [
    "input is genotyping-array text, not sequence data"
  ],
  "n_calls_read": 171,
  "n_no_call": 0,
  "n_vcf_records_kept": 0,
  "notes": [],
  "partition_call_status": {
    "ambiguous_strand": 8,
    "ok": 53
  },
  "pgs_call_status": {
    "ambiguous_strand": 4,
    "ok": 45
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
<h2>Type 1 diabetes genetic risk score (PGS Catalog)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<h3>Score chosen</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>PGS Catalog score</td><td>PGS004174 (t1d_4), 49 variants, weights from the catalogue&#x27;s harmonised scoring file</td></tr><tr><td>Publication</td><td>Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520)</td></tr><tr><td>Development sample</td><td>EUR 100%; cohorts: not reported</td></tr><tr><td>Evaluation samples</td><td>EUR 100%; cohorts: UKB</td></tr><tr><td>Scoring file</td><td>GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz</td></tr></table>
<p>Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.</p>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)</li></ul>
<p>Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot; Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).</p>
<h3>Score and coverage</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Status</td><td>SCORED</td></tr><tr><td>Variants found of expected</td><td>45 of 49 (minimum 90%; coverage 0.918)</td></tr><tr><td>Score (sum of catalogue weight x allele count)</td><td>0.006</td></tr><tr><td>Interval (missing variants bounded)</td><td>-0.019 to 0.006</td></tr><tr><td>Missing, with reason</td><td>rs9267798 (ambiguous_strand); rs3806155 (ambiguous_strand); rs7903146 (ambiguous_strand); rs17592 (ambiguous_strand)</td></tr></table>
<p>Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.</p>
<p>Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper&#x27;s own scale. This is PGS004174 (t1d_4), a different score on the catalogue&#x27;s own weight scale (weight type: beta), so they are shown as published context and not applied.</p>
<table><tr><th>Catalogue evaluation (AUROC)</th><th>Ancestry of the sample set</th><th>Samples</th><th>Cohorts</th></tr><tr><td>0.71 (PPM020107)</td><td>European</td><td>45334</td><td>UKB</td></tr></table>
<p>The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.</p>
<h3>Candidates</h3>
<p>34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Development</th><th>Evaluation</th><th>Passes rules</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>no: DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>not reported</td><td>EUR 100%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr></table>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).</p>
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
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.</li><li>The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.</li><li>Whether an exome VCF contains the chosen score&#x27;s variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.</li><li>A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Type 1 diabetes genetic risk score (PGS Catalog)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

### Score chosen

| Item | Value |
|---|---|
| PGS Catalog score | PGS004174 (t1d_4), 49 variants, weights from the catalogue's harmonised scoring file |
| Publication | Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520) |
| Development sample | EUR 100%; cohorts: not reported |
| Evaluation samples | EUR 100%; cohorts: UKB |
| Scoring file | GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz |

Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)

Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details." Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).

### Score and coverage

| Item | Value |
|---|---|
| Status | SCORED |
| Variants found of expected | 45 of 49 (minimum 90%; coverage 0.918) |
| Score (sum of catalogue weight x allele count) | 0.006 |
| Interval (missing variants bounded) | -0.019 to 0.006 |
| Missing, with reason | rs9267798 (ambiguous_strand); rs3806155 (ambiguous_strand); rs7903146 (ambiguous_strand); rs17592 (ambiguous_strand) |

Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.

Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.

| Catalogue evaluation (AUROC) | Ancestry of the sample set | Samples | Cohorts |
|---|---|---|---|
| 0.71 (PPM020107) | European | 45334 | UKB |

The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.

### Candidates

34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.

| PGS ID | Name | Variants | HLA rows | MHC variants | Development | Evaluation | Passes rules |
|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: ALL_SCOREABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN |
| PGS000023 | AA_GRS | 7 | 0 | 5 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | no: DEVELOPED_IN_EUROPEAN |
| PGS000024 | GRS2 | 85 | 32 | 19 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN |
| PGS000833 | T1D | 66 | 0 | 0 | not reported | EUR 100% | no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS000869 | T1D_48 | 48 | 0 | 0 | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: ALL_SCOREABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: ALL_SCOREABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |

### Oram 2016 and Patel 2016 (published context)

The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).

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
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.
- The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.
- Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.
- A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'dtc_array/reproducibility/checksums.sha256': """\
f843038977fd76195876965f524da3abc81fa93066b2af9bbc6ec5ced530dc1f  report.md
0ba8d112c344ed5bcc29a0f0f18def347bbb11d4f70273a062493f251d0f8afd  report.html
5190710cc2b71da531ad0ee4f161b7cf6ac1e3e581b573e7e0f0a4487dad3d88  result.json
a35084ffa52b6f2a61d5b49569f5a5cbbfc3046834aef50b3b4167338bee160a  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
3571d12104e79d11c67775f239acca2353240b68bb38a79481c4edb3f8e3d9a7  tables/pgs_candidates.tsv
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
    "t1d_pgs": {
      "candidates": [
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "WTCCC"
          ],
          "eval_ancestry": {
            "AFR": 16.7,
            "EUR": 66.7,
            "MAE": 16.7
          },
          "eval_cohorts": [
            "P2ID",
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UKB",
            "WTCCC",
            "FDS"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION"
          ],
          "hla_rows": 8,
          "inspected": true,
          "mhc_snps": 0,
          "name": "GRS1",
          "passes": false,
          "pgs_id": "PGS000021",
          "publication": "Oram RA 2015 doi:10.2337/dc15-1111",
          "scoreable_rows": 25,
          "variants": 33
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 33.3,
            "AMR": 33.3,
            "EUR": 33.3
          },
          "eval_cohorts": [
            "UFDI"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 9,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_GRS",
          "passes": false,
          "pgs_id": "PGS000022",
          "publication": "Perry DJ 2018 doi:10.1038/s41598-018-22574-5",
          "scoreable_rows": 28,
          "variants": 37
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 25,
            "MAE": 25,
            "MAO": 25
          },
          "eval_cohorts": [
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UOF",
            "MGBB",
            "BioMe",
            "BBofA"
          ],
          "failed": [
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 5,
          "name": "AA_GRS",
          "passes": false,
          "pgs_id": "PGS000023",
          "publication": "Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727",
          "scoreable_rows": 7,
          "variants": 7
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 5.3,
            "AMR": 5.3,
            "EUR": 57.9,
            "MAE": 10.5,
            "MAO": 5.3,
            "NR": 15.8
          },
          "eval_cohorts": [
            "UKB",
            "TEDDY",
            "SEARCH",
            "MGBB",
            "BioMe"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 32,
          "inspected": true,
          "mhc_snps": 19,
          "name": "GRS2",
          "passes": false,
          "pgs_id": "PGS000024",
          "publication": "Sharp SA 2019 doi:10.2337/dc18-1785",
          "scoreable_rows": 51,
          "variants": 85
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D",
          "passes": false,
          "pgs_id": "PGS000833",
          "publication": "Aly DM 2021 doi:10.1038/s41588-021-00948-2",
          "scoreable_rows": 0,
          "variants": 66
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "NR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_48",
          "passes": false,
          "pgs_id": "PGS000869",
          "publication": "Aksit MA 2020 doi:10.1210/clinem/dgz102",
          "scoreable_rows": 48,
          "variants": 48
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "EAS": 20,
            "EUR": 40,
            "SAS": 20
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 22,
          "name": "GBE_HC648",
          "passes": false,
          "pgs_id": "PGS001296",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 334,
          "variants": 356
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 50,
            "SAS": 25
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "GBE_HC337",
          "passes": false,
          "pgs_id": "PGS001297",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 65,
          "variants": 69
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "HAS_AUROC"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 140,
          "name": "portability-PLR_250.1",
          "passes": false,
          "pgs_id": "PGS001817",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": 825,
          "variants": 825
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "portability-ldpred2_250.1",
          "passes": false,
          "pgs_id": "PGS002025",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": null,
          "variants": 106800
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB",
            "MGI"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D_under25",
          "passes": false,
          "pgs_id": "PGS003749",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 6612
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D",
          "passes": false,
          "pgs_id": "PGS003750",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 7835
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "dbslmm.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS003993",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 63182
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004009",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 4031
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004020",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 6682
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ldpred2.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004035",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56562
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004063",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004078",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004093",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004102",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 9,
          "name": "pt_clump.auto.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004117",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 131,
          "variants": 131
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "pt_clump_nested.CV.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004132",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 354,
          "variants": 354
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "sbayesr.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004147",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 45996
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "UKBB_EnsPGS.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004162",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 62645
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 32,
          "name": "t1d_1",
          "passes": true,
          "pgs_id": "PGS004171",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 520,
          "variants": 520
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 19,
          "name": "t1d_2",
          "passes": false,
          "pgs_id": "PGS004172",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 69,
          "variants": 70
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 29,
          "name": "t1d_3",
          "passes": true,
          "pgs_id": "PGS004173",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 295,
          "variants": 295
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 21,
          "name": "t1d_4",
          "passes": true,
          "pgs_id": "PGS004174",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 49,
          "variants": 49
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 31,
          "name": "t1d_5",
          "passes": false,
          "pgs_id": "PGS004175",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 314,
          "variants": 315
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "1000G"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "INTERVENE_MegaPRS_T1D",
          "passes": false,
          "pgs_id": "PGS004874",
          "publication": "Jermy B 2024 doi:10.1038/s41467-024-48938-2",
          "scoreable_rows": null,
          "variants": 56916
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_combined",
          "passes": false,
          "pgs_id": "PGS005398",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 645391
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_male",
          "passes": false,
          "pgs_id": "PGS005399",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 264227
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_female",
          "passes": false,
          "pgs_id": "PGS005400",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 128279
        },
        {
          "dev_ancestry": {
            "AFR": 3,
            "AMR": 5.1,
            "EAS": 1.2,
            "EUR": 88.1,
            "SAS": 2.7
          },
          "dev_cohorts": [
            "MCH_montreal"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "AMR": 10,
            "EAS": 10,
            "EUR": 30,
            "MAE": 10,
            "OTH": 10,
            "SAS": 10
          },
          "eval_cohorts": [
            "CHOP",
            "GRACE",
            "AllofUs",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "TA-PS",
          "passes": false,
          "pgs_id": "PGS012555",
          "publication": "Jumentier B 2026 doi:10.1007/s00125-026-06706-5",
          "scoreable_rows": null,
          "variants": 1116345
        }
      ],
      "cutoffs": {
        "applied": false,
        "quote": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "quote_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "reason": "The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.",
        "t1d": 0.28,
        "t2d": 0.234
      },
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "license": "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.",
      "oram_paper_weights": {
        "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
        "status": "NO_WEIGHTS_CURATED"
      },
      "percentile": {
        "available": false,
        "metrics": [],
        "reason": "The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution."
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
      "score": {
        "coverage": 0.918367,
        "found": [
          "rs6679677",
          "rs60153055",
          "rs1734406",
          "rs2540917",
          "rs7588635",
          "rs10803501",
          "rs74747509",
          "rs35009641",
          "rs11919078",
          "rs62308307",
          "rs6876017",
          "rs10077929",
          "rs116763857",
          "rs114869225",
          "rs3117583",
          "rs805294",
          "rs707929",
          "rs2471980",
          "rs9268577",
          "rs3129871",
          "rs9268633",
          "rs146733600",
          "rs660895",
          "rs9273363",
          "rs3129716",
          "rs9275334",
          "rs3892710",
          "rs9275614",
          "rs115018313",
          "rs3101942",
          "rs115469976",
          "rs118180725",
          "rs77136144",
          "rs7090530",
          "rs11257655",
          "rs4506565",
          "rs3842752",
          "rs45438191",
          "rs74067884",
          "rs75134507",
          "rs28438860",
          "rs62057184",
          "rs16962198",
          "rs8107847",
          "rs56168869"
        ],
        "hi": 0.006289,
        "known": 0.006289,
        "lo": -0.01908,
        "min_coverage": 0.9,
        "missing": [
          "rs9267798",
          "rs3806155",
          "rs7903146",
          "rs17592"
        ],
        "missing_reasons": {
          "rs17592": "ambiguous_strand",
          "rs3806155": "ambiguous_strand",
          "rs7903146": "ambiguous_strand",
          "rs9267798": "ambiguous_strand"
        },
        "n_expected": 49,
        "n_observed": 45,
        "reason": null,
        "status": "SCORED"
      },
      "score_meta": {
        "auroc": [
          {
            "ancestry": "European",
            "cohorts": [
              "UKB"
            ],
            "estimate": 0.71,
            "n": 45334,
            "phenotype": "Type 1 diabetes",
            "ppm": "PPM020107"
          }
        ],
        "dev_ancestry": {
          "EUR": 100
        },
        "dev_cohorts": [],
        "dev_n": 200000,
        "eval_ancestry": {
          "EUR": 100
        },
        "eval_cohorts": [
          "UKB"
        ],
        "files": {
          "GRCh37": {
            "sha256": "f457b34d424d1657e2db76be92d100a59cf29938b62846a431fcad8926e08ed6",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz"
          },
          "GRCh38": {
            "sha256": "09fab94d19e0bdafded2dd1a0a0d2f136ef12adfc3ea1e340e5f619bc4cc4028",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh38.txt.gz"
          }
        },
        "name": "t1d_4",
        "pgs_id": "PGS004174",
        "publication": {
          "PMID": 37468507,
          "date_publication": "2023-07-19",
          "doi": "10.1038/s41598-023-37580-5",
          "firstauthor": "Raben TG",
          "id": "PGP000520",
          "journal": "Sci Rep",
          "title": "Biobank-scale methods and projections for sparse polygenic prediction from machine learning."
        },
        "scoring_file_retrieved": "2026-12-06",
        "variants_number": 49,
        "weight_type": "beta"
      },
      "selection": {
        "chosen": "PGS004174",
        "n_scores": 34,
        "reason": "PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.",
        "retrieved": "2026-12-06",
        "rules": [
          {
            "design_choice": false,
            "id": "NOT_INSPECTED",
            "text": "The scoring file was read (at most 1,000 variants)."
          },
          {
            "design_choice": false,
            "id": "ALL_SCOREABLE",
            "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows)."
          },
          {
            "design_choice": true,
            "id": "TAGS_HLA_REGION",
            "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37)."
          },
          {
            "design_choice": false,
            "id": "HAS_AUROC",
            "text": "The catalogue reports at least one AUROC for the score."
          },
          {
            "design_choice": true,
            "id": "DEVELOPED_IN_EUROPEAN",
            "text": "The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry)."
          }
        ],
        "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
        "table": [
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION"
            ],
            "id": "PGS000021",
            "name": "GRS1",
            "passes": false,
            "variants_number": 33
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000022",
            "name": "T1D_GRS",
            "passes": false,
            "variants_number": 37
          },
          {
            "failed": [
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000023",
            "name": "AA_GRS",
            "passes": false,
            "variants_number": 7
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000024",
            "name": "GRS2",
            "passes": false,
            "variants_number": 85
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000833",
            "name": "T1D",
            "passes": false,
            "variants_number": 66
          },
          {
            "failed": [
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000869",
            "name": "T1D_48",
            "passes": false,
            "variants_number": 48
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001296",
            "name": "GBE_HC648",
            "passes": false,
            "variants_number": 356
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001297",
            "name": "GBE_HC337",
            "passes": false,
            "variants_number": 69
          },
          {
            "failed": [
              "HAS_AUROC"
            ],
            "id": "PGS001817",
            "name": "portability-PLR_250.1",
            "passes": false,
            "variants_number": 825
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS002025",
            "name": "portability-ldpred2_250.1",
            "passes": false,
            "variants_number": 106800
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003749",
            "name": "ModelT1D_under25",
            "passes": false,
            "variants_number": 6612
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003750",
            "name": "ModelT1D",
            "passes": false,
            "variants_number": 7835
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003993",
            "name": "dbslmm.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 63182
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004009",
            "name": "lassosum.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 4031
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004020",
            "name": "lassosum.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 6682
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004035",
            "name": "ldpred2.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56562
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004063",
            "name": "megaprs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004078",
            "name": "megaprs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004093",
            "name": "prscs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004102",
            "name": "prscs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [],
            "id": "PGS004117",
            "name": "pt_clump.auto.GCST90013445.T1D",
            "passes": true,
            "variants_number": 131
          },
          {
            "failed": [],
            "id": "PGS004132",
            "name": "pt_clump_nested.CV.GCST90013445.T1D",
            "passes": true,
            "variants_number": 354
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004147",
            "name": "sbayesr.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 45996
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004162",
            "name": "UKBB_EnsPGS.GCST90013445.T1D",
            "passes": false,
            "variants_number": 62645
          },
          {
            "failed": [],
            "id": "PGS004171",
            "name": "t1d_1",
            "passes": true,
            "variants_number": 520
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004172",
            "name": "t1d_2",
            "passes": false,
            "variants_number": 70
          },
          {
            "failed": [],
            "id": "PGS004173",
            "name": "t1d_3",
            "passes": true,
            "variants_number": 295
          },
          {
            "failed": [],
            "id": "PGS004174",
            "name": "t1d_4",
            "passes": true,
            "variants_number": 49
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004175",
            "name": "t1d_5",
            "passes": false,
            "variants_number": 315
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004874",
            "name": "INTERVENE_MegaPRS_T1D",
            "passes": false,
            "variants_number": 56916
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005398",
            "name": "T1D_PRS_combined",
            "passes": false,
            "variants_number": 645391
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005399",
            "name": "T1D_PRS_male",
            "passes": false,
            "variants_number": 264227
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005400",
            "name": "T1D_PRS_female",
            "passes": false,
            "variants_number": 128279
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS012555",
            "name": "TA-PS",
            "passes": false,
            "variants_number": 1116345
          }
        ],
        "trait": {
          "id": "MONDO_0005147",
          "label": "type 1 diabetes mellitus"
        }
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
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
      "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
      "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
      "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "REFUSED",
    "partition_verdict": "REPORT",
    "pgs_score": "SCORED",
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
""", 'dtc_array/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	Oram RA 2015 doi:10.2337/dc15-1111	False	ALL_SCOREABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	ALL_SCOREABLE,TAGS_HLA_REGION,DEVELOPED_IN_EUROPEAN
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	False	DEVELOPED_IN_EUROPEAN
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	Sharp SA 2019 doi:10.2337/dc18-1785	False	ALL_SCOREABLE,DEVELOPED_IN_EUROPEAN
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	ALL_SCOREABLE,TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
""", 'gck_expert_panel_vcf/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_gck_variant.vcf",
  "input_sha256": "7f8d2d91533889d6d6038ec5d79d9ffc08b18c94ffc70c3f287f284b1cadc224",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 181,
  "n_no_call": 0,
  "n_vcf_records_kept": 181,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "pgs_call_status": {
    "ok": 49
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
<h2>Type 1 diabetes genetic risk score (PGS Catalog)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<h3>Score chosen</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>PGS Catalog score</td><td>PGS004174 (t1d_4), 49 variants, weights from the catalogue&#x27;s harmonised scoring file</td></tr><tr><td>Publication</td><td>Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520)</td></tr><tr><td>Development sample</td><td>EUR 100%; cohorts: not reported</td></tr><tr><td>Evaluation samples</td><td>EUR 100%; cohorts: UKB</td></tr><tr><td>Scoring file</td><td>GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz</td></tr></table>
<p>Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.</p>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)</li></ul>
<p>Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot; Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).</p>
<h3>Score and coverage</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Status</td><td>SCORED</td></tr><tr><td>Variants found of expected</td><td>49 of 49 (minimum 90%; coverage 1.000)</td></tr><tr><td>Score (sum of catalogue weight x allele count)</td><td>-0.002</td></tr><tr><td>Interval (missing variants bounded)</td><td>-0.002 to -0.002</td></tr></table>
<p>Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.</p>
<p>Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper&#x27;s own scale. This is PGS004174 (t1d_4), a different score on the catalogue&#x27;s own weight scale (weight type: beta), so they are shown as published context and not applied.</p>
<table><tr><th>Catalogue evaluation (AUROC)</th><th>Ancestry of the sample set</th><th>Samples</th><th>Cohorts</th></tr><tr><td>0.71 (PPM020107)</td><td>European</td><td>45334</td><td>UKB</td></tr></table>
<p>The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.</p>
<h3>Candidates</h3>
<p>34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Development</th><th>Evaluation</th><th>Passes rules</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>no: DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>not reported</td><td>EUR 100%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr></table>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).</p>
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
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.</li><li>The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.</li><li>Whether an exome VCF contains the chosen score&#x27;s variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.</li><li>A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Type 1 diabetes genetic risk score (PGS Catalog)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

### Score chosen

| Item | Value |
|---|---|
| PGS Catalog score | PGS004174 (t1d_4), 49 variants, weights from the catalogue's harmonised scoring file |
| Publication | Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520) |
| Development sample | EUR 100%; cohorts: not reported |
| Evaluation samples | EUR 100%; cohorts: UKB |
| Scoring file | GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz |

Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)

Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details." Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).

### Score and coverage

| Item | Value |
|---|---|
| Status | SCORED |
| Variants found of expected | 49 of 49 (minimum 90%; coverage 1.000) |
| Score (sum of catalogue weight x allele count) | -0.002 |
| Interval (missing variants bounded) | -0.002 to -0.002 |

Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.

Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.

| Catalogue evaluation (AUROC) | Ancestry of the sample set | Samples | Cohorts |
|---|---|---|---|
| 0.71 (PPM020107) | European | 45334 | UKB |

The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.

### Candidates

34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.

| PGS ID | Name | Variants | HLA rows | MHC variants | Development | Evaluation | Passes rules |
|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: ALL_SCOREABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN |
| PGS000023 | AA_GRS | 7 | 0 | 5 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | no: DEVELOPED_IN_EUROPEAN |
| PGS000024 | GRS2 | 85 | 32 | 19 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN |
| PGS000833 | T1D | 66 | 0 | 0 | not reported | EUR 100% | no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS000869 | T1D_48 | 48 | 0 | 0 | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: ALL_SCOREABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: ALL_SCOREABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |

### Oram 2016 and Patel 2016 (published context)

The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).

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
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.
- The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.
- Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.
- A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'gck_expert_panel_vcf/reproducibility/checksums.sha256': """\
32493d57cabd15e1ba4ab104fb3204d5428e1bb760ea2c6b65ff0cea53a059ec  report.md
3ff34de21015b2bcedaccc2fe31ac8ad013d89c9827e43ab291fd7cdd7419cf9  report.html
951b524020f79cd6845d0129c35df06f36a26e78dede2cbac5b2bd316e3097f2  result.json
c0df250bbce63c4c046e7c0d13dbddd0fd42436bdfc92fc37fee736e8b47a6fb  input_qc.json
419a55c03acffa6150b490c4395744cf4ce9bd6e77e9985e8656be1f78e7923e  tables/monogenic_findings.tsv
3571d12104e79d11c67775f239acca2353240b68bb38a79481c4edb3f8e3d9a7  tables/pgs_candidates.tsv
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
    "t1d_pgs": {
      "candidates": [
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "WTCCC"
          ],
          "eval_ancestry": {
            "AFR": 16.7,
            "EUR": 66.7,
            "MAE": 16.7
          },
          "eval_cohorts": [
            "P2ID",
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UKB",
            "WTCCC",
            "FDS"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION"
          ],
          "hla_rows": 8,
          "inspected": true,
          "mhc_snps": 0,
          "name": "GRS1",
          "passes": false,
          "pgs_id": "PGS000021",
          "publication": "Oram RA 2015 doi:10.2337/dc15-1111",
          "scoreable_rows": 25,
          "variants": 33
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 33.3,
            "AMR": 33.3,
            "EUR": 33.3
          },
          "eval_cohorts": [
            "UFDI"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 9,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_GRS",
          "passes": false,
          "pgs_id": "PGS000022",
          "publication": "Perry DJ 2018 doi:10.1038/s41598-018-22574-5",
          "scoreable_rows": 28,
          "variants": 37
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 25,
            "MAE": 25,
            "MAO": 25
          },
          "eval_cohorts": [
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UOF",
            "MGBB",
            "BioMe",
            "BBofA"
          ],
          "failed": [
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 5,
          "name": "AA_GRS",
          "passes": false,
          "pgs_id": "PGS000023",
          "publication": "Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727",
          "scoreable_rows": 7,
          "variants": 7
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 5.3,
            "AMR": 5.3,
            "EUR": 57.9,
            "MAE": 10.5,
            "MAO": 5.3,
            "NR": 15.8
          },
          "eval_cohorts": [
            "UKB",
            "TEDDY",
            "SEARCH",
            "MGBB",
            "BioMe"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 32,
          "inspected": true,
          "mhc_snps": 19,
          "name": "GRS2",
          "passes": false,
          "pgs_id": "PGS000024",
          "publication": "Sharp SA 2019 doi:10.2337/dc18-1785",
          "scoreable_rows": 51,
          "variants": 85
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D",
          "passes": false,
          "pgs_id": "PGS000833",
          "publication": "Aly DM 2021 doi:10.1038/s41588-021-00948-2",
          "scoreable_rows": 0,
          "variants": 66
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "NR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_48",
          "passes": false,
          "pgs_id": "PGS000869",
          "publication": "Aksit MA 2020 doi:10.1210/clinem/dgz102",
          "scoreable_rows": 48,
          "variants": 48
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "EAS": 20,
            "EUR": 40,
            "SAS": 20
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 22,
          "name": "GBE_HC648",
          "passes": false,
          "pgs_id": "PGS001296",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 334,
          "variants": 356
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 50,
            "SAS": 25
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "GBE_HC337",
          "passes": false,
          "pgs_id": "PGS001297",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 65,
          "variants": 69
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "HAS_AUROC"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 140,
          "name": "portability-PLR_250.1",
          "passes": false,
          "pgs_id": "PGS001817",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": 825,
          "variants": 825
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "portability-ldpred2_250.1",
          "passes": false,
          "pgs_id": "PGS002025",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": null,
          "variants": 106800
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB",
            "MGI"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D_under25",
          "passes": false,
          "pgs_id": "PGS003749",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 6612
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D",
          "passes": false,
          "pgs_id": "PGS003750",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 7835
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "dbslmm.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS003993",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 63182
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004009",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 4031
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004020",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 6682
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ldpred2.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004035",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56562
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004063",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004078",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004093",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004102",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 9,
          "name": "pt_clump.auto.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004117",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 131,
          "variants": 131
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "pt_clump_nested.CV.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004132",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 354,
          "variants": 354
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "sbayesr.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004147",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 45996
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "UKBB_EnsPGS.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004162",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 62645
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 32,
          "name": "t1d_1",
          "passes": true,
          "pgs_id": "PGS004171",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 520,
          "variants": 520
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 19,
          "name": "t1d_2",
          "passes": false,
          "pgs_id": "PGS004172",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 69,
          "variants": 70
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 29,
          "name": "t1d_3",
          "passes": true,
          "pgs_id": "PGS004173",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 295,
          "variants": 295
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 21,
          "name": "t1d_4",
          "passes": true,
          "pgs_id": "PGS004174",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 49,
          "variants": 49
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 31,
          "name": "t1d_5",
          "passes": false,
          "pgs_id": "PGS004175",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 314,
          "variants": 315
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "1000G"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "INTERVENE_MegaPRS_T1D",
          "passes": false,
          "pgs_id": "PGS004874",
          "publication": "Jermy B 2024 doi:10.1038/s41467-024-48938-2",
          "scoreable_rows": null,
          "variants": 56916
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_combined",
          "passes": false,
          "pgs_id": "PGS005398",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 645391
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_male",
          "passes": false,
          "pgs_id": "PGS005399",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 264227
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_female",
          "passes": false,
          "pgs_id": "PGS005400",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 128279
        },
        {
          "dev_ancestry": {
            "AFR": 3,
            "AMR": 5.1,
            "EAS": 1.2,
            "EUR": 88.1,
            "SAS": 2.7
          },
          "dev_cohorts": [
            "MCH_montreal"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "AMR": 10,
            "EAS": 10,
            "EUR": 30,
            "MAE": 10,
            "OTH": 10,
            "SAS": 10
          },
          "eval_cohorts": [
            "CHOP",
            "GRACE",
            "AllofUs",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "TA-PS",
          "passes": false,
          "pgs_id": "PGS012555",
          "publication": "Jumentier B 2026 doi:10.1007/s00125-026-06706-5",
          "scoreable_rows": null,
          "variants": 1116345
        }
      ],
      "cutoffs": {
        "applied": false,
        "quote": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "quote_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "reason": "The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.",
        "t1d": 0.28,
        "t2d": 0.234
      },
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "license": "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.",
      "oram_paper_weights": {
        "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
        "status": "NO_WEIGHTS_CURATED"
      },
      "percentile": {
        "available": false,
        "metrics": [],
        "reason": "The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution."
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
      "score": {
        "coverage": 1.0,
        "found": [
          "rs6679677",
          "rs60153055",
          "rs1734406",
          "rs2540917",
          "rs7588635",
          "rs10803501",
          "rs74747509",
          "rs35009641",
          "rs11919078",
          "rs62308307",
          "rs6876017",
          "rs10077929",
          "rs116763857",
          "rs114869225",
          "rs3117583",
          "rs805294",
          "rs707929",
          "rs2471980",
          "rs9267798",
          "rs3806155",
          "rs9268577",
          "rs3129871",
          "rs9268633",
          "rs146733600",
          "rs660895",
          "rs9273363",
          "rs3129716",
          "rs9275334",
          "rs3892710",
          "rs9275614",
          "rs115018313",
          "rs3101942",
          "rs115469976",
          "rs118180725",
          "rs77136144",
          "rs7090530",
          "rs11257655",
          "rs4506565",
          "rs7903146",
          "rs3842752",
          "rs45438191",
          "rs74067884",
          "rs75134507",
          "rs28438860",
          "rs17592",
          "rs62057184",
          "rs16962198",
          "rs8107847",
          "rs56168869"
        ],
        "hi": -0.001803,
        "known": -0.001803,
        "lo": -0.001803,
        "min_coverage": 0.9,
        "missing": [],
        "missing_reasons": {},
        "n_expected": 49,
        "n_observed": 49,
        "reason": null,
        "status": "SCORED"
      },
      "score_meta": {
        "auroc": [
          {
            "ancestry": "European",
            "cohorts": [
              "UKB"
            ],
            "estimate": 0.71,
            "n": 45334,
            "phenotype": "Type 1 diabetes",
            "ppm": "PPM020107"
          }
        ],
        "dev_ancestry": {
          "EUR": 100
        },
        "dev_cohorts": [],
        "dev_n": 200000,
        "eval_ancestry": {
          "EUR": 100
        },
        "eval_cohorts": [
          "UKB"
        ],
        "files": {
          "GRCh37": {
            "sha256": "f457b34d424d1657e2db76be92d100a59cf29938b62846a431fcad8926e08ed6",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz"
          },
          "GRCh38": {
            "sha256": "09fab94d19e0bdafded2dd1a0a0d2f136ef12adfc3ea1e340e5f619bc4cc4028",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh38.txt.gz"
          }
        },
        "name": "t1d_4",
        "pgs_id": "PGS004174",
        "publication": {
          "PMID": 37468507,
          "date_publication": "2023-07-19",
          "doi": "10.1038/s41598-023-37580-5",
          "firstauthor": "Raben TG",
          "id": "PGP000520",
          "journal": "Sci Rep",
          "title": "Biobank-scale methods and projections for sparse polygenic prediction from machine learning."
        },
        "scoring_file_retrieved": "2026-12-06",
        "variants_number": 49,
        "weight_type": "beta"
      },
      "selection": {
        "chosen": "PGS004174",
        "n_scores": 34,
        "reason": "PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.",
        "retrieved": "2026-12-06",
        "rules": [
          {
            "design_choice": false,
            "id": "NOT_INSPECTED",
            "text": "The scoring file was read (at most 1,000 variants)."
          },
          {
            "design_choice": false,
            "id": "ALL_SCOREABLE",
            "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows)."
          },
          {
            "design_choice": true,
            "id": "TAGS_HLA_REGION",
            "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37)."
          },
          {
            "design_choice": false,
            "id": "HAS_AUROC",
            "text": "The catalogue reports at least one AUROC for the score."
          },
          {
            "design_choice": true,
            "id": "DEVELOPED_IN_EUROPEAN",
            "text": "The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry)."
          }
        ],
        "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
        "table": [
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION"
            ],
            "id": "PGS000021",
            "name": "GRS1",
            "passes": false,
            "variants_number": 33
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000022",
            "name": "T1D_GRS",
            "passes": false,
            "variants_number": 37
          },
          {
            "failed": [
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000023",
            "name": "AA_GRS",
            "passes": false,
            "variants_number": 7
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000024",
            "name": "GRS2",
            "passes": false,
            "variants_number": 85
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000833",
            "name": "T1D",
            "passes": false,
            "variants_number": 66
          },
          {
            "failed": [
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000869",
            "name": "T1D_48",
            "passes": false,
            "variants_number": 48
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001296",
            "name": "GBE_HC648",
            "passes": false,
            "variants_number": 356
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001297",
            "name": "GBE_HC337",
            "passes": false,
            "variants_number": 69
          },
          {
            "failed": [
              "HAS_AUROC"
            ],
            "id": "PGS001817",
            "name": "portability-PLR_250.1",
            "passes": false,
            "variants_number": 825
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS002025",
            "name": "portability-ldpred2_250.1",
            "passes": false,
            "variants_number": 106800
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003749",
            "name": "ModelT1D_under25",
            "passes": false,
            "variants_number": 6612
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003750",
            "name": "ModelT1D",
            "passes": false,
            "variants_number": 7835
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003993",
            "name": "dbslmm.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 63182
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004009",
            "name": "lassosum.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 4031
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004020",
            "name": "lassosum.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 6682
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004035",
            "name": "ldpred2.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56562
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004063",
            "name": "megaprs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004078",
            "name": "megaprs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004093",
            "name": "prscs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004102",
            "name": "prscs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [],
            "id": "PGS004117",
            "name": "pt_clump.auto.GCST90013445.T1D",
            "passes": true,
            "variants_number": 131
          },
          {
            "failed": [],
            "id": "PGS004132",
            "name": "pt_clump_nested.CV.GCST90013445.T1D",
            "passes": true,
            "variants_number": 354
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004147",
            "name": "sbayesr.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 45996
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004162",
            "name": "UKBB_EnsPGS.GCST90013445.T1D",
            "passes": false,
            "variants_number": 62645
          },
          {
            "failed": [],
            "id": "PGS004171",
            "name": "t1d_1",
            "passes": true,
            "variants_number": 520
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004172",
            "name": "t1d_2",
            "passes": false,
            "variants_number": 70
          },
          {
            "failed": [],
            "id": "PGS004173",
            "name": "t1d_3",
            "passes": true,
            "variants_number": 295
          },
          {
            "failed": [],
            "id": "PGS004174",
            "name": "t1d_4",
            "passes": true,
            "variants_number": 49
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004175",
            "name": "t1d_5",
            "passes": false,
            "variants_number": 315
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004874",
            "name": "INTERVENE_MegaPRS_T1D",
            "passes": false,
            "variants_number": 56916
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005398",
            "name": "T1D_PRS_combined",
            "passes": false,
            "variants_number": 645391
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005399",
            "name": "T1D_PRS_male",
            "passes": false,
            "variants_number": 264227
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005400",
            "name": "T1D_PRS_female",
            "passes": false,
            "variants_number": 128279
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS012555",
            "name": "TA-PS",
            "passes": false,
            "variants_number": 1116345
          }
        ],
        "trait": {
          "id": "MONDO_0005147",
          "label": "type 1 diabetes mellitus"
        }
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
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
      "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
      "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
      "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "partition_verdict": "REPORT",
    "pgs_score": "SCORED",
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
""", 'gck_expert_panel_vcf/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	Oram RA 2015 doi:10.2337/dc15-1111	False	ALL_SCOREABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	ALL_SCOREABLE,TAGS_HLA_REGION,DEVELOPED_IN_EUROPEAN
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	False	DEVELOPED_IN_EUROPEAN
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	Sharp SA 2019 doi:10.2337/dc18-1785	False	ALL_SCOREABLE,DEVELOPED_IN_EUROPEAN
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	ALL_SCOREABLE,TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
""", 'non_european_abstains/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_t1d_high.vcf",
  "input_sha256": "55d07b43517836ce11808e0d68eca8d8c5d986503030be69eae3df14a4e5f446",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 180,
  "n_no_call": 0,
  "n_vcf_records_kept": 180,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "pgs_call_status": {
    "ok": 49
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
<h2>Type 1 diabetes genetic risk score (PGS Catalog)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_VALIDATION. ancestry AFR from self_report; these scores were validated in European cohorts; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;; no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access</p>
<h3>Score chosen</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>PGS Catalog score</td><td>PGS004174 (t1d_4), 49 variants, weights from the catalogue&#x27;s harmonised scoring file</td></tr><tr><td>Publication</td><td>Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520)</td></tr><tr><td>Development sample</td><td>EUR 100%; cohorts: not reported</td></tr><tr><td>Evaluation samples</td><td>EUR 100%; cohorts: UKB</td></tr><tr><td>Scoring file</td><td>GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz</td></tr></table>
<p>Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.</p>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)</li></ul>
<p>Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot; Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).</p>
<h3>Score and coverage</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Status</td><td>ABSTAIN</td></tr><tr><td>Variants found of expected</td><td>49 of 49 (minimum 90%; coverage 1.000)</td></tr></table>
<p>Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.</p>
<p>Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper&#x27;s own scale. This is PGS004174 (t1d_4), a different score on the catalogue&#x27;s own weight scale (weight type: beta), so they are shown as published context and not applied.</p>
<table><tr><th>Catalogue evaluation (AUROC)</th><th>Ancestry of the sample set</th><th>Samples</th><th>Cohorts</th></tr><tr><td>0.71 (PPM020107)</td><td>European</td><td>45334</td><td>UKB</td></tr></table>
<p>The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.</p>
<h3>Candidates</h3>
<p>34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Development</th><th>Evaluation</th><th>Passes rules</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>no: DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>not reported</td><td>EUR 100%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr></table>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).</p>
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
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.</li><li>The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.</li><li>Whether an exome VCF contains the chosen score&#x27;s variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.</li><li>A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Type 1 diabetes genetic risk score (PGS Catalog)

Abstained: no score is shown. Reason: FAR_FROM_VALIDATION. ancestry AFR from self_report; these scores were validated in European cohorts; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."; no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access

### Score chosen

| Item | Value |
|---|---|
| PGS Catalog score | PGS004174 (t1d_4), 49 variants, weights from the catalogue's harmonised scoring file |
| Publication | Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520) |
| Development sample | EUR 100%; cohorts: not reported |
| Evaluation samples | EUR 100%; cohorts: UKB |
| Scoring file | GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz |

Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)

Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details." Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).

### Score and coverage

| Item | Value |
|---|---|
| Status | ABSTAIN |
| Variants found of expected | 49 of 49 (minimum 90%; coverage 1.000) |

Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.

Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.

| Catalogue evaluation (AUROC) | Ancestry of the sample set | Samples | Cohorts |
|---|---|---|---|
| 0.71 (PPM020107) | European | 45334 | UKB |

The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.

### Candidates

34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.

| PGS ID | Name | Variants | HLA rows | MHC variants | Development | Evaluation | Passes rules |
|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: ALL_SCOREABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN |
| PGS000023 | AA_GRS | 7 | 0 | 5 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | no: DEVELOPED_IN_EUROPEAN |
| PGS000024 | GRS2 | 85 | 32 | 19 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN |
| PGS000833 | T1D | 66 | 0 | 0 | not reported | EUR 100% | no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS000869 | T1D_48 | 48 | 0 | 0 | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: ALL_SCOREABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: ALL_SCOREABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |

### Oram 2016 and Patel 2016 (published context)

The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).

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
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.
- The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.
- Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.
- A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'non_european_abstains/reproducibility/checksums.sha256': """\
ed4f3de693c7fac0ea833bb0e299686343d02a2a7cfbf83dc9f31dbe1b9ae941  report.md
415c1fcd5656bbbc49b47cd1cb95dabfd42c8f5377a115a5d1098427279a3558  report.html
8fefe4e11a5a1defacb24e1e907e874212a506e912189a4335e56a6670b0f786  result.json
75de34812a5ed3b4353051339e701e747c1731c03cc760cfd7d4a3fc51390b86  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
3571d12104e79d11c67775f239acca2353240b68bb38a79481c4edb3f8e3d9a7  tables/pgs_candidates.tsv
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
    "t1d_pgs": {
      "candidates": [
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "WTCCC"
          ],
          "eval_ancestry": {
            "AFR": 16.7,
            "EUR": 66.7,
            "MAE": 16.7
          },
          "eval_cohorts": [
            "P2ID",
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UKB",
            "WTCCC",
            "FDS"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION"
          ],
          "hla_rows": 8,
          "inspected": true,
          "mhc_snps": 0,
          "name": "GRS1",
          "passes": false,
          "pgs_id": "PGS000021",
          "publication": "Oram RA 2015 doi:10.2337/dc15-1111",
          "scoreable_rows": 25,
          "variants": 33
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 33.3,
            "AMR": 33.3,
            "EUR": 33.3
          },
          "eval_cohorts": [
            "UFDI"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 9,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_GRS",
          "passes": false,
          "pgs_id": "PGS000022",
          "publication": "Perry DJ 2018 doi:10.1038/s41598-018-22574-5",
          "scoreable_rows": 28,
          "variants": 37
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 25,
            "MAE": 25,
            "MAO": 25
          },
          "eval_cohorts": [
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UOF",
            "MGBB",
            "BioMe",
            "BBofA"
          ],
          "failed": [
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 5,
          "name": "AA_GRS",
          "passes": false,
          "pgs_id": "PGS000023",
          "publication": "Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727",
          "scoreable_rows": 7,
          "variants": 7
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 5.3,
            "AMR": 5.3,
            "EUR": 57.9,
            "MAE": 10.5,
            "MAO": 5.3,
            "NR": 15.8
          },
          "eval_cohorts": [
            "UKB",
            "TEDDY",
            "SEARCH",
            "MGBB",
            "BioMe"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 32,
          "inspected": true,
          "mhc_snps": 19,
          "name": "GRS2",
          "passes": false,
          "pgs_id": "PGS000024",
          "publication": "Sharp SA 2019 doi:10.2337/dc18-1785",
          "scoreable_rows": 51,
          "variants": 85
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D",
          "passes": false,
          "pgs_id": "PGS000833",
          "publication": "Aly DM 2021 doi:10.1038/s41588-021-00948-2",
          "scoreable_rows": 0,
          "variants": 66
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "NR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_48",
          "passes": false,
          "pgs_id": "PGS000869",
          "publication": "Aksit MA 2020 doi:10.1210/clinem/dgz102",
          "scoreable_rows": 48,
          "variants": 48
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "EAS": 20,
            "EUR": 40,
            "SAS": 20
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 22,
          "name": "GBE_HC648",
          "passes": false,
          "pgs_id": "PGS001296",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 334,
          "variants": 356
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 50,
            "SAS": 25
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "GBE_HC337",
          "passes": false,
          "pgs_id": "PGS001297",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 65,
          "variants": 69
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "HAS_AUROC"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 140,
          "name": "portability-PLR_250.1",
          "passes": false,
          "pgs_id": "PGS001817",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": 825,
          "variants": 825
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "portability-ldpred2_250.1",
          "passes": false,
          "pgs_id": "PGS002025",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": null,
          "variants": 106800
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB",
            "MGI"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D_under25",
          "passes": false,
          "pgs_id": "PGS003749",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 6612
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D",
          "passes": false,
          "pgs_id": "PGS003750",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 7835
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "dbslmm.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS003993",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 63182
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004009",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 4031
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004020",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 6682
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ldpred2.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004035",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56562
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004063",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004078",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004093",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004102",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 9,
          "name": "pt_clump.auto.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004117",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 131,
          "variants": 131
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "pt_clump_nested.CV.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004132",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 354,
          "variants": 354
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "sbayesr.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004147",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 45996
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "UKBB_EnsPGS.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004162",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 62645
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 32,
          "name": "t1d_1",
          "passes": true,
          "pgs_id": "PGS004171",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 520,
          "variants": 520
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 19,
          "name": "t1d_2",
          "passes": false,
          "pgs_id": "PGS004172",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 69,
          "variants": 70
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 29,
          "name": "t1d_3",
          "passes": true,
          "pgs_id": "PGS004173",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 295,
          "variants": 295
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 21,
          "name": "t1d_4",
          "passes": true,
          "pgs_id": "PGS004174",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 49,
          "variants": 49
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 31,
          "name": "t1d_5",
          "passes": false,
          "pgs_id": "PGS004175",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 314,
          "variants": 315
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "1000G"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "INTERVENE_MegaPRS_T1D",
          "passes": false,
          "pgs_id": "PGS004874",
          "publication": "Jermy B 2024 doi:10.1038/s41467-024-48938-2",
          "scoreable_rows": null,
          "variants": 56916
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_combined",
          "passes": false,
          "pgs_id": "PGS005398",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 645391
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_male",
          "passes": false,
          "pgs_id": "PGS005399",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 264227
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_female",
          "passes": false,
          "pgs_id": "PGS005400",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 128279
        },
        {
          "dev_ancestry": {
            "AFR": 3,
            "AMR": 5.1,
            "EAS": 1.2,
            "EUR": 88.1,
            "SAS": 2.7
          },
          "dev_cohorts": [
            "MCH_montreal"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "AMR": 10,
            "EAS": 10,
            "EUR": 30,
            "MAE": 10,
            "OTH": 10,
            "SAS": 10
          },
          "eval_cohorts": [
            "CHOP",
            "GRACE",
            "AllofUs",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "TA-PS",
          "passes": false,
          "pgs_id": "PGS012555",
          "publication": "Jumentier B 2026 doi:10.1007/s00125-026-06706-5",
          "scoreable_rows": null,
          "variants": 1116345
        }
      ],
      "cutoffs": {
        "applied": false,
        "quote": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "quote_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "reason": "The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.",
        "t1d": 0.28,
        "t2d": 0.234
      },
      "gate": {
        "reason_code": "FAR_FROM_VALIDATION",
        "trace": [
          "ancestry AFR from self_report",
          "these scores were validated in European cohorts; verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\"",
          "no verified statement supports use in AFR; the full texts, which could describe other cohorts, are not open access"
        ],
        "verdict": "ABSTAIN"
      },
      "license": "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.",
      "oram_paper_weights": {
        "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
        "status": "NO_WEIGHTS_CURATED"
      },
      "percentile": {
        "available": false,
        "metrics": [],
        "reason": "The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution."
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
      "score": {
        "coverage": 1.0,
        "found": [
          "rs6679677",
          "rs60153055",
          "rs1734406",
          "rs2540917",
          "rs7588635",
          "rs10803501",
          "rs74747509",
          "rs35009641",
          "rs11919078",
          "rs62308307",
          "rs6876017",
          "rs10077929",
          "rs116763857",
          "rs114869225",
          "rs3117583",
          "rs805294",
          "rs707929",
          "rs2471980",
          "rs9267798",
          "rs3806155",
          "rs9268577",
          "rs3129871",
          "rs9268633",
          "rs146733600",
          "rs660895",
          "rs9273363",
          "rs3129716",
          "rs9275334",
          "rs3892710",
          "rs9275614",
          "rs115018313",
          "rs3101942",
          "rs115469976",
          "rs118180725",
          "rs77136144",
          "rs7090530",
          "rs11257655",
          "rs4506565",
          "rs7903146",
          "rs3842752",
          "rs45438191",
          "rs74067884",
          "rs75134507",
          "rs28438860",
          "rs17592",
          "rs62057184",
          "rs16962198",
          "rs8107847",
          "rs56168869"
        ],
        "hi": null,
        "known": null,
        "lo": null,
        "min_coverage": 0.9,
        "missing": [],
        "missing_reasons": {},
        "n_expected": 49,
        "n_observed": 49,
        "reason": "FAR_FROM_VALIDATION",
        "status": "ABSTAIN"
      },
      "score_meta": {
        "auroc": [
          {
            "ancestry": "European",
            "cohorts": [
              "UKB"
            ],
            "estimate": 0.71,
            "n": 45334,
            "phenotype": "Type 1 diabetes",
            "ppm": "PPM020107"
          }
        ],
        "dev_ancestry": {
          "EUR": 100
        },
        "dev_cohorts": [],
        "dev_n": 200000,
        "eval_ancestry": {
          "EUR": 100
        },
        "eval_cohorts": [
          "UKB"
        ],
        "files": {
          "GRCh37": {
            "sha256": "f457b34d424d1657e2db76be92d100a59cf29938b62846a431fcad8926e08ed6",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz"
          },
          "GRCh38": {
            "sha256": "09fab94d19e0bdafded2dd1a0a0d2f136ef12adfc3ea1e340e5f619bc4cc4028",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh38.txt.gz"
          }
        },
        "name": "t1d_4",
        "pgs_id": "PGS004174",
        "publication": {
          "PMID": 37468507,
          "date_publication": "2023-07-19",
          "doi": "10.1038/s41598-023-37580-5",
          "firstauthor": "Raben TG",
          "id": "PGP000520",
          "journal": "Sci Rep",
          "title": "Biobank-scale methods and projections for sparse polygenic prediction from machine learning."
        },
        "scoring_file_retrieved": "2026-12-06",
        "variants_number": 49,
        "weight_type": "beta"
      },
      "selection": {
        "chosen": "PGS004174",
        "n_scores": 34,
        "reason": "PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.",
        "retrieved": "2026-12-06",
        "rules": [
          {
            "design_choice": false,
            "id": "NOT_INSPECTED",
            "text": "The scoring file was read (at most 1,000 variants)."
          },
          {
            "design_choice": false,
            "id": "ALL_SCOREABLE",
            "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows)."
          },
          {
            "design_choice": true,
            "id": "TAGS_HLA_REGION",
            "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37)."
          },
          {
            "design_choice": false,
            "id": "HAS_AUROC",
            "text": "The catalogue reports at least one AUROC for the score."
          },
          {
            "design_choice": true,
            "id": "DEVELOPED_IN_EUROPEAN",
            "text": "The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry)."
          }
        ],
        "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
        "table": [
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION"
            ],
            "id": "PGS000021",
            "name": "GRS1",
            "passes": false,
            "variants_number": 33
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000022",
            "name": "T1D_GRS",
            "passes": false,
            "variants_number": 37
          },
          {
            "failed": [
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000023",
            "name": "AA_GRS",
            "passes": false,
            "variants_number": 7
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000024",
            "name": "GRS2",
            "passes": false,
            "variants_number": 85
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000833",
            "name": "T1D",
            "passes": false,
            "variants_number": 66
          },
          {
            "failed": [
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000869",
            "name": "T1D_48",
            "passes": false,
            "variants_number": 48
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001296",
            "name": "GBE_HC648",
            "passes": false,
            "variants_number": 356
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001297",
            "name": "GBE_HC337",
            "passes": false,
            "variants_number": 69
          },
          {
            "failed": [
              "HAS_AUROC"
            ],
            "id": "PGS001817",
            "name": "portability-PLR_250.1",
            "passes": false,
            "variants_number": 825
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS002025",
            "name": "portability-ldpred2_250.1",
            "passes": false,
            "variants_number": 106800
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003749",
            "name": "ModelT1D_under25",
            "passes": false,
            "variants_number": 6612
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003750",
            "name": "ModelT1D",
            "passes": false,
            "variants_number": 7835
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003993",
            "name": "dbslmm.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 63182
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004009",
            "name": "lassosum.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 4031
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004020",
            "name": "lassosum.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 6682
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004035",
            "name": "ldpred2.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56562
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004063",
            "name": "megaprs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004078",
            "name": "megaprs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004093",
            "name": "prscs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004102",
            "name": "prscs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [],
            "id": "PGS004117",
            "name": "pt_clump.auto.GCST90013445.T1D",
            "passes": true,
            "variants_number": 131
          },
          {
            "failed": [],
            "id": "PGS004132",
            "name": "pt_clump_nested.CV.GCST90013445.T1D",
            "passes": true,
            "variants_number": 354
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004147",
            "name": "sbayesr.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 45996
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004162",
            "name": "UKBB_EnsPGS.GCST90013445.T1D",
            "passes": false,
            "variants_number": 62645
          },
          {
            "failed": [],
            "id": "PGS004171",
            "name": "t1d_1",
            "passes": true,
            "variants_number": 520
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004172",
            "name": "t1d_2",
            "passes": false,
            "variants_number": 70
          },
          {
            "failed": [],
            "id": "PGS004173",
            "name": "t1d_3",
            "passes": true,
            "variants_number": 295
          },
          {
            "failed": [],
            "id": "PGS004174",
            "name": "t1d_4",
            "passes": true,
            "variants_number": 49
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004175",
            "name": "t1d_5",
            "passes": false,
            "variants_number": 315
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004874",
            "name": "INTERVENE_MegaPRS_T1D",
            "passes": false,
            "variants_number": 56916
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005398",
            "name": "T1D_PRS_combined",
            "passes": false,
            "variants_number": 645391
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005399",
            "name": "T1D_PRS_male",
            "passes": false,
            "variants_number": 264227
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005400",
            "name": "T1D_PRS_female",
            "passes": false,
            "variants_number": 128279
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS012555",
            "name": "TA-PS",
            "passes": false,
            "variants_number": 1116345
          }
        ],
        "trait": {
          "id": "MONDO_0005147",
          "label": "type 1 diabetes mellitus"
        }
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
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
      "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
      "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
      "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "AFR",
    "monogenic_status": "SCREENED",
    "partition_verdict": "ABSTAIN",
    "pgs_score": "ABSTAIN",
    "recommendation": "NO_PRIORITY_TEST",
    "synthetic": true,
    "t1d_verdict": "ABSTAIN"
  },
  "version": "0.1.0"
}
""", 'non_european_abstains/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'non_european_abstains/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	Oram RA 2015 doi:10.2337/dc15-1111	False	ALL_SCOREABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	ALL_SCOREABLE,TAGS_HLA_REGION,DEVELOPED_IN_EUROPEAN
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	False	DEVELOPED_IN_EUROPEAN
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	Sharp SA 2019 doi:10.2337/dc18-1785	False	ALL_SCOREABLE,DEVELOPED_IN_EUROPEAN
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	ALL_SCOREABLE,TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
""", 'report.html': """\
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
  "input_sha256": "55d07b43517836ce11808e0d68eca8d8c5d986503030be69eae3df14a4e5f446",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 180,
  "n_no_call": 0,
  "n_vcf_records_kept": 180,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "pgs_call_status": {
    "ok": 49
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
<h2>Type 1 diabetes genetic risk score (PGS Catalog)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<h3>Score chosen</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>PGS Catalog score</td><td>PGS004174 (t1d_4), 49 variants, weights from the catalogue&#x27;s harmonised scoring file</td></tr><tr><td>Publication</td><td>Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520)</td></tr><tr><td>Development sample</td><td>EUR 100%; cohorts: not reported</td></tr><tr><td>Evaluation samples</td><td>EUR 100%; cohorts: UKB</td></tr><tr><td>Scoring file</td><td>GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz</td></tr></table>
<p>Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.</p>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)</li></ul>
<p>Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot; Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).</p>
<h3>Score and coverage</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Status</td><td>SCORED</td></tr><tr><td>Variants found of expected</td><td>49 of 49 (minimum 90%; coverage 1.000)</td></tr><tr><td>Score (sum of catalogue weight x allele count)</td><td>0.005</td></tr><tr><td>Interval (missing variants bounded)</td><td>0.005 to 0.005</td></tr></table>
<p>Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.</p>
<p>Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper&#x27;s own scale. This is PGS004174 (t1d_4), a different score on the catalogue&#x27;s own weight scale (weight type: beta), so they are shown as published context and not applied.</p>
<table><tr><th>Catalogue evaluation (AUROC)</th><th>Ancestry of the sample set</th><th>Samples</th><th>Cohorts</th></tr><tr><td>0.71 (PPM020107)</td><td>European</td><td>45334</td><td>UKB</td></tr></table>
<p>The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.</p>
<h3>Candidates</h3>
<p>34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Development</th><th>Evaluation</th><th>Passes rules</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>no: DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>not reported</td><td>EUR 100%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr></table>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).</p>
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
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.</li><li>The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.</li><li>Whether an exome VCF contains the chosen score&#x27;s variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.</li><li>A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Type 1 diabetes genetic risk score (PGS Catalog)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

### Score chosen

| Item | Value |
|---|---|
| PGS Catalog score | PGS004174 (t1d_4), 49 variants, weights from the catalogue's harmonised scoring file |
| Publication | Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520) |
| Development sample | EUR 100%; cohorts: not reported |
| Evaluation samples | EUR 100%; cohorts: UKB |
| Scoring file | GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz |

Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)

Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details." Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).

### Score and coverage

| Item | Value |
|---|---|
| Status | SCORED |
| Variants found of expected | 49 of 49 (minimum 90%; coverage 1.000) |
| Score (sum of catalogue weight x allele count) | 0.005 |
| Interval (missing variants bounded) | 0.005 to 0.005 |

Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.

Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.

| Catalogue evaluation (AUROC) | Ancestry of the sample set | Samples | Cohorts |
|---|---|---|---|
| 0.71 (PPM020107) | European | 45334 | UKB |

The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.

### Candidates

34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.

| PGS ID | Name | Variants | HLA rows | MHC variants | Development | Evaluation | Passes rules |
|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: ALL_SCOREABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN |
| PGS000023 | AA_GRS | 7 | 0 | 5 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | no: DEVELOPED_IN_EUROPEAN |
| PGS000024 | GRS2 | 85 | 32 | 19 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN |
| PGS000833 | T1D | 66 | 0 | 0 | not reported | EUR 100% | no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS000869 | T1D_48 | 48 | 0 | 0 | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: ALL_SCOREABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: ALL_SCOREABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |

### Oram 2016 and Patel 2016 (published context)

The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).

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
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.
- The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.
- Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.
- A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_high_vcf/reproducibility/checksums.sha256': """\
a13c97b9fd09d61cdbfef6fec94d0a263abee6aae1b237cec87868beafffff4c  report.md
86271634fe88dd2b890f56324f32b2062d7cb2ed15e1f7df130515a6eb313906  report.html
11c5028f4f057fc4871155efe3e848dbb77530011b8c5a760e51410432c23cc6  result.json
75de34812a5ed3b4353051339e701e747c1731c03cc760cfd7d4a3fc51390b86  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
3571d12104e79d11c67775f239acca2353240b68bb38a79481c4edb3f8e3d9a7  tables/pgs_candidates.tsv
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
    "t1d_pgs": {
      "candidates": [
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "WTCCC"
          ],
          "eval_ancestry": {
            "AFR": 16.7,
            "EUR": 66.7,
            "MAE": 16.7
          },
          "eval_cohorts": [
            "P2ID",
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UKB",
            "WTCCC",
            "FDS"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION"
          ],
          "hla_rows": 8,
          "inspected": true,
          "mhc_snps": 0,
          "name": "GRS1",
          "passes": false,
          "pgs_id": "PGS000021",
          "publication": "Oram RA 2015 doi:10.2337/dc15-1111",
          "scoreable_rows": 25,
          "variants": 33
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 33.3,
            "AMR": 33.3,
            "EUR": 33.3
          },
          "eval_cohorts": [
            "UFDI"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 9,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_GRS",
          "passes": false,
          "pgs_id": "PGS000022",
          "publication": "Perry DJ 2018 doi:10.1038/s41598-018-22574-5",
          "scoreable_rows": 28,
          "variants": 37
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 25,
            "MAE": 25,
            "MAO": 25
          },
          "eval_cohorts": [
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UOF",
            "MGBB",
            "BioMe",
            "BBofA"
          ],
          "failed": [
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 5,
          "name": "AA_GRS",
          "passes": false,
          "pgs_id": "PGS000023",
          "publication": "Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727",
          "scoreable_rows": 7,
          "variants": 7
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 5.3,
            "AMR": 5.3,
            "EUR": 57.9,
            "MAE": 10.5,
            "MAO": 5.3,
            "NR": 15.8
          },
          "eval_cohorts": [
            "UKB",
            "TEDDY",
            "SEARCH",
            "MGBB",
            "BioMe"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 32,
          "inspected": true,
          "mhc_snps": 19,
          "name": "GRS2",
          "passes": false,
          "pgs_id": "PGS000024",
          "publication": "Sharp SA 2019 doi:10.2337/dc18-1785",
          "scoreable_rows": 51,
          "variants": 85
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D",
          "passes": false,
          "pgs_id": "PGS000833",
          "publication": "Aly DM 2021 doi:10.1038/s41588-021-00948-2",
          "scoreable_rows": 0,
          "variants": 66
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "NR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_48",
          "passes": false,
          "pgs_id": "PGS000869",
          "publication": "Aksit MA 2020 doi:10.1210/clinem/dgz102",
          "scoreable_rows": 48,
          "variants": 48
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "EAS": 20,
            "EUR": 40,
            "SAS": 20
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 22,
          "name": "GBE_HC648",
          "passes": false,
          "pgs_id": "PGS001296",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 334,
          "variants": 356
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 50,
            "SAS": 25
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "GBE_HC337",
          "passes": false,
          "pgs_id": "PGS001297",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 65,
          "variants": 69
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "HAS_AUROC"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 140,
          "name": "portability-PLR_250.1",
          "passes": false,
          "pgs_id": "PGS001817",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": 825,
          "variants": 825
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "portability-ldpred2_250.1",
          "passes": false,
          "pgs_id": "PGS002025",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": null,
          "variants": 106800
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB",
            "MGI"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D_under25",
          "passes": false,
          "pgs_id": "PGS003749",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 6612
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D",
          "passes": false,
          "pgs_id": "PGS003750",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 7835
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "dbslmm.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS003993",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 63182
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004009",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 4031
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004020",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 6682
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ldpred2.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004035",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56562
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004063",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004078",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004093",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004102",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 9,
          "name": "pt_clump.auto.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004117",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 131,
          "variants": 131
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "pt_clump_nested.CV.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004132",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 354,
          "variants": 354
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "sbayesr.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004147",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 45996
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "UKBB_EnsPGS.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004162",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 62645
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 32,
          "name": "t1d_1",
          "passes": true,
          "pgs_id": "PGS004171",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 520,
          "variants": 520
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 19,
          "name": "t1d_2",
          "passes": false,
          "pgs_id": "PGS004172",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 69,
          "variants": 70
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 29,
          "name": "t1d_3",
          "passes": true,
          "pgs_id": "PGS004173",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 295,
          "variants": 295
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 21,
          "name": "t1d_4",
          "passes": true,
          "pgs_id": "PGS004174",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 49,
          "variants": 49
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 31,
          "name": "t1d_5",
          "passes": false,
          "pgs_id": "PGS004175",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 314,
          "variants": 315
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "1000G"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "INTERVENE_MegaPRS_T1D",
          "passes": false,
          "pgs_id": "PGS004874",
          "publication": "Jermy B 2024 doi:10.1038/s41467-024-48938-2",
          "scoreable_rows": null,
          "variants": 56916
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_combined",
          "passes": false,
          "pgs_id": "PGS005398",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 645391
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_male",
          "passes": false,
          "pgs_id": "PGS005399",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 264227
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_female",
          "passes": false,
          "pgs_id": "PGS005400",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 128279
        },
        {
          "dev_ancestry": {
            "AFR": 3,
            "AMR": 5.1,
            "EAS": 1.2,
            "EUR": 88.1,
            "SAS": 2.7
          },
          "dev_cohorts": [
            "MCH_montreal"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "AMR": 10,
            "EAS": 10,
            "EUR": 30,
            "MAE": 10,
            "OTH": 10,
            "SAS": 10
          },
          "eval_cohorts": [
            "CHOP",
            "GRACE",
            "AllofUs",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "TA-PS",
          "passes": false,
          "pgs_id": "PGS012555",
          "publication": "Jumentier B 2026 doi:10.1007/s00125-026-06706-5",
          "scoreable_rows": null,
          "variants": 1116345
        }
      ],
      "cutoffs": {
        "applied": false,
        "quote": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "quote_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "reason": "The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.",
        "t1d": 0.28,
        "t2d": 0.234
      },
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "license": "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.",
      "oram_paper_weights": {
        "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
        "status": "NO_WEIGHTS_CURATED"
      },
      "percentile": {
        "available": false,
        "metrics": [],
        "reason": "The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution."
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
      "score": {
        "coverage": 1.0,
        "found": [
          "rs6679677",
          "rs60153055",
          "rs1734406",
          "rs2540917",
          "rs7588635",
          "rs10803501",
          "rs74747509",
          "rs35009641",
          "rs11919078",
          "rs62308307",
          "rs6876017",
          "rs10077929",
          "rs116763857",
          "rs114869225",
          "rs3117583",
          "rs805294",
          "rs707929",
          "rs2471980",
          "rs9267798",
          "rs3806155",
          "rs9268577",
          "rs3129871",
          "rs9268633",
          "rs146733600",
          "rs660895",
          "rs9273363",
          "rs3129716",
          "rs9275334",
          "rs3892710",
          "rs9275614",
          "rs115018313",
          "rs3101942",
          "rs115469976",
          "rs118180725",
          "rs77136144",
          "rs7090530",
          "rs11257655",
          "rs4506565",
          "rs7903146",
          "rs3842752",
          "rs45438191",
          "rs74067884",
          "rs75134507",
          "rs28438860",
          "rs17592",
          "rs62057184",
          "rs16962198",
          "rs8107847",
          "rs56168869"
        ],
        "hi": 0.005186,
        "known": 0.005186,
        "lo": 0.005186,
        "min_coverage": 0.9,
        "missing": [],
        "missing_reasons": {},
        "n_expected": 49,
        "n_observed": 49,
        "reason": null,
        "status": "SCORED"
      },
      "score_meta": {
        "auroc": [
          {
            "ancestry": "European",
            "cohorts": [
              "UKB"
            ],
            "estimate": 0.71,
            "n": 45334,
            "phenotype": "Type 1 diabetes",
            "ppm": "PPM020107"
          }
        ],
        "dev_ancestry": {
          "EUR": 100
        },
        "dev_cohorts": [],
        "dev_n": 200000,
        "eval_ancestry": {
          "EUR": 100
        },
        "eval_cohorts": [
          "UKB"
        ],
        "files": {
          "GRCh37": {
            "sha256": "f457b34d424d1657e2db76be92d100a59cf29938b62846a431fcad8926e08ed6",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz"
          },
          "GRCh38": {
            "sha256": "09fab94d19e0bdafded2dd1a0a0d2f136ef12adfc3ea1e340e5f619bc4cc4028",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh38.txt.gz"
          }
        },
        "name": "t1d_4",
        "pgs_id": "PGS004174",
        "publication": {
          "PMID": 37468507,
          "date_publication": "2023-07-19",
          "doi": "10.1038/s41598-023-37580-5",
          "firstauthor": "Raben TG",
          "id": "PGP000520",
          "journal": "Sci Rep",
          "title": "Biobank-scale methods and projections for sparse polygenic prediction from machine learning."
        },
        "scoring_file_retrieved": "2026-12-06",
        "variants_number": 49,
        "weight_type": "beta"
      },
      "selection": {
        "chosen": "PGS004174",
        "n_scores": 34,
        "reason": "PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.",
        "retrieved": "2026-12-06",
        "rules": [
          {
            "design_choice": false,
            "id": "NOT_INSPECTED",
            "text": "The scoring file was read (at most 1,000 variants)."
          },
          {
            "design_choice": false,
            "id": "ALL_SCOREABLE",
            "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows)."
          },
          {
            "design_choice": true,
            "id": "TAGS_HLA_REGION",
            "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37)."
          },
          {
            "design_choice": false,
            "id": "HAS_AUROC",
            "text": "The catalogue reports at least one AUROC for the score."
          },
          {
            "design_choice": true,
            "id": "DEVELOPED_IN_EUROPEAN",
            "text": "The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry)."
          }
        ],
        "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
        "table": [
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION"
            ],
            "id": "PGS000021",
            "name": "GRS1",
            "passes": false,
            "variants_number": 33
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000022",
            "name": "T1D_GRS",
            "passes": false,
            "variants_number": 37
          },
          {
            "failed": [
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000023",
            "name": "AA_GRS",
            "passes": false,
            "variants_number": 7
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000024",
            "name": "GRS2",
            "passes": false,
            "variants_number": 85
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000833",
            "name": "T1D",
            "passes": false,
            "variants_number": 66
          },
          {
            "failed": [
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000869",
            "name": "T1D_48",
            "passes": false,
            "variants_number": 48
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001296",
            "name": "GBE_HC648",
            "passes": false,
            "variants_number": 356
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001297",
            "name": "GBE_HC337",
            "passes": false,
            "variants_number": 69
          },
          {
            "failed": [
              "HAS_AUROC"
            ],
            "id": "PGS001817",
            "name": "portability-PLR_250.1",
            "passes": false,
            "variants_number": 825
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS002025",
            "name": "portability-ldpred2_250.1",
            "passes": false,
            "variants_number": 106800
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003749",
            "name": "ModelT1D_under25",
            "passes": false,
            "variants_number": 6612
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003750",
            "name": "ModelT1D",
            "passes": false,
            "variants_number": 7835
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003993",
            "name": "dbslmm.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 63182
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004009",
            "name": "lassosum.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 4031
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004020",
            "name": "lassosum.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 6682
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004035",
            "name": "ldpred2.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56562
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004063",
            "name": "megaprs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004078",
            "name": "megaprs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004093",
            "name": "prscs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004102",
            "name": "prscs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [],
            "id": "PGS004117",
            "name": "pt_clump.auto.GCST90013445.T1D",
            "passes": true,
            "variants_number": 131
          },
          {
            "failed": [],
            "id": "PGS004132",
            "name": "pt_clump_nested.CV.GCST90013445.T1D",
            "passes": true,
            "variants_number": 354
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004147",
            "name": "sbayesr.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 45996
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004162",
            "name": "UKBB_EnsPGS.GCST90013445.T1D",
            "passes": false,
            "variants_number": 62645
          },
          {
            "failed": [],
            "id": "PGS004171",
            "name": "t1d_1",
            "passes": true,
            "variants_number": 520
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004172",
            "name": "t1d_2",
            "passes": false,
            "variants_number": 70
          },
          {
            "failed": [],
            "id": "PGS004173",
            "name": "t1d_3",
            "passes": true,
            "variants_number": 295
          },
          {
            "failed": [],
            "id": "PGS004174",
            "name": "t1d_4",
            "passes": true,
            "variants_number": 49
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004175",
            "name": "t1d_5",
            "passes": false,
            "variants_number": 315
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004874",
            "name": "INTERVENE_MegaPRS_T1D",
            "passes": false,
            "variants_number": 56916
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005398",
            "name": "T1D_PRS_combined",
            "passes": false,
            "variants_number": 645391
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005399",
            "name": "T1D_PRS_male",
            "passes": false,
            "variants_number": 264227
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005400",
            "name": "T1D_PRS_female",
            "passes": false,
            "variants_number": 128279
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS012555",
            "name": "TA-PS",
            "passes": false,
            "variants_number": 1116345
          }
        ],
        "trait": {
          "id": "MONDO_0005147",
          "label": "type 1 diabetes mellitus"
        }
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
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
      "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
      "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
      "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "partition_verdict": "REPORT",
    "pgs_score": "SCORED",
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
""", 't1d_high_vcf/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	Oram RA 2015 doi:10.2337/dc15-1111	False	ALL_SCOREABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	ALL_SCOREABLE,TAGS_HLA_REGION,DEVELOPED_IN_EUROPEAN
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	False	DEVELOPED_IN_EUROPEAN
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	Sharp SA 2019 doi:10.2337/dc18-1785	False	ALL_SCOREABLE,DEVELOPED_IN_EUROPEAN
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	ALL_SCOREABLE,TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
""", 't1d_low_vcf/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_t1d_low.vcf",
  "input_sha256": "b49d78537e667640cc906c532d11ce7ba8ac16db519698a405ac0b61e70e106f",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 180,
  "n_no_call": 0,
  "n_vcf_records_kept": 180,
  "notes": [],
  "partition_call_status": {
    "ok": 61
  },
  "pgs_call_status": {
    "ok": 49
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
<h2>Type 1 diabetes genetic risk score (PGS Catalog)</h2>
<p>Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): &quot;We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.&quot;</p>
<h3>Score chosen</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>PGS Catalog score</td><td>PGS004174 (t1d_4), 49 variants, weights from the catalogue&#x27;s harmonised scoring file</td></tr><tr><td>Publication</td><td>Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520)</td></tr><tr><td>Development sample</td><td>EUR 100%; cohorts: not reported</td></tr><tr><td>Evaluation samples</td><td>EUR 100%; cohorts: UKB</td></tr><tr><td>Scoring file</td><td>GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz</td></tr></table>
<p>Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.</p>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)</li></ul>
<p>Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot; Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).</p>
<h3>Score and coverage</h3>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Status</td><td>SCORED</td></tr><tr><td>Variants found of expected</td><td>49 of 49 (minimum 90%; coverage 1.000)</td></tr><tr><td>Score (sum of catalogue weight x allele count)</td><td>-0.002</td></tr><tr><td>Interval (missing variants bounded)</td><td>-0.002 to -0.002</td></tr></table>
<p>Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.</p>
<p>Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper&#x27;s own scale. This is PGS004174 (t1d_4), a different score on the catalogue&#x27;s own weight scale (weight type: beta), so they are shown as published context and not applied.</p>
<table><tr><th>Catalogue evaluation (AUROC)</th><th>Ancestry of the sample set</th><th>Samples</th><th>Cohorts</th></tr><tr><td>0.71 (PPM020107)</td><td>European</td><td>45334</td><td>UKB</td></tr></table>
<p>The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.</p>
<h3>Candidates</h3>
<p>34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Development</th><th>Evaluation</th><th>Passes rules</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>no: DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>not reported</td><td>EUR 100%</td><td>no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>EUR 100%</td><td>EUR 100%</td><td>no: ALL_SCOREABLE</td></tr></table>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).</p>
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
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.</li><li>The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.</li><li>Whether an exome VCF contains the chosen score&#x27;s variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.</li><li>A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Type 1 diabetes genetic risk score (PGS Catalog)

Ancestry check passed: the ancestry used matches the white European samples the verified source text describes. This is not a calibration claim. Reason: VALIDATION_MATCH. ancestry EUR from self_report; verified source text (Patel 2016 abstract): "We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes."

### Score chosen

| Item | Value |
|---|---|
| PGS Catalog score | PGS004174 (t1d_4), 49 variants, weights from the catalogue's harmonised scoring file |
| Publication | Raben TG 2023, Sci Rep, doi:10.1038/s41598-023-37580-5 (PGP000520) |
| Development sample | EUR 100%; cohorts: not reported |
| Evaluation samples | EUR 100%; cohorts: UKB |
| Scoring file | GRCh37 sha256 f457b34d424d1657..., retrieved 2026-12-06: https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz |

Why this one: PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- ALL_SCOREABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- DEVELOPED_IN_EUROPEAN: The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry). (design choice of this skill)

Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details." Trait: type 1 diabetes mellitus (MONDO_0005147). Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/ (retrieved 2026-12-06).

### Score and coverage

| Item | Value |
|---|---|
| Status | SCORED |
| Variants found of expected | 49 of 49 (minimum 90%; coverage 1.000) |
| Score (sum of catalogue weight x allele count) | -0.002 |
| Interval (missing variants bounded) | -0.002 to -0.002 |

Percentile: none. The PGS Catalog provides no reference distribution for this score, so no percentile is reported. The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution.

Published cut-offs (Oram 2016, PubMed abstract): 0.280 (50th T1D centile, indicates T1D) and 0.234 (5th T1D centile, indicates T2D). The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.

| Catalogue evaluation (AUROC) | Ancestry of the sample set | Samples | Cohorts |
|---|---|---|---|
| 0.71 (PPM020107) | European | 45334 | UKB |

The gate above is unchanged: only European ancestry passes. Catalogue evaluations that include other ancestries are shown for information and do not relax it.

### Candidates

34 type 1 diabetes scores are in the catalogue. Those with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score.

| PGS ID | Name | Variants | HLA rows | MHC variants | Development | Evaluation | Passes rules |
|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: ALL_SCOREABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: ALL_SCOREABLE, TAGS_HLA_REGION, DEVELOPED_IN_EUROPEAN |
| PGS000023 | AA_GRS | 7 | 0 | 5 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | no: DEVELOPED_IN_EUROPEAN |
| PGS000024 | GRS2 | 85 | 32 | 19 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | no: ALL_SCOREABLE, DEVELOPED_IN_EUROPEAN |
| PGS000833 | T1D | 66 | 0 | 0 | not reported | EUR 100% | no: ALL_SCOREABLE, TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS000869 | T1D_48 | 48 | 0 | 0 | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC, DEVELOPED_IN_EUROPEAN |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: ALL_SCOREABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: ALL_SCOREABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | EUR 100% | EUR 100% | no: ALL_SCOREABLE |

### Oram 2016 and Patel 2016 (published context)

The Oram weights are not curated from the paper: Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published discrimination (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants).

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
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.
- The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.
- Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.
- A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_low_vcf/reproducibility/checksums.sha256': """\
effd1051475005a3b6098172778050554b204d6fd3354f463a7a7c2c2ba9ab25  report.md
7d4f642911e9618fd602d7c9b823391e37644059f76914f1f147e98cf81f924f  report.html
92dc43821a2e27243795140588299d4990e765fb595755bb189b376b6301b8fa  result.json
2cc9fa829eb2248a7c7775e9fdb725ff8a560cb4aa1df2c6d30a3d01e9d4486a  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
3571d12104e79d11c67775f239acca2353240b68bb38a79481c4edb3f8e3d9a7  tables/pgs_candidates.tsv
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
    "t1d_pgs": {
      "candidates": [
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "WTCCC"
          ],
          "eval_ancestry": {
            "AFR": 16.7,
            "EUR": 66.7,
            "MAE": 16.7
          },
          "eval_cohorts": [
            "P2ID",
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UKB",
            "WTCCC",
            "FDS"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION"
          ],
          "hla_rows": 8,
          "inspected": true,
          "mhc_snps": 0,
          "name": "GRS1",
          "passes": false,
          "pgs_id": "PGS000021",
          "publication": "Oram RA 2015 doi:10.2337/dc15-1111",
          "scoreable_rows": 25,
          "variants": 33
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 33.3,
            "AMR": 33.3,
            "EUR": 33.3
          },
          "eval_cohorts": [
            "UFDI"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 9,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_GRS",
          "passes": false,
          "pgs_id": "PGS000022",
          "publication": "Perry DJ 2018 doi:10.1038/s41598-018-22574-5",
          "scoreable_rows": 28,
          "variants": 37
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 25,
            "MAE": 25,
            "MAO": 25
          },
          "eval_cohorts": [
            "SEARCH",
            "BDC",
            "CLEAR",
            "GoKinD",
            "NYCP",
            "T1DGC",
            "UAB",
            "UOF",
            "MGBB",
            "BioMe",
            "BBofA"
          ],
          "failed": [
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 5,
          "name": "AA_GRS",
          "passes": false,
          "pgs_id": "PGS000023",
          "publication": "Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727",
          "scoreable_rows": 7,
          "variants": 7
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "AFR": 5.3,
            "AMR": 5.3,
            "EUR": 57.9,
            "MAE": 10.5,
            "MAO": 5.3,
            "NR": 15.8
          },
          "eval_cohorts": [
            "UKB",
            "TEDDY",
            "SEARCH",
            "MGBB",
            "BioMe"
          ],
          "failed": [
            "ALL_SCOREABLE",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 32,
          "inspected": true,
          "mhc_snps": 19,
          "name": "GRS2",
          "passes": false,
          "pgs_id": "PGS000024",
          "publication": "Sharp SA 2019 doi:10.2337/dc18-1785",
          "scoreable_rows": 51,
          "variants": 85
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "ALL_SCOREABLE",
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D",
          "passes": false,
          "pgs_id": "PGS000833",
          "publication": "Aly DM 2021 doi:10.1038/s41588-021-00948-2",
          "scoreable_rows": 0,
          "variants": 66
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "NR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "TAGS_HLA_REGION",
            "HAS_AUROC",
            "DEVELOPED_IN_EUROPEAN"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 0,
          "name": "T1D_48",
          "passes": false,
          "pgs_id": "PGS000869",
          "publication": "Aksit MA 2020 doi:10.1210/clinem/dgz102",
          "scoreable_rows": 48,
          "variants": 48
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "EAS": 20,
            "EUR": 40,
            "SAS": 20
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 22,
          "name": "GBE_HC648",
          "passes": false,
          "pgs_id": "PGS001296",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 334,
          "variants": 356
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 25,
            "EUR": 50,
            "SAS": 25
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "GBE_HC337",
          "passes": false,
          "pgs_id": "PGS001297",
          "publication": "Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105",
          "scoreable_rows": 65,
          "variants": 69
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "HAS_AUROC"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 140,
          "name": "portability-PLR_250.1",
          "passes": false,
          "pgs_id": "PGS001817",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": 825,
          "variants": 825
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "AFR": 22.2,
            "EAS": 11.1,
            "EUR": 44.4,
            "GME": 11.1,
            "SAS": 11.1
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "portability-ldpred2_250.1",
          "passes": false,
          "pgs_id": "PGS002025",
          "publication": "Priv\\u00e9 F 2022 doi:10.1016/j.ajhg.2021.11.008",
          "scoreable_rows": null,
          "variants": 106800
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB",
            "MGI"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D_under25",
          "passes": false,
          "pgs_id": "PGS003749",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 6612
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ModelT1D",
          "passes": false,
          "pgs_id": "PGS003750",
          "publication": "Shoaib M 2023 doi:10.1002/gepi.22521",
          "scoreable_rows": null,
          "variants": 7835
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "dbslmm.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS003993",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 63182
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004009",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 4031
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "lassosum.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004020",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 6682
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "ldpred2.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004035",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56562
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004063",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "megaprs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004078",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 56288
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004093",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "prscs.CV.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004102",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 61651
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 9,
          "name": "pt_clump.auto.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004117",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 131,
          "variants": 131
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 14,
          "name": "pt_clump_nested.CV.GCST90013445.T1D",
          "passes": true,
          "pgs_id": "PGS004132",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": 354,
          "variants": 354
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "sbayesr.auto.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004147",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 45996
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "UKB"
          ],
          "eval_ancestry": {
            "EUR": 80,
            "SAS": 20
          },
          "eval_cohorts": [
            "EB",
            "FinnGen",
            "G&H",
            "HUNT",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "UKBB_EnsPGS.GCST90013445.T1D",
          "passes": false,
          "pgs_id": "PGS004162",
          "publication": "Monti R 2024 doi:10.1016/j.ajhg.2024.06.003",
          "scoreable_rows": null,
          "variants": 62645
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 32,
          "name": "t1d_1",
          "passes": true,
          "pgs_id": "PGS004171",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 520,
          "variants": 520
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 19,
          "name": "t1d_2",
          "passes": false,
          "pgs_id": "PGS004172",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 69,
          "variants": 70
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 29,
          "name": "t1d_3",
          "passes": true,
          "pgs_id": "PGS004173",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 295,
          "variants": 295
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 21,
          "name": "t1d_4",
          "passes": true,
          "pgs_id": "PGS004174",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 49,
          "variants": 49
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "UKB"
          ],
          "failed": [
            "ALL_SCOREABLE"
          ],
          "hla_rows": 0,
          "inspected": true,
          "mhc_snps": 31,
          "name": "t1d_5",
          "passes": false,
          "pgs_id": "PGS004175",
          "publication": "Raben TG 2023 doi:10.1038/s41598-023-37580-5",
          "scoreable_rows": 314,
          "variants": 315
        },
        {
          "dev_ancestry": {
            "EUR": 100
          },
          "dev_cohorts": [
            "1000G"
          ],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "INTERVENE_MegaPRS_T1D",
          "passes": false,
          "pgs_id": "PGS004874",
          "publication": "Jermy B 2024 doi:10.1038/s41467-024-48938-2",
          "scoreable_rows": null,
          "variants": 56916
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_combined",
          "passes": false,
          "pgs_id": "PGS005398",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 645391
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_male",
          "passes": false,
          "pgs_id": "PGS005399",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 264227
        },
        {
          "dev_ancestry": null,
          "dev_cohorts": [],
          "eval_ancestry": {
            "EUR": 100
          },
          "eval_cohorts": [
            "CHOP"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "T1D_PRS_female",
          "passes": false,
          "pgs_id": "PGS005400",
          "publication": "Qu HQ 2026 doi:10.1016/j.diabres.2026.113181",
          "scoreable_rows": null,
          "variants": 128279
        },
        {
          "dev_ancestry": {
            "AFR": 3,
            "AMR": 5.1,
            "EAS": 1.2,
            "EUR": 88.1,
            "SAS": 2.7
          },
          "dev_cohorts": [
            "MCH_montreal"
          ],
          "eval_ancestry": {
            "AFR": 20,
            "AMR": 10,
            "EAS": 10,
            "EUR": 30,
            "MAE": 10,
            "OTH": 10,
            "SAS": 10
          },
          "eval_cohorts": [
            "CHOP",
            "GRACE",
            "AllofUs",
            "UKB"
          ],
          "failed": [
            "NOT_INSPECTED"
          ],
          "hla_rows": null,
          "inspected": false,
          "mhc_snps": null,
          "name": "TA-PS",
          "passes": false,
          "pgs_id": "PGS012555",
          "publication": "Jumentier B 2026 doi:10.1007/s00125-026-06706-5",
          "scoreable_rows": null,
          "variants": 1116345
        }
      ],
      "cutoffs": {
        "applied": false,
        "quote": "A T1D GRS >0.280 (>50th centile in those with T1D) is indicative of T1D (50% sensitivity, 95% specificity).",
        "quote_t2d": "A low T1D GRS (<0.234, <5th centile T1D) is indicative of T2D (53% sensitivity, 95% specificity).",
        "reason": "The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is PGS004174 (t1d_4), a different score on the catalogue's own weight scale (weight type: beta), so they are shown as published context and not applied.",
        "t1d": 0.28,
        "t2d": 0.234
      },
      "gate": {
        "reason_code": "VALIDATION_MATCH",
        "trace": [
          "ancestry EUR from self_report",
          "verified source text (Patel 2016 abstract): \\"We then analyzed the T1D-GRS of 242 white European patients with neonatal diabetes (NDM) who had been tested for all known NDM genes.\\""
        ],
        "verdict": "REPORT"
      },
      "license": "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.",
      "oram_paper_weights": {
        "explanation": "Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.",
        "status": "NO_WEIGHTS_CURATED"
      },
      "percentile": {
        "available": false,
        "metrics": [],
        "reason": "The PGS Catalog holds no score distribution for PGS004174: its 1 performance records report only AUROC. The same holds for all 34 type 1 diabetes scores (175 records, retrieved 2026-12-06). No percentile is computed, because a percentile needs a reference distribution."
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
      "score": {
        "coverage": 1.0,
        "found": [
          "rs6679677",
          "rs60153055",
          "rs1734406",
          "rs2540917",
          "rs7588635",
          "rs10803501",
          "rs74747509",
          "rs35009641",
          "rs11919078",
          "rs62308307",
          "rs6876017",
          "rs10077929",
          "rs116763857",
          "rs114869225",
          "rs3117583",
          "rs805294",
          "rs707929",
          "rs2471980",
          "rs9267798",
          "rs3806155",
          "rs9268577",
          "rs3129871",
          "rs9268633",
          "rs146733600",
          "rs660895",
          "rs9273363",
          "rs3129716",
          "rs9275334",
          "rs3892710",
          "rs9275614",
          "rs115018313",
          "rs3101942",
          "rs115469976",
          "rs118180725",
          "rs77136144",
          "rs7090530",
          "rs11257655",
          "rs4506565",
          "rs7903146",
          "rs3842752",
          "rs45438191",
          "rs74067884",
          "rs75134507",
          "rs28438860",
          "rs17592",
          "rs62057184",
          "rs16962198",
          "rs8107847",
          "rs56168869"
        ],
        "hi": -0.001803,
        "known": -0.001803,
        "lo": -0.001803,
        "min_coverage": 0.9,
        "missing": [],
        "missing_reasons": {},
        "n_expected": 49,
        "n_observed": 49,
        "reason": null,
        "status": "SCORED"
      },
      "score_meta": {
        "auroc": [
          {
            "ancestry": "European",
            "cohorts": [
              "UKB"
            ],
            "estimate": 0.71,
            "n": 45334,
            "phenotype": "Type 1 diabetes",
            "ppm": "PPM020107"
          }
        ],
        "dev_ancestry": {
          "EUR": 100
        },
        "dev_cohorts": [],
        "dev_n": 200000,
        "eval_ancestry": {
          "EUR": 100
        },
        "eval_cohorts": [
          "UKB"
        ],
        "files": {
          "GRCh37": {
            "sha256": "f457b34d424d1657e2db76be92d100a59cf29938b62846a431fcad8926e08ed6",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh37.txt.gz"
          },
          "GRCh38": {
            "sha256": "09fab94d19e0bdafded2dd1a0a0d2f136ef12adfc3ea1e340e5f619bc4cc4028",
            "url": "https://ftp.ebi.ac.uk/pub/databases/spot/pgs/scores/PGS004174/ScoringFiles/Harmonized/PGS004174_hmPOS_GRCh38.txt.gz"
          }
        },
        "name": "t1d_4",
        "pgs_id": "PGS004174",
        "publication": {
          "PMID": 37468507,
          "date_publication": "2023-07-19",
          "doi": "10.1038/s41598-023-37580-5",
          "firstauthor": "Raben TG",
          "id": "PGP000520",
          "journal": "Sci Rep",
          "title": "Biobank-scale methods and projections for sparse polygenic prediction from machine learning."
        },
        "scoring_file_retrieved": "2026-12-06",
        "variants_number": 49,
        "weight_type": "beta"
      },
      "selection": {
        "chosen": "PGS004174",
        "n_scores": 34,
        "reason": "PGS004174 (t1d_4, 49 variants) has the fewest variants of the 5 scores that pass all five rules.",
        "retrieved": "2026-12-06",
        "rules": [
          {
            "design_choice": false,
            "id": "NOT_INSPECTED",
            "text": "The scoring file was read (at most 1,000 variants)."
          },
          {
            "design_choice": false,
            "id": "ALL_SCOREABLE",
            "text": "Every row is a single-nucleotide variant with an rsID and a harmonised position (no imputed HLA rows)."
          },
          {
            "design_choice": true,
            "id": "TAGS_HLA_REGION",
            "text": "At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37)."
          },
          {
            "design_choice": false,
            "id": "HAS_AUROC",
            "text": "The catalogue reports at least one AUROC for the score."
          },
          {
            "design_choice": true,
            "id": "DEVELOPED_IN_EUROPEAN",
            "text": "The catalogue reports at least 50% European development ancestry (the gate admits only European ancestry)."
          }
        ],
        "source": "PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/",
        "table": [
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION"
            ],
            "id": "PGS000021",
            "name": "GRS1",
            "passes": false,
            "variants_number": 33
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000022",
            "name": "T1D_GRS",
            "passes": false,
            "variants_number": 37
          },
          {
            "failed": [
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000023",
            "name": "AA_GRS",
            "passes": false,
            "variants_number": 7
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000024",
            "name": "GRS2",
            "passes": false,
            "variants_number": 85
          },
          {
            "failed": [
              "ALL_SCOREABLE",
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000833",
            "name": "T1D",
            "passes": false,
            "variants_number": 66
          },
          {
            "failed": [
              "TAGS_HLA_REGION",
              "HAS_AUROC",
              "DEVELOPED_IN_EUROPEAN"
            ],
            "id": "PGS000869",
            "name": "T1D_48",
            "passes": false,
            "variants_number": 48
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001296",
            "name": "GBE_HC648",
            "passes": false,
            "variants_number": 356
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS001297",
            "name": "GBE_HC337",
            "passes": false,
            "variants_number": 69
          },
          {
            "failed": [
              "HAS_AUROC"
            ],
            "id": "PGS001817",
            "name": "portability-PLR_250.1",
            "passes": false,
            "variants_number": 825
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS002025",
            "name": "portability-ldpred2_250.1",
            "passes": false,
            "variants_number": 106800
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003749",
            "name": "ModelT1D_under25",
            "passes": false,
            "variants_number": 6612
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003750",
            "name": "ModelT1D",
            "passes": false,
            "variants_number": 7835
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS003993",
            "name": "dbslmm.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 63182
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004009",
            "name": "lassosum.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 4031
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004020",
            "name": "lassosum.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 6682
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004035",
            "name": "ldpred2.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56562
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004063",
            "name": "megaprs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004078",
            "name": "megaprs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 56288
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004093",
            "name": "prscs.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004102",
            "name": "prscs.CV.GCST90013445.T1D",
            "passes": false,
            "variants_number": 61651
          },
          {
            "failed": [],
            "id": "PGS004117",
            "name": "pt_clump.auto.GCST90013445.T1D",
            "passes": true,
            "variants_number": 131
          },
          {
            "failed": [],
            "id": "PGS004132",
            "name": "pt_clump_nested.CV.GCST90013445.T1D",
            "passes": true,
            "variants_number": 354
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004147",
            "name": "sbayesr.auto.GCST90013445.T1D",
            "passes": false,
            "variants_number": 45996
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004162",
            "name": "UKBB_EnsPGS.GCST90013445.T1D",
            "passes": false,
            "variants_number": 62645
          },
          {
            "failed": [],
            "id": "PGS004171",
            "name": "t1d_1",
            "passes": true,
            "variants_number": 520
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004172",
            "name": "t1d_2",
            "passes": false,
            "variants_number": 70
          },
          {
            "failed": [],
            "id": "PGS004173",
            "name": "t1d_3",
            "passes": true,
            "variants_number": 295
          },
          {
            "failed": [],
            "id": "PGS004174",
            "name": "t1d_4",
            "passes": true,
            "variants_number": 49
          },
          {
            "failed": [
              "ALL_SCOREABLE"
            ],
            "id": "PGS004175",
            "name": "t1d_5",
            "passes": false,
            "variants_number": 315
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS004874",
            "name": "INTERVENE_MegaPRS_T1D",
            "passes": false,
            "variants_number": 56916
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005398",
            "name": "T1D_PRS_combined",
            "passes": false,
            "variants_number": 645391
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005399",
            "name": "T1D_PRS_male",
            "passes": false,
            "variants_number": 264227
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS005400",
            "name": "T1D_PRS_female",
            "passes": false,
            "variants_number": 128279
          },
          {
            "failed": [
              "NOT_INSPECTED"
            ],
            "id": "PGS012555",
            "name": "TA-PS",
            "passes": false,
            "variants_number": 1116345
          }
        ],
        "trait": {
          "id": "MONDO_0005147",
          "label": "type 1 diabetes mellitus"
        }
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
      "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
      "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
      "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
      "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
      "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance."
    ],
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "ancestry": "EUR",
    "monogenic_status": "SCREENED",
    "partition_verdict": "REPORT",
    "pgs_score": "SCORED",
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
""", 't1d_low_vcf/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	Oram RA 2015 doi:10.2337/dc15-1111	False	ALL_SCOREABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	ALL_SCOREABLE,TAGS_HLA_REGION,DEVELOPED_IN_EUROPEAN
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	False	DEVELOPED_IN_EUROPEAN
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	Sharp SA 2019 doi:10.2337/dc18-1785	False	ALL_SCOREABLE,DEVELOPED_IN_EUROPEAN
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	ALL_SCOREABLE,TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC,DEVELOPED_IN_EUROPEAN
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	ALL_SCOREABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	ALL_SCOREABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
"""})
