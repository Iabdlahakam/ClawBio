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
<h2>Conditional clinical synthesis</h2>
<p>The findings do not support a single clinical synthesis.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<p>The type 1 genetic risk score is not scored from an array. Input verdict: UNSUPPORTED, reason ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE. input is genotyping-array text, which has no REF base; DR-DQ tag SNPs whose alleles overlap their own complement, so a homozygous call can read two ways: rs12527228, rs17843689, rs1794265, rs9275490; a missing or ambiguous DR-DQ tag makes the DR-DQ term unscoreable, so the score is not reported from an array even when the tags happen to resolve.</p>
<table><tr><th>DR-DQ tag SNP</th><th>Call status in this file</th></tr><tr><td>rs10947332</td><td>ok</td></tr><tr><td>rs117806464</td><td>ok</td></tr><tr><td>rs12527228</td><td>ok</td></tr><tr><td>rs1281935</td><td>ok</td></tr><tr><td>rs16822632</td><td>ok</td></tr><tr><td>rs17211699</td><td>ok</td></tr><tr><td>rs17843689</td><td>ambiguous_strand</td></tr><tr><td>rs1794265</td><td>ambiguous_strand</td></tr><tr><td>rs28746898</td><td>ok</td></tr><tr><td>rs62406889</td><td>ok</td></tr><tr><td>rs9273369</td><td>ok</td></tr><tr><td>rs9275490</td><td>ok</td></tr><tr><td>rs9405117</td><td>ok</td></tr><tr><td>rs9469200</td><td>ok</td></tr></table>
<p>UNSUPPORTED_INPUT ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE: The DR-DQ term needs all 14 HLA tag SNPs read; four of them cannot always be placed on a strand from an array call, so no type 1 score is reported from an array.</p>
<h2>Choice of the type 1 score: PGS Catalog comparison (provenance)</h2>
<p>Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).</p>
<p>34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot;</p>
<h3>Selection rules</h3>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.</li></ul>
<h3>Selection history</h3>
<ul><li>2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).</li><li>2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.</li></ul>
<h3>Candidates</h3>
<p>Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue&#x27;s own records and come from different cohorts and case definitions, so they are not strictly comparable.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Largest AUROC sample</th><th>AUROC in it</th><th>Development</th><th>Evaluation ancestry</th><th>Passes</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>374000</td><td>0.893</td><td>n=3852, EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>1447</td><td>0.8508</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>57643</td><td>0.817</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>yes</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>374000</td><td>0.921</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>yes</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>EUR 100%</td><td>no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>67425</td><td>0.65986</td><td>n=269704, EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: COVERABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>67425</td><td>0.7643</td><td>n=269704, EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: COVERABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>none</td><td>n/a</td><td>n=391124, EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>322349</td><td>0.656811</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>322349</td><td>0.665663</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr></table>
<h3>Gate by ancestry</h3>
<p>The gate is unchanged and its abstentions are documented here, not hidden. The catalogue&#x27;s evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.</p>
<table><tr><th>Ancestry</th><th>Gate verdict</th><th>Reason</th><th>Catalogue AUROC records (AUROC, n, cohort)</th></tr><tr><td>EUR</td><td>REPORT</td><td>DISCOVERY_MATCH</td><td>0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named</td></tr><tr><td>AMR</td><td>RAW_ONLY</td><td>DIRECTIONAL_ONLY</td><td>0.935, 412, SEARCH</td></tr><tr><td>AFR</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>0.851, 366, SEARCH</td></tr><tr><td>SAS</td><td>ABSTAIN</td><td>EVIDENCE_UNPUBLISHED</td><td>none</td></tr><tr><td>EAS</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr><tr><td>MID</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr></table>
<p>Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).</p>
<h3>Cross-check of the curated GRS2 weights against the catalogue file</h3>
<p>The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.</p>
<p>The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.</p>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).</p>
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
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>30.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>unknown</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Conditional clinical synthesis

The findings do not support a single clinical synthesis.

## Type 1 diabetes genetic risk score (GRS2)

Reported: the person's ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)

The type 1 genetic risk score is not scored from an array. Input verdict: UNSUPPORTED, reason ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE. input is genotyping-array text, which has no REF base; DR-DQ tag SNPs whose alleles overlap their own complement, so a homozygous call can read two ways: rs12527228, rs17843689, rs1794265, rs9275490; a missing or ambiguous DR-DQ tag makes the DR-DQ term unscoreable, so the score is not reported from an array even when the tags happen to resolve.

| DR-DQ tag SNP | Call status in this file |
|---|---|
| rs10947332 | ok |
| rs117806464 | ok |
| rs12527228 | ok |
| rs1281935 | ok |
| rs16822632 | ok |
| rs17211699 | ok |
| rs17843689 | ambiguous_strand |
| rs1794265 | ambiguous_strand |
| rs28746898 | ok |
| rs62406889 | ok |
| rs9273369 | ok |
| rs9275490 | ok |
| rs9405117 | ok |
| rs9469200 | ok |

UNSUPPORTED_INPUT ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE: The DR-DQ term needs all 14 HLA tag SNPs read; four of them cannot always be placed on a strand from an array call, so no type 1 score is reported from an array.

## Choice of the type 1 score: PGS Catalog comparison (provenance)

Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).

34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details."

### Selection rules

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.

### Selection history

- 2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.

### Candidates

Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable.

| PGS ID | Name | Variants | HLA rows | MHC variants | Largest AUROC sample | AUROC in it | Development | Evaluation ancestry | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | 374000 | 0.893 | n=3852, EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | 1447 | 0.8508 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000023 | AA_GRS | 7 | 0 | 5 | 57643 | 0.817 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | yes |
| PGS000024 | GRS2 | 85 | 32 | 19 | 374000 | 0.921 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | yes |
| PGS000833 | T1D | 66 | 0 | 0 | none | n/a | not reported | EUR 100% | no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC |
| PGS000869 | T1D_48 | 48 | 0 | 0 | none | n/a | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | 67425 | 0.65986 | n=269704, EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: COVERABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | 67425 | 0.7643 | n=269704, EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: COVERABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | none | n/a | n=391124, EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | 322349 | 0.656811 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | 322349 | 0.665663 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |

### Gate by ancestry

The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.

| Ancestry | Gate verdict | Reason | Catalogue AUROC records (AUROC, n, cohort) |
|---|---|---|---|
| EUR | REPORT | DISCOVERY_MATCH | 0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named |
| AMR | RAW_ONLY | DIRECTIONAL_ONLY | 0.935, 412, SEARCH |
| AFR | ABSTAIN | FAR_FROM_DISCOVERY | 0.851, 366, SEARCH |
| SAS | ABSTAIN | EVIDENCE_UNPUBLISHED | none |
| EAS | ABSTAIN | FAR_FROM_DISCOVERY | none |
| MID | ABSTAIN | FAR_FROM_DISCOVERY | none |

Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).

### Cross-check of the curated GRS2 weights against the catalogue file

The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.

The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Oram 2016 and Patel 2016 (published context)

Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).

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
| insulin_resistance_pattern | False |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.
- The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.
- The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.
- Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'dtc_array/reproducibility/checksums.sha256': """\
947981731f68d7575f6610c6a84e9437095af20021d5fd456dacfa7dd27a37e4  report.md
0c161af5acacf9ed59de6dd3aa2d56e3b97162bc7222def0d37b4b3ca37243c7  report.html
f85b006d5e45d6f7edfb825a96f2f57e08755054db1fcf600471705d7cf1d0de  result.json
035d3d37086c0f9a58dccd3fe44120688bff95538dd6ca6621224006132039a6  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
9d30713a7ae4e103a7597fd446830a02d885af797e7af94a65a37d69ea38d437  tables/pgs_candidates.tsv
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
""", 'dtc_array/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'dtc_array/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	20.404102	0.0	0.225436	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	9.925485	0.0	0.422827	5
Lipodystrophy	0.0	0.0	7.700984	0.0	0.133296	20
Liver/lipid	0.0	0.0	1.682952	0.0	0.083787	5
""", 'dtc_array/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	largest_auroc_sample	best_auroc_in_it	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	374000	0.893	Oram RA 2015 doi:10.2337/dc15-1111	False	COVERABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	1447	0.8508	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	COVERABLE,TAGS_HLA_REGION
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	57643	0.817	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	True	
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	374000	0.921	Sharp SA 2019 doi:10.2337/dc18-1785	True	
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	not inspected	not inspected	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	COVERABLE,TAGS_HLA_REGION,HAS_AUROC
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	not inspected	not inspected	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	67425	0.65986	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	67425	0.7643	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	119273	0.797	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	120028	0.64	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73363858	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73426579	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.7376236	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69175836	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71356686	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.70512558	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74220929	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74071767	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.65681081	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.66566349	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69901452	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71872811	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	not inspected	not inspected	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	2771	0.629	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1435	0.668	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1336	0.719	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	406390	0.857	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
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
<h2>Conditional clinical synthesis</h2>
<p>Findings are consistent with GCK-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.</p>
<p>Clinical context: “When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Treatment: “affected individuals do not generally require any treatment” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Prognosis: “this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Pregnancy: “except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>5.22</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>3.34 to 10.04</td></tr><tr><td>DR-DQ term</td><td>0.00</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>below the 70.2th population centile</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Choice of the type 1 score: PGS Catalog comparison (provenance)</h2>
<p>Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).</p>
<p>34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot;</p>
<h3>Selection rules</h3>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.</li></ul>
<h3>Selection history</h3>
<ul><li>2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).</li><li>2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.</li></ul>
<h3>Candidates</h3>
<p>Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue&#x27;s own records and come from different cohorts and case definitions, so they are not strictly comparable.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Largest AUROC sample</th><th>AUROC in it</th><th>Development</th><th>Evaluation ancestry</th><th>Passes</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>374000</td><td>0.893</td><td>n=3852, EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>1447</td><td>0.8508</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>57643</td><td>0.817</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>yes</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>374000</td><td>0.921</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>yes</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>EUR 100%</td><td>no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>67425</td><td>0.65986</td><td>n=269704, EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: COVERABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>67425</td><td>0.7643</td><td>n=269704, EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: COVERABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>none</td><td>n/a</td><td>n=391124, EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>322349</td><td>0.656811</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>322349</td><td>0.665663</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr></table>
<h3>Gate by ancestry</h3>
<p>The gate is unchanged and its abstentions are documented here, not hidden. The catalogue&#x27;s evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.</p>
<table><tr><th>Ancestry</th><th>Gate verdict</th><th>Reason</th><th>Catalogue AUROC records (AUROC, n, cohort)</th></tr><tr><td>EUR</td><td>REPORT</td><td>DISCOVERY_MATCH</td><td>0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named</td></tr><tr><td>AMR</td><td>RAW_ONLY</td><td>DIRECTIONAL_ONLY</td><td>0.935, 412, SEARCH</td></tr><tr><td>AFR</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>0.851, 366, SEARCH</td></tr><tr><td>SAS</td><td>ABSTAIN</td><td>EVIDENCE_UNPUBLISHED</td><td>none</td></tr><tr><td>EAS</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr><tr><td>MID</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr></table>
<p>Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).</p>
<h3>Cross-check of the curated GRS2 weights against the catalogue file</h3>
<p>The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.</p>
<p>The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.</p>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).</p>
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
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>14.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>parent_and_relatives</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Conditional clinical synthesis

Findings are consistent with GCK-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.

Clinical context: “When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Treatment: “affected individuals do not generally require any treatment” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Prognosis: “this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Pregnancy: “except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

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

## Choice of the type 1 score: PGS Catalog comparison (provenance)

Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).

34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details."

### Selection rules

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.

### Selection history

- 2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.

### Candidates

Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable.

| PGS ID | Name | Variants | HLA rows | MHC variants | Largest AUROC sample | AUROC in it | Development | Evaluation ancestry | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | 374000 | 0.893 | n=3852, EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | 1447 | 0.8508 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000023 | AA_GRS | 7 | 0 | 5 | 57643 | 0.817 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | yes |
| PGS000024 | GRS2 | 85 | 32 | 19 | 374000 | 0.921 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | yes |
| PGS000833 | T1D | 66 | 0 | 0 | none | n/a | not reported | EUR 100% | no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC |
| PGS000869 | T1D_48 | 48 | 0 | 0 | none | n/a | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | 67425 | 0.65986 | n=269704, EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: COVERABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | 67425 | 0.7643 | n=269704, EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: COVERABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | none | n/a | n=391124, EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | 322349 | 0.656811 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | 322349 | 0.665663 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |

### Gate by ancestry

The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.

| Ancestry | Gate verdict | Reason | Catalogue AUROC records (AUROC, n, cohort) |
|---|---|---|---|
| EUR | REPORT | DISCOVERY_MATCH | 0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named |
| AMR | RAW_ONLY | DIRECTIONAL_ONLY | 0.935, 412, SEARCH |
| AFR | ABSTAIN | FAR_FROM_DISCOVERY | 0.851, 366, SEARCH |
| SAS | ABSTAIN | EVIDENCE_UNPUBLISHED | none |
| EAS | ABSTAIN | FAR_FROM_DISCOVERY | none |
| MID | ABSTAIN | FAR_FROM_DISCOVERY | none |

Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).

### Cross-check of the curated GRS2 weights against the catalogue file

The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.

The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Oram 2016 and Patel 2016 (published context)

Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).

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
| insulin_resistance_pattern | False |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.
- The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.
- The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.
- Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'gck_expert_panel_vcf/reproducibility/checksums.sha256': """\
c7ca7ebc61171c904bb74a301e02e8f623c0f102da29522c552af741681812bb  report.md
857688fcd2165fcd0372e65dacbc48d2e870ed982dd7e10f74954797feb9d2fe  report.html
f5850e3fe6046ed56f4b7917dd31c9b22235229665ca1997a2f9a3269f92751a  result.json
a78790bb3e12a13d157a5a50e98376434868d32a2540ee1e94106720dcd26649  input_qc.json
419a55c03acffa6150b490c4395744cf4ce9bd6e77e9985e8656be1f78e7923e  tables/monogenic_findings.tsv
9d30713a7ae4e103a7597fd446830a02d885af797e7af94a65a37d69ea38d437  tables/pgs_candidates.tsv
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
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	largest_auroc_sample	best_auroc_in_it	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	374000	0.893	Oram RA 2015 doi:10.2337/dc15-1111	False	COVERABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	1447	0.8508	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	COVERABLE,TAGS_HLA_REGION
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	57643	0.817	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	True	
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	374000	0.921	Sharp SA 2019 doi:10.2337/dc18-1785	True	
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	not inspected	not inspected	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	COVERABLE,TAGS_HLA_REGION,HAS_AUROC
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	not inspected	not inspected	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	67425	0.65986	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	67425	0.7643	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	119273	0.797	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	120028	0.64	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73363858	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73426579	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.7376236	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69175836	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71356686	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.70512558	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74220929	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74071767	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.65681081	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.66566349	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69901452	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71872811	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	not inspected	not inspected	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	2771	0.629	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1435	0.668	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1336	0.719	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	406390	0.857	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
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
  "monogenic_build": null,
  "monogenic_notes": [
    "Monogenic testing is not indicated on these inputs: positive islet autoantibodies."
  ],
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
<p>The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.</p>
<h2>Conditional clinical synthesis</h2>
<p>The findings do not support a single clinical synthesis.</p>
<h3>What could clarify this abstention</h3>
<p>Review the clinical phenotype and existing laboratory results with the diabetes team.</p>
<p>Family segregation does not resolve polygenic score applicability.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: &#x27;possibly less so in Africans&#x27;; limitation to European cohorts</p>
<p>Abstained: no score is computed or shown.</p>
<h2>Choice of the type 1 score: PGS Catalog comparison (provenance)</h2>
<p>Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).</p>
<p>34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot;</p>
<h3>Selection rules</h3>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.</li></ul>
<h3>Selection history</h3>
<ul><li>2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).</li><li>2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.</li></ul>
<h3>Candidates</h3>
<p>Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue&#x27;s own records and come from different cohorts and case definitions, so they are not strictly comparable.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Largest AUROC sample</th><th>AUROC in it</th><th>Development</th><th>Evaluation ancestry</th><th>Passes</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>374000</td><td>0.893</td><td>n=3852, EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>1447</td><td>0.8508</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>57643</td><td>0.817</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>yes</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>374000</td><td>0.921</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>yes</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>EUR 100%</td><td>no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>67425</td><td>0.65986</td><td>n=269704, EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: COVERABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>67425</td><td>0.7643</td><td>n=269704, EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: COVERABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>none</td><td>n/a</td><td>n=391124, EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>322349</td><td>0.656811</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>322349</td><td>0.665663</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr></table>
<h3>Gate by ancestry</h3>
<p>The gate is unchanged and its abstentions are documented here, not hidden. The catalogue&#x27;s evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.</p>
<table><tr><th>Ancestry</th><th>Gate verdict</th><th>Reason</th><th>Catalogue AUROC records (AUROC, n, cohort)</th></tr><tr><td>EUR</td><td>REPORT</td><td>DISCOVERY_MATCH</td><td>0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named</td></tr><tr><td>AMR</td><td>RAW_ONLY</td><td>DIRECTIONAL_ONLY</td><td>0.935, 412, SEARCH</td></tr><tr><td>AFR</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>0.851, 366, SEARCH</td></tr><tr><td>SAS</td><td>ABSTAIN</td><td>EVIDENCE_UNPUBLISHED</td><td>none</td></tr><tr><td>EAS</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr><tr><td>MID</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr></table>
<p>Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).</p>
<h3>Cross-check of the curated GRS2 weights against the catalogue file</h3>
<p>The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.</p>
<p>The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.</p>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).</p>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: NOT_INDICATED (CLINICAL_TRIAGE).</p>
<p>Monogenic testing is not indicated on these inputs: positive islet autoantibodies.</p>
<p>No finding is not a negative result here: the screen did not look.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: loci and cluster weights come from mostly European data; no evidence for AFR</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>9.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>positive</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.

## Conditional clinical synthesis

The findings do not support a single clinical synthesis.

### What could clarify this abstention

Review the clinical phenotype and existing laboratory results with the diabetes team.

Family segregation does not resolve polygenic score applicability.

## Type 1 diabetes genetic risk score (GRS2)

Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry AFR from self_report; source: 'possibly less so in Africans'; limitation to European cohorts

Abstained: no score is computed or shown.

## Choice of the type 1 score: PGS Catalog comparison (provenance)

Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).

34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details."

### Selection rules

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.

### Selection history

- 2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.

### Candidates

Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable.

| PGS ID | Name | Variants | HLA rows | MHC variants | Largest AUROC sample | AUROC in it | Development | Evaluation ancestry | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | 374000 | 0.893 | n=3852, EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | 1447 | 0.8508 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000023 | AA_GRS | 7 | 0 | 5 | 57643 | 0.817 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | yes |
| PGS000024 | GRS2 | 85 | 32 | 19 | 374000 | 0.921 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | yes |
| PGS000833 | T1D | 66 | 0 | 0 | none | n/a | not reported | EUR 100% | no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC |
| PGS000869 | T1D_48 | 48 | 0 | 0 | none | n/a | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | 67425 | 0.65986 | n=269704, EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: COVERABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | 67425 | 0.7643 | n=269704, EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: COVERABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | none | n/a | n=391124, EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | 322349 | 0.656811 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | 322349 | 0.665663 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |

### Gate by ancestry

The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.

| Ancestry | Gate verdict | Reason | Catalogue AUROC records (AUROC, n, cohort) |
|---|---|---|---|
| EUR | REPORT | DISCOVERY_MATCH | 0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named |
| AMR | RAW_ONLY | DIRECTIONAL_ONLY | 0.935, 412, SEARCH |
| AFR | ABSTAIN | FAR_FROM_DISCOVERY | 0.851, 366, SEARCH |
| SAS | ABSTAIN | EVIDENCE_UNPUBLISHED | none |
| EAS | ABSTAIN | FAR_FROM_DISCOVERY | none |
| MID | ABSTAIN | FAR_FROM_DISCOVERY | none |

Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).

### Cross-check of the curated GRS2 weights against the catalogue file

The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.

The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Oram 2016 and Patel 2016 (published context)

Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: NOT_INDICATED (CLINICAL_TRIAGE).

Monogenic testing is not indicated on these inputs: positive islet autoantibodies.

No finding is not a negative result here: the screen did not look.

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
| insulin_resistance_pattern | False |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.
- The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.
- The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.
- Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'non_european_abstains/reproducibility/checksums.sha256': """\
2e45a3d7aae075e0d92f4dc6a5fbfc8c96a78957095c85e25ccdc9329288e6c1  report.md
f4508ceefbc7e2513142cc0cdfd7e7992342e8cacfb47db7ad91a77f0951f37c  report.html
89e740b4fffa9ded93e2926195540324302bf3b2cc7a7fefa5294a8d2f7ac611  result.json
98c973960dd3183692e3b619152b70cdf76a3a54eb0554a4f05086fdb2f93524  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
9d30713a7ae4e103a7597fd446830a02d885af797e7af94a65a37d69ea38d437  tables/pgs_candidates.tsv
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
""", 'non_european_abstains/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'non_european_abstains/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	largest_auroc_sample	best_auroc_in_it	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	374000	0.893	Oram RA 2015 doi:10.2337/dc15-1111	False	COVERABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	1447	0.8508	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	COVERABLE,TAGS_HLA_REGION
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	57643	0.817	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	True	
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	374000	0.921	Sharp SA 2019 doi:10.2337/dc18-1785	True	
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	not inspected	not inspected	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	COVERABLE,TAGS_HLA_REGION,HAS_AUROC
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	not inspected	not inspected	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	67425	0.65986	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	67425	0.7643	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	119273	0.797	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	120028	0.64	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73363858	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73426579	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.7376236	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69175836	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71356686	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.70512558	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74220929	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74071767	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.65681081	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.66566349	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69901452	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71872811	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	not inspected	not inspected	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	2771	0.629	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1435	0.668	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1336	0.719	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	406390	0.857	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
""", 'report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassifier: demo</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<p>Five synthetic genomes, each run end to end. Open each folder for its own report.md and report.html.</p>
<table><tr><th>Scenario</th><th>Type 1 score</th><th>Monogenic screen</th><th>Partitioned</th><th>Confirm next</th></tr><tr><td>t1d_high_vcf</td><td>REPORT</td><td>NOT_INDICATED</td><td>REPORT</td><td>REPEAT_AUTOANTIBODIES</td></tr><tr><td>t1d_low_vcf</td><td>REPORT</td><td>SCREENED</td><td>REPORT</td><td>CONFIRM_MODY_TESTING</td></tr><tr><td>gck_expert_panel_vcf</td><td>REPORT</td><td>SCREENED</td><td>REPORT</td><td>CONFIRM_VARIANT</td></tr><tr><td>dtc_array</td><td>REPORT</td><td>REFUSED</td><td>REPORT</td><td>CONFIRM_AUTOANTIBODIES</td></tr><tr><td>non_european_abstains</td><td>ABSTAIN</td><td>NOT_INDICATED</td><td>ABSTAIN</td><td>NO_PRIORITY_TEST</td></tr></table>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'report.md': """\
# Diabetes reclassifier: demo

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

Five synthetic genomes, each run end to end. Open each folder for its own report.md and report.html.

| Scenario | Type 1 score | Monogenic screen | Partitioned | Confirm next |
|---|---|---|---|---|
| t1d_high_vcf | REPORT | NOT_INDICATED | REPORT | REPEAT_AUTOANTIBODIES |
| t1d_low_vcf | REPORT | SCREENED | REPORT | CONFIRM_MODY_TESTING |
| gck_expert_panel_vcf | REPORT | SCREENED | REPORT | CONFIRM_VARIANT |
| dtc_array | REPORT | REFUSED | REPORT | CONFIRM_AUTOANTIBODIES |
| non_european_abstains | ABSTAIN | NOT_INDICATED | ABSTAIN | NO_PRIORITY_TEST |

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
  "monogenic_build": null,
  "monogenic_notes": [
    "Monogenic testing is not indicated on these inputs: a high calibrated type 1 GRS."
  ],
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
<p>The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.</p>
<h2>Conditional clinical synthesis</h2>
<p>The findings do not support a single clinical synthesis.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>37.57</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>35.69 to 42.39</td></tr><tr><td>DR-DQ term</td><td>3.63</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>at or above the 99.9th population centile (the highest published point)</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Choice of the type 1 score: PGS Catalog comparison (provenance)</h2>
<p>Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).</p>
<p>34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot;</p>
<h3>Selection rules</h3>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.</li></ul>
<h3>Selection history</h3>
<ul><li>2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).</li><li>2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.</li></ul>
<h3>Candidates</h3>
<p>Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue&#x27;s own records and come from different cohorts and case definitions, so they are not strictly comparable.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Largest AUROC sample</th><th>AUROC in it</th><th>Development</th><th>Evaluation ancestry</th><th>Passes</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>374000</td><td>0.893</td><td>n=3852, EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>1447</td><td>0.8508</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>57643</td><td>0.817</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>yes</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>374000</td><td>0.921</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>yes</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>EUR 100%</td><td>no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>67425</td><td>0.65986</td><td>n=269704, EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: COVERABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>67425</td><td>0.7643</td><td>n=269704, EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: COVERABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>none</td><td>n/a</td><td>n=391124, EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>322349</td><td>0.656811</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>322349</td><td>0.665663</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr></table>
<h3>Gate by ancestry</h3>
<p>The gate is unchanged and its abstentions are documented here, not hidden. The catalogue&#x27;s evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.</p>
<table><tr><th>Ancestry</th><th>Gate verdict</th><th>Reason</th><th>Catalogue AUROC records (AUROC, n, cohort)</th></tr><tr><td>EUR</td><td>REPORT</td><td>DISCOVERY_MATCH</td><td>0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named</td></tr><tr><td>AMR</td><td>RAW_ONLY</td><td>DIRECTIONAL_ONLY</td><td>0.935, 412, SEARCH</td></tr><tr><td>AFR</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>0.851, 366, SEARCH</td></tr><tr><td>SAS</td><td>ABSTAIN</td><td>EVIDENCE_UNPUBLISHED</td><td>none</td></tr><tr><td>EAS</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr><tr><td>MID</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr></table>
<p>Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).</p>
<h3>Cross-check of the curated GRS2 weights against the catalogue file</h3>
<p>The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.</p>
<p>The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.</p>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).</p>
<p>Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)</p>
<h2>Monogenic diabetes screen (ClinGen MDEP)</h2>
<p>Status: NOT_INDICATED (CLINICAL_TRIAGE).</p>
<p>Monogenic testing is not indicated on these inputs: a high calibrated type 1 GRS.</p>
<p>No finding is not a negative result here: the screen did not look.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>9.0</td></tr><tr><td>bmi</td><td>None</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>unknown</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.

## Conditional clinical synthesis

The findings do not support a single clinical synthesis.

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

## Choice of the type 1 score: PGS Catalog comparison (provenance)

Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).

34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details."

### Selection rules

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.

### Selection history

- 2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.

### Candidates

Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable.

| PGS ID | Name | Variants | HLA rows | MHC variants | Largest AUROC sample | AUROC in it | Development | Evaluation ancestry | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | 374000 | 0.893 | n=3852, EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | 1447 | 0.8508 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000023 | AA_GRS | 7 | 0 | 5 | 57643 | 0.817 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | yes |
| PGS000024 | GRS2 | 85 | 32 | 19 | 374000 | 0.921 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | yes |
| PGS000833 | T1D | 66 | 0 | 0 | none | n/a | not reported | EUR 100% | no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC |
| PGS000869 | T1D_48 | 48 | 0 | 0 | none | n/a | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | 67425 | 0.65986 | n=269704, EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: COVERABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | 67425 | 0.7643 | n=269704, EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: COVERABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | none | n/a | n=391124, EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | 322349 | 0.656811 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | 322349 | 0.665663 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |

### Gate by ancestry

The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.

| Ancestry | Gate verdict | Reason | Catalogue AUROC records (AUROC, n, cohort) |
|---|---|---|---|
| EUR | REPORT | DISCOVERY_MATCH | 0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named |
| AMR | RAW_ONLY | DIRECTIONAL_ONLY | 0.935, 412, SEARCH |
| AFR | ABSTAIN | FAR_FROM_DISCOVERY | 0.851, 366, SEARCH |
| SAS | ABSTAIN | EVIDENCE_UNPUBLISHED | none |
| EAS | ABSTAIN | FAR_FROM_DISCOVERY | none |
| MID | ABSTAIN | FAR_FROM_DISCOVERY | none |

Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).

### Cross-check of the curated GRS2 weights against the catalogue file

The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.

The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Oram 2016 and Patel 2016 (published context)

Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).

Sources: Oram RA et al. A Type 1 Diabetes Genetic Risk Score Can Aid Discrimination Between Type 1 and Type 2 Diabetes in Young Adults. Diabetes Care 2016;39:337-44. https://pubmed.ncbi.nlm.nih.gov/26577414/ (retrieved 2026-12-06); Patel KA et al. Type 1 Diabetes Genetic Risk Score: A Novel Tool to Discriminate Monogenic and Type 1 Diabetes. Diabetes 2016;65:2094-9. https://pubmed.ncbi.nlm.nih.gov/27207547/ (retrieved 2026-12-06)

## Monogenic diabetes screen (ClinGen MDEP)

Status: NOT_INDICATED (CLINICAL_TRIAGE).

Monogenic testing is not indicated on these inputs: a high calibrated type 1 GRS.

No finding is not a negative result here: the screen did not look.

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
| insulin_resistance_pattern | False |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.
- The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.
- The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.
- Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_high_vcf/reproducibility/checksums.sha256': """\
03d1061d8c719e9a5dd226a27637fd34081dce978ddf063dfd3c18a4289266f7  report.md
cf0564e07bff8b7d63a8b0224b1405a8fac8615a04d88c8c67e946651c8ba092  report.html
15ad0afbe22454449d148349fc69e234030d14e347df12552da228e325573c80  result.json
c452727e80a9b39b5efaeaf742922614f42259f2f405bd2288139b6d4212fc61  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
9d30713a7ae4e103a7597fd446830a02d885af797e7af94a65a37d69ea38d437  tables/pgs_candidates.tsv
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
""", 't1d_high_vcf/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 't1d_high_vcf/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 't1d_high_vcf/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	largest_auroc_sample	best_auroc_in_it	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	374000	0.893	Oram RA 2015 doi:10.2337/dc15-1111	False	COVERABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	1447	0.8508	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	COVERABLE,TAGS_HLA_REGION
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	57643	0.817	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	True	
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	374000	0.921	Sharp SA 2019 doi:10.2337/dc18-1785	True	
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	not inspected	not inspected	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	COVERABLE,TAGS_HLA_REGION,HAS_AUROC
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	not inspected	not inspected	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	67425	0.65986	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	67425	0.7643	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	119273	0.797	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	120028	0.64	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73363858	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73426579	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.7376236	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69175836	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71356686	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.70512558	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74220929	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74071767	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.65681081	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.66566349	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69901452	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71872811	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	not inspected	not inspected	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	2771	0.629	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1435	0.668	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1336	0.719	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	406390	0.857	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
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
<h2>Conditional clinical synthesis</h2>
<p>The findings do not support a single clinical synthesis.</p>
<h3>What could clarify this abstention</h3>
<p>Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.</p>
<p>A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: discovery and Table 1 centiles are in European cohorts (UK Biobank European population)</p>
<table><tr><th>Item</th><th>Value</th></tr><tr><td>Score (measured part)</td><td>-5.58</td></tr><tr><td>Interval (all unmeasured variants bounded)</td><td>-7.46 to -0.76</td></tr><tr><td>DR-DQ term</td><td>0.00</td></tr><tr><td>Unmeasured or unusable variants</td><td>4</td></tr><tr><td>Population centile</td><td>below the 70.2th population centile</td></tr><tr><td>Centile basis</td><td>UK Biobank European population centiles, Sharp 2019 Table 1 (published points only, not interpolated)</td></tr><tr><td>Evidence grade</td><td>PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY</td></tr></table>
<p>Source: Sharp et al. 2019, Diabetes Care (PMC6341291). Four repeat-length variants cannot be scored from a genotype file, so they widen the interval.</p>
<h2>Choice of the type 1 score: PGS Catalog comparison (provenance)</h2>
<p>Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).</p>
<p>34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: &quot;PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details.&quot;</p>
<h3>Selection rules</h3>
<ul><li>NOT_INSPECTED: The scoring file was read (at most 1,000 variants).</li><li>COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).</li><li>TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)</li><li>HAS_AUROC: The catalogue reports at least one AUROC for the score.</li><li>Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.</li></ul>
<h3>Selection history</h3>
<ul><li>2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).</li><li>2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.</li></ul>
<h3>Candidates</h3>
<p>Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue&#x27;s own records and come from different cohorts and case definitions, so they are not strictly comparable.</p>
<table><tr><th>PGS ID</th><th>Name</th><th>Variants</th><th>HLA rows</th><th>MHC variants</th><th>Largest AUROC sample</th><th>AUROC in it</th><th>Development</th><th>Evaluation ancestry</th><th>Passes</th></tr><tr><td>PGS000021</td><td>GRS1</td><td>33</td><td>8</td><td>0</td><td>374000</td><td>0.893</td><td>n=3852, EUR 100%</td><td>AFR 16.7%, EUR 66.7%, MAE 16.7%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000022</td><td>T1D_GRS</td><td>37</td><td>9</td><td>0</td><td>1447</td><td>0.8508</td><td>not reported</td><td>AFR 33.3%, AMR 33.3%, EUR 33.3%</td><td>no: COVERABLE, TAGS_HLA_REGION</td></tr><tr><td>PGS000023</td><td>AA_GRS</td><td>7</td><td>0</td><td>5</td><td>57643</td><td>0.817</td><td>not reported</td><td>AFR 25%, EUR 25%, MAE 25%, MAO 25%</td><td>yes</td></tr><tr><td>PGS000024</td><td>GRS2</td><td>85</td><td>32</td><td>19</td><td>374000</td><td>0.921</td><td>not reported</td><td>NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3%</td><td>yes</td></tr><tr><td>PGS000833</td><td>T1D</td><td>66</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>EUR 100%</td><td>no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS000869</td><td>T1D_48</td><td>48</td><td>0</td><td>0</td><td>none</td><td>n/a</td><td>not reported</td><td>NR 100%</td><td>no: TAGS_HLA_REGION, HAS_AUROC</td></tr><tr><td>PGS001296</td><td>GBE_HC648</td><td>356</td><td>0</td><td>22</td><td>67425</td><td>0.65986</td><td>n=269704, EUR 100%</td><td>AFR 20%, EAS 20%, EUR 40%, SAS 20%</td><td>no: COVERABLE</td></tr><tr><td>PGS001297</td><td>GBE_HC337</td><td>69</td><td>0</td><td>14</td><td>67425</td><td>0.7643</td><td>n=269704, EUR 100%</td><td>AFR 25%, EUR 50%, SAS 25%</td><td>no: COVERABLE</td></tr><tr><td>PGS001817</td><td>portability-PLR_250.1</td><td>825</td><td>0</td><td>140</td><td>none</td><td>n/a</td><td>n=391124, EUR 100%</td><td>AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1%</td><td>no: HAS_AUROC</td></tr><tr><td>PGS004117</td><td>pt_clump.auto.GCST90013445.T1D</td><td>131</td><td>0</td><td>9</td><td>322349</td><td>0.656811</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004132</td><td>pt_clump_nested.CV.GCST90013445.T1D</td><td>354</td><td>0</td><td>14</td><td>322349</td><td>0.665663</td><td>n=804, EUR 100%</td><td>EUR 80%, SAS 20%</td><td>yes</td></tr><tr><td>PGS004171</td><td>t1d_1</td><td>520</td><td>0</td><td>32</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004172</td><td>t1d_2</td><td>70</td><td>0</td><td>19</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr><tr><td>PGS004173</td><td>t1d_3</td><td>295</td><td>0</td><td>29</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004174</td><td>t1d_4</td><td>49</td><td>0</td><td>21</td><td>45334</td><td>0.71</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>yes</td></tr><tr><td>PGS004175</td><td>t1d_5</td><td>315</td><td>0</td><td>31</td><td>45334</td><td>0.7</td><td>n=200000, EUR 100%</td><td>EUR 100%</td><td>no: COVERABLE</td></tr></table>
<h3>Gate by ancestry</h3>
<p>The gate is unchanged and its abstentions are documented here, not hidden. The catalogue&#x27;s evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.</p>
<table><tr><th>Ancestry</th><th>Gate verdict</th><th>Reason</th><th>Catalogue AUROC records (AUROC, n, cohort)</th></tr><tr><td>EUR</td><td>REPORT</td><td>DISCOVERY_MATCH</td><td>0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named</td></tr><tr><td>AMR</td><td>RAW_ONLY</td><td>DIRECTIONAL_ONLY</td><td>0.935, 412, SEARCH</td></tr><tr><td>AFR</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>0.851, 366, SEARCH</td></tr><tr><td>SAS</td><td>ABSTAIN</td><td>EVIDENCE_UNPUBLISHED</td><td>none</td></tr><tr><td>EAS</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr><tr><td>MID</td><td>ABSTAIN</td><td>FAR_FROM_DISCOVERY</td><td>none</td></tr></table>
<p>Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).</p>
<h3>Cross-check of the curated GRS2 weights against the catalogue file</h3>
<p>The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.</p>
<p>The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.</p>
<h3>Oram 2016 and Patel 2016 (published context)</h3>
<p>Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.</p>
<p>Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).</p>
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
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>24.0</td></tr><tr><td>bmi</td><td>31.0</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>7</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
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

## Conditional clinical synthesis

The findings do not support a single clinical synthesis.

### What could clarify this abstention

Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.

A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.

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

## Choice of the type 1 score: PGS Catalog comparison (provenance)

Chosen: PGS000024. PGS000024 (GRS2, 85 variants) has the largest evaluation sample with an AUROC (374,000 samples, AUROC 0.921) of the 7 scores that pass all four rules. Implemented here by dbr_t1d: Sharp 2019 supplement Tables S1 and S3-S5 (14 DR-DQ tag SNPs and 18 interaction rows replace the 32 imputed HLA rows; the 2 non-SNV rows widen the interval).

34 type 1 diabetes scores are in the catalogue for type 1 diabetes mellitus (MONDO_0005147), retrieved 2026-12-06. Source: PGS Catalog REST API https://www.pgscatalog.org/rest/ (trait/search, score/search, performance/search) and harmonised scoring files from https://ftp.ebi.ac.uk/pub/databases/spot/pgs/. Licence statement from the catalogue: "PGS obtained from the Catalog should be cited appropriately, and used in accordance with any licensing restrictions set by the authors. See EBI Terms of Use (https://www.ebi.ac.uk/about/terms-of-use/) for additional details."

### Selection rules

- NOT_INSPECTED: The scoring file was read (at most 1,000 variants).
- COVERABLE: Every row is a single-nucleotide variant with an rsID and a harmonised position, or the score is implemented in this skill (HLA rows handled by verified tag SNPs).
- TAGS_HLA_REGION: At least one variant lies in the MHC (chr6:25-34 Mb, GRCh37). (design choice of this skill)
- HAS_AUROC: The catalogue reports at least one AUROC for the score.
- Ranking: Among the scores that pass, the largest evaluation sample with an AUROC (ties: higher AUROC, then lower PGS ID). A design choice: it ranks evidence volume.

### Selection history

- 2026-12-06, first selection: five rules (the four above, with COVERABLE meaning every row scoreable, plus European development ancestry of at least 50%), ranked by fewest variants. It chose PGS004174 (t1d_4, 49 variants; AUROC 0.71 in 45,334 UK Biobank Europeans).
- 2026-12-06, revision: the catalogue comparison showed PGS000024 (GRS2) with AUROC 0.921 in 374,000 UK Biobank Europeans and evaluations in African American and Hispanic samples. Ancestry breadth is now documented (gate table, evaluations by ancestry) instead of used to filter, so the development-ancestry rule was dropped; COVERABLE accepts a score this skill implements; ranking changed from fewest variants to evidence volume. PGS000024 is chosen. The first result is kept here, not erased.

### Candidates

Scores with at most 1,000 variants were read; the others are listed in tables/pgs_candidates.tsv. HLA rows are imputed HLA alleles that a genotype file cannot score. Sample sizes and AUROCs are the catalogue's own records and come from different cohorts and case definitions, so they are not strictly comparable.

| PGS ID | Name | Variants | HLA rows | MHC variants | Largest AUROC sample | AUROC in it | Development | Evaluation ancestry | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PGS000021 | GRS1 | 33 | 8 | 0 | 374000 | 0.893 | n=3852, EUR 100% | AFR 16.7%, EUR 66.7%, MAE 16.7% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000022 | T1D_GRS | 37 | 9 | 0 | 1447 | 0.8508 | not reported | AFR 33.3%, AMR 33.3%, EUR 33.3% | no: COVERABLE, TAGS_HLA_REGION |
| PGS000023 | AA_GRS | 7 | 0 | 5 | 57643 | 0.817 | not reported | AFR 25%, EUR 25%, MAE 25%, MAO 25% | yes |
| PGS000024 | GRS2 | 85 | 32 | 19 | 374000 | 0.921 | not reported | NR 15.8%, AFR 5.3%, AMR 5.3%, EUR 57.9%, MAE 10.5%, MAO 5.3% | yes |
| PGS000833 | T1D | 66 | 0 | 0 | none | n/a | not reported | EUR 100% | no: COVERABLE, TAGS_HLA_REGION, HAS_AUROC |
| PGS000869 | T1D_48 | 48 | 0 | 0 | none | n/a | not reported | NR 100% | no: TAGS_HLA_REGION, HAS_AUROC |
| PGS001296 | GBE_HC648 | 356 | 0 | 22 | 67425 | 0.65986 | n=269704, EUR 100% | AFR 20%, EAS 20%, EUR 40%, SAS 20% | no: COVERABLE |
| PGS001297 | GBE_HC337 | 69 | 0 | 14 | 67425 | 0.7643 | n=269704, EUR 100% | AFR 25%, EUR 50%, SAS 25% | no: COVERABLE |
| PGS001817 | portability-PLR_250.1 | 825 | 0 | 140 | none | n/a | n=391124, EUR 100% | AFR 22.2%, EAS 11.1%, EUR 44.4%, GME 11.1%, SAS 11.1% | no: HAS_AUROC |
| PGS004117 | pt_clump.auto.GCST90013445.T1D | 131 | 0 | 9 | 322349 | 0.656811 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004132 | pt_clump_nested.CV.GCST90013445.T1D | 354 | 0 | 14 | 322349 | 0.665663 | n=804, EUR 100% | EUR 80%, SAS 20% | yes |
| PGS004171 | t1d_1 | 520 | 0 | 32 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004172 | t1d_2 | 70 | 0 | 19 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |
| PGS004173 | t1d_3 | 295 | 0 | 29 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004174 | t1d_4 | 49 | 0 | 21 | 45334 | 0.71 | n=200000, EUR 100% | EUR 100% | yes |
| PGS004175 | t1d_5 | 315 | 0 | 31 | 45334 | 0.7 | n=200000, EUR 100% | EUR 100% | no: COVERABLE |

### Gate by ancestry

The gate is unchanged and its abstentions are documented here, not hidden. The catalogue's evaluations of the chosen score by ancestry are shown for information; they do not relax the gate.

| Ancestry | Gate verdict | Reason | Catalogue AUROC records (AUROC, n, cohort) |
|---|---|---|---|
| EUR | REPORT | DISCOVERY_MATCH | 0.921, 374000, UKB; 0.864, 1168, SEARCH; 0.888, 34939, MGBB; 0.858, 34939, MGBB; 0.87, 9465, no cohort named; 0.862, 9450, no cohort named |
| AMR | RAW_ONLY | DIRECTIONAL_ONLY | 0.935, 412, SEARCH |
| AFR | ABSTAIN | FAR_FROM_DISCOVERY | 0.851, 366, SEARCH |
| SAS | ABSTAIN | EVIDENCE_UNPUBLISHED | none |
| EAS | ABSTAIN | FAR_FROM_DISCOVERY | none |
| MID | ABSTAIN | FAR_FROM_DISCOVERY | none |

Evaluations in mixed-ancestry or unlabelled sample sets: 0.73 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.94 (n=7798, NR, TEDDY); 0.93 (n=7798, NR, TEDDY); 0.87 (n=7798, NR, TEDDY); 0.96 (n=7798, NR, TEDDY); 0.79 (n=99, Not reported, SEARCH); 0.875 (n=39820, European; African American or Afro-Caribbean; Hispanic or Latin American; Native American, Asian unspecified, Oceanian, Other, MGBB); 0.822 (n=57643, European; African American or Afro-Caribbean; Hispanic or Latin American; East Asian, South East Asian, Native American, South Asian, Other, BioMe).

### Cross-check of the curated GRS2 weights against the catalogue file

The catalogue file is an independent source for the betas curated from the Sharp 2019 supplement. 51 of 51 compared rows have the same effect allele; 46 betas agree within 0.005 (the supplement prints two decimals); 5 differ by more (largest difference 0.00902): rs75658393 supplement 0.81 vs catalogue 0.8154, rs72848653 supplement 0.78 vs catalogue 0.7747, rs17214657 supplement -0.19 vs catalogue -0.1985, rs6934289 supplement -0.68 vs catalogue -0.6733, rs16899379 supplement -0.83 vs catalogue -0.8210. Curated terms with no scoreable catalogue row: rs540653847, rs559242105. Nothing was changed on the basis of this check.

The PGS Catalog provides no reference distribution for the chosen score or for any of the 34 type 1 diabetes scores (175 performance records, retrieved 2026-12-06); the centile bracket reported with the score comes from Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue.

### Oram 2016 and Patel 2016 (published context)

Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale. Score withheld (NO_WEIGHTS_CURATED). The weights are in the full text and supplement of papers that are not open access: the abstract is the only text that can be quoted, and it prints no weight and no rsID. The score is not estimated, reconstructed from memory or replaced by another score. To unlock: save the open-access supplementary table as curation/sources/oram2016_weights_excerpt.txt, add one number claim per variant ({rsid, effect_allele, value, token, quote, source}) under weights.variants, register the source with its sha256, and re-run the tests.

Published (PubMed abstracts, quoted): MODY vs T1D AUC 0.87 in 805 MODY and 1963 T1D (Patel 2016); T1D vs T2D AUC 0.88 (Oram 2016, 30 variants); cut-offs 0.280 (50th T1D centile) and 0.234 (5th).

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
| insulin_resistance_pattern | False |

## Not confirmed

- Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.
- For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.
- Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.
- Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.
- The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.
- Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.
- The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.
- The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.
- Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.
- ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 't1d_low_vcf/reproducibility/checksums.sha256': """\
a0c3924360d4e14b087f93f18bfc3b78080779ac7ea2ef7f91555a2f09f3abd3  report.md
9ebeca1102ef69e664b2119f876aa0b1488f7de80799b06e825b53e99d6c5f29  report.html
676763aa84db940ef1ae379cc392ea3c98281ea8c2a8036fa519f5876891cc09  result.json
e9a5300beb6db93090e1ae4cf08709a17683adf375b6c7e447533c6204618f79  input_qc.json
7fa7d2eb2eca615f7884b2f14d83b5548d7c0b838c1826814ea8c50fa20c6ed9  tables/monogenic_findings.tsv
9d30713a7ae4e103a7597fd446830a02d885af797e7af94a65a37d69ea38d437  tables/pgs_candidates.tsv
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
""", 't1d_low_vcf/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 't1d_low_vcf/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 't1d_low_vcf/tables/pgs_candidates.tsv': """\
pgs_id	name	variants	hla_rows	scoreable_rows	mhc_snps	dev_ancestry	dev_cohorts	eval_ancestry	eval_cohorts	largest_auroc_sample	best_auroc_in_it	publication	passes_rules	failed_rules
PGS000021	GRS1	33	8	25	0	{"EUR": 100}	WTCCC	{"AFR": 16.7, "EUR": 66.7, "MAE": 16.7}	P2ID,SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UKB,WTCCC,FDS	374000	0.893	Oram RA 2015 doi:10.2337/dc15-1111	False	COVERABLE,TAGS_HLA_REGION
PGS000022	T1D_GRS	37	9	28	0	null	not reported	{"AFR": 33.3, "AMR": 33.3, "EUR": 33.3}	UFDI	1447	0.8508	Perry DJ 2018 doi:10.1038/s41598-018-22574-5	False	COVERABLE,TAGS_HLA_REGION
PGS000023	AA_GRS	7	0	7	5	null	not reported	{"AFR": 25, "EUR": 25, "MAE": 25, "MAO": 25}	SEARCH,BDC,CLEAR,GoKinD,NYCP,T1DGC,UAB,UOF,MGBB,BioMe,BBofA	57643	0.817	Onengut-Gumuscu S 2019 doi:10.2337/dc18-1727	True	
PGS000024	GRS2	85	32	51	19	null	not reported	{"NR": 15.8, "AFR": 5.3, "AMR": 5.3, "EUR": 57.9, "MAE": 10.5, "MAO": 5.3}	UKB,TEDDY,SEARCH,MGBB,BioMe	374000	0.921	Sharp SA 2019 doi:10.2337/dc18-1785	True	
PGS000833	T1D	66	0	0	0	null	not reported	{"EUR": 100}	not reported	not inspected	not inspected	Aly DM 2021 doi:10.1038/s41588-021-00948-2	False	COVERABLE,TAGS_HLA_REGION,HAS_AUROC
PGS000869	T1D_48	48	0	48	0	null	not reported	{"NR": 100}	not reported	not inspected	not inspected	Aksit MA 2020 doi:10.1210/clinem/dgz102	False	TAGS_HLA_REGION,HAS_AUROC
PGS001296	GBE_HC648	356	0	334	22	{"EUR": 100}	UKB	{"AFR": 20, "EAS": 20, "EUR": 40, "SAS": 20}	UKB	67425	0.65986	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001297	GBE_HC337	69	0	65	14	{"EUR": 100}	UKB	{"AFR": 25, "EUR": 50, "SAS": 25}	UKB	67425	0.7643	Tanigawa Y 2022 doi:10.1371/journal.pgen.1010105	False	COVERABLE
PGS001817	portability-PLR_250.1	825	0	825	140	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	HAS_AUROC
PGS002025	portability-ldpred2_250.1	106800	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"AFR": 22.2, "EAS": 11.1, "EUR": 44.4, "GME": 11.1, "SAS": 11.1}	not reported	not inspected	not inspected	Privé F 2022 doi:10.1016/j.ajhg.2021.11.008	False	NOT_INSPECTED
PGS003749	ModelT1D_under25	6612	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB,MGI	119273	0.797	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003750	ModelT1D	7835	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 100}	UKB	120028	0.64	Shoaib M 2023 doi:10.1002/gepi.22521	False	NOT_INSPECTED
PGS003993	dbslmm.auto.GCST90013445.T1D	63182	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73363858	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004009	lassosum.auto.GCST90013445.T1D	4031	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.73426579	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004020	lassosum.CV.GCST90013445.T1D	6682	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.7376236	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004035	ldpred2.auto.GCST90013445.T1D	56562	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69175836	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004063	megaprs.auto.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71356686	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004078	megaprs.CV.GCST90013445.T1D	56288	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.70512558	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004093	prscs.auto.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74220929	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004102	prscs.CV.GCST90013445.T1D	61651	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.74071767	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004117	pt_clump.auto.GCST90013445.T1D	131	0	131	9	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.65681081	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004132	pt_clump_nested.CV.GCST90013445.T1D	354	0	354	14	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.66566349	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	True	
PGS004147	sbayesr.auto.GCST90013445.T1D	45996	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.69901452	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004162	UKBB_EnsPGS.GCST90013445.T1D	62645	not inspected	not inspected	not inspected	{"EUR": 100}	UKB	{"EUR": 80, "SAS": 20}	EB,FinnGen,G&H,HUNT,UKB	322349	0.71872811	Monti R 2024 doi:10.1016/j.ajhg.2024.06.003	False	NOT_INSPECTED
PGS004171	t1d_1	520	0	520	32	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004172	t1d_2	70	0	69	19	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004173	t1d_3	295	0	295	29	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004174	t1d_4	49	0	49	21	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.71	Raben TG 2023 doi:10.1038/s41598-023-37580-5	True	
PGS004175	t1d_5	315	0	314	31	{"EUR": 100}	not reported	{"EUR": 100}	UKB	45334	0.7	Raben TG 2023 doi:10.1038/s41598-023-37580-5	False	COVERABLE
PGS004874	INTERVENE_MegaPRS_T1D	56916	not inspected	not inspected	not inspected	{"EUR": 100}	1000G	{"EUR": 100}	not reported	not inspected	not inspected	Jermy B 2024 doi:10.1038/s41467-024-48938-2	False	NOT_INSPECTED
PGS005398	T1D_PRS_combined	645391	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	2771	0.629	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005399	T1D_PRS_male	264227	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1435	0.668	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS005400	T1D_PRS_female	128279	not inspected	not inspected	not inspected	null	not reported	{"EUR": 100}	CHOP	1336	0.719	Qu HQ 2026 doi:10.1016/j.diabres.2026.113181	False	NOT_INSPECTED
PGS012555	TA-PS	1116345	not inspected	not inspected	not inspected	{"AFR": 3, "AMR": 5.1, "EAS": 1.2, "EUR": 88.1, "SAS": 2.7}	MCH_montreal	{"AFR": 20, "AMR": 10, "EAS": 10, "EUR": 30, "MAE": 10, "OTH": 10, "SAS": 10}	CHOP,GRACE,AllofUs,UKB	406390	0.857	Jumentier B 2026 doi:10.1007/s00125-026-06706-5	False	NOT_INSPECTED
"""})
