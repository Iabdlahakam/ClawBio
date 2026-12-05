"""Pins the demo's outputs so a change that moves a demo value fails CI."""

import pytest
from inline_snapshot import snapshot

from clawbio.common import demo_runner


@pytest.mark.demo_snapshot
def test_demo_output_matches_snapshot(tmp_path):
    assert demo_runner.demo_outputs("insulin-index-review", tmp_path) == snapshot({'report.md': """\
# Insulin index review: surrogate indices and omics markers against the clamp

> **OFFLINE DEMO.** This run reads PubMed abstracts and excerpts of PMC full texts (only the paragraphs that hold a quoted sentence) saved on 2026-12-05 in `examples/fixtures`. It sends nothing over the network and does not search; the live run re-fetches every record in full and re-checks every quote.

**Records retrieved:** 2026-12-05
**Mode:** offline demo (saved records)

## Summary

- 13 indices and 5 omics marker sets, 168 extracted values.
- Source scope of those values: 143 from an abstract only, 25 from a PMC full text.
- Quotes not found verbatim in their record: **0**.
- Formulas extracted: 8; partial: 1; not in any retrievable source: 4; unverified: 0.
- Indices with at least one clamp validation: 10 of 13.
- Marked as key prior work for novelty positioning: 2 (next section).

## Key prior work for novelty positioning

These entries are marked as key prior work to cite when positioning novelty: published predictors of the clamp M value. The marking is a ClawBio classification made at the user's request, not a claim made by the cited paper. Every number below carries its source link and quote.

### PREDIM (index)

- Paper: [PMID 29484470](https://pubmed.ncbi.nlm.nih.gov/29484470/), Prediction of clamp-derived insulin sensitivity from the oral glucose insulin sensitivity index. (abstract only)
- Why marked: develops an index (PREDIM) that predicts the clamp-derived M value from OGIS, BMI, 2 h glucose and fasting insulin. “The aim of this study was to develop a new index to predict clamp-derived insulin sensitivity (M value) from the OGTT-derived oral glucose insulin sensitivity index (OGIS)”
- Formula: formula not extracted. The abstract names the inputs but prints no equation, and no full text could be retrieved; none is recorded.
- Inputs: `OGIS` OGTT-derived oral glucose insulin sensitivity index (OGIS); `BMI` body mass index; `G120` glucose at 2 h of the OGTT; `I0` fasting insulin.
  - “The new index, called PREDIcted M (PREDIM), was based on OGIS, BMI, 2 h glucose during OGTT and fasting insulin”
- Clamp outcome: M value derived from the clamp (units not stated in the abstract). “to predict clamp-derived insulin sensitivity (M value) from the OGTT-derived oral glucose insulin sensitivity index (OGIS)”
- Population: people who underwent both a clamp and an OGTT or meal test, split into a training and a validation cohort. “We analysed datasets of people that underwent both a clamp and an OGTT or meal test”
- n: 513 (derived: sum of the group sizes in the quote). “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
- n_training = 359. “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
- n_validation = 154. “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
- observations_outside_limits_of_agreement = 9. “only 9 of 154 observations outside limits of agreement”
- equivalence_test_p_below = 0.0063. “no significant differences were found between the M value and PREDIM (equivalence test: p < 0.0063)”
- subgroup_p_below = 0.02. “Subgroup stratification showed that measured M value and PREDIM have a similar ability to detect intergroup differences (p < 0.02, both M value and PREDIM)”

_Marked at the user's request on 2026-12-05 as key prior work for novelty positioning. This is a ClawBio classification, not a claim made by the cited paper._

### pea_m_value_signature_risc_ulsam (proteomic)

- Paper: [PMID 37329449](https://pubmed.ncbi.nlm.nih.gov/37329449/), Plasma proteomic signatures of a direct measure of insulin sensitivity in two population cohorts. (abstract only)
- Why marked: develops plasma-protein signatures of the clamp M value in two cohorts and reports the R2 gain over routine clinical variables alone. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables increased the M value R2 from 0.237 (95% CI 0.178, 0.303) to 0.456 (0.372, 0.536) in RISC.”
- Platform: high-throughput proximity extension assay (828 proteins). “We measured 828 proteins in the fasting plasma of 966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM) using a high-throughput proximity extension assay.”
- Population: 966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM). “966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM)”
- n: 1711 (derived: sum of the group sizes in the quote). “966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM)”
- R2_RISC_clinical_only = 0.237. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables increased the M value R2 from 0.237 (95% CI 0.178, 0.303) to 0.456 (0.372, 0.536) in RISC.”
- R2_RISC_with_53_proteins = 0.456. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables increased the M value R2 from 0.237 (95% CI 0.178, 0.303) to 0.456 (0.372, 0.536) in RISC.”
- R2_ULSAM_clinical_only = 0.443. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”
- R2_ULSAM_with_61_proteins = 0.632. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”
- n_proteins_measured = 828. “We measured 828 proteins in the fasting plasma of 966 participants”
- n_proteins_in_model_RISC = 53. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables”
- n_proteins_in_model_ULSAM = 61. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”

_Marked at the user's request on 2026-12-05 as key prior work for novelty positioning. This is a ClawBio classification, not a claim made by the cited paper._

## Formulas

| Index | Formula as printed | Machine-readable (`indices.json`) | Scope | Source |
|---|---|---|---|---|
| HOMA-IR | “HOMA-IR = fasting insulin (μU/mL) × FPG (mmol/L)/22.5” | `I0 * G0 / 22.5` | PMC full text (secondary source) | [pmc:PMC4773118](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/) |
| QUICKI | “QUICKI = 1/[log(I(0)) + log(G(0))]” | `1 / (log10(I0) + log10(G0))` | abstract only | [pubmed:10902785](https://pubmed.ncbi.nlm.nih.gov/10902785/) |
| Matsuda ISI | “10,000/square root of [fasting glucose x fasting insulin] x [mean glucose x mean insulin during OGTT]” | `10000 / sqrt(G0 * I0 * G_mean * I_mean)` | abstract only | [pubmed:10480510](https://pubmed.ncbi.nlm.nih.gov/10480510/) |
| SPISE | “SPISE = 600 × HDL-C(0.185)/(TG(0.2) × BMI(1.338))” | `600 * HDL_C ** 0.185 / (TG ** 0.2 * BMI ** 1.338)` | abstract only | [pubmed:27471037](https://pubmed.ncbi.nlm.nih.gov/27471037/) |
| TyG index | “TyG index: Ln [TG (mg/dL) × FPG (mg/dL)/2]” | `ln(TG * FPG / 2)` | PMC full text (secondary source) | [pmc:PMC4773118](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/) |
| TyG-BMI | “TyG-BMI: TyG index × BMI.” | `ln(TG * FPG / 2) * BMI` | PMC full text | [pmc:PMC4773118](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/) |
| METS-IR | “We defined METS-IR as Ln((2*G0)+TG0)*BMI)/(Ln(HDL-c)) (G0: fasting glucose, TG0: fasting triglycerides, BMI: body mass index, HDL-c: high-density lipoprotein cholesterol)” | `ln(2 * FPG + TG) * BMI / ln(HDL_C)` | abstract only | [pubmed:29535168](https://pubmed.ncbi.nlm.nih.gov/29535168/) |
| TG/HDL-C ratio | “ratio of triglyceride to high-density lipoprotein cholesterol concentrations” | `TG / HDL_C` | abstract only | [pubmed:14623617](https://pubmed.ncbi.nlm.nih.gov/14623617/) |
| Avignon Sib / Si2h / SiM | “Sib = 10(8)/(I x G x VD), Si2h = 10(8)/(I2hr x G2hr x VD) where VD is an estimate of the apparent glucose distribution volume” | withheld (partial) | abstract only | [pubmed:10375055](https://pubmed.ncbi.nlm.nih.gov/10375055/) |

- **Stumvoll (OGTT)**: formula not extracted. The abstract names its inputs but prints no equation, and no full text was retrievable. Nothing was written from memory. No formula is recorded. Open-access papers that cite Stumvoll print coefficient sets that differ from each other and from the abstract's predictor list (BMI, insulin 120 min, glucose 90 min), so none was adopted.
- **Gutt ISI(0,120)**: formula not extracted. The abstract names its inputs but prints no equation, and no full text was retrievable. Nothing was written from memory.
- **OGIS**: formula not extracted. The abstract names its inputs but prints no equation, and no full text was retrievable. Nothing was written from memory.
- **Avignon Sib / Si2h / SiM**: partial formula only. The abstract does not say how VD (apparent glucose distribution volume) is estimated, so no computable expression is recorded. SiM is the average of Sib and Si2h.
- **PREDIM**: formula not extracted. The abstract names its inputs but prints no equation, and no full text was retrievable. Nothing was written from memory.

- **HOMA-IR** note: The 1985 original (PMID 3899825) prints no formula in its abstract and its full text could not be retrieved, so the formula is quoted from an open-access paper that cites it. The mg/dL form divides by 405 instead of 22.5.
  - Units / constants: “The constant 405 (22.5 if glucose is expressed in mmol/L)” ([pmc:PMC10734222](https://pmc.ncbi.nlm.nih.gov/articles/PMC10734222/))
- **QUICKI** note: The abstract writes 'log' without a base. The base-10 reading and the units come from an independent open-access paper that prints the formula with log 10, mg/dL and μU/mL (PMC5497030).
  - Units / constants: “QUICKI: 1 / (log 10 G 0 [mg/dL] + log 10 I 0 [μU/mL])” ([pmc:PMC5497030](https://pmc.ncbi.nlm.nih.gov/articles/PMC5497030/))
- **Matsuda ISI** note: The abstract's brackets are ambiguous; the normalised expression is the square root of the product of all four terms, as printed with units in an independent open-access paper (PMC5497030). The abstract itself gives no units.
  - Units / constants: “Matsuda Index: 10,000 / (G 0 [mg/dL] × I 0 [μU/mL] × G m [mg/dL] × I m [μU/mL]) 0.5” ([pmc:PMC5497030](https://pmc.ncbi.nlm.nih.gov/articles/PMC5497030/))
- **SPISE** note: PubMed flattens superscripts: HDL-C(0.185), TG(0.2) and BMI(1.338) are read as exponents. The abstract's units are mg/dL for HDL-C and TG and kg/m2 for BMI.
  - Units / constants: “with fasting HDL-C (mg/dL), fasting TG concentrations (mg/dL), and BMI (kg/m(2))” ([pubmed:27471037](https://pubmed.ncbi.nlm.nih.gov/27471037/))
- **TyG index** note: The original abstract's brackets are ambiguous (ln of TG times glucose/2, or ln(TG) times glucose/2). An open-access paper citing it prints the product inside the logarithm, which is what the expression uses.
  - Units / constants: “TG (mg/dL) × FPG (mg/dL)” ([pmc:PMC4773118](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/))
- **TyG-BMI** note: Quoted from the Er 2016 full text, which compares it with HOMA-IR, not the clamp. Whether this paper introduced the index was not verified here.
  - Units / constants: “TyG index: Ln [TG (mg/dL) × FPG (mg/dL)/2]” ([pmc:PMC4773118](https://pmc.ncbi.nlm.nih.gov/articles/PMC4773118/))
- **METS-IR** note: The abstract's parentheses are unbalanced; the normalised expression is ln(2*G0 + TG0) * BMI / ln(HDL-c). The abstract states no units, so none are asserted here.
- **TG/HDL-C ratio** note: The abstract describes the ratio in words; the expression TG / HDL_C is that description. The abstract gives cut-points in SI and traditional units.
  - Units / constants: “1.8 in SI units (3.0 in traditional units) for the triglyceride-high-density lipoprotein cholesterol ratio” ([pubmed:14623617](https://pubmed.ncbi.nlm.nih.gov/14623617/))

## Variables, stated rationale and cost tier

Cost tier is a ClawBio classification by variable type (anthropometric, fasting routine lab, insulin, OGTT, omics). It is not a claim made by the cited papers. A rationale is shown only when the source states one.

| Index | Variable | Unit | Cost tier | Stated rationale |
|---|---|---|---|---|
| HOMA-IR | `I0` fasting insulin | μU/mL | insulin | “The steady-state basal plasma glucose and insulin concentrations are determined by their interaction in a feedback loop.” |
| HOMA-IR | `G0` fasting plasma glucose | mmol/L | fasting routine lab | “The steady-state basal plasma glucose and insulin concentrations are determined by their interaction in a feedback loop.” |
| QUICKI | `I0` fasting insulin | μU/mL | insulin | “physiological steady state values [i.e. fasting insulin (I(0)) and glucose (G(0))] contain critical information about insulin sensitivity” |
| QUICKI | `G0` fasting glucose | mg/dL | fasting routine lab | “physiological steady state values [i.e. fasting insulin (I(0)) and glucose (G(0))] contain critical information about insulin sensitivity” |
| Matsuda ISI | `G0` fasting glucose | mg/dL | fasting routine lab | not stated in the source |
| Matsuda ISI | `I0` fasting insulin | μU/mL | insulin | not stated in the source |
| Matsuda ISI | `G_mean` mean glucose during the OGTT | mg/dL | OGTT | not stated in the source |
| Matsuda ISI | `I_mean` mean insulin during the OGTT | μU/mL | OGTT | not stated in the source |
| SPISE | `HDL_C` fasting HDL cholesterol | mg/dL | fasting routine lab | “The triglyceride-to-HDL cholesterol (TG/HDL-C) ratio was introduced as a tool to estimate insulin resistance, because circulating lipid measurements are available in routine settings.” |
| SPISE | `TG` fasting triglycerides | mg/dL | fasting routine lab | “The triglyceride-to-HDL cholesterol (TG/HDL-C) ratio was introduced as a tool to estimate insulin resistance, because circulating lipid measurements are available in routine settings.” |
| SPISE | `BMI` body mass index | kg/m2 | anthropometric | not stated in the source |
| TyG index | `TG` fasting triglycerides | mg/dL | fasting routine lab | “accessible and inexpensive tests to identify insulin resistance are needed” |
| TyG index | `FPG` fasting plasma glucose | mg/dL | fasting routine lab | “accessible and inexpensive tests to identify insulin resistance are needed” |
| TyG-BMI | `TG` fasting triglycerides | mg/dL | fasting routine lab | not stated in the source |
| TyG-BMI | `FPG` fasting plasma glucose | mg/dL | fasting routine lab | not stated in the source |
| TyG-BMI | `BMI` body mass index | not stated | anthropometric | not stated in the source |
| METS-IR | `FPG` fasting glucose (G0) | not stated | fasting routine lab | not stated in the source |
| METS-IR | `TG` fasting triglycerides (TG0) | not stated | fasting routine lab | not stated in the source |
| METS-IR | `BMI` body mass index | not stated | anthropometric | not stated in the source |
| METS-IR | `HDL_C` HDL cholesterol (HDL-c) | not stated | fasting routine lab | not stated in the source |
| TG/HDL-C ratio | `TG` fasting triglycerides | not stated | fasting routine lab | not stated in the source |
| TG/HDL-C ratio | `HDL_C` fasting HDL cholesterol | not stated | fasting routine lab | not stated in the source |
| Stumvoll (OGTT) | `BMI` body mass index | not stated | anthropometric | not stated in the source |
| Stumvoll (OGTT) | `I120` insulin at 120 min of the OGTT | not stated | OGTT | not stated in the source |
| Stumvoll (OGTT) | `G90` glucose at 90 min of the OGTT | not stated | OGTT | not stated in the source |
| Gutt ISI(0,120) | `G0` fasting glucose | not stated | fasting routine lab | not stated in the source |
| Gutt ISI(0,120) | `I0` fasting insulin | not stated | insulin | not stated in the source |
| Gutt ISI(0,120) | `G120` glucose at 120 min of the OGTT | not stated | OGTT | not stated in the source |
| Gutt ISI(0,120) | `I120` insulin at 120 min of the OGTT | not stated | OGTT | not stated in the source |
| OGIS | `G_ogtt` glucose at the OGTT time points | not stated | OGTT | not stated in the source |
| OGIS | `I_ogtt` insulin at the OGTT time points | not stated | OGTT | not stated in the source |
| Avignon Sib / Si2h / SiM | `I` insulin, basal or at 2 h | not stated | insulin | not stated in the source |
| Avignon Sib / Si2h / SiM | `G` glucose, basal or at 2 h | not stated | fasting routine lab | not stated in the source |
| Avignon Sib / Si2h / SiM | `VD` apparent glucose distribution volume (estimate) | not stated | not determined | not stated in the source |
| PREDIM | `OGIS` OGTT-derived oral glucose insulin sensitivity index (OGIS) | not stated | OGTT | not stated in the source |
| PREDIM | `BMI` body mass index | not stated | anthropometric | not stated in the source |
| PREDIM | `G120` glucose at 2 h of the OGTT | not stated | OGTT | not stated in the source |
| PREDIM | `I0` fasting insulin | not stated | insulin | not stated in the source |

- **Matsuda ISI** (index-level rationale): “Previous methods used to derive an index of insulin sensitivity from the OGTT have relied on the ratio of plasma glucose to insulin concentration during the OGTT. Our results demonstrate the limitations of such an approach.”
- **SPISE** (index-level rationale): “Insulin, C-peptide, and free fatty acids are components of other insulin-sensitivity indices but their measurement is expensive.”
- **METS-IR** (index-level rationale): “We developed a novel non-insulin-based fasting score to evaluate insulin sensitivity validated against the euglycemic-hyperinsulinemic clamp (EHC).”
- **TG/HDL-C ratio** (index-level rationale): “a relatively simple means to identify overweight individuals who are insulin resistant would be clinically useful”

## Validation against the clamp

### HOMA-IR

- [PMID 3899825](https://pubmed.ncbi.nlm.nih.gov/3899825/), Homeostasis model assessment: insulin resistance and beta-cell function from fasting plasma glucose and insulin concentrations in man. (abstract only): validated against the clamp.
  - Comparator: euglycaemic clamp. “euglycaemic clamp”
  - Clamp outcome: not stated in the source (abstract names the euglycaemic clamp but gives no outcome name or units).
  - Population: not stated in the source (not stated in the abstract).
  - n: not stated in the source (not stated in the abstract).
  - Rs = 0.88. “The estimate of insulin resistance obtained by homeostasis model assessment correlated with estimates obtained by use of the euglycaemic clamp (Rs = 0.88, p less than 0.0001)”
- [PMID 10857969](https://pubmed.ncbi.nlm.nih.gov/10857969/), Homeostasis model assessment closely mirrors the glucose clamp technique in the assessment of insulin sensitivity: studies in subjects with various degrees of glucose tolerance and insulin sensitivity. (abstract only): validated against the clamp.
  - Comparator: 4-h euglycemic hyperinsulinemic clamp. “4-h euglycemic (approximately 5 mmol/l) hyperinsulinemic (approximately 300 pmol/l) clamp”
  - Clamp outcome: total glucose disposal (units not stated in the abstract). “clamp-measured total glucose disposal”
  - Population: 115 subjects with various degrees of glucose tolerance and insulin sensitivity. “115 subjects with various degrees of glucose tolerance and insulin sensitivity”
  - n: 115. “in 115 subjects with various degrees of glucose tolerance and insulin sensitivity”
  - r = -0.82. “We found a strong correlation between clamp-measured total glucose disposal and HOMA-estimated insulin sensitivity (r = -0.820, P<0.0001)”

### QUICKI

- [PMID 10902785](https://pubmed.ncbi.nlm.nih.gov/10902785/), Quantitative insulin sensitivity check index: a simple, accurate method for assessing insulin sensitivity in humans. (abstract only): validated against the clamp.
  - Comparator: hyperinsulinemic isoglycemic glucose clamp. “hyperinsulinemic isoglycemic glucose clamp”
  - Clamp outcome: SI(Clamp) (units not stated in the abstract). “indexes of insulin sensitivity from glucose clamp studies (SI(Clamp))”
  - Population: 28 nonobese, 13 obese, and 15 type 2 diabetic subjects. “28 nonobese, 13 obese, and 15 type 2 diabetic subjects”
  - n: 56 (derived: sum of the group sizes in the quote). “28 nonobese, 13 obese, and 15 type 2 diabetic subjects”
  - r = 0.78. “We defined a quantitative insulin sensitivity check index (QUICKI = 1/[log(I(0)) + log(G(0))]) that has substantially better correlation with SI(Clamp) (r = 0.78)”

### Matsuda ISI

- [PMID 10480510](https://pubmed.ncbi.nlm.nih.gov/10480510/), Insulin sensitivity indices obtained from oral glucose tolerance testing: comparison with the euglycemic insulin clamp. (abstract only): validated against the clamp.
  - Comparator: euglycemic insulin clamp. “euglycemic insulin clamp technique”
  - Clamp outcome: whole-body glucose disposal rate (units not stated in the abstract). “the rate of whole-body glucose disposal during the euglycemic insulin clamp”
  - Population: 153 subjects (66 men and 87 women, aged 18-71 years, BMI 20-65 kg/m2) with varying degrees of glucose tolerance (62 subjects with normal glucose tolerance, 31 subjects with impaired glucose tolerance, and 60 subjects with type 2 diabetes). “153 subjects (66 men and 87 women, aged 18-71 years, BMI 20-65 kg/m2) with varying degrees of glucose tolerance (62 subjects with normal glucose tolerance, 31 subjects with impaired glucose tolerance, and 60 subjects with type 2 diabetes)”
  - n: 153. “153 subjects (66 men and 87 women”
  - r = 0.73. “which is highly correlated (r = 0.73, P < 0.0001) with the rate of whole-body glucose disposal during the euglycemic insulin clamp”

### SPISE

- [PMID 27471037](https://pubmed.ncbi.nlm.nih.gov/27471037/), Modification and Validation of the Triglyceride-to-HDL Cholesterol Ratio as a Surrogate of Insulin Sensitivity in White Juveniles and Adults without Diabetes Mellitus: The Single Point Insulin Sensitivity Estimator (SPISE). (abstract only): validated against the clamp.
  - Comparator: euglycemic clamp. “euglycemic clamp tests”
  - Clamp outcome: M-value  mg · kg(-1) · min(-1). “A cutoff value of 6.61 corresponds to an M-value smaller than 4.7 mg · kg(-1) · min(-1)”
  - Population: Study participants from the Relationship Between Insulin Sensitivity and Cardiovascular Disease [43.9 (8.3) years, n = 1260] as well as the Beta-Cell Function in Juvenile Diabetes and Obesity study cohorts [15 (1.9) years, n = 29]. “Study participants from the Relationship Between Insulin Sensitivity and Cardiovascular Disease [43.9 (8.3) years, n = 1260] as well as the Beta-Cell Function in Juvenile Diabetes and Obesity study cohorts [15 (1.9) years, n = 29]”
  - n: 1260. “Relationship Between Insulin Sensitivity and Cardiovascular Disease [43.9 (8.3) years, n = 1260]”
  - AUC = 0.797. “A cutoff value of 6.61 corresponds to an M-value smaller than 4.7 mg · kg(-1) · min(-1) (aROC, M:0.797)”

### TyG index

- [PMID 20484475](https://pubmed.ncbi.nlm.nih.gov/20484475/), The product of triglycerides and glucose, a simple measure of insulin sensitivity. Comparison with the euglycemic-hyperinsulinemic clamp. (abstract only): validated against the clamp.
  - Comparator: euglycemic-hyperinsulinemic clamp. “euglycemic-hyperinsulinemic clamp test”
  - Clamp outcome: total glucose metabolism (M) rate (units not stated in the abstract). “the total glucose metabolism (M) rates”
  - Population: Eleven nonobese healthy subjects, 34 obese normal glucose tolerance individuals, 22 subjects with prediabetes, and 32 diabetic patients participated in the study. “Eleven nonobese healthy subjects, 34 obese normal glucose tolerance individuals, 22 subjects with prediabetes, and 32 diabetic patients participated in the study.”
  - n: 99 (derived: sum of the group sizes in the quote). “Eleven nonobese healthy subjects, 34 obese normal glucose tolerance individuals, 22 subjects with prediabetes, and 32 diabetic patients”
  - r = -0.681. “Pearson's correlation coefficient between the TyG index and M rates was -0.681 (P < 0.005)”
  - AUC = 0.858. “(96.5%) and specificity (85.0%; area under the curve + 0.858)”
- [PMID 19067533](https://pubmed.ncbi.nlm.nih.gov/19067533/), The product of fasting glucose and triglycerides as surrogate for identifying insulin resistance in apparently healthy subjects. (abstract only): **NOT validated against the clamp**.
  - Comparator: HOMA-IR. “homeostasis model assessment of insulin resistance (HOMA-IR) index”
  - Clamp outcome: not stated in the source (no clamp in this study: the comparator is HOMA-IR).
  - Population: Only apparently healthy subjects, men and nonpregnant women aged 18-65 years, with newly diagnosed impaired fasting glucose (IFG), impaired glucose tolerance (IGT), or IFG + IGT were enrolled. “Only apparently healthy subjects, men and nonpregnant women aged 18-65 years, with newly diagnosed impaired fasting glucose (IFG), impaired glucose tolerance (IGT), or IFG + IGT were enrolled.”
  - n: 748. “A total of 748 apparently healthy subjects”
  - sensitivity_pct = 84.0. “which showed the highest sensitivity (84.0%) and specificity (45.0%) values”

### TyG-BMI

- [PMID 26930652](https://pubmed.ncbi.nlm.nih.gov/26930652/), Triglyceride Glucose-Body Mass Index Is a Simple and Clinically Useful Surrogate Marker for Insulin Resistance in Nondiabetic Individuals. (abstract only): **NOT validated against the clamp**.
  - Comparator: HOMA-IR. “TyG-BMI and leptin-adiponectin ratio (LAR) were strongly associated with HOMA-IR”
  - Clamp outcome: not stated in the source (no clamp in this study: the comparator is HOMA-IR).
  - Population: We enrolled 511 Taiwanese individuals for the analysis. “We enrolled 511 Taiwanese individuals for the analysis.”
  - n: 511. “We enrolled 511 Taiwanese individuals”
  - AUC = 0.801. “TyG-BMI and LAR had the largest AUC (0.801 and 0.801, respectively)”

### METS-IR

- [PMID 29535168](https://pubmed.ncbi.nlm.nih.gov/29535168/), METS-IR, a novel score to evaluate insulin sensitivity, is predictive of visceral adiposity and incident type 2 diabetes. (abstract only): validated against the clamp.
  - Comparator: euglycemic-hyperinsulinemic clamp. “euglycemic-hyperinsulinemic clamp (EHC)”
  - Clamp outcome: M-value adjusted by fat-free mass (MFFM; units not stated in the abstract). “the M-value adjusted by fat-free mass (MFFM) obtained by an EHC”
  - Population: The discovery sample was composed by 125 subjects (57 without and 68 with T2D) that underwent an EHC. “The discovery sample was composed by 125 subjects (57 without and 68 with T2D) that underwent an EHC.”
  - n: 125. “The discovery sample was composed by 125 subjects”
  - rho = -0.622. “METS-IR demonstrated the better correlation with the MFFM (ρ = -0.622, P < 0.001)”
  - AUC = 0.84. “(AUC: 0.84, 95% CI: 0.78-0.90)”
  - HR_incident_T2D_top_quartile = 3.91. “subjects with METS-IR in the highest quartile (>50.39) had the highest adjusted risk to develop T2D (HR: 3.91, 95% CI: 2.25-6.81)”

### TG/HDL-C ratio

- [PMID 14623617](https://pubmed.ncbi.nlm.nih.gov/14623617/), Use of metabolic markers to identify overweight individuals who are insulin resistant. (abstract only): **NOT validated against the clamp**.
  - Comparator: steady-state plasma glucose during the insulin suppression test (not a clamp). “insulin-mediated glucose disposal as quantified by the steady-state plasma glucose concentration during the insulin suppression test”
  - Clamp outcome: not stated in the source (no clamp in this study: the comparator is the insulin suppression test).
  - Population: 258 nondiabetic, overweight volunteers. “258 nondiabetic, overweight volunteers”
  - n: 258. “258 nondiabetic, overweight volunteers”
  - optimal_cutpoint_SI = 1.8. “1.8 in SI units (3.0 in traditional units) for the triglyceride-high-density lipoprotein cholesterol ratio”

### Stumvoll (OGTT)

- [PMID 10868854](https://pubmed.ncbi.nlm.nih.gov/10868854/), Use of the oral glucose tolerance test to assess insulin release and insulin sensitivity. (abstract only): validated against the clamp.
  - Comparator: euglycemic-hyperinsulinemic clamp. “insulin sensitivity using the euglycemic-hyperinsulinemic clamp”
  - Clamp outcome: MCR of glucose and ISI (units not stated in the abstract). “the metabolic clearance rate (MCR) of glucose, the insulin sensitivity index (ISI)”
  - Population: 104 nondiabetic volunteers who had also undergone an OGTT. “104 nondiabetic volunteers who had also undergone an OGTT”
  - n: 104. “in 104 nondiabetic volunteers”
  - r_MCR = 0.8. “highly correlated with the measured MCR (r = 0.80, P < 0.00005) and ISI (r = 0.79, P < 0.00005)”
  - r_ISI = 0.79. “highly correlated with the measured MCR (r = 0.80, P < 0.00005) and ISI (r = 0.79, P < 0.00005)”

### Gutt ISI(0,120)

- [PMID 10741566](https://pubmed.ncbi.nlm.nih.gov/10741566/), Validation of the insulin sensitivity index (ISI(0,120)): comparison with other measures. (abstract only): validated against the clamp.
  - Comparator: euglycemic hyperinsulinemic clamp. “euglycemic hyperinsulinemic clamp”
  - Clamp outcome: insulin sensitivity index (M) from the clamp (units not stated in the abstract). “the insulin sensitivity index obtained from the euglycemic hyperinsulinemic clamp (r = 0.63, P < 0.001)”
  - Population: not stated in the source (not stated in the abstract).
  - n: not stated in the source (not stated in the abstract).
  - r = 0.63. “correlates well, when applied prospectively in comparative studies, with the insulin sensitivity index obtained from the euglycemic hyperinsulinemic clamp (r = 0.63, P < 0.001)”

### OGIS

- [PMID 11289482](https://pubmed.ncbi.nlm.nih.gov/11289482/), A model-based method for assessing insulin sensitivity from the oral glucose tolerance test. (abstract only): validated against the clamp.
  - Comparator: euglycemic clamp (120 mU x min(-1) x m(-2) insulin infusion). “120 mU x min(-1) x m(-2) insulin infusion euglycemic clamp”
  - Clamp outcome: glucose clearance (Cl CLAMP)  ml x min(-1) x m(-2). “Glucose clearance (Cl CLAMP), calculated as the ratio of glucose infusion to concentration during the last hour of the clamp”
  - Population: 15 lean nondiabetic subjects (BMI < 25 kg/m2), 38 obese nondiabetic subjects (BMI > 25 kg/m2), and 38 subjects with type 2 diabetes. “15 lean nondiabetic subjects (BMI < 25 kg/m2), 38 obese nondiabetic subjects (BMI > 25 kg/m2), and 38 subjects with type 2 diabetes”
  - n: 91 (derived: sum of the group sizes in the quote). “15 lean nondiabetic subjects (BMI < 25 kg/m2), 38 obese nondiabetic subjects (BMI > 25 kg/m2), and 38 subjects with type 2 diabetes”
  - R = 0.77. “OGIS and Cl CLAMP were correlated in the whole group (R = 0.77, P < 0.0001)”

### Avignon Sib / Si2h / SiM

- [PMID 10375055](https://pubmed.ncbi.nlm.nih.gov/10375055/), Assessment of insulin sensitivity from plasma insulin and glucose in the fasting or post oral glucose-load state. (abstract only): **NOT validated against the clamp**.
  - Comparator: insulin-modified FSIVGTT (not a clamp). “insulin modified frequently sampled intravenous glucose tolerance test (FSIVGTT)”
  - Clamp outcome: not stated in the source (no clamp in this study: the comparator is the FSIVGTT).
  - Population: 31 subjects were classified as having normal glucose tolerance (NGT), 10 as having impaired tolerance to glucose (IGT) and six as type 2 diabetes mellitus. “31 subjects were classified as having normal glucose tolerance (NGT), 10 as having impaired tolerance to glucose (IGT) and six as type 2 diabetes mellitus”
  - n: 47. “47 subjects entered the study”
  - r_SiM_vs_IVGTT = 0.92. “SiM was the index that correlated best with Si(IVGTT) in the whole group (r = 0.92, P < 0.0001)”

### PREDIM

- [PMID 29484470](https://pubmed.ncbi.nlm.nih.gov/29484470/), Prediction of clamp-derived insulin sensitivity from the oral glucose insulin sensitivity index. (abstract only): validated against the clamp.
  - Comparator: euglycaemic-hyperinsulinaemic clamp (M value). “The euglycaemic-hyperinsulinaemic clamp is the gold-standard method for measuring insulin sensitivity”
  - Clamp outcome: M value derived from the clamp (units not stated in the abstract). “to predict clamp-derived insulin sensitivity (M value) from the OGTT-derived oral glucose insulin sensitivity index (OGIS)”
  - Population: people who underwent both a clamp and an OGTT or meal test, split into a training and a validation cohort. “We analysed datasets of people that underwent both a clamp and an OGTT or meal test”
  - n: 513 (derived: sum of the group sizes in the quote). “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
  - n_training = 359. “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
  - n_validation = 154. “The population was divided into a training and a validation cohort (n = 359 and n = 154, respectively)”
  - observations_outside_limits_of_agreement = 9. “only 9 of 154 observations outside limits of agreement”
  - equivalence_test_p_below = 0.0063. “no significant differences were found between the M value and PREDIM (equivalence test: p < 0.0063)”
  - subgroup_p_below = 0.02. “Subgroup stratification showed that measured M value and PREDIM have a similar ability to detect intergroup differences (p < 0.02, both M value and PREDIM)”

## Omics markers

| Layer | Marker(s) | Platform | Outcome | n | Performance | Scope | Source |
|---|---|---|---|---|---|---|---|
| metabolomic | alpha-hydroxybutyrate (alpha-HB), top-ranked of the profiled biochemicals | mass spectrometry, non-targeted biochemical profiling | clamp | 399 | accuracy_pct = 76 | abstract only | [PMID 20526369](https://pubmed.ncbi.nlm.nih.gov/20526369/) |
| metabolomic | isoleucine, leucine, valine, tyrosine, phenylalanine | liquid chromatography-tandem mass spectrometry (LC-MS) | incident type 2 diabetes | 2422 | risk_top_quartile = more than fivefold higher risk (three-amino-acid combination) | abstract only | [PMID 21423183](https://pubmed.ncbi.nlm.nih.gov/21423183/) |
| proteomic | IGF-binding protein 2 (the single most consistently selected protein) | high-throughput proximity extension assay (828 proteins) | clamp | 1711 | R2_RISC_clinical_only = 0.237; R2_RISC_with_53_proteins = 0.456; R2_ULSAM_clinical_only = 0.443; R2_ULSAM_with_61_proteins = 0.632; n_proteins_measured = 828; n_proteins_in_model_RISC = 53; n_proteins_in_model_ULSAM = 61 | abstract only | [PMID 37329449](https://pubmed.ncbi.nlm.nih.gov/37329449/) |
| lipidomic | lipidomic signatures of insulin resistance and metabolic plasticity (individual lipid species are not named in the abstract) | LC-MS/MS lipidomics, triple quadrupole (Agilent 6495 QQQ) with 1290 Infinity II UHPLC | clamp | 235 | lipid_species_passing_qc = 672 | PMC full text, abstract only | [PMID 40644319](https://pubmed.ncbi.nlm.nih.gov/40644319/) |
| proteomic | 13 proteins including IGFBP1, LEP, GDF15, PON3 and LDLR, plus sex, HbA1c and TG/HDL-C | multiworkflow proteomics (the abstract names no instrument or assay) | clamp and type 2 diabetes prediction | 161 | R2_insulin_sensitivity = 0.67; concordance_index_t2d_model = 0.86; concordance_index_t2d_tg_hdl = 0.74 | abstract only | [PMID 43040099](https://pubmed.ncbi.nlm.nih.gov/43040099/) |

### alpha_hydroxybutyrate (metabolomic)

- Markers: “Random forest statistical analysis selected alpha-hydroxybutyrate (alpha-HB) as the top-ranked biochemical for separating insulin resistant”
- Platform: “Using mass spectrometry, non-targeted biochemical profiling was conducted in a cohort of 399 nondiabetic subjects” (abstract only)
- Clamp outcome: clamp-derived M(FFM)  micromol x min(-1) x kg(FFM) (-1). “lower third of the clamp-derived M(FFM) = 33 [12] micromol x min(-1) x kg(FFM) (-1)”
- Population: “a cohort of 399 nondiabetic subjects representing a broad spectrum of insulin sensitivity and glucose tolerance”
- accuracy_pct = 76. “insulin sensitive subjects (M(FFM) = 66 [23] micromol x min(-1) x kg(FFM) (-1)) with a 76% accuracy”

### bcaa_aromatic_amino_acids (metabolomic)

- Markers: “Five branched-chain and aromatic amino acids had highly significant associations with future diabetes: isoleucine, leucine, valine, tyrosine and phenylalanine.”
- Platform: “Amino acids, amines and other polar metabolites were profiled in baseline specimens by liquid chromatography-tandem mass spectrometry (LC-MS).” (abstract only)
- Population: “Among 2,422 normoglycemic individuals followed for 12 years, 201 developed diabetes.”
- risk_top_quartile = more than fivefold higher risk (three-amino-acid combination). “A combination of three amino acids predicted future diabetes (with a more than fivefold higher risk for individuals in top quartile).”

### pea_m_value_signature_risc_ulsam (proteomic)

- Markers: “The single most consistently selected protein across all analyses and models was IGF-binding protein 2.”
- Platform: “We measured 828 proteins in the fasting plasma of 966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM) using a high-throughput proximity extension assay.” (abstract only)
- Clamp outcome: M value derived from the euglycaemic-hyperinsulinaemic clamp (EIC; units not stated in the abstract). “developing signatures correlating with the M value derived from the EIC”
- Population: “966 participants from the Relationship between Insulin Sensitivity and Cardiovascular disease (RISC) study and 745 participants from the Uppsala Longitudinal Study of Adult Men (ULSAM)”
- R2_RISC_clinical_only = 0.237. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables increased the M value R2 from 0.237 (95% CI 0.178, 0.303) to 0.456 (0.372, 0.536) in RISC.”
- R2_RISC_with_53_proteins = 0.456. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables increased the M value R2 from 0.237 (95% CI 0.178, 0.303) to 0.456 (0.372, 0.536) in RISC.”
- R2_ULSAM_clinical_only = 0.443. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”
- R2_ULSAM_with_61_proteins = 0.632. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”
- n_proteins_measured = 828. “We measured 828 proteins in the fasting plasma of 966 participants”
- n_proteins_in_model_RISC = 53. “A standard LASSO model incorporating 53 proteins in addition to routinely available clinical variables”
- n_proteins_in_model_ULSAM = 61. “in which the M value R2 increased from 0.443 (0.360, 0.530) to 0.632 (0.569, 0.698) with the addition of 61 proteins”

### serum_lipidomic_signature_asian_men (lipidomic)

- Markers: “We identified lipidomic signatures of insulin resistance and metabolic plasticity.”
- Platform: “High-coverage quantitative lipidomics was conducted by electrospray ionization-MS/MS using a triple quadrupole mass spectrometer (Agilent 6495 QQQ mass spectrometer) interfaced with a1290 Infinity II UHPLC system” (PMC full text)
- Clamp outcome: ISI = M/I (M value over steady-state insulin) from the hyperinsulinemic-euglycemic clamp. “The average value of the glucose infusion rate during the final 30 min of the insulin infusion (the M value), together with the steady-state insulin concentration (I) during this period, was used to calculate the; that is, ISI = M/I.”
- Population: “A total of 1,175 serum samples from 235 adult men, comprising 86 Chinese (36.5%), 73 Malay (31.06%), and 76 South Asian (32.3%) participants”
- lipid_species_passing_qc = 672. “A total of 672 lipid species representing 39 lipid classes passed the QC and were used for the statistical analysis.”

### plasma_proteomic_ir_signature (proteomic)

- Markers: “We further developed a model combining 13 proteins, including IGFBP1, LEP, GDF15, PON3 and LDLR, with clinical variables (sex, HbA1c and the triglyceride-to-high-density lipoprotein cholesterol ratio) to predict insulin sensitivity (R2 = 0.67).”
- Platform: “We applied multiworkflow proteomics to plasma from 161 individuals spanning the insulin sensitivity spectrum defined by the hyperinsulinaemic-euglycaemic clamp and identified 488 proteins associated with insulin sensitivity” (abstract only)
- Clamp outcome: insulin sensitivity defined by the hyperinsulinaemic-euglycaemic clamp (outcome name and units not stated in the abstract). “insulin sensitivity spectrum defined by the hyperinsulinaemic-euglycaemic clamp”
- Population: “161 individuals spanning the insulin sensitivity spectrum defined by the hyperinsulinaemic-euglycaemic clamp”
- R2_insulin_sensitivity = 0.67. “We further developed a model combining 13 proteins, including IGFBP1, LEP, GDF15, PON3 and LDLR, with clinical variables (sex, HbA1c and the triglyceride-to-high-density lipoprotein cholesterol ratio) to predict insulin sensitivity (R2 = 0.67).”
- concordance_index_t2d_model = 0.86. “In ~20,000 UK Biobank participants, the model outperformed the triglyceride-to-high-density lipoprotein cholesterol ratio in predicting type 2 diabetes (concordance index, 0.86 versus 0.74)”
- concordance_index_t2d_tg_hdl = 0.74. “In ~20,000 UK Biobank participants, the model outperformed the triglyceride-to-high-density lipoprotein cholesterol ratio in predicting type 2 diabetes (concordance index, 0.86 versus 0.74)”

## What this review does not do

- A value is only as good as the abstract or full text it quotes. Abstract-only values may be missing detail the full text holds (units, sample sizes, constants); those gaps are reported as 'not stated', never filled in.
- No formula is written down unless a retrieved text prints it. Gutt, Stumvoll and OGIS have none here because their abstracts do not print one and their full texts could not be retrieved.
- The HOMA-IR, QUICKI log base, Matsuda units and TyG bracket reading come from open-access papers that cite the originals. They are marked as secondary sources in the evidence table.
- Cost tiers are a ClawBio classification by variable type, not a claim made by the cited papers.
- Indices validated against HOMA-IR, an insulin suppression test or an FSIVGTT are listed but flagged: they are not validated against the clamp.
- Candidate sentences from papers outside the curated set are unreviewed. No index or value is assigned to them.
- Correlations and AUCs come from different populations, clamp protocols and outcome units, so they are not ranked against each other here.

---

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'result.json': """\
{
  "skill": "insulin-index-review",
  "version": "0.1.0",
  "completed_at": "<TIMESTAMP>",
  "input_checksum": "",
  "datasets": {
    "saved_records": "examples/fixtures"
  },
  "summary": {
    "n_indices": 13,
    "n_omics": 5,
    "n_values": 168,
    "n_abstract_only_values": 143,
    "n_pmc_fulltext_values": 25,
    "n_candidates": 0,
    "formula_status": {
      "extracted": 8,
      "partial": 1,
      "not_in_source": 4,
      "unverified": 0
    },
    "unverified_quotes": 0,
    "demo": true
  },
  "data": {
    "records_retrieved": "2026-12-05",
    "queries": null,
    "n_search_hits": 0,
    "warnings": [],
    "curation_file": null,
    "outputs": [
      "report.md",
      "evidence_table.csv",
      "indices.json"
    ]
  }
}\
"""})
