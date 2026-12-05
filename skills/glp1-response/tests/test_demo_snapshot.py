"""Pins the demo's outputs (CI runs `pytest skills/ -m demo_snapshot` on every PR)."""

import pytest
from inline_snapshot import snapshot

from clawbio.common import demo_runner


@pytest.mark.demo_snapshot
def test_demo_output_matches_snapshot(tmp_path):
    assert demo_runner.demo_outputs("glp1-response", tmp_path) == snapshot({'george_church/input_qc.json': """\
{
  "build": "NCBI36",
  "build_conflict": false,
  "call_detail": {},
  "declared_build": "NCBI36",
  "format": "23andme",
  "input_file": "george_church_23andme.txt.gz",
  "input_sha256": "538d32b5dc9de76d73cab66848daa53178f51124ca7f912caedc97fe5bd33158",
  "n_calls_read": 569227,
  "n_no_call": 2449,
  "notes": [
    "Build 36 declared: no build-36 coordinates are curated, so variants were matched by rsid and positions were not verified."
  ],
  "positions_verified": false,
  "strand": {
    "rs1800437": "either",
    "rs6923761": "forward"
  },
  "strand_flipped": []
}
""", 'george_church/report.html': """\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>GLP-1 response: genetic estimate (research use only)</title>
<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}table{border-collapse:collapse;margin:.6rem 0;width:100%;font-size:13px}th,td{border:1px solid #c9d1d9;padding:.3rem .5rem;text-align:left;vertical-align:top}th{background:#f0f3f6}blockquote{margin:.5rem 0;padding:.3rem .8rem;border-left:4px solid #8b949e;background:#f6f8fa}.alert{padding:.6rem .9rem;margin:.8rem 0;border:2px solid #9a6700;background:#fff8c5;font-weight:600}h1{font-size:1.5rem}</style></head><body>
<h1>GLP-1 response: genetic estimate (research use only)</h1>
<div class="alert">Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.</div>
<h2>Summary</h2>
<table><thead><tr><th>Outcome</th><th>Transferability verdict</th><th>Genetic estimate</th><th>Evidence grade</th></tr></thead><tbody><tr><td>Weight loss</td><td>ABSTAIN</td><td>none</td><td>CONFLICTING</td></tr><tr><td>HbA1c response</td><td>NOT_APPLICABLE</td><td>none</td><td>n/a</td></tr><tr><td>Nausea</td><td>ABSTAIN</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr><tr><td>Vomiting</td><td>ABSTAIN</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr></tbody></table>
<h2>Clinical context</h2>
<table><thead><tr><th>Age</th><th>Sex</th><th>BMI</th><th>Diabetes</th><th>Drug</th></tr></thead><tbody><tr><td>not given</td><td>not given</td><td>not given</td><td>not given</td><td>not given</td></tr></tbody></table>
<p>Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.</p>
<p>Not given, so nothing was assumed for: age, sex, bmi, diabetes, drug.</p>
<blockquote>“each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”<br><small>— Nature 2026 (PMC13190316) (age)</small></blockquote>
<blockquote>“ΔBMI% = −12.2% in women versus −10.0% in men”<br><small>— Nature 2026 (PMC13190316) (sex)</small></blockquote>
<blockquote>“Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”<br><small>— Nature 2026 (PMC13190316) (drug)</small></blockquote>
<blockquote>“has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”<br><small>— Nature 2026 (PMC13190316) (bmi)</small></blockquote>
<blockquote>“with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”<br><small>— Nature 2026 (PMC13190316) (t2d)</small></blockquote>
<blockquote>“GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”<br><small>— Nature 2026 (PMC13190316) (ancestry)</small></blockquote>
<blockquote>“this model explained about 21.4% of variance in percentage BMI loss”<br><small>— Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)</small></blockquote>
<blockquote>“with most of the variance explained by non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (combined model, held-out test set)</small></blockquote>
<blockquote>“the contribution from genetics was relatively modest compared with that from non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (nausea and vomiting models)</small></blockquote>
<h2>Genetic estimates</h2>
<h3>Weight loss: ABSTAIN: nothing is estimated</h3>
<p>Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.</p>
<p>ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.</p>
<p>MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>not on the array</td><td>n/a</td><td>ABSTAIN</td><td>CONFLICTING</td><td>yes</td></tr></tbody></table>
<p>No proxy for rs10305420 was found on this array among the published LD partners.</p>
<h3>HbA1c response: NOT_APPLICABLE: this outcome does not apply to the inputs given</h3>
<p>Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.</p>
<p>DIABETES_STATUS_UNKNOWN: HbA1c response was studied in people with type 2 diabetes; status was not given.</p>
<h3>Nausea: ABSTAIN: nothing is estimated</h3>
<p>Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.</p>
<p>ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.</p>
<p>MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>not on the array</td><td>n/a</td><td>ABSTAIN</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>No proxy for rs9357296 was found on this array among the published LD partners.</p>
<h3>Vomiting: ABSTAIN: nothing is estimated</h3>
<p>Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.</p>
<p>ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.</p>
<p>NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.</p>
<p>MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.</p>
<p>DRUG_NOT_SPECIFIED: The evidence is specific to one drug and no intended drug was given.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs1800437</td><td>GIPR</td><td>called</td><td>1 x C</td><td>ABSTAIN</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>not on the array</td><td>n/a</td><td>ABSTAIN</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>No proxy for rs11760106 was found on this array among the published LD partners.</p>
<h2>Ancestry and transferability</h2>
<p>Ancestry used: none. Method: unknown (inference failed and nothing was self-reported). High-Fst markers matched: 3 of 30 required.</p>
<p>Ancestry inference failed: only 3 high-Fst marker(s) matched, 30 are required.</p>
<p>No self-reported ancestry was given.</p>
<h2>Variants and evidence</h2>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Outcome</th><th>Effect allele</th><th>This genome</th><th>Published per-allele effect</th><th>Grade</th><th>n</th><th>P</th><th>Discovery population</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>weight loss</td><td>T</td><td>not on the array</td><td>-0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34)</td><td>CONFLICTING</td><td>15,237</td><td>2.9e-10</td><td>Self-reported survey (23andMe); European-ancestry discovery, other groups retested</td></tr><tr><td>rs1800437</td><td>GIPR</td><td>vomiting (moderate or severe) on tirzepatide</td><td>C</td><td>called</td><td>1.83 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>5.1e-09</td><td>Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>vomiting (moderate or severe) on GLP-1 medication</td><td>T</td><td>not on the array</td><td>1.57 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.5e-27</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>nausea (moderate or severe) on GLP-1 medication</td><td>G</td><td>not on the array</td><td>1.36 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.6e-28</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs6923761</td><td>GLP1R</td><td>HbA1c reduction at 6 months</td><td>A</td><td>called</td><td>0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12)</td><td>SINGLE_STUDY</td><td>4,571</td><td>6.0e-05</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr><tr><td>rs140226575</td><td>ARRB1</td><td>HbA1c reduction at 6 months</td><td>A</td><td>not on the array</td><td>-0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text)</td><td>SINGLE_STUDY</td><td>4,571</td><td>5.2e-06</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr></tbody></table>
<blockquote>“approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)</small></blockquote>
<blockquote>“We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: sample size)</small></blockquote>
<blockquote>“rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: P value)</small></blockquote>
<blockquote>“We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”<br><small>— Nature 2026 (PMC13190316) (rs10305420: discovery population)</small></blockquote>
<blockquote>“In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: drug)</small></blockquote>
<blockquote>“although with opposite directionality to our study”<br><small>— Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))</small></blockquote>
<blockquote>“The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: effect size)</small></blockquote>
<blockquote>“missense variant within GIPR (rs1800437, P = 5.1 × 10−9”<br><small>— Nature 2026 (PMC13190316) (rs1800437: P value)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: discovery population)</small></blockquote>
<blockquote>“No evidence of effect was observed within the semaglutide population (Fig. 2c).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: drug)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: effect size)</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs11760106: drug)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: effect size)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs9357296: drug)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)</small></blockquote>
<blockquote>“A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))</small></blockquote>
<h3>Sources</h3>
<ul><li>Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.</li><li>Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher&#x27;s). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.</li></ul>
<h2>Population context (gnomAD allele frequency)</h2>
<div class="alert">Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.</div>
<table><thead><tr><th>Variant (allele)</th><th>European (non-Finnish)</th><th>Middle Eastern</th><th>South Asian</th><th>East Asian</th><th>African/African American</th><th>Admixed American</th><th>Ashkenazi Jewish</th><th>European (Finnish)</th><th>Amish</th><th>Remaining</th></tr></thead><tbody><tr><td>rs10305420 (T)</td><td>0.382</td><td>0.363</td><td>0.192</td><td>0.144</td><td>0.077</td><td>0.299</td><td>0.369</td><td>0.398</td><td>0.262</td><td>0.284</td></tr><tr><td>rs1800437 (C)</td><td>0.206</td><td>0.16</td><td>0.151</td><td>0.199</td><td>0.115</td><td>0.132</td><td>0.295</td><td>0.228</td><td>0.116</td><td>0.198</td></tr><tr><td>rs11760106 (T)</td><td>0.409</td><td>0.427</td><td>0.376</td><td>0.418</td><td>0.096</td><td>0.349</td><td>0.4</td><td>0.461</td><td>0.35</td><td>0.333</td></tr><tr><td>rs9357296 (G)</td><td>0.343</td><td>0.282</td><td>0.186</td><td>0.177</td><td>0.069</td><td>0.252</td><td>0.304</td><td>0.32</td><td>0.226</td><td>0.243</td></tr><tr><td>rs6923761 (A)</td><td>0.335</td><td>0.224</td><td>0.144</td><td>0.012</td><td>0.061</td><td>0.189</td><td>0.244</td><td>0.266</td><td>0.155</td><td>0.225</td></tr><tr><td>rs140226575 (A)</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0.002</td><td>0.059</td><td>0</td><td>0</td><td>0</td><td>0.009</td></tr></tbody></table>
<p>gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.</p>
<h2>What this does not do</h2>
<ul><li>It is not a treatment recommendation and is not a medical device.</li><li>It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.</li><li>It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.</li><li>It does not give a confident estimate when ancestry is unknown or far from the discovery population.</li><li>The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
<p>Per-file details (build, strand, file hash) are in input_qc.json.</p>
</body></html>
""", 'george_church/report.md': """\
# GLP-1 response: genetic estimate (research use only)

> **Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.**

## Summary

| Outcome | Transferability verdict | Genetic estimate | Evidence grade |
|---|---|---|---|
| Weight loss | ABSTAIN | none | CONFLICTING |
| HbA1c response | NOT_APPLICABLE | none | n/a |
| Nausea | ABSTAIN | none | GWAS_SIGNIFICANT |
| Vomiting | ABSTAIN | none | GWAS_SIGNIFICANT |

## Clinical context

| Age | Sex | BMI | Diabetes | Drug |
|---|---|---|---|---|
| not given | not given | not given | not given | not given |

Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.

Not given, so nothing was assumed for: age, sex, bmi, diabetes, drug.

> “each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”
> — Nature 2026 (PMC13190316) (age)

> “ΔBMI% = −12.2% in women versus −10.0% in men”
> — Nature 2026 (PMC13190316) (sex)

> “Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”
> — Nature 2026 (PMC13190316) (drug)

> “has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”
> — Nature 2026 (PMC13190316) (bmi)

> “with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”
> — Nature 2026 (PMC13190316) (t2d)

> “GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”
> — Nature 2026 (PMC13190316) (ancestry)

> “this model explained about 21.4% of variance in percentage BMI loss”
> — Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)

> “with most of the variance explained by non-genetic factors”
> — Nature 2026 (PMC13190316) (combined model, held-out test set)

> “the contribution from genetics was relatively modest compared with that from non-genetic factors”
> — Nature 2026 (PMC13190316) (nausea and vomiting models)

## Genetic estimates

### Weight loss: ABSTAIN: nothing is estimated

Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.

ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.

MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | not on the array | n/a | ABSTAIN | CONFLICTING | yes |

No proxy for rs10305420 was found on this array among the published LD partners.

### HbA1c response: NOT_APPLICABLE: this outcome does not apply to the inputs given

Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.

DIABETES_STATUS_UNKNOWN: HbA1c response was studied in people with type 2 diabetes; status was not given.

### Nausea: ABSTAIN: nothing is estimated

Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.

ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.

MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs9357296 | GLP1R region (intronic) | not on the array | n/a | ABSTAIN | GWAS_SIGNIFICANT | no |

No proxy for rs9357296 was found on this array among the published LD partners.

### Vomiting: ABSTAIN: nothing is estimated

Read beside the clinical context above (age not given, sex not given, drug not given, diabetes not given), which are the larger predictors.

ANCESTRY_UNKNOWN: Ancestry could not be inferred from the genotype and none was self-reported.

NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.

MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.

DRUG_NOT_SPECIFIED: The evidence is specific to one drug and no intended drug was given.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs1800437 | GIPR | called | 1 x C | ABSTAIN | GWAS_SIGNIFICANT | no |
| rs11760106 | GLP1R region (intronic) | not on the array | n/a | ABSTAIN | GWAS_SIGNIFICANT | no |

No proxy for rs11760106 was found on this array among the published LD partners.

## Ancestry and transferability

Ancestry used: none. Method: unknown (inference failed and nothing was self-reported). High-Fst markers matched: 3 of 30 required.

Ancestry inference failed: only 3 high-Fst marker(s) matched, 30 are required.

No self-reported ancestry was given.

## Variants and evidence

| Variant | Gene | Outcome | Effect allele | This genome | Published per-allele effect | Grade | n | P | Discovery population |
|---|---|---|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | weight loss | T | not on the array | -0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34) | CONFLICTING | 15,237 | 2.9e-10 | Self-reported survey (23andMe); European-ancestry discovery, other groups retested |
| rs1800437 | GIPR | vomiting (moderate or severe) on tirzepatide | C | called | 1.83 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 5.1e-09 | Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people |
| rs11760106 | GLP1R region (intronic) | vomiting (moderate or severe) on GLP-1 medication | T | not on the array | 1.57 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.5e-27 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs9357296 | GLP1R region (intronic) | nausea (moderate or severe) on GLP-1 medication | G | not on the array | 1.36 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.6e-28 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs6923761 | GLP1R | HbA1c reduction at 6 months | A | called | 0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12) | SINGLE_STUDY | 4,571 | 6.0e-05 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |
| rs140226575 | ARRB1 | HbA1c reduction at 6 months | A | not on the array | -0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text) | SINGLE_STUDY | 4,571 | 5.2e-06 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |

> “approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”
> — Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)

> “We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”
> — Nature 2026 (PMC13190316) (rs10305420: sample size)

> “rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”
> — Nature 2026 (PMC13190316) (rs10305420: P value)

> “We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”
> — Nature 2026 (PMC13190316) (rs10305420: discovery population)

> “In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”
> — Nature 2026 (PMC13190316) (rs10305420: drug)

> “although with opposite directionality to our study”
> — Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))

> “The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”
> — Nature 2026 (PMC13190316) (rs1800437: effect size)

> “missense variant within GIPR (rs1800437, P = 5.1 × 10−9”
> — Nature 2026 (PMC13190316) (rs1800437: P value)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: discovery population)

> “No evidence of effect was observed within the semaglutide population (Fig. 2c).”
> — Nature 2026 (PMC13190316) (rs1800437: drug)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: effect size)

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs11760106: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs11760106: drug)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: effect size)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs9357296: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs9357296: drug)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)

> “A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))

### Sources

- Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.
- Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.

## Population context (gnomAD allele frequency)

> **Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.**

| Variant (allele) | European (non-Finnish) | Middle Eastern | South Asian | East Asian | African/African American | Admixed American | Ashkenazi Jewish | European (Finnish) | Amish | Remaining |
|---|---|---|---|---|---|---|---|---|---|---|
| rs10305420 (T) | 0.382 | 0.363 | 0.192 | 0.144 | 0.077 | 0.299 | 0.369 | 0.398 | 0.262 | 0.284 |
| rs1800437 (C) | 0.206 | 0.16 | 0.151 | 0.199 | 0.115 | 0.132 | 0.295 | 0.228 | 0.116 | 0.198 |
| rs11760106 (T) | 0.409 | 0.427 | 0.376 | 0.418 | 0.096 | 0.349 | 0.4 | 0.461 | 0.35 | 0.333 |
| rs9357296 (G) | 0.343 | 0.282 | 0.186 | 0.177 | 0.069 | 0.252 | 0.304 | 0.32 | 0.226 | 0.243 |
| rs6923761 (A) | 0.335 | 0.224 | 0.144 | 0.012 | 0.061 | 0.189 | 0.244 | 0.266 | 0.155 | 0.225 |
| rs140226575 (A) | 0 | 0 | 0 | 0 | 0.002 | 0.059 | 0 | 0 | 0 | 0.009 |

gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.

## What this does not do

- It is not a treatment recommendation and is not a medical device.
- It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.
- It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.
- It does not give a confident estimate when ancestry is unknown or far from the discovery population.
- The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.

Per-file details (build, strand, file hash) are in input_qc.json.
""", 'george_church/result.json': """\
{
  "data": {
    "ancestry": {
      "aim_coverage": 3,
      "confidence": null,
      "method": "unknown",
      "notes": [
        "Ancestry inference failed: only 3 high-Fst marker(s) matched, 30 are required.",
        "No self-reported ancestry was given."
      ],
      "posterior": null,
      "superpop": null
    },
    "clinical_context": {
      "genetics_vs_rest": [
        {
          "about": "non-genetic model of percentage BMI loss",
          "quote": "this model explained about 21.4% of variance in percentage BMI loss",
          "source": "nature2026"
        },
        {
          "about": "combined model, held-out test set",
          "quote": "with most of the variance explained by non-genetic factors",
          "source": "nature2026"
        },
        {
          "about": "nausea and vomiting models",
          "quote": "the contribution from genetics was relatively modest compared with that from non-genetic factors",
          "source": "nature2026"
        }
      ],
      "inputs": {
        "age": null,
        "bmi": null,
        "diabetes": null,
        "drug": null,
        "sex": null
      },
      "missing": [
        "age",
        "sex",
        "bmi",
        "diabetes",
        "drug"
      ],
      "quoted_predictors": [
        {
          "factor": "age",
          "quote": "each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)",
          "source": "nature2026"
        },
        {
          "factor": "sex",
          "quote": "\\u0394BMI% = \\u221212.2% in women versus \\u221210.0% in men",
          "source": "nature2026"
        },
        {
          "factor": "drug",
          "quote": "Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m\\u22122",
          "source": "nature2026"
        },
        {
          "factor": "bmi",
          "quote": "has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)",
          "source": "nature2026"
        },
        {
          "factor": "t2d",
          "quote": "with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis",
          "source": "nature2026"
        },
        {
          "factor": "ancestry",
          "quote": "GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry",
          "source": "nature2026"
        }
      ],
      "statement": "Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it."
    },
    "evidence": {
      "rs10305420": {
        "alt": "T",
        "conflicting": true,
        "consequence": "missense p.Pro7Leu (signal peptide)",
        "discovery_label": "Self-reported survey (23andMe); European-ancestry discovery, other groups retested",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": -0.34,
          "ci_low": -1.27,
          "pct_bmi": -0.641,
          "se": null,
          "type": "beta",
          "unit": "kg per effect allele (negative = more weight loss)",
          "value": -0.76
        },
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "n": 15237,
        "outcome": "weight loss",
        "outcome_kind": "weight",
        "p_value": 2.9e-10,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [\\u22121.27, \\u22120.34] kg)",
            "source": "nature2026"
          },
          {
            "about": "sample size",
            "quote": "We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "rs10305420 (P = 2.9 \\u00d7 10\\u221210, reference allele C, effect allele T)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)",
            "source": "nature2026"
          },
          {
            "about": "conflicting prior evidence",
            "quote": "although with opposite directionality to our study",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "AFR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "EAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "SAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "MID retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          }
        ],
        "ref": "C",
        "requires_t2d": false,
        "transfer": {
          "AFR": "directional",
          "AMR": "directional",
          "EAS": "directional",
          "MID": "directional",
          "SAS": "directional"
        }
      },
      "rs11760106": {
        "alt": "T",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.57
        },
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on GLP-1 medication",
        "outcome_kind": "vomiting",
        "p_value": 2.5e-27,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {}
      },
      "rs140226575": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Thr370Met",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": 0.06,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (negative = GREATER reduction)",
          "value": -0.25
        },
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 5.2e-06,
        "quotes": [
          {
            "about": "effect size",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          },
          {
            "about": "AMR retest (similar_effect)",
            "quote": "A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {
          "AMR": "similar_effect"
        }
      },
      "rs1800437": {
        "alt": "C",
        "conflicting": false,
        "consequence": "missense p.Glu354Gln",
        "discovery_label": "Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.83
        },
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on tirzepatide",
        "outcome_kind": "vomiting",
        "p_value": 5.1e-09,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "missense variant within GIPR (rs1800437, P = 5.1 \\u00d7 10\\u22129",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "No evidence of effect was observed within the semaglutide population (Fig. 2c).",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {
          "AMR": "directional"
        }
      },
      "rs6923761": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Gly168Ser",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": 0.12,
          "ci_low": 0.04,
          "pct_bmi": null,
          "se": null,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (positive = SMALLER reduction)",
          "value": 0.08
        },
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 6e-05,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {}
      },
      "rs9357296": {
        "alt": "G",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.36
        },
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "nausea (moderate or severe) on GLP-1 medication",
        "outcome_kind": "nausea",
        "p_value": 2.6e-28,
        "quotes": [
          {
            "about": "effect size",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "A",
        "requires_t2d": false,
        "transfer": {}
      }
    },
    "ld": {
      "min_r2": 0.8,
      "providers": [
        [
          "published",
          "ok"
        ],
        [
          "published",
          "ok"
        ],
        [
          "published",
          "ok"
        ]
      ]
    },
    "outcomes": {
      "hba1c": {
        "contributors": [],
        "estimate": null,
        "grade": null,
        "kind": "hba1c",
        "notes": [],
        "reason_codes": [
          "DIABETES_STATUS_UNKNOWN"
        ],
        "unit": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)",
        "verdict": "NOT_APPLICABLE"
      },
      "nausea": {
        "contributors": [
          {
            "call_status": "not_on_array",
            "dosage": null,
            "effect_allele": "G",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs9357296",
            "transfer_reason": "ANCESTRY_UNKNOWN",
            "transfer_trace": [
              "ancestry method is 'unknown'"
            ],
            "transfer_verdict": "ABSTAIN"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "nausea",
        "notes": [],
        "reason_codes": [
          "ANCESTRY_UNKNOWN",
          "MISSING_VARIANT"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "ABSTAIN"
      },
      "vomiting": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "C",
            "gene": "GIPR",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs1800437",
            "transfer_reason": "ANCESTRY_UNKNOWN",
            "transfer_trace": [
              "ancestry method is 'unknown'"
            ],
            "transfer_verdict": "ABSTAIN"
          },
          {
            "call_status": "not_on_array",
            "dosage": null,
            "effect_allele": "T",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs11760106",
            "transfer_reason": "ANCESTRY_UNKNOWN",
            "transfer_trace": [
              "ancestry method is 'unknown'"
            ],
            "transfer_verdict": "ABSTAIN"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "vomiting",
        "notes": [],
        "reason_codes": [
          "ANCESTRY_UNKNOWN",
          "NO_PUBLISHED_CI",
          "MISSING_VARIANT",
          "DRUG_NOT_SPECIFIED"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "ABSTAIN"
      },
      "weight": {
        "contributors": [
          {
            "call_status": "not_on_array",
            "dosage": null,
            "effect_allele": "T",
            "gene": "GLP1R",
            "grade": "CONFLICTING",
            "has_published_ci": true,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs10305420",
            "transfer_reason": "ANCESTRY_UNKNOWN",
            "transfer_trace": [
              "ancestry method is 'unknown'"
            ],
            "transfer_verdict": "ABSTAIN"
          }
        ],
        "estimate": null,
        "grade": "CONFLICTING",
        "kind": "weight",
        "notes": [],
        "reason_codes": [
          "ANCESTRY_UNKNOWN",
          "MISSING_VARIANT"
        ],
        "unit": "kg",
        "verdict": "ABSTAIN"
      }
    },
    "population_context": {
      "dataset": "gnomad_r4",
      "fetched": "2026-12-05",
      "groups": [
        "nfe",
        "mid",
        "sas",
        "eas",
        "afr",
        "amr",
        "asj",
        "fin",
        "ami",
        "remaining"
      ],
      "labels": {
        "afr": "African/African American",
        "ami": "Amish",
        "amr": "Admixed American",
        "asj": "Ashkenazi Jewish",
        "eas": "East Asian",
        "fin": "European (Finnish)",
        "mid": "Middle Eastern",
        "nfe": "European (non-Finnish)",
        "remaining": "Remaining",
        "sas": "South Asian"
      },
      "reference_genome": "GRCh38",
      "variants": {
        "rs10305420": {
          "af": {
            "afr": 0.07716732416049264,
            "ami": 0.26206140350877194,
            "amr": 0.29900614620112465,
            "asj": 0.36858789625360233,
            "eas": 0.1435778036476523,
            "fin": 0.39820585457979224,
            "mid": 0.363013698630137,
            "nfe": 0.3822300061813793,
            "remaining": 0.28429517502365187,
            "sas": 0.19171842650103518
          },
          "allele": "T"
        },
        "rs11760106": {
          "af": {
            "afr": 0.09578277302566143,
            "ami": 0.35033259423503327,
            "amr": 0.34852725576436094,
            "asj": 0.40040650406504064,
            "eas": 0.4184006527947776,
            "fin": 0.46085858585858586,
            "mid": 0.42657342657342656,
            "nfe": 0.40865128660159716,
            "remaining": 0.33268858800773693,
            "sas": 0.37627334465195245
          },
          "allele": "T"
        },
        "rs140226575": {
          "af": {
            "afr": 0.002364881509582697,
            "ami": 0.0,
            "amr": 0.05898159344350396,
            "asj": 0.0,
            "eas": 0.0,
            "fin": 0.0,
            "mid": 0.0,
            "nfe": 0.00018147173577715272,
            "remaining": 0.009143407122232916,
            "sas": 0.0
          },
          "allele": "A"
        },
        "rs1800437": {
          "af": {
            "afr": 0.11496192037019184,
            "ami": 0.11648351648351649,
            "amr": 0.13201622399581317,
            "asj": 0.29452449567723343,
            "eas": 0.1985608712563205,
            "fin": 0.22753074739829707,
            "mid": 0.1598639455782313,
            "nfe": 0.20601994880395447,
            "remaining": 0.1976303317535545,
            "sas": 0.1506849315068493
          },
          "allele": "C"
        },
        "rs6923761": {
          "af": {
            "afr": 0.061482516135247085,
            "ami": 0.15494505494505495,
            "amr": 0.18868541530412034,
            "asj": 0.2442329873125721,
            "eas": 0.011636927851047323,
            "fin": 0.2659494148735372,
            "mid": 0.22448979591836735,
            "nfe": 0.3345738577858845,
            "remaining": 0.22542533081285443,
            "sas": 0.14413106594773953
          },
          "allele": "A"
        },
        "rs9357296": {
          "af": {
            "afr": 0.06903695138989256,
            "ami": 0.22587719298245615,
            "amr": 0.2517684045061567,
            "asj": 0.3042099192618224,
            "eas": 0.17713178294573642,
            "fin": 0.31963166888171635,
            "mid": 0.282312925170068,
            "nfe": 0.34339955849889625,
            "remaining": 0.24337121212121213,
            "sas": 0.18594009983361065
          },
          "allele": "G"
        }
      }
    },
    "run_label": null,
    "sources": {
      "dawed2023": {
        "citation": "Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0",
        "label": "Dawed 2023 abstract (PubMed 36528349)",
        "licence": "Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.",
        "text_read": "Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/36528349/"
      },
      "nature2026": {
        "citation": "Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z",
        "label": "Nature 2026 (PMC13190316)",
        "licence": "CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.",
        "text_read": "PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/"
      }
    },
    "study_caveats": [
      "a genome-wide association study of self-reported weight loss and treatment-related side effects in 27,885 people following GLP1 receptor agonist therapy"
    ],
    "variants": {
      "rs10305420": {
        "alt": "T",
        "call_status": "not_on_array",
        "dosage": null,
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "ref": "C"
      },
      "rs11760106": {
        "alt": "T",
        "call_status": "not_on_array",
        "dosage": null,
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs140226575": {
        "alt": "A",
        "call_status": "not_on_array",
        "dosage": null,
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs1800437": {
        "alt": "C",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs6923761": {
        "alt": "A",
        "call_status": "ok",
        "dosage": 0,
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs9357296": {
        "alt": "G",
        "call_status": "not_on_array",
        "dosage": null,
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "A"
      }
    },
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "glp1-response",
  "summary": {
    "ancestry": null,
    "ancestry_method": "unknown",
    "synthetic": false,
    "verdicts": {
      "hba1c": "NOT_APPLICABLE",
      "nausea": "ABSTAIN",
      "vomiting": "ABSTAIN",
      "weight": "ABSTAIN"
    }
  },
  "version": "0.1.0"
}
""", 'george_church/tables/outcomes.tsv': """\
outcome	verdict	point	lo	hi	unit	grade	reason_codes
weight	ABSTAIN				kg	CONFLICTING	ANCESTRY_UNKNOWN,MISSING_VARIANT
hba1c	NOT_APPLICABLE				percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)		DIABETES_STATUS_UNKNOWN
nausea	ABSTAIN				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	ANCESTRY_UNKNOWN,MISSING_VARIANT
vomiting	ABSTAIN				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	ANCESTRY_UNKNOWN,NO_PUBLISHED_CI,MISSING_VARIANT,DRUG_NOT_SPECIFIED
""", 'george_church/tables/population_frequencies.tsv': """\
rsid	effect_allele	nfe	mid	sas	eas	afr	amr	asj	fin	ami	remaining
rs10305420	T	0.382230	0.363014	0.191718	0.143578	0.077167	0.299006	0.368588	0.398206	0.262061	0.284295
rs1800437	C	0.206020	0.159864	0.150685	0.198561	0.114962	0.132016	0.294524	0.227531	0.116484	0.197630
rs11760106	T	0.408651	0.426573	0.376273	0.418401	0.095783	0.348527	0.400407	0.460859	0.350333	0.332689
rs9357296	G	0.343400	0.282313	0.185940	0.177132	0.069037	0.251768	0.304210	0.319632	0.225877	0.243371
rs6923761	A	0.334574	0.224490	0.144131	0.011637	0.061483	0.188685	0.244233	0.265949	0.154945	0.225425
rs140226575	A	0.000181	0.000000	0.000000	0.000000	0.002365	0.058982	0.000000	0.000000	0.000000	0.009143
""", 'george_church/tables/variant_calls.tsv': """\
rsid	gene	effect_allele	call_status	dosage	grade
rs10305420	GLP1R	T	not_on_array		CONFLICTING
rs1800437	GIPR	C	ok	1	GWAS_SIGNIFICANT
rs11760106	GLP1R region (intronic)	T	not_on_array		GWAS_SIGNIFICANT
rs9357296	GLP1R region (intronic)	G	not_on_array		GWAS_SIGNIFICANT
rs6923761	GLP1R	A	ok	0	SINGLE_STUDY
rs140226575	ARRB1	A	not_on_array		SINGLE_STUDY
""", 'report.html': """\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>GLP-1 response: genetic estimate (research use only)</title>
<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}table{border-collapse:collapse;margin:.6rem 0;width:100%;font-size:13px}th,td{border:1px solid #c9d1d9;padding:.3rem .5rem;text-align:left;vertical-align:top}th{background:#f0f3f6}blockquote{margin:.5rem 0;padding:.3rem .8rem;border-left:4px solid #8b949e;background:#f6f8fa}.alert{padding:.6rem .9rem;margin:.8rem 0;border:2px solid #9a6700;background:#fff8c5;font-weight:600}h1{font-size:1.5rem}</style></head><body>
<h1>GLP-1 response: demo (research use only)</h1>
<div class="alert">SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</div>
<div class="alert">Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.</div>
<p>Three runs. The first two use SYNTHETIC genotypes written for this demo. The third is the existing George Church 23andMe reference file shipped with genome-compare. Open each folder for its own report.md and report.html.</p>
<table><thead><tr><th>Run</th><th>What it shows</th><th>Weight</th><th>HbA1c</th><th>Nausea</th><th>Vomiting</th></tr></thead><tbody><tr><td>synthetic_all_six</td><td>Synthetic genome that carries all six variants. Ancestry falls back to the stated self-report because the repo&#x27;s panel cannot infer it.</td><td>REPORT</td><td>REPORT</td><td>RAW_ONLY</td><td>RAW_ONLY</td></tr><tr><td>synthetic_missing_rs10305420</td><td>Synthetic genome without rs10305420: the LD proxy path fires (tags rs9357296 and rs11760106 are present) and is reported with r2.</td><td>ABSTAIN</td><td>REPORT</td><td>RAW_ONLY</td><td>RAW_ONLY</td></tr><tr><td>george_church</td><td>The George Church 23andMe reference file (build 36, 2 of the 6 variants): ancestry cannot be inferred and none is self-reported, so the run abstains.</td><td>ABSTAIN</td><td>NOT_APPLICABLE</td><td>ABSTAIN</td><td>ABSTAIN</td></tr></tbody></table>
<h2>How to read the verdicts</h2>
<ul><li>REPORT: a per-person estimate with an interval. RAW_ONLY: genotype and the published effect, no estimate. ABSTAIN: nothing estimated. NOT_APPLICABLE: the outcome does not apply to the inputs.</li><li>Side-effect outcomes are RAW_ONLY for carriers because the open text prints no per-SNP confidence interval.</li><li>The Church file abstains for every outcome: ancestry cannot be inferred from it with the repo&#x27;s panel and none was given.</li><li>In the proxy run the published r2 values are unsigned (no allele phase), so the proxy is reported and not used.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'report.md': """\
# GLP-1 response: demo (research use only)

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

> **Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.**

Three runs. The first two use SYNTHETIC genotypes written for this demo. The third is the existing George Church 23andMe reference file shipped with genome-compare. Open each folder for its own report.md and report.html.

| Run | What it shows | Weight | HbA1c | Nausea | Vomiting |
|---|---|---|---|---|---|
| synthetic_all_six | Synthetic genome that carries all six variants. Ancestry falls back to the stated self-report because the repo's panel cannot infer it. | REPORT | REPORT | RAW_ONLY | RAW_ONLY |
| synthetic_missing_rs10305420 | Synthetic genome without rs10305420: the LD proxy path fires (tags rs9357296 and rs11760106 are present) and is reported with r2. | ABSTAIN | REPORT | RAW_ONLY | RAW_ONLY |
| george_church | The George Church 23andMe reference file (build 36, 2 of the 6 variants): ancestry cannot be inferred and none is self-reported, so the run abstains. | ABSTAIN | NOT_APPLICABLE | ABSTAIN | ABSTAIN |

## How to read the verdicts

- REPORT: a per-person estimate with an interval. RAW_ONLY: genotype and the published effect, no estimate. ABSTAIN: nothing estimated. NOT_APPLICABLE: the outcome does not apply to the inputs.
- Side-effect outcomes are RAW_ONLY for carriers because the open text prints no per-SNP confidence interval.
- The Church file abstains for every outcome: ancestry cannot be inferred from it with the repo's panel and none was given.
- In the proxy run the published r2 values are unsigned (no allele phase), so the proxy is reported and not used.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'result.json': """\
{
  "data": {
    "runs": [
      "george_church",
      "synthetic_all_six",
      "synthetic_missing_rs10305420"
    ]
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "glp1-response",
  "summary": {
    "runs": {
      "george_church": {
        "hba1c": "NOT_APPLICABLE",
        "nausea": "ABSTAIN",
        "vomiting": "ABSTAIN",
        "weight": "ABSTAIN"
      },
      "synthetic_all_six": {
        "hba1c": "REPORT",
        "nausea": "RAW_ONLY",
        "vomiting": "RAW_ONLY",
        "weight": "REPORT"
      },
      "synthetic_missing_rs10305420": {
        "hba1c": "REPORT",
        "nausea": "RAW_ONLY",
        "vomiting": "RAW_ONLY",
        "weight": "ABSTAIN"
      }
    },
    "synthetic": true
  },
  "version": "0.1.0"
}
""", 'synthetic_all_six/input_qc.json': """\
{
  "build": "GRCh37",
  "build_conflict": false,
  "call_detail": {},
  "declared_build": "GRCh37",
  "format": "23andme",
  "input_file": "synthetic_all_six_23andme.txt",
  "input_sha256": "f552b3b9a14328bbe7d9cff3a0d9cc78f81b448c679c7a5cec4286667d269fb8",
  "n_calls_read": 6,
  "n_no_call": 0,
  "notes": [],
  "positions_verified": true,
  "strand": {
    "rs10305420": "forward",
    "rs11760106": "forward",
    "rs140226575": "forward",
    "rs1800437": "either",
    "rs6923761": "forward",
    "rs9357296": "forward"
  },
  "strand_flipped": []
}
""", 'synthetic_all_six/report.html': """\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>GLP-1 response: genetic estimate (research use only)</title>
<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}table{border-collapse:collapse;margin:.6rem 0;width:100%;font-size:13px}th,td{border:1px solid #c9d1d9;padding:.3rem .5rem;text-align:left;vertical-align:top}th{background:#f0f3f6}blockquote{margin:.5rem 0;padding:.3rem .8rem;border-left:4px solid #8b949e;background:#f6f8fa}.alert{padding:.6rem .9rem;margin:.8rem 0;border:2px solid #9a6700;background:#fff8c5;font-weight:600}h1{font-size:1.5rem}</style></head><body>
<h1>GLP-1 response: genetic estimate (research use only)</h1>
<div class="alert">SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</div>
<div class="alert">Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.</div>
<h2>Summary</h2>
<table><thead><tr><th>Outcome</th><th>Transferability verdict</th><th>Genetic estimate</th><th>Evidence grade</th></tr></thead><tbody><tr><td>Weight loss</td><td>REPORT</td><td>0.76 kg more weight loss than a person with no effect alleles (95% CI 0.34 to 1.27 kg).</td><td>CONFLICTING</td></tr><tr><td>HbA1c response</td><td>REPORT</td><td>+0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.</td><td>SINGLE_STUDY</td></tr><tr><td>Nausea</td><td>RAW_ONLY</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr><tr><td>Vomiting</td><td>RAW_ONLY</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr></tbody></table>
<h2>Clinical context</h2>
<table><thead><tr><th>Age</th><th>Sex</th><th>BMI</th><th>Diabetes</th><th>Drug</th></tr></thead><tbody><tr><td>52</td><td>F</td><td>35.1</td><td>yes</td><td>tirzepatide</td></tr></tbody></table>
<p>Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.</p>
<blockquote>“each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”<br><small>— Nature 2026 (PMC13190316) (age)</small></blockquote>
<blockquote>“ΔBMI% = −12.2% in women versus −10.0% in men”<br><small>— Nature 2026 (PMC13190316) (sex)</small></blockquote>
<blockquote>“Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”<br><small>— Nature 2026 (PMC13190316) (drug)</small></blockquote>
<blockquote>“has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”<br><small>— Nature 2026 (PMC13190316) (bmi)</small></blockquote>
<blockquote>“with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”<br><small>— Nature 2026 (PMC13190316) (t2d)</small></blockquote>
<blockquote>“GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”<br><small>— Nature 2026 (PMC13190316) (ancestry)</small></blockquote>
<blockquote>“this model explained about 21.4% of variance in percentage BMI loss”<br><small>— Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)</small></blockquote>
<blockquote>“with most of the variance explained by non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (combined model, held-out test set)</small></blockquote>
<blockquote>“the contribution from genetics was relatively modest compared with that from non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (nausea and vomiting models)</small></blockquote>
<h2>Genetic estimates</h2>
<h3>Weight loss: REPORT: a per-person estimate with an interval is shown</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>Genetic shift: 0.76 kg more weight loss than a person with no effect alleles (95% CI 0.34 to 1.27 kg).</p>
<p>Evidence grade (weakest contributing variant): CONFLICTING.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>called</td><td>1 x T</td><td>REPORT</td><td>CONFLICTING</td><td>yes</td></tr></tbody></table>
<h3>HbA1c response: REPORT: a per-person estimate with an interval is shown</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>Genetic shift: +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.</p>
<p>Evidence grade (weakest contributing variant): SINGLE_STUDY.</p>
<p>rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.</p>
<p>rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs6923761</td><td>GLP1R</td><td>called</td><td>1 x A</td><td>REPORT</td><td>SINGLE_STUDY</td><td>yes</td></tr><tr><td>rs140226575</td><td>ARRB1</td><td>called</td><td>0 x A</td><td>REPORT</td><td>SINGLE_STUDY</td><td>no</td></tr></tbody></table>
<h3>Nausea: RAW_ONLY: genotype and the published effect are shown, no per-person estimate</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.</p>
<p>NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>called</td><td>1 x G</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>Published per-allele effect, rs9357296 (reference only, not a personal estimate): 1.36 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<h3>Vomiting: RAW_ONLY: genotype and the published effect are shown, no per-person estimate</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.</p>
<p>NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs1800437</td><td>GIPR</td><td>called</td><td>1 x C</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>called</td><td>1 x T</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>Published per-allele effect, rs1800437 (reference only, not a personal estimate): 1.83 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<p>Published per-allele effect, rs11760106 (reference only, not a personal estimate): 1.57 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<h2>Ancestry and transferability</h2>
<p>Ancestry used: EUR. Method: self-report (fallback: inference failed). High-Fst markers matched: 0 of 30 required.</p>
<p>Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.</p>
<p>Self-reported ancestry used as a stated fallback.</p>
<h2>Variants and evidence</h2>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Outcome</th><th>Effect allele</th><th>This genome</th><th>Published per-allele effect</th><th>Grade</th><th>n</th><th>P</th><th>Discovery population</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>weight loss</td><td>T</td><td>called</td><td>-0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34)</td><td>CONFLICTING</td><td>15,237</td><td>2.9e-10</td><td>Self-reported survey (23andMe); European-ancestry discovery, other groups retested</td></tr><tr><td>rs1800437</td><td>GIPR</td><td>vomiting (moderate or severe) on tirzepatide</td><td>C</td><td>called</td><td>1.83 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>5.1e-09</td><td>Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>vomiting (moderate or severe) on GLP-1 medication</td><td>T</td><td>called</td><td>1.57 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.5e-27</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>nausea (moderate or severe) on GLP-1 medication</td><td>G</td><td>called</td><td>1.36 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.6e-28</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs6923761</td><td>GLP1R</td><td>HbA1c reduction at 6 months</td><td>A</td><td>called</td><td>0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12)</td><td>SINGLE_STUDY</td><td>4,571</td><td>6.0e-05</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr><tr><td>rs140226575</td><td>ARRB1</td><td>HbA1c reduction at 6 months</td><td>A</td><td>called</td><td>-0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text)</td><td>SINGLE_STUDY</td><td>4,571</td><td>5.2e-06</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr></tbody></table>
<blockquote>“approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)</small></blockquote>
<blockquote>“We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: sample size)</small></blockquote>
<blockquote>“rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: P value)</small></blockquote>
<blockquote>“We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”<br><small>— Nature 2026 (PMC13190316) (rs10305420: discovery population)</small></blockquote>
<blockquote>“In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: drug)</small></blockquote>
<blockquote>“although with opposite directionality to our study”<br><small>— Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))</small></blockquote>
<blockquote>“The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: effect size)</small></blockquote>
<blockquote>“missense variant within GIPR (rs1800437, P = 5.1 × 10−9”<br><small>— Nature 2026 (PMC13190316) (rs1800437: P value)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: discovery population)</small></blockquote>
<blockquote>“No evidence of effect was observed within the semaglutide population (Fig. 2c).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: drug)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: effect size)</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs11760106: drug)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: effect size)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs9357296: drug)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)</small></blockquote>
<blockquote>“A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))</small></blockquote>
<h3>Sources</h3>
<ul><li>Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.</li><li>Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher&#x27;s). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.</li></ul>
<h2>Population context (gnomAD allele frequency)</h2>
<div class="alert">Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.</div>
<table><thead><tr><th>Variant (allele)</th><th>European (non-Finnish)</th><th>Middle Eastern</th><th>South Asian</th><th>East Asian</th><th>African/African American</th><th>Admixed American</th><th>Ashkenazi Jewish</th><th>European (Finnish)</th><th>Amish</th><th>Remaining</th></tr></thead><tbody><tr><td>rs10305420 (T)</td><td>0.382</td><td>0.363</td><td>0.192</td><td>0.144</td><td>0.077</td><td>0.299</td><td>0.369</td><td>0.398</td><td>0.262</td><td>0.284</td></tr><tr><td>rs1800437 (C)</td><td>0.206</td><td>0.16</td><td>0.151</td><td>0.199</td><td>0.115</td><td>0.132</td><td>0.295</td><td>0.228</td><td>0.116</td><td>0.198</td></tr><tr><td>rs11760106 (T)</td><td>0.409</td><td>0.427</td><td>0.376</td><td>0.418</td><td>0.096</td><td>0.349</td><td>0.4</td><td>0.461</td><td>0.35</td><td>0.333</td></tr><tr><td>rs9357296 (G)</td><td>0.343</td><td>0.282</td><td>0.186</td><td>0.177</td><td>0.069</td><td>0.252</td><td>0.304</td><td>0.32</td><td>0.226</td><td>0.243</td></tr><tr><td>rs6923761 (A)</td><td>0.335</td><td>0.224</td><td>0.144</td><td>0.012</td><td>0.061</td><td>0.189</td><td>0.244</td><td>0.266</td><td>0.155</td><td>0.225</td></tr><tr><td>rs140226575 (A)</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0.002</td><td>0.059</td><td>0</td><td>0</td><td>0</td><td>0.009</td></tr></tbody></table>
<p>gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.</p>
<h2>What this does not do</h2>
<ul><li>It is not a treatment recommendation and is not a medical device.</li><li>It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.</li><li>It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.</li><li>It does not give a confident estimate when ancestry is unknown or far from the discovery population.</li><li>The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
<p>Per-file details (build, strand, file hash) are in input_qc.json.</p>
</body></html>
""", 'synthetic_all_six/report.md': """\
# GLP-1 response: genetic estimate (research use only)

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

> **Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.**

## Summary

| Outcome | Transferability verdict | Genetic estimate | Evidence grade |
|---|---|---|---|
| Weight loss | REPORT | 0.76 kg more weight loss than a person with no effect alleles (95% CI 0.34 to 1.27 kg). | CONFLICTING |
| HbA1c response | REPORT | +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction. | SINGLE_STUDY |
| Nausea | RAW_ONLY | none | GWAS_SIGNIFICANT |
| Vomiting | RAW_ONLY | none | GWAS_SIGNIFICANT |

## Clinical context

| Age | Sex | BMI | Diabetes | Drug |
|---|---|---|---|---|
| 52 | F | 35.1 | yes | tirzepatide |

Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.

> “each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”
> — Nature 2026 (PMC13190316) (age)

> “ΔBMI% = −12.2% in women versus −10.0% in men”
> — Nature 2026 (PMC13190316) (sex)

> “Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”
> — Nature 2026 (PMC13190316) (drug)

> “has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”
> — Nature 2026 (PMC13190316) (bmi)

> “with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”
> — Nature 2026 (PMC13190316) (t2d)

> “GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”
> — Nature 2026 (PMC13190316) (ancestry)

> “this model explained about 21.4% of variance in percentage BMI loss”
> — Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)

> “with most of the variance explained by non-genetic factors”
> — Nature 2026 (PMC13190316) (combined model, held-out test set)

> “the contribution from genetics was relatively modest compared with that from non-genetic factors”
> — Nature 2026 (PMC13190316) (nausea and vomiting models)

## Genetic estimates

### Weight loss: REPORT: a per-person estimate with an interval is shown

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

Genetic shift: 0.76 kg more weight loss than a person with no effect alleles (95% CI 0.34 to 1.27 kg).

Evidence grade (weakest contributing variant): CONFLICTING.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | called | 1 x T | REPORT | CONFLICTING | yes |

### HbA1c response: REPORT: a per-person estimate with an interval is shown

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

Genetic shift: +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.

Evidence grade (weakest contributing variant): SINGLE_STUDY.

rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.

rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs6923761 | GLP1R | called | 1 x A | REPORT | SINGLE_STUDY | yes |
| rs140226575 | ARRB1 | called | 0 x A | REPORT | SINGLE_STUDY | no |

### Nausea: RAW_ONLY: genotype and the published effect are shown, no per-person estimate

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.

NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs9357296 | GLP1R region (intronic) | called | 1 x G | REPORT | GWAS_SIGNIFICANT | no |

Published per-allele effect, rs9357296 (reference only, not a personal estimate): 1.36 odds ratio per effect allele (risk) (no CI printed in the open text).

### Vomiting: RAW_ONLY: genotype and the published effect are shown, no per-person estimate

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.

NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs1800437 | GIPR | called | 1 x C | REPORT | GWAS_SIGNIFICANT | no |
| rs11760106 | GLP1R region (intronic) | called | 1 x T | REPORT | GWAS_SIGNIFICANT | no |

Published per-allele effect, rs1800437 (reference only, not a personal estimate): 1.83 odds ratio per effect allele (risk) (no CI printed in the open text).

Published per-allele effect, rs11760106 (reference only, not a personal estimate): 1.57 odds ratio per effect allele (risk) (no CI printed in the open text).

## Ancestry and transferability

Ancestry used: EUR. Method: self-report (fallback: inference failed). High-Fst markers matched: 0 of 30 required.

Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.

Self-reported ancestry used as a stated fallback.

## Variants and evidence

| Variant | Gene | Outcome | Effect allele | This genome | Published per-allele effect | Grade | n | P | Discovery population |
|---|---|---|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | weight loss | T | called | -0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34) | CONFLICTING | 15,237 | 2.9e-10 | Self-reported survey (23andMe); European-ancestry discovery, other groups retested |
| rs1800437 | GIPR | vomiting (moderate or severe) on tirzepatide | C | called | 1.83 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 5.1e-09 | Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people |
| rs11760106 | GLP1R region (intronic) | vomiting (moderate or severe) on GLP-1 medication | T | called | 1.57 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.5e-27 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs9357296 | GLP1R region (intronic) | nausea (moderate or severe) on GLP-1 medication | G | called | 1.36 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.6e-28 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs6923761 | GLP1R | HbA1c reduction at 6 months | A | called | 0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12) | SINGLE_STUDY | 4,571 | 6.0e-05 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |
| rs140226575 | ARRB1 | HbA1c reduction at 6 months | A | called | -0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text) | SINGLE_STUDY | 4,571 | 5.2e-06 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |

> “approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”
> — Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)

> “We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”
> — Nature 2026 (PMC13190316) (rs10305420: sample size)

> “rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”
> — Nature 2026 (PMC13190316) (rs10305420: P value)

> “We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”
> — Nature 2026 (PMC13190316) (rs10305420: discovery population)

> “In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”
> — Nature 2026 (PMC13190316) (rs10305420: drug)

> “although with opposite directionality to our study”
> — Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))

> “The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”
> — Nature 2026 (PMC13190316) (rs1800437: effect size)

> “missense variant within GIPR (rs1800437, P = 5.1 × 10−9”
> — Nature 2026 (PMC13190316) (rs1800437: P value)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: discovery population)

> “No evidence of effect was observed within the semaglutide population (Fig. 2c).”
> — Nature 2026 (PMC13190316) (rs1800437: drug)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: effect size)

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs11760106: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs11760106: drug)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: effect size)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs9357296: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs9357296: drug)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)

> “A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))

### Sources

- Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.
- Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.

## Population context (gnomAD allele frequency)

> **Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.**

| Variant (allele) | European (non-Finnish) | Middle Eastern | South Asian | East Asian | African/African American | Admixed American | Ashkenazi Jewish | European (Finnish) | Amish | Remaining |
|---|---|---|---|---|---|---|---|---|---|---|
| rs10305420 (T) | 0.382 | 0.363 | 0.192 | 0.144 | 0.077 | 0.299 | 0.369 | 0.398 | 0.262 | 0.284 |
| rs1800437 (C) | 0.206 | 0.16 | 0.151 | 0.199 | 0.115 | 0.132 | 0.295 | 0.228 | 0.116 | 0.198 |
| rs11760106 (T) | 0.409 | 0.427 | 0.376 | 0.418 | 0.096 | 0.349 | 0.4 | 0.461 | 0.35 | 0.333 |
| rs9357296 (G) | 0.343 | 0.282 | 0.186 | 0.177 | 0.069 | 0.252 | 0.304 | 0.32 | 0.226 | 0.243 |
| rs6923761 (A) | 0.335 | 0.224 | 0.144 | 0.012 | 0.061 | 0.189 | 0.244 | 0.266 | 0.155 | 0.225 |
| rs140226575 (A) | 0 | 0 | 0 | 0 | 0.002 | 0.059 | 0 | 0 | 0 | 0.009 |

gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.

## What this does not do

- It is not a treatment recommendation and is not a medical device.
- It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.
- It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.
- It does not give a confident estimate when ancestry is unknown or far from the discovery population.
- The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.

Per-file details (build, strand, file hash) are in input_qc.json.
""", 'synthetic_all_six/result.json': """\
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
    "clinical_context": {
      "genetics_vs_rest": [
        {
          "about": "non-genetic model of percentage BMI loss",
          "quote": "this model explained about 21.4% of variance in percentage BMI loss",
          "source": "nature2026"
        },
        {
          "about": "combined model, held-out test set",
          "quote": "with most of the variance explained by non-genetic factors",
          "source": "nature2026"
        },
        {
          "about": "nausea and vomiting models",
          "quote": "the contribution from genetics was relatively modest compared with that from non-genetic factors",
          "source": "nature2026"
        }
      ],
      "inputs": {
        "age": 52,
        "bmi": 35.1,
        "diabetes": true,
        "drug": "tirzepatide",
        "sex": "F"
      },
      "missing": [],
      "quoted_predictors": [
        {
          "factor": "age",
          "quote": "each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)",
          "source": "nature2026"
        },
        {
          "factor": "sex",
          "quote": "\\u0394BMI% = \\u221212.2% in women versus \\u221210.0% in men",
          "source": "nature2026"
        },
        {
          "factor": "drug",
          "quote": "Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m\\u22122",
          "source": "nature2026"
        },
        {
          "factor": "bmi",
          "quote": "has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)",
          "source": "nature2026"
        },
        {
          "factor": "t2d",
          "quote": "with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis",
          "source": "nature2026"
        },
        {
          "factor": "ancestry",
          "quote": "GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry",
          "source": "nature2026"
        }
      ],
      "statement": "Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it."
    },
    "evidence": {
      "rs10305420": {
        "alt": "T",
        "conflicting": true,
        "consequence": "missense p.Pro7Leu (signal peptide)",
        "discovery_label": "Self-reported survey (23andMe); European-ancestry discovery, other groups retested",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": -0.34,
          "ci_low": -1.27,
          "pct_bmi": -0.641,
          "se": null,
          "type": "beta",
          "unit": "kg per effect allele (negative = more weight loss)",
          "value": -0.76
        },
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "n": 15237,
        "outcome": "weight loss",
        "outcome_kind": "weight",
        "p_value": 2.9e-10,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [\\u22121.27, \\u22120.34] kg)",
            "source": "nature2026"
          },
          {
            "about": "sample size",
            "quote": "We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "rs10305420 (P = 2.9 \\u00d7 10\\u221210, reference allele C, effect allele T)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)",
            "source": "nature2026"
          },
          {
            "about": "conflicting prior evidence",
            "quote": "although with opposite directionality to our study",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "AFR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "EAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "SAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "MID retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          }
        ],
        "ref": "C",
        "requires_t2d": false,
        "transfer": {
          "AFR": "directional",
          "AMR": "directional",
          "EAS": "directional",
          "MID": "directional",
          "SAS": "directional"
        }
      },
      "rs11760106": {
        "alt": "T",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.57
        },
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on GLP-1 medication",
        "outcome_kind": "vomiting",
        "p_value": 2.5e-27,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {}
      },
      "rs140226575": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Thr370Met",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": 0.06,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (negative = GREATER reduction)",
          "value": -0.25
        },
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 5.2e-06,
        "quotes": [
          {
            "about": "effect size",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          },
          {
            "about": "AMR retest (similar_effect)",
            "quote": "A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {
          "AMR": "similar_effect"
        }
      },
      "rs1800437": {
        "alt": "C",
        "conflicting": false,
        "consequence": "missense p.Glu354Gln",
        "discovery_label": "Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.83
        },
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on tirzepatide",
        "outcome_kind": "vomiting",
        "p_value": 5.1e-09,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "missense variant within GIPR (rs1800437, P = 5.1 \\u00d7 10\\u22129",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "No evidence of effect was observed within the semaglutide population (Fig. 2c).",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {
          "AMR": "directional"
        }
      },
      "rs6923761": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Gly168Ser",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": 0.12,
          "ci_low": 0.04,
          "pct_bmi": null,
          "se": null,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (positive = SMALLER reduction)",
          "value": 0.08
        },
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 6e-05,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {}
      },
      "rs9357296": {
        "alt": "G",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.36
        },
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "nausea (moderate or severe) on GLP-1 medication",
        "outcome_kind": "nausea",
        "p_value": 2.6e-28,
        "quotes": [
          {
            "about": "effect size",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "A",
        "requires_t2d": false,
        "transfer": {}
      }
    },
    "ld": {
      "min_r2": 0.8,
      "providers": []
    },
    "outcomes": {
      "hba1c": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "A",
            "gene": "GLP1R",
            "grade": "SINGLE_STUDY",
            "has_published_ci": true,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs6923761",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          },
          {
            "call_status": "ok",
            "dosage": 0,
            "effect_allele": "A",
            "gene": "ARRB1",
            "grade": "SINGLE_STUDY",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs140226575",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": {
          "baseline": false,
          "hi": 0.12,
          "lo": 0.04,
          "point": 0.08,
          "proxy_based": false,
          "type": "beta",
          "unit": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)"
        },
        "grade": "SINGLE_STUDY",
        "kind": "hba1c",
        "notes": [
          "rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.",
          "rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide."
        ],
        "reason_codes": [
          "DISCOVERY_MATCH"
        ],
        "unit": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)",
        "verdict": "REPORT"
      },
      "nausea": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "G",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs9357296",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "nausea",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH",
          "NO_PUBLISHED_CI"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "RAW_ONLY"
      },
      "vomiting": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "C",
            "gene": "GIPR",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs1800437",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          },
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "T",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs11760106",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "vomiting",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH",
          "NO_PUBLISHED_CI"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "RAW_ONLY"
      },
      "weight": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "T",
            "gene": "GLP1R",
            "grade": "CONFLICTING",
            "has_published_ci": true,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs10305420",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": {
          "baseline": false,
          "hi": -0.34,
          "lo": -1.27,
          "point": -0.76,
          "proxy_based": false,
          "type": "beta",
          "unit": "kg"
        },
        "grade": "CONFLICTING",
        "kind": "weight",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH"
        ],
        "unit": "kg",
        "verdict": "REPORT"
      }
    },
    "population_context": {
      "dataset": "gnomad_r4",
      "fetched": "2026-12-05",
      "groups": [
        "nfe",
        "mid",
        "sas",
        "eas",
        "afr",
        "amr",
        "asj",
        "fin",
        "ami",
        "remaining"
      ],
      "labels": {
        "afr": "African/African American",
        "ami": "Amish",
        "amr": "Admixed American",
        "asj": "Ashkenazi Jewish",
        "eas": "East Asian",
        "fin": "European (Finnish)",
        "mid": "Middle Eastern",
        "nfe": "European (non-Finnish)",
        "remaining": "Remaining",
        "sas": "South Asian"
      },
      "reference_genome": "GRCh38",
      "variants": {
        "rs10305420": {
          "af": {
            "afr": 0.07716732416049264,
            "ami": 0.26206140350877194,
            "amr": 0.29900614620112465,
            "asj": 0.36858789625360233,
            "eas": 0.1435778036476523,
            "fin": 0.39820585457979224,
            "mid": 0.363013698630137,
            "nfe": 0.3822300061813793,
            "remaining": 0.28429517502365187,
            "sas": 0.19171842650103518
          },
          "allele": "T"
        },
        "rs11760106": {
          "af": {
            "afr": 0.09578277302566143,
            "ami": 0.35033259423503327,
            "amr": 0.34852725576436094,
            "asj": 0.40040650406504064,
            "eas": 0.4184006527947776,
            "fin": 0.46085858585858586,
            "mid": 0.42657342657342656,
            "nfe": 0.40865128660159716,
            "remaining": 0.33268858800773693,
            "sas": 0.37627334465195245
          },
          "allele": "T"
        },
        "rs140226575": {
          "af": {
            "afr": 0.002364881509582697,
            "ami": 0.0,
            "amr": 0.05898159344350396,
            "asj": 0.0,
            "eas": 0.0,
            "fin": 0.0,
            "mid": 0.0,
            "nfe": 0.00018147173577715272,
            "remaining": 0.009143407122232916,
            "sas": 0.0
          },
          "allele": "A"
        },
        "rs1800437": {
          "af": {
            "afr": 0.11496192037019184,
            "ami": 0.11648351648351649,
            "amr": 0.13201622399581317,
            "asj": 0.29452449567723343,
            "eas": 0.1985608712563205,
            "fin": 0.22753074739829707,
            "mid": 0.1598639455782313,
            "nfe": 0.20601994880395447,
            "remaining": 0.1976303317535545,
            "sas": 0.1506849315068493
          },
          "allele": "C"
        },
        "rs6923761": {
          "af": {
            "afr": 0.061482516135247085,
            "ami": 0.15494505494505495,
            "amr": 0.18868541530412034,
            "asj": 0.2442329873125721,
            "eas": 0.011636927851047323,
            "fin": 0.2659494148735372,
            "mid": 0.22448979591836735,
            "nfe": 0.3345738577858845,
            "remaining": 0.22542533081285443,
            "sas": 0.14413106594773953
          },
          "allele": "A"
        },
        "rs9357296": {
          "af": {
            "afr": 0.06903695138989256,
            "ami": 0.22587719298245615,
            "amr": 0.2517684045061567,
            "asj": 0.3042099192618224,
            "eas": 0.17713178294573642,
            "fin": 0.31963166888171635,
            "mid": 0.282312925170068,
            "nfe": 0.34339955849889625,
            "remaining": 0.24337121212121213,
            "sas": 0.18594009983361065
          },
          "allele": "G"
        }
      }
    },
    "run_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "sources": {
      "dawed2023": {
        "citation": "Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0",
        "label": "Dawed 2023 abstract (PubMed 36528349)",
        "licence": "Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.",
        "text_read": "Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/36528349/"
      },
      "nature2026": {
        "citation": "Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z",
        "label": "Nature 2026 (PMC13190316)",
        "licence": "CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.",
        "text_read": "PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/"
      }
    },
    "study_caveats": [
      "a genome-wide association study of self-reported weight loss and treatment-related side effects in 27,885 people following GLP1 receptor agonist therapy"
    ],
    "variants": {
      "rs10305420": {
        "alt": "T",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "ref": "C"
      },
      "rs11760106": {
        "alt": "T",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs140226575": {
        "alt": "A",
        "call_status": "ok",
        "dosage": 0,
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs1800437": {
        "alt": "C",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs6923761": {
        "alt": "A",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs9357296": {
        "alt": "G",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "A"
      }
    },
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "glp1-response",
  "summary": {
    "ancestry": "EUR",
    "ancestry_method": "self_report",
    "synthetic": true,
    "verdicts": {
      "hba1c": "REPORT",
      "nausea": "RAW_ONLY",
      "vomiting": "RAW_ONLY",
      "weight": "REPORT"
    }
  },
  "version": "0.1.0"
}
""", 'synthetic_all_six/tables/outcomes.tsv': """\
outcome	verdict	point	lo	hi	unit	grade	reason_codes
weight	REPORT	-0.76	-1.27	-0.34	kg	CONFLICTING	DISCOVERY_MATCH
hba1c	REPORT	0.08	0.04	0.12	percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)	SINGLE_STUDY	DISCOVERY_MATCH
nausea	RAW_ONLY				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	DISCOVERY_MATCH,NO_PUBLISHED_CI
vomiting	RAW_ONLY				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	DISCOVERY_MATCH,NO_PUBLISHED_CI
""", 'synthetic_all_six/tables/population_frequencies.tsv': """\
rsid	effect_allele	nfe	mid	sas	eas	afr	amr	asj	fin	ami	remaining
rs10305420	T	0.382230	0.363014	0.191718	0.143578	0.077167	0.299006	0.368588	0.398206	0.262061	0.284295
rs1800437	C	0.206020	0.159864	0.150685	0.198561	0.114962	0.132016	0.294524	0.227531	0.116484	0.197630
rs11760106	T	0.408651	0.426573	0.376273	0.418401	0.095783	0.348527	0.400407	0.460859	0.350333	0.332689
rs9357296	G	0.343400	0.282313	0.185940	0.177132	0.069037	0.251768	0.304210	0.319632	0.225877	0.243371
rs6923761	A	0.334574	0.224490	0.144131	0.011637	0.061483	0.188685	0.244233	0.265949	0.154945	0.225425
rs140226575	A	0.000181	0.000000	0.000000	0.000000	0.002365	0.058982	0.000000	0.000000	0.000000	0.009143
""", 'synthetic_all_six/tables/variant_calls.tsv': """\
rsid	gene	effect_allele	call_status	dosage	grade
rs10305420	GLP1R	T	ok	1	CONFLICTING
rs1800437	GIPR	C	ok	1	GWAS_SIGNIFICANT
rs11760106	GLP1R region (intronic)	T	ok	1	GWAS_SIGNIFICANT
rs9357296	GLP1R region (intronic)	G	ok	1	GWAS_SIGNIFICANT
rs6923761	GLP1R	A	ok	1	SINGLE_STUDY
rs140226575	ARRB1	A	ok	0	SINGLE_STUDY
""", 'synthetic_missing_rs10305420/input_qc.json': """\
{
  "build": "GRCh37",
  "build_conflict": false,
  "call_detail": {},
  "declared_build": "GRCh37",
  "format": "23andme",
  "input_file": "synthetic_missing_rs10305420_23andme.txt",
  "input_sha256": "d7ec37b2faa9a3c56fa75947222f21d38f17a8506d3444c6fe7bc367cf687d8b",
  "n_calls_read": 5,
  "n_no_call": 0,
  "notes": [],
  "positions_verified": true,
  "strand": {
    "rs11760106": "forward",
    "rs140226575": "forward",
    "rs1800437": "either",
    "rs6923761": "forward",
    "rs9357296": "forward"
  },
  "strand_flipped": []
}
""", 'synthetic_missing_rs10305420/report.html': """\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>GLP-1 response: genetic estimate (research use only)</title>
<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#1b1f24}table{border-collapse:collapse;margin:.6rem 0;width:100%;font-size:13px}th,td{border:1px solid #c9d1d9;padding:.3rem .5rem;text-align:left;vertical-align:top}th{background:#f0f3f6}blockquote{margin:.5rem 0;padding:.3rem .8rem;border-left:4px solid #8b949e;background:#f6f8fa}.alert{padding:.6rem .9rem;margin:.8rem 0;border:2px solid #9a6700;background:#fff8c5;font-weight:600}h1{font-size:1.5rem}</style></head><body>
<h1>GLP-1 response: genetic estimate (research use only)</h1>
<div class="alert">SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</div>
<div class="alert">Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.</div>
<h2>Summary</h2>
<table><thead><tr><th>Outcome</th><th>Transferability verdict</th><th>Genetic estimate</th><th>Evidence grade</th></tr></thead><tbody><tr><td>Weight loss</td><td>ABSTAIN</td><td>none</td><td>CONFLICTING</td></tr><tr><td>HbA1c response</td><td>REPORT</td><td>+0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.</td><td>SINGLE_STUDY</td></tr><tr><td>Nausea</td><td>RAW_ONLY</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr><tr><td>Vomiting</td><td>RAW_ONLY</td><td>none</td><td>GWAS_SIGNIFICANT</td></tr></tbody></table>
<h2>Clinical context</h2>
<table><thead><tr><th>Age</th><th>Sex</th><th>BMI</th><th>Diabetes</th><th>Drug</th></tr></thead><tbody><tr><td>52</td><td>F</td><td>35.1</td><td>yes</td><td>tirzepatide</td></tr></tbody></table>
<p>Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.</p>
<blockquote>“each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”<br><small>— Nature 2026 (PMC13190316) (age)</small></blockquote>
<blockquote>“ΔBMI% = −12.2% in women versus −10.0% in men”<br><small>— Nature 2026 (PMC13190316) (sex)</small></blockquote>
<blockquote>“Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”<br><small>— Nature 2026 (PMC13190316) (drug)</small></blockquote>
<blockquote>“has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”<br><small>— Nature 2026 (PMC13190316) (bmi)</small></blockquote>
<blockquote>“with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”<br><small>— Nature 2026 (PMC13190316) (t2d)</small></blockquote>
<blockquote>“GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”<br><small>— Nature 2026 (PMC13190316) (ancestry)</small></blockquote>
<blockquote>“this model explained about 21.4% of variance in percentage BMI loss”<br><small>— Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)</small></blockquote>
<blockquote>“with most of the variance explained by non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (combined model, held-out test set)</small></blockquote>
<blockquote>“the contribution from genetics was relatively modest compared with that from non-genetic factors”<br><small>— Nature 2026 (PMC13190316) (nausea and vomiting models)</small></blockquote>
<h2>Genetic estimates</h2>
<h3>Weight loss: ABSTAIN: nothing is estimated</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.</p>
<p>MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>not on the array</td><td>n/a</td><td>REPORT</td><td>CONFLICTING</td><td>yes</td></tr></tbody></table>
<p>Proxy considered for rs10305420: tag rs9357296, r2 = 0.75 (not stated in the text read); not used because orientation unknown.</p>
<p>Proxy considered for rs10305420: tag rs11760106, r2 = 0.57 (not stated in the text read); not used because orientation unknown.</p>
<h3>HbA1c response: REPORT: a per-person estimate with an interval is shown</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>Genetic shift: +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.</p>
<p>Evidence grade (weakest contributing variant): SINGLE_STUDY.</p>
<p>rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.</p>
<p>rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs6923761</td><td>GLP1R</td><td>called</td><td>1 x A</td><td>REPORT</td><td>SINGLE_STUDY</td><td>yes</td></tr><tr><td>rs140226575</td><td>ARRB1</td><td>called</td><td>0 x A</td><td>REPORT</td><td>SINGLE_STUDY</td><td>no</td></tr></tbody></table>
<h3>Nausea: RAW_ONLY: genotype and the published effect are shown, no per-person estimate</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.</p>
<p>NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>called</td><td>1 x G</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>Published per-allele effect, rs9357296 (reference only, not a personal estimate): 1.36 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<h3>Vomiting: RAW_ONLY: genotype and the published effect are shown, no per-person estimate</h3>
<p>Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.</p>
<p>DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.</p>
<p>NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.</p>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Genotype call</th><th>Effect-allele dosage</th><th>Transferability</th><th>Grade</th><th>Published CI</th></tr></thead><tbody><tr><td>rs1800437</td><td>GIPR</td><td>called</td><td>1 x C</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>called</td><td>1 x T</td><td>REPORT</td><td>GWAS_SIGNIFICANT</td><td>no</td></tr></tbody></table>
<p>Published per-allele effect, rs1800437 (reference only, not a personal estimate): 1.83 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<p>Published per-allele effect, rs11760106 (reference only, not a personal estimate): 1.57 odds ratio per effect allele (risk) (no CI printed in the open text).</p>
<h2>Ancestry and transferability</h2>
<p>Ancestry used: EUR. Method: self-report (fallback: inference failed). High-Fst markers matched: 0 of 30 required.</p>
<p>Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.</p>
<p>Self-reported ancestry used as a stated fallback.</p>
<h2>Variants and evidence</h2>
<table><thead><tr><th>Variant</th><th>Gene</th><th>Outcome</th><th>Effect allele</th><th>This genome</th><th>Published per-allele effect</th><th>Grade</th><th>n</th><th>P</th><th>Discovery population</th></tr></thead><tbody><tr><td>rs10305420</td><td>GLP1R</td><td>weight loss</td><td>T</td><td>not on the array</td><td>-0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34)</td><td>CONFLICTING</td><td>15,237</td><td>2.9e-10</td><td>Self-reported survey (23andMe); European-ancestry discovery, other groups retested</td></tr><tr><td>rs1800437</td><td>GIPR</td><td>vomiting (moderate or severe) on tirzepatide</td><td>C</td><td>called</td><td>1.83 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>5.1e-09</td><td>Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people</td></tr><tr><td>rs11760106</td><td>GLP1R region (intronic)</td><td>vomiting (moderate or severe) on GLP-1 medication</td><td>T</td><td>called</td><td>1.57 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.5e-27</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs9357296</td><td>GLP1R region (intronic)</td><td>nausea (moderate or severe) on GLP-1 medication</td><td>G</td><td>called</td><td>1.36 odds ratio per effect allele (risk) (no CI printed in the open text)</td><td>GWAS_SIGNIFICANT</td><td>not stated</td><td>2.6e-28</td><td>Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed</td></tr><tr><td>rs6923761</td><td>GLP1R</td><td>HbA1c reduction at 6 months</td><td>A</td><td>called</td><td>0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12)</td><td>SINGLE_STUDY</td><td>4,571</td><td>6.0e-05</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr><tr><td>rs140226575</td><td>ARRB1</td><td>HbA1c reduction at 6 months</td><td>A</td><td>called</td><td>-0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text)</td><td>SINGLE_STUDY</td><td>4,571</td><td>5.2e-06</td><td>Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native</td></tr></tbody></table>
<blockquote>“approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)</small></blockquote>
<blockquote>“We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: sample size)</small></blockquote>
<blockquote>“rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: P value)</small></blockquote>
<blockquote>“We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”<br><small>— Nature 2026 (PMC13190316) (rs10305420: discovery population)</small></blockquote>
<blockquote>“In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: drug)</small></blockquote>
<blockquote>“although with opposite directionality to our study”<br><small>— Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))</small></blockquote>
<blockquote>“Although the SNP did not achieve significance (P &lt; 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”<br><small>— Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))</small></blockquote>
<blockquote>“The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: effect size)</small></blockquote>
<blockquote>“missense variant within GIPR (rs1800437, P = 5.1 × 10−9”<br><small>— Nature 2026 (PMC13190316) (rs1800437: P value)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: discovery population)</small></blockquote>
<blockquote>“No evidence of effect was observed within the semaglutide population (Fig. 2c).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: drug)</small></blockquote>
<blockquote>“We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”<br><small>— Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: effect size)</small></blockquote>
<blockquote>“The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs11760106: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs11760106: drug)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: effect size)</small></blockquote>
<blockquote>“the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: P value)</small></blockquote>
<blockquote>“Most respondents were of European ancestry (78.3%)”<br><small>— Nature 2026 (PMC13190316) (rs9357296: discovery population)</small></blockquote>
<blockquote>“We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”<br><small>— Nature 2026 (PMC13190316) (rs9357296: drug)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)</small></blockquote>
<blockquote>“rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)</small></blockquote>
<blockquote>“4571 adults were included in our analysis”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)</small></blockquote>
<blockquote>“largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)</small></blockquote>
<blockquote>“3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)</small></blockquote>
<blockquote>“adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)</small></blockquote>
<blockquote>“A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”<br><small>— Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))</small></blockquote>
<h3>Sources</h3>
<ul><li>Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.</li><li>Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher&#x27;s). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.</li></ul>
<h2>Population context (gnomAD allele frequency)</h2>
<div class="alert">Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.</div>
<table><thead><tr><th>Variant (allele)</th><th>European (non-Finnish)</th><th>Middle Eastern</th><th>South Asian</th><th>East Asian</th><th>African/African American</th><th>Admixed American</th><th>Ashkenazi Jewish</th><th>European (Finnish)</th><th>Amish</th><th>Remaining</th></tr></thead><tbody><tr><td>rs10305420 (T)</td><td>0.382</td><td>0.363</td><td>0.192</td><td>0.144</td><td>0.077</td><td>0.299</td><td>0.369</td><td>0.398</td><td>0.262</td><td>0.284</td></tr><tr><td>rs1800437 (C)</td><td>0.206</td><td>0.16</td><td>0.151</td><td>0.199</td><td>0.115</td><td>0.132</td><td>0.295</td><td>0.228</td><td>0.116</td><td>0.198</td></tr><tr><td>rs11760106 (T)</td><td>0.409</td><td>0.427</td><td>0.376</td><td>0.418</td><td>0.096</td><td>0.349</td><td>0.4</td><td>0.461</td><td>0.35</td><td>0.333</td></tr><tr><td>rs9357296 (G)</td><td>0.343</td><td>0.282</td><td>0.186</td><td>0.177</td><td>0.069</td><td>0.252</td><td>0.304</td><td>0.32</td><td>0.226</td><td>0.243</td></tr><tr><td>rs6923761 (A)</td><td>0.335</td><td>0.224</td><td>0.144</td><td>0.012</td><td>0.061</td><td>0.189</td><td>0.244</td><td>0.266</td><td>0.155</td><td>0.225</td></tr><tr><td>rs140226575 (A)</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0.002</td><td>0.059</td><td>0</td><td>0</td><td>0</td><td>0.009</td></tr></tbody></table>
<p>gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.</p>
<h2>What this does not do</h2>
<ul><li>It is not a treatment recommendation and is not a medical device.</li><li>It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.</li><li>It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.</li><li>It does not give a confident estimate when ancestry is unknown or far from the discovery population.</li><li>The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
<p>Per-file details (build, strand, file hash) are in input_qc.json.</p>
</body></html>
""", 'synthetic_missing_rs10305420/report.md': """\
# GLP-1 response: genetic estimate (research use only)

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

> **Nothing here is a treatment recommendation. It does not say whether to start, continue, change or stop any medicine, and it must not be used to choose a drug or a dose. A prescriber decides that with the whole clinical picture.**

## Summary

| Outcome | Transferability verdict | Genetic estimate | Evidence grade |
|---|---|---|---|
| Weight loss | ABSTAIN | none | CONFLICTING |
| HbA1c response | REPORT | +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction. | SINGLE_STUDY |
| Nausea | RAW_ONLY | none | GWAS_SIGNIFICANT |
| Vomiting | RAW_ONLY | none | GWAS_SIGNIFICANT |

## Clinical context

| Age | Sex | BMI | Diabetes | Drug |
|---|---|---|---|---|
| 52 | F | 35.1 | yes | tirzepatide |

Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it.

> “each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)”
> — Nature 2026 (PMC13190316) (age)

> “ΔBMI% = −12.2% in women versus −10.0% in men”
> — Nature 2026 (PMC13190316) (sex)

> “Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m−2”
> — Nature 2026 (PMC13190316) (drug)

> “has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)”
> — Nature 2026 (PMC13190316) (bmi)

> “with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis”
> — Nature 2026 (PMC13190316) (t2d)

> “GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry”
> — Nature 2026 (PMC13190316) (ancestry)

> “this model explained about 21.4% of variance in percentage BMI loss”
> — Nature 2026 (PMC13190316) (non-genetic model of percentage BMI loss)

> “with most of the variance explained by non-genetic factors”
> — Nature 2026 (PMC13190316) (combined model, held-out test set)

> “the contribution from genetics was relatively modest compared with that from non-genetic factors”
> — Nature 2026 (PMC13190316) (nausea and vomiting models)

## Genetic estimates

### Weight loss: ABSTAIN: nothing is estimated

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.

MISSING_VARIANT: A needed variant is not on the array and no usable LD proxy was found.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | not on the array | n/a | REPORT | CONFLICTING | yes |

Proxy considered for rs10305420: tag rs9357296, r2 = 0.75 (not stated in the text read); not used because orientation unknown.

Proxy considered for rs10305420: tag rs11760106, r2 = 0.57 (not stated in the text read); not used because orientation unknown.

### HbA1c response: REPORT: a per-person estimate with an interval is shown

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

Genetic shift: +0.08 percentage points of HbA1c against a person with no effect alleles (95% CI 0.04 to 0.12); positive means a smaller HbA1c reduction.

Evidence grade (weakest contributing variant): SINGLE_STUDY.

rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.

rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs6923761 | GLP1R | called | 1 x A | REPORT | SINGLE_STUDY | yes |
| rs140226575 | ARRB1 | called | 0 x A | REPORT | SINGLE_STUDY | no |

### Nausea: RAW_ONLY: genotype and the published effect are shown, no per-person estimate

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.

NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs9357296 | GLP1R region (intronic) | called | 1 x G | REPORT | GWAS_SIGNIFICANT | no |

Published per-allele effect, rs9357296 (reference only, not a personal estimate): 1.36 odds ratio per effect allele (risk) (no CI printed in the open text).

### Vomiting: RAW_ONLY: genotype and the published effect are shown, no per-person estimate

Read beside the clinical context above (age 52, sex F, drug tirzepatide, diabetes yes), which are the larger predictors.

DISCOVERY_MATCH: The ancestry used (inferred or self-reported: see Ancestry) is in the discovery population.

NO_PUBLISHED_CI: The open-access text prints no confidence interval for this effect, so no interval can be propagated.

| Variant | Gene | Genotype call | Effect-allele dosage | Transferability | Grade | Published CI |
|---|---|---|---|---|---|---|
| rs1800437 | GIPR | called | 1 x C | REPORT | GWAS_SIGNIFICANT | no |
| rs11760106 | GLP1R region (intronic) | called | 1 x T | REPORT | GWAS_SIGNIFICANT | no |

Published per-allele effect, rs1800437 (reference only, not a personal estimate): 1.83 odds ratio per effect allele (risk) (no CI printed in the open text).

Published per-allele effect, rs11760106 (reference only, not a personal estimate): 1.57 odds ratio per effect allele (risk) (no CI printed in the open text).

## Ancestry and transferability

Ancestry used: EUR. Method: self-report (fallback: inference failed). High-Fst markers matched: 0 of 30 required.

Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required.

Self-reported ancestry used as a stated fallback.

## Variants and evidence

| Variant | Gene | Outcome | Effect allele | This genome | Published per-allele effect | Grade | n | P | Discovery population |
|---|---|---|---|---|---|---|---|---|---|
| rs10305420 | GLP1R | weight loss | T | not on the array | -0.76 kg per effect allele (negative = more weight loss) (95% CI -1.27 to -0.34) | CONFLICTING | 15,237 | 2.9e-10 | Self-reported survey (23andMe); European-ancestry discovery, other groups retested |
| rs1800437 | GIPR | vomiting (moderate or severe) on tirzepatide | C | called | 1.83 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 5.1e-09 | Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people |
| rs11760106 | GLP1R region (intronic) | vomiting (moderate or severe) on GLP-1 medication | T | called | 1.57 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.5e-27 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs9357296 | GLP1R region (intronic) | nausea (moderate or severe) on GLP-1 medication | G | called | 1.36 odds ratio per effect allele (risk) (no CI printed in the open text) | GWAS_SIGNIFICANT | not stated | 2.6e-28 | Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed |
| rs6923761 | GLP1R | HbA1c reduction at 6 months | A | called | 0.08 percentage points of HbA1c per effect allele (positive = SMALLER reduction) (95% CI 0.04 to 0.12) | SINGLE_STUDY | 4,571 | 6.0e-05 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |
| rs140226575 | ARRB1 | HbA1c reduction at 6 months | A | called | -0.25 percentage points of HbA1c per effect allele (negative = GREATER reduction) (no CI printed in the open text) | SINGLE_STUDY | 4,571 | 5.2e-06 | Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native |

> “approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [−1.27, −0.34] kg)”
> — Nature 2026 (PMC13190316) (rs10305420: effect size and 95% CI)

> “We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)”
> — Nature 2026 (PMC13190316) (rs10305420: sample size)

> “rs10305420 (P = 2.9 × 10−10, reference allele C, effect allele T)”
> — Nature 2026 (PMC13190316) (rs10305420: P value)

> “We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.”
> — Nature 2026 (PMC13190316) (rs10305420: discovery population)

> “In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)”
> — Nature 2026 (PMC13190316) (rs10305420: drug)

> “although with opposite directionality to our study”
> — Nature 2026 (PMC13190316) (rs10305420: conflicting prior evidence)

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AMR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: AFR retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: EAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: SAS retest (directional))

> “Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)”
> — Nature 2026 (PMC13190316) (rs10305420: MID retest (directional))

> “The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).”
> — Nature 2026 (PMC13190316) (rs1800437: effect size)

> “missense variant within GIPR (rs1800437, P = 5.1 × 10−9”
> — Nature 2026 (PMC13190316) (rs1800437: P value)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: discovery population)

> “No evidence of effect was observed within the semaglutide population (Fig. 2c).”
> — Nature 2026 (PMC13190316) (rs1800437: drug)

> “We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).”
> — Nature 2026 (PMC13190316) (rs1800437: AMR retest (directional))

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: effect size)

> “The index SNP for the vomiting signal was rs11760106 (P = 2.5 × 10−27; T allele odds ratio = 1.57)”
> — Nature 2026 (PMC13190316) (rs11760106: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs11760106: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs11760106: drug)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: effect size)

> “the index SNP for the nausea signal was rs9357296 (P = 2.6 × 10−28; G allele odds ratio = 1.36)”
> — Nature 2026 (PMC13190316) (rs9357296: P value)

> “Most respondents were of European ancestry (78.3%)”
> — Nature 2026 (PMC13190316) (rs9357296: discovery population)

> “We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide”
> — Nature 2026 (PMC13190316) (rs9357296: drug)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: effect size and 95% CI)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: sample size)

> “rs6923761G→A (Gly168Ser) in the GLP1R (0·08% [95% CI 0·04-0·12] or 0·9 mmol/mol lower reduction in HbA1c per serine, p=6·0 × 10-5)”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs6923761: drug)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: effect size)

> “4571 adults were included in our analysis”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: sample size)

> “largely driven by rs140226575G→A (Thr370Met; 0·25% [SE 0·06] or 2·7 mmol/mol [SE 0·7] greater HbA1c reduction per methionine, p=5·2 × 10-6)”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: P value)

> “3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: discovery population)

> “adults (aged ≥18 years) with type 2 diabetes treated with GLP-1 receptor agonists”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: drug)

> “A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.”
> — Dawed 2023 abstract (PubMed 36528349) (rs140226575: AMR retest (similar_effect))

### Sources

- Nature 2026 (PMC13190316): Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/. Licence: CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.. Read: PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.
- Dawed 2023 abstract (PubMed 36528349): Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0 https://pubmed.ncbi.nlm.nih.gov/36528349/. Licence: Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.. Read: Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.

## Population context (gnomAD allele frequency)

> **Allele frequency is a population fact, not a measure of drug response. It says how common the allele is in each group; it says nothing about how anyone responds to a medicine.**

| Variant (allele) | European (non-Finnish) | Middle Eastern | South Asian | East Asian | African/African American | Admixed American | Ashkenazi Jewish | European (Finnish) | Amish | Remaining |
|---|---|---|---|---|---|---|---|---|---|---|
| rs10305420 (T) | 0.382 | 0.363 | 0.192 | 0.144 | 0.077 | 0.299 | 0.369 | 0.398 | 0.262 | 0.284 |
| rs1800437 (C) | 0.206 | 0.16 | 0.151 | 0.199 | 0.115 | 0.132 | 0.295 | 0.228 | 0.116 | 0.198 |
| rs11760106 (T) | 0.409 | 0.427 | 0.376 | 0.418 | 0.096 | 0.349 | 0.4 | 0.461 | 0.35 | 0.333 |
| rs9357296 (G) | 0.343 | 0.282 | 0.186 | 0.177 | 0.069 | 0.252 | 0.304 | 0.32 | 0.226 | 0.243 |
| rs6923761 (A) | 0.335 | 0.224 | 0.144 | 0.012 | 0.061 | 0.189 | 0.244 | 0.266 | 0.155 | 0.225 |
| rs140226575 (A) | 0 | 0 | 0 | 0 | 0.002 | 0.059 | 0 | 0 | 0 | 0.009 |

gnomad_r4, GRCh38, fetched 2026-12-05 (pinned fixture; genomes). Middle Eastern is included; the ancestry panel used above cannot infer it, so it can only be self-reported.

## What this does not do

- It is not a treatment recommendation and is not a medical device.
- It does not use or invent an effect size that the source does not print; where the open text prints no confidence interval, no interval or number is produced.
- It does not fill a missing variant silently: an LD proxy is reported with its tag SNP and r2, and used only if its allele phase is known.
- It does not give a confident estimate when ancestry is unknown or far from the discovery population.
- The source outcomes are self-reported in a survey cohort; they are associations, not clinical trial results.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.

Per-file details (build, strand, file hash) are in input_qc.json.
""", 'synthetic_missing_rs10305420/result.json': """\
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
    "clinical_context": {
      "genetics_vs_rest": [
        {
          "about": "non-genetic model of percentage BMI loss",
          "quote": "this model explained about 21.4% of variance in percentage BMI loss",
          "source": "nature2026"
        },
        {
          "about": "combined model, held-out test set",
          "quote": "with most of the variance explained by non-genetic factors",
          "source": "nature2026"
        },
        {
          "about": "nausea and vomiting models",
          "quote": "the contribution from genetics was relatively modest compared with that from non-genetic factors",
          "source": "nature2026"
        }
      ],
      "inputs": {
        "age": 52,
        "bmi": 35.1,
        "diabetes": true,
        "drug": "tirzepatide",
        "sex": "F"
      },
      "missing": [],
      "quoted_predictors": [
        {
          "factor": "age",
          "quote": "each additional 10 years of age corresponded to a 0.5% reduction in BMI change (around 0.45 kg reduced weight loss efficacy)",
          "source": "nature2026"
        },
        {
          "factor": "sex",
          "quote": "\\u0394BMI% = \\u221212.2% in women versus \\u221210.0% in men",
          "source": "nature2026"
        },
        {
          "factor": "drug",
          "quote": "Participants reported greater BMI loss using tirzepatide compared with semaglutide (median 4.75 versus 3.71 kg m\\u22122",
          "source": "nature2026"
        },
        {
          "factor": "bmi",
          "quote": "has a relatively weak dependence on pre-treatment BMI (with higher starting BMI associated with greater BMI loss)",
          "source": "nature2026"
        },
        {
          "factor": "t2d",
          "quote": "with an average predicted reduction of 2.87 percentage points in BMI loss for people with a T2D diagnosis",
          "source": "nature2026"
        },
        {
          "factor": "ancestry",
          "quote": "GLP1 medications being most effective in people of European ancestry, less effective in people of Latino ancestry and least effective in people of African American ancestry",
          "source": "nature2026"
        }
      ],
      "statement": "Age, sex, drug and diabetes status are the larger predictors of response; the genetic estimate above is the smaller part. They are shown beside it and are not combined into it."
    },
    "evidence": {
      "rs10305420": {
        "alt": "T",
        "conflicting": true,
        "consequence": "missense p.Pro7Leu (signal peptide)",
        "discovery_label": "Self-reported survey (23andMe); European-ancestry discovery, other groups retested",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": -0.34,
          "ci_low": -1.27,
          "pct_bmi": -0.641,
          "se": null,
          "type": "beta",
          "unit": "kg per effect allele (negative = more weight loss)",
          "value": -0.76
        },
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "n": 15237,
        "outcome": "weight loss",
        "outcome_kind": "weight",
        "p_value": 2.9e-10,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "approximately equivalent to an additional 0.76 kg weight loss per allele (95% CI, [\\u22121.27, \\u22120.34] kg)",
            "source": "nature2026"
          },
          {
            "about": "sample size",
            "quote": "We performed a GWAS of the percentage BMI loss phenotype (n = 15,237)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "rs10305420 (P = 2.9 \\u00d7 10\\u221210, reference allele C, effect allele T)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs10305420 for association in each of five additional populations; Latino, African American, East Asian, South Asian and Middle Eastern.",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "In a joint regression model including a snp:drug type interaction term, we determined the difference to be weakly significant (P = 0.02)",
            "source": "nature2026"
          },
          {
            "about": "conflicting prior evidence",
            "quote": "although with opposite directionality to our study",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "AFR retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "EAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "SAS retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          },
          {
            "about": "MID retest (directional)",
            "quote": "Although the SNP did not achieve significance (P < 0.001) in any non-European population, the estimated effects were all directionally consistent (Fig. 1c)",
            "source": "nature2026"
          }
        ],
        "ref": "C",
        "requires_t2d": false,
        "transfer": {
          "AFR": "directional",
          "AMR": "directional",
          "EAS": "directional",
          "MID": "directional",
          "SAS": "directional"
        }
      },
      "rs11760106": {
        "alt": "T",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.57
        },
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on GLP-1 medication",
        "outcome_kind": "vomiting",
        "p_value": 2.5e-27,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "The index SNP for the vomiting signal was rs11760106 (P = 2.5 \\u00d7 10\\u221227; T allele odds ratio = 1.57)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {}
      },
      "rs140226575": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Thr370Met",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": 0.06,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (negative = GREATER reduction)",
          "value": -0.25
        },
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 5.2e-06,
        "quotes": [
          {
            "about": "effect size",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "largely driven by rs140226575G\\u2192A (Thr370Met; 0\\u00b725% [SE 0\\u00b706] or 2\\u00b77 mmol/mol [SE 0\\u00b77] greater HbA1c reduction per methionine, p=5\\u00b72 \\u00d7 10-6)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          },
          {
            "about": "AMR retest (similar_effect)",
            "quote": "A similar effect size for the ARRB1 Thr370Met was seen in Hispanic and American Indian or Alaska Native populations who have a higher frequency of this variant (6-11%) than in White European populations.",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {
          "AMR": "similar_effect"
        }
      },
      "rs1800437": {
        "alt": "C",
        "conflicting": false,
        "consequence": "missense p.Glu354Gln",
        "discovery_label": "Tirzepatide-treated subset of the 23andMe survey; Latino retest was the only non-European group with enough people",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.83
        },
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "vomiting (moderate or severe) on tirzepatide",
        "outcome_kind": "vomiting",
        "p_value": 5.1e-09,
        "quotes": [
          {
            "about": "effect size",
            "quote": "The G allele (our reported effect allele, odds ratio = 0.546) is protective, whereas the C allele is associated with a higher risk of the vomiting side effect (odds ratio = 1/0.546 = 1.83).",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "missense variant within GIPR (rs1800437, P = 5.1 \\u00d7 10\\u22129",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "No evidence of effect was observed within the semaglutide population (Fig. 2c).",
            "source": "nature2026"
          },
          {
            "about": "AMR retest (directional)",
            "quote": "We retested rs1800437 for association with the vomiting side effect in the Latino population, which was the only non-European population with sufficient sample size, and found it to be directionally consistent (P = 0.03, odds ratio = 0.49).",
            "source": "nature2026"
          }
        ],
        "ref": "G",
        "requires_t2d": false,
        "transfer": {
          "AMR": "directional"
        }
      },
      "rs6923761": {
        "alt": "A",
        "conflicting": false,
        "consequence": "missense p.Gly168Ser",
        "discovery_label": "Adults with type 2 diabetes, pooled cohorts: 73% White European, 10% Hispanic, 7% American Indian or Alaskan Native",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": true,
        "drug_scope": null,
        "effect": {
          "ci_high": 0.12,
          "ci_low": 0.04,
          "pct_bmi": null,
          "se": null,
          "type": "beta",
          "unit": "percentage points of HbA1c per effect allele (positive = SMALLER reduction)",
          "value": 0.08
        },
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "n": 4571,
        "outcome": "HbA1c reduction at 6 months",
        "outcome_kind": "hba1c",
        "p_value": 6e-05,
        "quotes": [
          {
            "about": "effect size and 95% CI",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "sample size",
            "quote": "4571 adults were included in our analysis",
            "source": "dawed2023"
          },
          {
            "about": "P value",
            "quote": "rs6923761G\\u2192A (Gly168Ser) in the GLP1R (0\\u00b708% [95% CI 0\\u00b704-0\\u00b712] or 0\\u00b79 mmol/mol lower reduction in HbA1c per serine, p=6\\u00b70 \\u00d7 10-5)",
            "source": "dawed2023"
          },
          {
            "about": "discovery population",
            "quote": "3339 (73%) were White European, 449 (10%) Hispanic, 312 (7%) American Indian or Alaskan Native, and 471 (10%) were other",
            "source": "dawed2023"
          },
          {
            "about": "drug",
            "quote": "adults (aged \\u226518 years) with type 2 diabetes treated with GLP-1 receptor agonists",
            "source": "dawed2023"
          }
        ],
        "ref": "G",
        "requires_t2d": true,
        "transfer": {}
      },
      "rs9357296": {
        "alt": "G",
        "conflicting": false,
        "consequence": "intron variant",
        "discovery_label": "Survey cohort, 78.3% European; ancestry of this specific analysis is not stated, so EUR-only is assumed",
        "discovery_super_pops": [
          "EUR"
        ],
        "drug_class_only": false,
        "drug_scope": [
          "semaglutide",
          "tirzepatide"
        ],
        "effect": {
          "ci_high": null,
          "ci_low": null,
          "pct_bmi": null,
          "se": null,
          "type": "odds_ratio",
          "unit": "odds ratio per effect allele (risk)",
          "value": 1.36
        },
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "n": null,
        "outcome": "nausea (moderate or severe) on GLP-1 medication",
        "outcome_kind": "nausea",
        "p_value": 2.6e-28,
        "quotes": [
          {
            "about": "effect size",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "P value",
            "quote": "the index SNP for the nausea signal was rs9357296 (P = 2.6 \\u00d7 10\\u221228; G allele odds ratio = 1.36)",
            "source": "nature2026"
          },
          {
            "about": "discovery population",
            "quote": "Most respondents were of European ancestry (78.3%)",
            "source": "nature2026"
          },
          {
            "about": "drug",
            "quote": "We did not observe any difference in the SNP effect on side effects for semaglutide versus tirzepatide",
            "source": "nature2026"
          }
        ],
        "ref": "A",
        "requires_t2d": false,
        "transfer": {}
      }
    },
    "ld": {
      "min_r2": 0.8,
      "providers": [
        [
          "published",
          "ok"
        ]
      ]
    },
    "outcomes": {
      "hba1c": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "A",
            "gene": "GLP1R",
            "grade": "SINGLE_STUDY",
            "has_published_ci": true,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs6923761",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          },
          {
            "call_status": "ok",
            "dosage": 0,
            "effect_allele": "A",
            "gene": "ARRB1",
            "grade": "SINGLE_STUDY",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs140226575",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": {
          "baseline": false,
          "hi": 0.12,
          "lo": 0.04,
          "point": 0.08,
          "proxy_based": false,
          "type": "beta",
          "unit": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)"
        },
        "grade": "SINGLE_STUDY",
        "kind": "hba1c",
        "notes": [
          "rs6923761: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide.",
          "rs140226575: the evidence is for GLP-1 receptor agonists as a class (the source read names no drug); it is not specific to tirzepatide."
        ],
        "reason_codes": [
          "DISCOVERY_MATCH"
        ],
        "unit": "percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)",
        "verdict": "REPORT"
      },
      "nausea": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "G",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs9357296",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "nausea",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH",
          "NO_PUBLISHED_CI"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "RAW_ONLY"
      },
      "vomiting": {
        "contributors": [
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "C",
            "gene": "GIPR",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs1800437",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          },
          {
            "call_status": "ok",
            "dosage": 1,
            "effect_allele": "T",
            "gene": "GLP1R region (intronic)",
            "grade": "GWAS_SIGNIFICANT",
            "has_published_ci": false,
            "proxy": null,
            "proxy_candidates": [],
            "rsid": "rs11760106",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": null,
        "grade": "GWAS_SIGNIFICANT",
        "kind": "vomiting",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH",
          "NO_PUBLISHED_CI"
        ],
        "unit": "odds ratio vs a person with no effect alleles",
        "verdict": "RAW_ONLY"
      },
      "weight": {
        "contributors": [
          {
            "call_status": "not_on_array",
            "dosage": null,
            "effect_allele": "T",
            "gene": "GLP1R",
            "grade": "CONFLICTING",
            "has_published_ci": true,
            "proxy": null,
            "proxy_candidates": [
              {
                "effect_allele_on_tag": null,
                "population": "not stated in the text read",
                "r2": 0.75,
                "rejected_because": "orientation_unknown",
                "source": "published r2 (verified quote in the source paper)",
                "tag_dosage": null,
                "tag_rsid": "rs9357296",
                "used": false
              },
              {
                "effect_allele_on_tag": null,
                "population": "not stated in the text read",
                "r2": 0.57,
                "rejected_because": "orientation_unknown",
                "source": "published r2 (verified quote in the source paper)",
                "tag_dosage": null,
                "tag_rsid": "rs11760106",
                "used": false
              }
            ],
            "rsid": "rs10305420",
            "transfer_reason": "DISCOVERY_MATCH",
            "transfer_trace": [
              "ancestry EUR from self_report",
              "EUR is in the discovery super-populations ['EUR']"
            ],
            "transfer_verdict": "REPORT"
          }
        ],
        "estimate": null,
        "grade": "CONFLICTING",
        "kind": "weight",
        "notes": [],
        "reason_codes": [
          "DISCOVERY_MATCH",
          "MISSING_VARIANT"
        ],
        "unit": "kg",
        "verdict": "ABSTAIN"
      }
    },
    "population_context": {
      "dataset": "gnomad_r4",
      "fetched": "2026-12-05",
      "groups": [
        "nfe",
        "mid",
        "sas",
        "eas",
        "afr",
        "amr",
        "asj",
        "fin",
        "ami",
        "remaining"
      ],
      "labels": {
        "afr": "African/African American",
        "ami": "Amish",
        "amr": "Admixed American",
        "asj": "Ashkenazi Jewish",
        "eas": "East Asian",
        "fin": "European (Finnish)",
        "mid": "Middle Eastern",
        "nfe": "European (non-Finnish)",
        "remaining": "Remaining",
        "sas": "South Asian"
      },
      "reference_genome": "GRCh38",
      "variants": {
        "rs10305420": {
          "af": {
            "afr": 0.07716732416049264,
            "ami": 0.26206140350877194,
            "amr": 0.29900614620112465,
            "asj": 0.36858789625360233,
            "eas": 0.1435778036476523,
            "fin": 0.39820585457979224,
            "mid": 0.363013698630137,
            "nfe": 0.3822300061813793,
            "remaining": 0.28429517502365187,
            "sas": 0.19171842650103518
          },
          "allele": "T"
        },
        "rs11760106": {
          "af": {
            "afr": 0.09578277302566143,
            "ami": 0.35033259423503327,
            "amr": 0.34852725576436094,
            "asj": 0.40040650406504064,
            "eas": 0.4184006527947776,
            "fin": 0.46085858585858586,
            "mid": 0.42657342657342656,
            "nfe": 0.40865128660159716,
            "remaining": 0.33268858800773693,
            "sas": 0.37627334465195245
          },
          "allele": "T"
        },
        "rs140226575": {
          "af": {
            "afr": 0.002364881509582697,
            "ami": 0.0,
            "amr": 0.05898159344350396,
            "asj": 0.0,
            "eas": 0.0,
            "fin": 0.0,
            "mid": 0.0,
            "nfe": 0.00018147173577715272,
            "remaining": 0.009143407122232916,
            "sas": 0.0
          },
          "allele": "A"
        },
        "rs1800437": {
          "af": {
            "afr": 0.11496192037019184,
            "ami": 0.11648351648351649,
            "amr": 0.13201622399581317,
            "asj": 0.29452449567723343,
            "eas": 0.1985608712563205,
            "fin": 0.22753074739829707,
            "mid": 0.1598639455782313,
            "nfe": 0.20601994880395447,
            "remaining": 0.1976303317535545,
            "sas": 0.1506849315068493
          },
          "allele": "C"
        },
        "rs6923761": {
          "af": {
            "afr": 0.061482516135247085,
            "ami": 0.15494505494505495,
            "amr": 0.18868541530412034,
            "asj": 0.2442329873125721,
            "eas": 0.011636927851047323,
            "fin": 0.2659494148735372,
            "mid": 0.22448979591836735,
            "nfe": 0.3345738577858845,
            "remaining": 0.22542533081285443,
            "sas": 0.14413106594773953
          },
          "allele": "A"
        },
        "rs9357296": {
          "af": {
            "afr": 0.06903695138989256,
            "ami": 0.22587719298245615,
            "amr": 0.2517684045061567,
            "asj": 0.3042099192618224,
            "eas": 0.17713178294573642,
            "fin": 0.31963166888171635,
            "mid": 0.282312925170068,
            "nfe": 0.34339955849889625,
            "remaining": 0.24337121212121213,
            "sas": 0.18594009983361065
          },
          "allele": "G"
        }
      }
    },
    "run_label": "SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.",
    "sources": {
      "dawed2023": {
        "citation": "Dawed AY et al. Pharmacogenomics of GLP-1 receptor agonists: a genome-wide analysis of observational data and large randomised controlled trials. Lancet Diabetes Endocrinol 2023;11(1):33-41. doi:10.1016/S2213-8587(22)00340-0",
        "label": "Dawed 2023 abstract (PubMed 36528349)",
        "licence": "Not verified here (Europe PMC lists CC BY for this record; the abstract is the publisher's). Only the quoted sentences are redistributed, as attributed excerpts; the full abstract is not.",
        "text_read": "Abstract only (PubMed record). The paper has no PMC full text and the publisher site refused automated access, so per-variant n, the drugs in the cohort and any CI the abstract omits were NOT read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pubmed.ncbi.nlm.nih.gov/36528349/"
      },
      "nature2026": {
        "citation": "Genetic predictors of GLP1 receptor agonist weight loss and side effects. Nature 2026. doi:10.1038/s41586-026-10330-z",
        "label": "Nature 2026 (PMC13190316)",
        "licence": "CC BY-NC-ND 4.0 (as stated in the PMC JATS record). Only the quoted sentences are redistributed here, as attributed excerpts; the full text is not.",
        "text_read": "PMC full text (main text, Methods, figure legends). Supplementary Tables and Extended Data were not retrievable (HTTP 403) and were not read. The saved file holds only the sentences quoted in this curation.",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13190316/"
      }
    },
    "study_caveats": [
      "a genome-wide association study of self-reported weight loss and treatment-related side effects in 27,885 people following GLP1 receptor agonist therapy"
    ],
    "variants": {
      "rs10305420": {
        "alt": "T",
        "call_status": "not_on_array",
        "dosage": null,
        "effect_allele": "T",
        "gene": "GLP1R",
        "grade": "CONFLICTING",
        "ref": "C"
      },
      "rs11760106": {
        "alt": "T",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "T",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs140226575": {
        "alt": "A",
        "call_status": "ok",
        "dosage": 0,
        "effect_allele": "A",
        "gene": "ARRB1",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs1800437": {
        "alt": "C",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "C",
        "gene": "GIPR",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "G"
      },
      "rs6923761": {
        "alt": "A",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "A",
        "gene": "GLP1R",
        "grade": "SINGLE_STUDY",
        "ref": "G"
      },
      "rs9357296": {
        "alt": "G",
        "call_status": "ok",
        "dosage": 1,
        "effect_allele": "G",
        "gene": "GLP1R region (intronic)",
        "grade": "GWAS_SIGNIFICANT",
        "ref": "A"
      }
    },
    "withheld": []
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "glp1-response",
  "summary": {
    "ancestry": "EUR",
    "ancestry_method": "self_report",
    "synthetic": true,
    "verdicts": {
      "hba1c": "REPORT",
      "nausea": "RAW_ONLY",
      "vomiting": "RAW_ONLY",
      "weight": "ABSTAIN"
    }
  },
  "version": "0.1.0"
}
""", 'synthetic_missing_rs10305420/tables/outcomes.tsv': """\
outcome	verdict	point	lo	hi	unit	grade	reason_codes
weight	ABSTAIN				kg	CONFLICTING	DISCOVERY_MATCH,MISSING_VARIANT
hba1c	REPORT	0.08	0.04	0.12	percentage points of HbA1c (positive = smaller reduction than a person with no effect alleles)	SINGLE_STUDY	DISCOVERY_MATCH
nausea	RAW_ONLY				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	DISCOVERY_MATCH,NO_PUBLISHED_CI
vomiting	RAW_ONLY				odds ratio vs a person with no effect alleles	GWAS_SIGNIFICANT	DISCOVERY_MATCH,NO_PUBLISHED_CI
""", 'synthetic_missing_rs10305420/tables/population_frequencies.tsv': """\
rsid	effect_allele	nfe	mid	sas	eas	afr	amr	asj	fin	ami	remaining
rs10305420	T	0.382230	0.363014	0.191718	0.143578	0.077167	0.299006	0.368588	0.398206	0.262061	0.284295
rs1800437	C	0.206020	0.159864	0.150685	0.198561	0.114962	0.132016	0.294524	0.227531	0.116484	0.197630
rs11760106	T	0.408651	0.426573	0.376273	0.418401	0.095783	0.348527	0.400407	0.460859	0.350333	0.332689
rs9357296	G	0.343400	0.282313	0.185940	0.177132	0.069037	0.251768	0.304210	0.319632	0.225877	0.243371
rs6923761	A	0.334574	0.224490	0.144131	0.011637	0.061483	0.188685	0.244233	0.265949	0.154945	0.225425
rs140226575	A	0.000181	0.000000	0.000000	0.000000	0.002365	0.058982	0.000000	0.000000	0.000000	0.009143
""", 'synthetic_missing_rs10305420/tables/variant_calls.tsv': """\
rsid	gene	effect_allele	call_status	dosage	grade
rs10305420	GLP1R	T	not_on_array		CONFLICTING
rs1800437	GIPR	C	ok	1	GWAS_SIGNIFICANT
rs11760106	GLP1R region (intronic)	T	ok	1	GWAS_SIGNIFICANT
rs9357296	GLP1R region (intronic)	G	ok	1	GWAS_SIGNIFICANT
rs6923761	GLP1R	A	ok	1	SINGLE_STUDY
rs140226575	ARRB1	A	ok	0	SINGLE_STUDY
"""})
