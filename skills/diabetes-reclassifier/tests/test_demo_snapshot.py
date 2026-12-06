"""Pins the demo's outputs (CI runs `pytest skills/ -m demo_snapshot` on every PR)."""

import pytest
from inline_snapshot import snapshot

from clawbio.common import demo_runner


@pytest.mark.demo_snapshot
def test_demo_output_matches_snapshot(tmp_path):
    assert demo_runner.demo_outputs("diabetes-reclassifier", tmp_path) == snapshot({'gck_mody/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_gck_mody.vcf",
  "input_sha256": "c95c8e516bd8f5179fa4ad53a8ceabb67c0edb290d3e65811c8de1af72113e7c",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 127,
  "n_no_call": 0,
  "n_vcf_records_kept": 127,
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
""", 'gck_mody/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: Case 1: 24-year-old woman, mild stable fasting hyperglycaemia</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>1. Data entered</h2>
<p>Case 1: 24-year-old woman, mild stable fasting hyperglycaemia. Case as written (synthetic): 24F, BMI 22. Fasting glucose 6.4 mmol/L on pre-employment screening and HbA1c 6.3% (45 mmol/mol). Prior readings over four years were 5.9–6.7 mmol/L, with no progression. Father and paternal grandmother have mild diabetes without treatment or complications. Autoantibodies negative. C-peptide 0.7 nmol/L (normal). Not pregnant.</p>
<table><tr><th>Field</th><th>Supplied</th></tr><tr><td>Age at diagnosis</td><td>not supplied (24 years old at presentation)</td></tr><tr><td>BMI</td><td>22</td></tr><tr><td>Family history</td><td>diabetes in a parent and that parent&#x27;s first-degree relatives</td></tr><tr><td>Autoantibodies</td><td>negative</td></tr><tr><td>C-peptide</td><td>detectable (0.7 nmol/L (normal))</td></tr><tr><td>Treatment</td><td>none stated</td></tr><tr><td>HbA1c</td><td>6.3% (45 mmol/mol)</td></tr><tr><td>Genetic data</td><td>provided (VCF, synthetic)</td></tr></table>
<p>HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.</p>
<h2>2. Clinical assessment</h2>
<p>MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).</p>
<p>Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Published limitation (Shields et al. 2012): &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<p>Published criteria for considering a monogenic cause, each against the information supplied:</p>
<table><tr><th>Criterion</th><th>Result</th><th>Source</th></tr><tr><td>Diagnosis before 6 months of age</td><td>not assessable</td><td>&quot;All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Family history in a parent and that parent&#x27;s first-degree relatives</td><td>met</td><td>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Islet autoantibodies absent</td><td>met</td><td>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Preserved beta-cell function (detectable C-peptide)</td><td>met</td><td>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Body weight (obesity does not exclude a monogenic cause; shown, never counted against)</td><td>context</td><td>&quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr></table>
<h2>3. Gate decision</h2>
<p>Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.</p>
<h2>5. Variant analysis</h2>
<p>Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel&#x27;s specifications. Genes ClinGen has refuted for monogenic diabetes are not read.</p>
<table><tr><th>Gene</th><th>Variant</th><th>Classification</th><th>Criteria and source</th><th>ClinVar record</th><th>Zygosity</th></tr><tr><td>GCK</td><td>NM_000162.5(GCK):c.683C&gt;T (p.Thr228Met)</td><td>Pathogenic</td><td>ClinGen Monogenic Diabetes Variant Curation Expert Panel specification GN086 v3.1, review status &quot;reviewed by expert panel&quot;, last evaluated 2024-02-28; returned unchanged, not re-derived here</td><td>VCV000016134</td><td>heterozygous</td></tr></table>
<p>Regional evidence: no curated regional record for the reported variants; its absence is not evidence either way.</p>
<h2>6. Interpretation</h2>
<p>Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):</p>
<table><tr><th>Rank</th><th>Possibility</th><th>Evidence for</th><th>Evidence against</th></tr><tr><td>1</td><td>Monogenic (GCK-MODY)</td><td>an expert-panel pathogenic or likely pathogenic finding: GCK NM_000162.5(GCK):c.683C&gt;T (p.Thr228Met); islet autoantibodies negative; diabetes in a parent and that parent&#x27;s relatives; C-peptide detectable (preserved beta-cell function)</td><td>none identified from the inputs</td></tr><tr><td>2</td><td>Type 2</td><td>none identified from the inputs</td><td>none identified from the inputs</td></tr><tr><td>3</td><td>Type 1</td><td>none identified from the inputs</td><td>islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against)</td></tr></table>
<p>Most likely: the findings are consistent with GCK-MODY, because the published pattern is matched: &quot;When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate.&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/). If confirmed by the treating team, the published context is:</p>
<ul><li>Treatment: &quot;affected individuals do not generally require any treatment&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Prognosis: &quot;this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes.&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Cascade testing: &quot;testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Pregnancy: &quot;except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth.&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li></ul>
<p>Confirmatory test: Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.</p>
<p>This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'gck_mody/report.md': """\
# Diabetes clinical workup: Case 1: 24-year-old woman, mild stable fasting hyperglycaemia

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## 1. Data entered

Case 1: 24-year-old woman, mild stable fasting hyperglycaemia. Case as written (synthetic): 24F, BMI 22. Fasting glucose 6.4 mmol/L on pre-employment screening and HbA1c 6.3% (45 mmol/mol). Prior readings over four years were 5.9–6.7 mmol/L, with no progression. Father and paternal grandmother have mild diabetes without treatment or complications. Autoantibodies negative. C-peptide 0.7 nmol/L (normal). Not pregnant.

| Field | Supplied |
|---|---|
| Age at diagnosis | not supplied (24 years old at presentation) |
| BMI | 22 |
| Family history | diabetes in a parent and that parent's first-degree relatives |
| Autoantibodies | negative |
| C-peptide | detectable (0.7 nmol/L (normal)) |
| Treatment | none stated |
| HbA1c | 6.3% (45 mmol/mol) |
| Genetic data | provided (VCF, synthetic) |

HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.

## 2. Clinical assessment

MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).

Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Published limitation (Shields et al. 2012): "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

Published criteria for considering a monogenic cause, each against the information supplied:

| Criterion | Result | Source |
|---|---|---|
| Diagnosis before 6 months of age | not assessable | "All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Family history in a parent and that parent's first-degree relatives | met | "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Islet autoantibodies absent | met | "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Preserved beta-cell function (detectable C-peptide) | met | "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Body weight (obesity does not exclude a monogenic cause; shown, never counted against) | context | "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |

## 3. Gate decision

Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.

## 5. Variant analysis

Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel's specifications. Genes ClinGen has refuted for monogenic diabetes are not read.

| Gene | Variant | Classification | Criteria and source | ClinVar record | Zygosity |
|---|---|---|---|---|---|
| GCK | NM_000162.5(GCK):c.683C>T (p.Thr228Met) | Pathogenic | ClinGen Monogenic Diabetes Variant Curation Expert Panel specification GN086 v3.1, review status "reviewed by expert panel", last evaluated 2024-02-28; returned unchanged, not re-derived here | VCV000016134 | heterozygous |

Regional evidence: no curated regional record for the reported variants; its absence is not evidence either way.

## 6. Interpretation

Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):

| Rank | Possibility | Evidence for | Evidence against |
|---|---|---|---|
| 1 | Monogenic (GCK-MODY) | an expert-panel pathogenic or likely pathogenic finding: GCK NM_000162.5(GCK):c.683C>T (p.Thr228Met); islet autoantibodies negative; diabetes in a parent and that parent's relatives; C-peptide detectable (preserved beta-cell function) | none identified from the inputs |
| 2 | Type 2 | none identified from the inputs | none identified from the inputs |
| 3 | Type 1 | none identified from the inputs | islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against) |

Most likely: the findings are consistent with GCK-MODY, because the published pattern is matched: "When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/). If confirmed by the treating team, the published context is:

- Treatment: "affected individuals do not generally require any treatment" (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Prognosis: "this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Cascade testing: "testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing)." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Pregnancy: "except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Confirmatory test: Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'gck_mody/tables/monogenic_findings.tsv': """\
gene	vcv	classification	review_status	last_evaluated	zygosity
GCK	VCV000016134	Pathogenic	reviewed by expert panel	2024-02-28	heterozygous
""", 'gck_mody/tables/pgs_candidates.tsv': """\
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
""", 'gck_mody/technical_report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: none (method: unknown). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. No self-reported ancestry was given.</p>
<h2>Confirm next</h2>
<p>Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.</p>
<ul><li>&quot;Referral to a specialist in monogenic diabetes or an interested clinical genetics unit&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>Other rules that also applied: CONFIRM_MODY_TESTING.</p>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Conditional clinical synthesis</h2>
<p>Findings are consistent with GCK-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.</p>
<p>Clinical context: “When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Treatment: “affected individuals do not generally require any treatment” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Prognosis: “this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Pregnancy: “except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is &#x27;unknown&#x27;</p>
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
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>2</td><td>yes</td><td>Definitive</td></tr></table>
<table><tr><th>Gene</th><th>ClinVar</th><th>Classification (expert panel)</th><th>Review status</th><th>Last evaluated</th><th>Zygosity</th></tr><tr><td>GCK</td><td>VCV000016134</td><td>Pathogenic</td><td>reviewed by expert panel</td><td>2024-02-28</td><td>heterozygous</td></tr></table>
<p>Each classification above is the ClinGen Monogenic Diabetes Expert Panel&#x27;s own, returned unchanged. It was not re-derived here.</p>
<p>Variants in these genes with no expert-panel record: 0. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is &#x27;unknown&#x27;</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>None</td></tr><tr><td>bmi</td><td>22</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>parent_and_relatives</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'gck_mody/technical_report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: none (method: unknown). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. No self-reported ancestry was given.

## Confirm next

Confirm the expert-panel variant in GCK with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

- "Referral to a specialist in monogenic diabetes or an interested clinical genetics unit" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

Other rules that also applied: CONFIRM_MODY_TESTING.

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Conditional clinical synthesis

Findings are consistent with GCK-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.

Clinical context: “When the clinical features of asymptomatic, long‐standing, stable mild fasting hyperglycemia are present, specific testing of GCK is appropriate.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Treatment: “affected individuals do not generally require any treatment” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Prognosis: “this subtype of monogenic diabetes is rarely associated with chronic microvascular or macrovascular complications of diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Pregnancy: “except in the setting of pregnancy where an affected mother has an unaffected fetus and there is in utero evidence of accelerated growth.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

## Type 1 diabetes genetic risk score (GRS2)

Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is 'unknown'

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

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 1 | yes | Definitive |
| HNF1A | GN017 v3.1 | 1 | yes | Definitive |
| HNF4A | GN085 v4.0 | 2 | yes | Definitive |

| Gene | ClinVar | Classification (expert panel) | Review status | Last evaluated | Zygosity |
|---|---|---|---|---|---|
| GCK | VCV000016134 | Pathogenic | reviewed by expert panel | 2024-02-28 | heterozygous |

Each classification above is the ClinGen Monogenic Diabetes Expert Panel's own, returned unchanged. It was not re-derived here.

Variants in these genes with no expert-panel record: 0. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is 'unknown'

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | None |
| bmi | 22 |
| autoantibodies | negative |
| c_peptide | detectable |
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
""", 'hnf1a_mody/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_hnf1a_mody.vcf",
  "input_sha256": "fb3b6f56cfd7950f564e41ebb79ef16cf9de3c4c6126e86dfb67ff67997c065d",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 127,
  "n_no_call": 0,
  "n_vcf_records_kept": 127,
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
""", 'hnf1a_mody/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: Case 2: 19-year-old man, diabetes since 17</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>1. Data entered</h2>
<p>Case 2: 19-year-old man, diabetes since 17. Case as written (synthetic): 19M, BMI 23. Presented with glycosuria and osmotic symptoms at 17. Fasting glucose initially near-normal, with a marked postprandial rise. Diabetes in father (diagnosed at 22), paternal aunt and paternal grandfather. Autoantibodies negative. C-peptide 0.8 nmol/L two years after diagnosis. On basal-bolus insulin. Low hsCRP.</p>
<table><tr><th>Field</th><th>Supplied</th></tr><tr><td>Age at diagnosis</td><td>17 years</td></tr><tr><td>BMI</td><td>23</td></tr><tr><td>Family history</td><td>diabetes in a parent and that parent&#x27;s first-degree relatives</td></tr><tr><td>Autoantibodies</td><td>negative</td></tr><tr><td>C-peptide</td><td>detectable (0.8 nmol/L two years after diagnosis)</td></tr><tr><td>Treatment</td><td>basal-bolus insulin</td></tr><tr><td>HbA1c</td><td>not supplied</td></tr><tr><td>Genetic data</td><td>provided (VCF, synthetic)</td></tr></table>
<p>HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.</p>
<h2>2. Clinical assessment</h2>
<p>MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).</p>
<p>Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Published limitation (Shields et al. 2012): &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<p>Published criteria for considering a monogenic cause, each against the information supplied:</p>
<table><tr><th>Criterion</th><th>Result</th><th>Source</th></tr><tr><td>Diagnosis before 6 months of age</td><td>not met</td><td>&quot;All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Family history in a parent and that parent&#x27;s first-degree relatives</td><td>met</td><td>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Islet autoantibodies absent</td><td>met</td><td>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Preserved beta-cell function (detectable C-peptide)</td><td>met</td><td>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Body weight (obesity does not exclude a monogenic cause; shown, never counted against)</td><td>context</td><td>&quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr></table>
<h2>3. Gate decision</h2>
<p>Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.</p>
<h2>5. Variant analysis</h2>
<p>Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel&#x27;s specifications. Genes ClinGen has refuted for monogenic diabetes are not read.</p>
<table><tr><th>Gene</th><th>Variant</th><th>Classification</th><th>Criteria and source</th><th>ClinVar record</th><th>Zygosity</th></tr><tr><td>HNF1A</td><td>NM_000545.8(HNF1A):c.815G&gt;A (p.Arg272His)</td><td>Pathogenic</td><td>ClinGen Monogenic Diabetes Variant Curation Expert Panel specification GN017 v3.1, review status &quot;reviewed by expert panel&quot;, last evaluated 2022-07-05; returned unchanged, not re-derived here</td><td>VCV000014931</td><td>heterozygous</td></tr></table>
<p>Regional evidence: HNF1A p.Arg272his is reported in qatar_mody (population-based QBB cohort, carriers 1); HNF1A p.Arg272His is reported in clingen_ere (None, carriers None); HNF1A p.Arg272His is reported in clinvar (None, carriers None).</p>
<h2>6. Interpretation</h2>
<p>Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):</p>
<table><tr><th>Rank</th><th>Possibility</th><th>Evidence for</th><th>Evidence against</th></tr><tr><td>1</td><td>Monogenic (HNF1A-MODY)</td><td>an expert-panel pathogenic or likely pathogenic finding: HNF1A NM_000545.8(HNF1A):c.815G&gt;A (p.Arg272His); islet autoantibodies negative; diabetes in a parent and that parent&#x27;s relatives; C-peptide detectable (preserved beta-cell function)</td><td>none identified from the inputs</td></tr><tr><td>2</td><td>Type 2</td><td>none identified from the inputs</td><td>none identified from the inputs</td></tr><tr><td>3</td><td>Type 1</td><td>none identified from the inputs</td><td>islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against)</td></tr></table>
<p>Most likely: the findings are consistent with HNF1A-MODY, because the published pattern is matched: &quot;Therefore, HNF1A‐MODY is the first diagnostic possibility to be considered in families with autosomal dominant symptomatic diabetes.&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/). If confirmed by the treating team, the published context is:</p>
<ul><li>Treatment: &quot;They are extremely sensitive to SUs,&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Prognosis: &quot;Chronic complications of diabetes are frequent, and their development is related to the degree of glycemic management.&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Cascade testing: &quot;testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).&quot; (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</li><li>Supervised insulin transition: &quot;often allows cessation of insulin treatment and improvement in quality of life.&quot; (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)</li><li>Microvascular surveillance: &quot;routine surveillance for diabetes-related microvascular complications&quot; (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)</li><li>Specialist support during transition: &quot;We recommend daily contact with a Diabetes Specialist Nurse (DSN) initially for support and dosage adjustment.&quot; (https://www.diabetesgenes.org/wp-content/uploads/Guidance-for-transferring-HNF1A-or-HNF4A-patients-from-insulin-to-sulphonylureas-01.03.2017.pdf)</li></ul>
<p>Confirmatory test: Confirm the expert-panel variant in HNF1A with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.</p>
<p>This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'hnf1a_mody/report.md': """\
# Diabetes clinical workup: Case 2: 19-year-old man, diabetes since 17

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## 1. Data entered

Case 2: 19-year-old man, diabetes since 17. Case as written (synthetic): 19M, BMI 23. Presented with glycosuria and osmotic symptoms at 17. Fasting glucose initially near-normal, with a marked postprandial rise. Diabetes in father (diagnosed at 22), paternal aunt and paternal grandfather. Autoantibodies negative. C-peptide 0.8 nmol/L two years after diagnosis. On basal-bolus insulin. Low hsCRP.

| Field | Supplied |
|---|---|
| Age at diagnosis | 17 years |
| BMI | 23 |
| Family history | diabetes in a parent and that parent's first-degree relatives |
| Autoantibodies | negative |
| C-peptide | detectable (0.8 nmol/L two years after diagnosis) |
| Treatment | basal-bolus insulin |
| HbA1c | not supplied |
| Genetic data | provided (VCF, synthetic) |

HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.

## 2. Clinical assessment

MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).

Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Published limitation (Shields et al. 2012): "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

Published criteria for considering a monogenic cause, each against the information supplied:

| Criterion | Result | Source |
|---|---|---|
| Diagnosis before 6 months of age | not met | "All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Family history in a parent and that parent's first-degree relatives | met | "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Islet autoantibodies absent | met | "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Preserved beta-cell function (detectable C-peptide) | met | "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Body weight (obesity does not exclude a monogenic cause; shown, never counted against) | context | "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |

## 3. Gate decision

Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.

## 5. Variant analysis

Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel's specifications. Genes ClinGen has refuted for monogenic diabetes are not read.

| Gene | Variant | Classification | Criteria and source | ClinVar record | Zygosity |
|---|---|---|---|---|---|
| HNF1A | NM_000545.8(HNF1A):c.815G>A (p.Arg272His) | Pathogenic | ClinGen Monogenic Diabetes Variant Curation Expert Panel specification GN017 v3.1, review status "reviewed by expert panel", last evaluated 2022-07-05; returned unchanged, not re-derived here | VCV000014931 | heterozygous |

Regional evidence: HNF1A p.Arg272his is reported in qatar_mody (population-based QBB cohort, carriers 1); HNF1A p.Arg272His is reported in clingen_ere (None, carriers None); HNF1A p.Arg272His is reported in clinvar (None, carriers None).

## 6. Interpretation

Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):

| Rank | Possibility | Evidence for | Evidence against |
|---|---|---|---|
| 1 | Monogenic (HNF1A-MODY) | an expert-panel pathogenic or likely pathogenic finding: HNF1A NM_000545.8(HNF1A):c.815G>A (p.Arg272His); islet autoantibodies negative; diabetes in a parent and that parent's relatives; C-peptide detectable (preserved beta-cell function) | none identified from the inputs |
| 2 | Type 2 | none identified from the inputs | none identified from the inputs |
| 3 | Type 1 | none identified from the inputs | islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against) |

Most likely: the findings are consistent with HNF1A-MODY, because the published pattern is matched: "Therefore, HNF1A‐MODY is the first diagnostic possibility to be considered in families with autosomal dominant symptomatic diabetes." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/). If confirmed by the treating team, the published context is:

- Treatment: "They are extremely sensitive to SUs," (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Prognosis: "Chronic complications of diabetes are frequent, and their development is related to the degree of glycemic management." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Cascade testing: "testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing)." (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)
- Supervised insulin transition: "often allows cessation of insulin treatment and improvement in quality of life." (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)
- Microvascular surveillance: "routine surveillance for diabetes-related microvascular complications" (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)
- Specialist support during transition: "We recommend daily contact with a Diabetes Specialist Nurse (DSN) initially for support and dosage adjustment." (https://www.diabetesgenes.org/wp-content/uploads/Guidance-for-transferring-HNF1A-or-HNF4A-patients-from-insulin-to-sulphonylureas-01.03.2017.pdf)

Confirmatory test: Confirm the expert-panel variant in HNF1A with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'hnf1a_mody/tables/monogenic_findings.tsv': """\
gene	vcv	classification	review_status	last_evaluated	zygosity
HNF1A	VCV000014931	Pathogenic	reviewed by expert panel	2022-07-05	heterozygous
""", 'hnf1a_mody/tables/pgs_candidates.tsv': """\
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
""", 'hnf1a_mody/technical_report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: none (method: unknown). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. No self-reported ancestry was given.</p>
<h2>Confirm next</h2>
<p>Confirm the expert-panel variant in HNF1A with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.</p>
<ul><li>&quot;Referral to a specialist in monogenic diabetes or an interested clinical genetics unit&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>Other rules that also applied: CONFIRM_MODY_TESTING.</p>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Conditional clinical synthesis</h2>
<p>Findings are consistent with HNF1A-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.</p>
<p>Clinical context: “Therefore, HNF1A‐MODY is the first diagnostic possibility to be considered in families with autosomal dominant symptomatic diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Treatment: “They are extremely sensitive to SUs,” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Prognosis: “Chronic complications of diabetes are frequent, and their development is related to the degree of glycemic management.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)</p>
<p>Supervised insulin transition: “often allows cessation of insulin treatment and improvement in quality of life.” (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)</p>
<p>Microvascular surveillance: “routine surveillance for diabetes-related microvascular complications” (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)</p>
<p>Specialist support during transition: “We recommend daily contact with a Diabetes Specialist Nurse (DSN) initially for support and dosage adjustment.” (https://www.diabetesgenes.org/wp-content/uploads/Guidance-for-transferring-HNF1A-or-HNF4A-patients-from-insulin-to-sulphonylureas-01.03.2017.pdf)</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is &#x27;unknown&#x27;</p>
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
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>2</td><td>yes</td><td>Definitive</td></tr></table>
<table><tr><th>Gene</th><th>ClinVar</th><th>Classification (expert panel)</th><th>Review status</th><th>Last evaluated</th><th>Zygosity</th></tr><tr><td>HNF1A</td><td>VCV000014931</td><td>Pathogenic</td><td>reviewed by expert panel</td><td>2022-07-05</td><td>heterozygous</td></tr></table>
<p>Each classification above is the ClinGen Monogenic Diabetes Expert Panel&#x27;s own, returned unchanged. It was not re-derived here.</p>
<p>Variants in these genes with no expert-panel record: 0. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is &#x27;unknown&#x27;</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>17</td></tr><tr><td>bmi</td><td>23</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>parent_and_relatives</td></tr><tr><td>diabetes_duration_years</td><td>2</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'hnf1a_mody/technical_report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: none (method: unknown). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. No self-reported ancestry was given.

## Confirm next

Confirm the expert-panel variant in HNF1A with an accredited clinical genetic testing laboratory, and ask for review by a monogenic diabetes or clinical genetics service. A ClinVar assertion read from a research file is not a diagnosis.

- "Referral to a specialist in monogenic diabetes or an interested clinical genetics unit" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

Other rules that also applied: CONFIRM_MODY_TESTING.

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Conditional clinical synthesis

Findings are consistent with HNF1A-MODY. If confirmed in an accredited laboratory, the published implications are listed below. A diabetes specialist can assess which published implications apply.

Clinical context: “Therefore, HNF1A‐MODY is the first diagnostic possibility to be considered in families with autosomal dominant symptomatic diabetes.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Treatment: “They are extremely sensitive to SUs,” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Prognosis: “Chronic complications of diabetes are frequent, and their development is related to the degree of glycemic management.” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Cascade testing: “testing of a variant found by NGS testing of the first individual in other affected or at‐risk family members (cascade testing).” (https://pmc.ncbi.nlm.nih.gov/articles/PMC10107883/)

Supervised insulin transition: “often allows cessation of insulin treatment and improvement in quality of life.” (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)

Microvascular surveillance: “routine surveillance for diabetes-related microvascular complications” (https://onlinelibrary.wiley.com/doi/10.5694/mja2.52717)

Specialist support during transition: “We recommend daily contact with a Diabetes Specialist Nurse (DSN) initially for support and dosage adjustment.” (https://www.diabetesgenes.org/wp-content/uploads/Guidance-for-transferring-HNF1A-or-HNF4A-patients-from-insulin-to-sulphonylureas-01.03.2017.pdf)

## Type 1 diabetes genetic risk score (GRS2)

Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is 'unknown'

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

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 1 | yes | Definitive |
| HNF1A | GN017 v3.1 | 1 | yes | Definitive |
| HNF4A | GN085 v4.0 | 2 | yes | Definitive |

| Gene | ClinVar | Classification (expert panel) | Review status | Last evaluated | Zygosity |
|---|---|---|---|---|---|
| HNF1A | VCV000014931 | Pathogenic | reviewed by expert panel | 2022-07-05 | heterozygous |

Each classification above is the ClinGen Monogenic Diabetes Expert Panel's own, returned unchanged. It was not re-derived here.

Variants in these genes with no expert-panel record: 0. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Abstained: no score is shown. Reason: ANCESTRY_UNKNOWN. ancestry method is 'unknown'

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 17 |
| bmi | 23 |
| autoantibodies | negative |
| c_peptide | detectable |
| family_history | parent_and_relatives |
| diabetes_duration_years | 2 |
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
""", 'qatari_ambiguous/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_qatari_ambiguous.vcf",
  "input_sha256": "7ac707a87ee14b57ebaff8d5253ccfee271aad645655fdc858d959ac77fcbca3",
  "kind": "vcf",
  "monogenic_build": "GRCh38",
  "monogenic_notes": [],
  "n_calls_read": 127,
  "n_no_call": 0,
  "n_vcf_records_kept": 127,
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
""", 'qatari_ambiguous/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: Case 5: 28-year-old Qatari woman, gestational diabetes that persisted</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>1. Data entered</h2>
<p>Case 5: 28-year-old Qatari woman, gestational diabetes that persisted. Case as written (synthetic): 28F, BMI 29, Qatari. Gestational diabetes at 26 persisted postpartum. Mother and maternal grandmother diagnosed in their thirties and managed on oral agents. Parents are first cousins. Autoantibodies negative. C-peptide 0.55 nmol/L (low-normal). On metformin, HbA1c 7.4% (57 mmol/mol).</p>
<table><tr><th>Field</th><th>Supplied</th></tr><tr><td>Age at diagnosis</td><td>26 years</td></tr><tr><td>BMI</td><td>29</td></tr><tr><td>Family history</td><td>diabetes in a parent and that parent&#x27;s first-degree relatives</td></tr><tr><td>Autoantibodies</td><td>negative</td></tr><tr><td>C-peptide</td><td>detectable (0.55 nmol/L (low-normal))</td></tr><tr><td>Treatment</td><td>metformin</td></tr><tr><td>HbA1c</td><td>7.4% (57 mmol/mol)</td></tr><tr><td>Genetic data</td><td>provided (VCF, synthetic)</td></tr></table>
<p>HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.</p>
<h2>2. Clinical assessment</h2>
<p>MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).</p>
<p>Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Published limitation (Shields et al. 2012): &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<p>Published criteria for considering a monogenic cause, each against the information supplied:</p>
<table><tr><th>Criterion</th><th>Result</th><th>Source</th></tr><tr><td>Diagnosis before 6 months of age</td><td>not met</td><td>&quot;All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Family history in a parent and that parent&#x27;s first-degree relatives</td><td>met</td><td>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Islet autoantibodies absent</td><td>met</td><td>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Preserved beta-cell function (detectable C-peptide)</td><td>met</td><td>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Body weight (obesity does not exclude a monogenic cause; shown, never counted against)</td><td>context</td><td>&quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr></table>
<h2>3. Gate decision</h2>
<p>Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.</p>
<h2>5. Variant analysis</h2>
<p>Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel&#x27;s specifications. Genes ClinGen has refuted for monogenic diabetes are not read.</p>
<p>No variant matched an expert-panel record in the genes read.</p>
<p>1 variant(s) in these genes have no expert-panel record. They are counted, not classified: this skill applies no generic ACMG criteria, so their pathogenicity is unknown.</p>
<p>Regional evidence: Regional frequency evidence is insufficient to interpret the variant from the local fixtures.</p>
<p>A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.</p>
<h2>6. Interpretation</h2>
<p>Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):</p>
<table><tr><th>Rank</th><th>Possibility</th><th>Evidence for</th><th>Evidence against</th></tr><tr><td>1</td><td>Monogenic (subtype undetermined)</td><td>islet autoantibodies negative; diabetes in a parent and that parent&#x27;s relatives; C-peptide detectable (preserved beta-cell function); an unclassified variant in the screened genes (unknown significance)</td><td>no expert-panel pathogenic finding in GCK, HNF1A and HNF4A (the screen does not cover every monogenic gene, so this does not exclude it)</td></tr><tr><td>2</td><td>Type 2</td><td>none identified from the inputs</td><td>none identified from the inputs</td></tr><tr><td>3</td><td>Type 1</td><td>none identified from the inputs</td><td>islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against)</td></tr></table>
<p>Most likely: none can be singled out. The findings do not support one explanation above the others, and the table lists what each possibility rests on.</p>
<p>What could clarify this: Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.</p>
<p>Confirmatory test: Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.</p>
<p>This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'qatari_ambiguous/report.md': """\
# Diabetes clinical workup: Case 5: 28-year-old Qatari woman, gestational diabetes that persisted

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## 1. Data entered

Case 5: 28-year-old Qatari woman, gestational diabetes that persisted. Case as written (synthetic): 28F, BMI 29, Qatari. Gestational diabetes at 26 persisted postpartum. Mother and maternal grandmother diagnosed in their thirties and managed on oral agents. Parents are first cousins. Autoantibodies negative. C-peptide 0.55 nmol/L (low-normal). On metformin, HbA1c 7.4% (57 mmol/mol).

| Field | Supplied |
|---|---|
| Age at diagnosis | 26 years |
| BMI | 29 |
| Family history | diabetes in a parent and that parent's first-degree relatives |
| Autoantibodies | negative |
| C-peptide | detectable (0.55 nmol/L (low-normal)) |
| Treatment | metformin |
| HbA1c | 7.4% (57 mmol/mol) |
| Genetic data | provided (VCF, synthetic) |

HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.

## 2. Clinical assessment

MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).

Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Published limitation (Shields et al. 2012): "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

Published criteria for considering a monogenic cause, each against the information supplied:

| Criterion | Result | Source |
|---|---|---|
| Diagnosis before 6 months of age | not met | "All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Family history in a parent and that parent's first-degree relatives | met | "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Islet autoantibodies absent | met | "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Preserved beta-cell function (detectable C-peptide) | met | "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Body weight (obesity does not exclude a monogenic cause; shown, never counted against) | context | "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |

## 3. Gate decision

Monogenic testing is considered: none of the features that point firmly to type 1 or type 2 diabetes were present.

## 5. Variant analysis

Genes read: GCK, HNF1A and HNF4A, using the ClinGen Monogenic Diabetes Variant Curation Expert Panel's specifications. Genes ClinGen has refuted for monogenic diabetes are not read.

No variant matched an expert-panel record in the genes read.

1 variant(s) in these genes have no expert-panel record. They are counted, not classified: this skill applies no generic ACMG criteria, so their pathogenicity is unknown.

Regional evidence: Regional frequency evidence is insufficient to interpret the variant from the local fixtures.

A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.

## 6. Interpretation

Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):

| Rank | Possibility | Evidence for | Evidence against |
|---|---|---|---|
| 1 | Monogenic (subtype undetermined) | islet autoantibodies negative; diabetes in a parent and that parent's relatives; C-peptide detectable (preserved beta-cell function); an unclassified variant in the screened genes (unknown significance) | no expert-panel pathogenic finding in GCK, HNF1A and HNF4A (the screen does not cover every monogenic gene, so this does not exclude it) |
| 2 | Type 2 | none identified from the inputs | none identified from the inputs |
| 3 | Type 1 | none identified from the inputs | islet autoantibodies negative; C-peptide detectable; no type 1 score could be used for this ancestry (neither for nor against) |

Most likely: none can be singled out. The findings do not support one explanation above the others, and the table lists what each possibility rests on.

What could clarify this: Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.

Confirmatory test: Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.

This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'qatari_ambiguous/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'qatari_ambiguous/tables/pgs_candidates.tsv': """\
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
""", 'qatari_ambiguous/technical_report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: MID (method: self_report_mid_override). Self-reported Middle Eastern ancestry used: the 1000 Genomes panel has no such class, so inference cannot confirm it.</p>
<h2>Confirm next</h2>
<p>Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.</p>
<ul><li>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li><li>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</li></ul>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Conditional clinical synthesis</h2>
<p>The findings do not support a single clinical synthesis.</p>
<h3>What could clarify this abstention</h3>
<p>Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.</p>
<p>A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.</p>
<p>Regional frequency evidence is insufficient to interpret the variant from the local fixtures.</p>
<h2>Type 1 diabetes genetic risk score (GRS2)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry MID from self_report_mid_override; source: no statement for MID; limitation to European cohorts</p>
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
<p>Status: SCREENED.</p>
<table><tr><th>Gene</th><th>Specification</th><th>Records in gene</th><th>Covered</th><th>ClinGen gene validity</th></tr><tr><td>GCK</td><td>GN086 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF1A</td><td>GN017 v3.1</td><td>1</td><td>yes</td><td>Definitive</td></tr><tr><td>HNF4A</td><td>GN085 v4.0</td><td>2</td><td>yes</td><td>Definitive</td></tr></table>
<p>No variant matched an expert-panel record in the covered genes.</p>
<p>Variants in these genes with no expert-panel record: 1. They are counted, not classified: this skill applies no generic ACMG criteria.</p>
<p>Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry MID from self_report_mid_override; source: loci and cluster weights come from mostly European data; no evidence for MID</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>26</td></tr><tr><td>bmi</td><td>29</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>parent_and_relatives</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'qatari_ambiguous/technical_report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: MID (method: self_report_mid_override). Self-reported Middle Eastern ancestry used: the 1000 Genomes panel has no such class, so inference cannot confirm it.

## Confirm next

Consider confirmatory molecular genetic testing for monogenic (MODY) diabetes: islet autoantibodies are negative and the pattern matches the ISPAD scenario.

- "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))
- "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Conditional clinical synthesis

The findings do not support a single clinical synthesis.

### What could clarify this abstention

Confirm with molecular genetic testing in an accredited laboratory and request clinical genetics review.

A family segregation study may add evidence for or against the candidate variant. It cannot establish pathogenicity on its own.

Regional frequency evidence is insufficient to interpret the variant from the local fixtures.

## Type 1 diabetes genetic risk score (GRS2)

Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry MID from self_report_mid_override; source: no statement for MID; limitation to European cohorts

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

Status: SCREENED.

| Gene | Specification | Records in gene | Covered | ClinGen gene validity |
|---|---|---|---|---|
| GCK | GN086 v3.1 | 1 | yes | Definitive |
| HNF1A | GN017 v3.1 | 1 | yes | Definitive |
| HNF4A | GN085 v4.0 | 2 | yes | Definitive |

No variant matched an expert-panel record in the covered genes.

Variants in these genes with no expert-panel record: 1. They are counted, not classified: this skill applies no generic ACMG criteria.

Genes ClinGen has refuted for monogenic diabetes are never read: APPL1, BLK, KLF11, PAX4.

## Partitioned polygenic scores (Udler 2018)

Abstained: no score is shown. Reason: FAR_FROM_DISCOVERY. ancestry MID from self_report_mid_override; source: loci and cluster weights come from mostly European data; no evidence for MID

## Clinical inputs

| Input | Value |
|---|---|
| age_at_diagnosis | 26 |
| bmi | 29 |
| autoantibodies | negative |
| c_peptide | detectable |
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
""", 'report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: demo</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<p>Five synthetic clinical cases, each written as a workup: data entered, clinical assessment, gate decision, genetics, interpretation. technical_report.md in each folder holds the module-by-module output.</p>
<table><tr><th>Case</th><th>Workup</th></tr><tr><td>Case 1: 24-year-old woman, mild stable fasting hyperglycaemia</td><td>[report](gck_mody/report.md)</td></tr><tr><td>Case 2: 19-year-old man, diabetes since 17</td><td>[report](hnf1a_mody/report.md)</td></tr><tr><td>Case 3: 14-year-old girl presenting in ketoacidosis</td><td>[report](type_1/report.md)</td></tr><tr><td>Case 4: 52-year-old man with obesity and insulin-resistance features</td><td>[report](type_2/report.md)</td></tr><tr><td>Case 5: 28-year-old Qatari woman, gestational diabetes that persisted</td><td>[report](qatari_ambiguous/report.md)</td></tr></table>
<h2>Published evidence: Shields 2012 MODY probability model</h2>
<p>Shields BM, McDonald TJ, Ellard S, Campbell MJ, Hyde C, Hattersley AT. Diabetologia 2012;55:1265-1272. doi:10.1007/s00125-011-2418-8. Open access, CC BY-NC; quoted from an excerpt pinned by hash. MODY probability cannot be computed exactly: the paper prints the beta coefficients but not the intercept, and no intercept is derived or assumed here. The extracted text of the open-access PDF has 0 matches for &#x27;intercept&#x27; and for &#x27;constant&#x27;; Table 1 prints log OR, SE, z, p, OR and 95% CI only. The ESM supplement was not read. The calculator is therefore marked not computable from open sources.</p>
<h3>Table 1: beta coefficients as published (one unit increase in the variable)</h3>
<p>Type 2 diabetes vs MODY model (not treated with insulin within 6 months of diagnosis)</p>
<table><tr><th>Predictor</th><th>Log OR (beta)</th><th>SE</th><th>z</th><th>p</th><th>OR</th></tr><tr><td>Age at diagnosis (years)</td><td>-0.32</td><td>0.03</td><td>-9.27</td><td>&lt;0.0001</td><td>0.73</td></tr><tr><td>BMI (kg/m2)</td><td>-0.23</td><td>0.03</td><td>-7.29</td><td>&lt;0.0001</td><td>0.79</td></tr><tr><td>HbA1c (%)</td><td>-0.63</td><td>0.13</td><td>-4.89</td><td>&lt;0.0001</td><td>0.53</td></tr><tr><td>Parent diabetic</td><td>1.74</td><td>0.42</td><td>4.21</td><td>&lt;0.0001</td><td>5.74</td></tr><tr><td>Age (years)</td><td>-0.04</td><td>0.01</td><td>-2.64</td><td>0.008</td><td>0.97</td></tr><tr><td>Insulin or OHA treated</td><td>-1</td><td>0.44</td><td>-2.26</td><td>0.024</td><td>0.37</td></tr><tr><td>Sex (male=1, female=2)</td><td>0.69</td><td>0.34</td><td>2.05</td><td>0.04</td><td>2</td></tr></table>
<p>Type 1 diabetes vs MODY model (treated with insulin within 6 months of diagnosis)</p>
<table><tr><th>Predictor</th><th>Log OR (beta)</th><th>SE</th><th>z</th><th>p</th><th>OR</th></tr><tr><td>Parent diabetic</td><td>3.14</td><td>0.34</td><td>9.12</td><td>&lt;0.0001</td><td>23.11</td></tr><tr><td>Age (years)</td><td>-0.08</td><td>0.01</td><td>-6.86</td><td>&lt;0.0001</td><td>0.92</td></tr><tr><td>HbA1c (%)</td><td>-0.66</td><td>0.1</td><td>-6.31</td><td>&lt;0.0001</td><td>0.52</td></tr><tr><td>Age at diagnosis (years)</td><td>0.1</td><td>0.02</td><td>4.25</td><td>&lt;0.0001</td><td>1.11</td></tr><tr><td>Sex (male=1, female=2)</td><td>1.31</td><td>0.35</td><td>3.71</td><td>0.0002</td><td>3.72</td></tr></table>
<h3>Table 2: performance at each probability cut-off, as published</h3>
<p>Type 2 diabetes vs MODY model (not treated with insulin within 6 months of diagnosis)</p>
<table><tr><th>Cut-off (%)</th><th>Sensitivity (%)</th><th>Specificity (%)</th><th>LR+</th><th>PPV (%)</th></tr><tr><td>10</td><td>99</td><td>73</td><td>3.7</td><td>15.1</td></tr><tr><td>20</td><td>97</td><td>82</td><td>5.5</td><td>21</td></tr><tr><td>30</td><td>97</td><td>86</td><td>6.7</td><td>24.4</td></tr><tr><td>40</td><td>96</td><td>91</td><td>10.2</td><td>32.9</td></tr><tr><td>50</td><td>94</td><td>92</td><td>11.6</td><td>35.8</td></tr><tr><td>60</td><td>92</td><td>95</td><td>17.3</td><td>45.5</td></tr><tr><td>70</td><td>90</td><td>97</td><td>28.6</td><td>58</td></tr><tr><td>80</td><td>86</td><td>98</td><td>34.4</td><td>62.4</td></tr><tr><td>90</td><td>80</td><td>99</td><td>63.9</td><td>75.5</td></tr></table>
<p>Type 1 diabetes vs MODY model (treated with insulin within 6 months of diagnosis)</p>
<table><tr><th>Cut-off (%)</th><th>Sensitivity (%)</th><th>Specificity (%)</th><th>LR+</th><th>PPV (%)</th></tr><tr><td>10</td><td>96</td><td>65</td><td>2.8</td><td>1.9</td></tr><tr><td>20</td><td>94</td><td>76</td><td>3.8</td><td>2.6</td></tr><tr><td>30</td><td>91</td><td>85</td><td>5.9</td><td>4</td></tr><tr><td>40</td><td>87</td><td>88</td><td>7.3</td><td>4.9</td></tr><tr><td>50</td><td>83</td><td>91</td><td>9.6</td><td>6.4</td></tr><tr><td>60</td><td>80</td><td>93</td><td>11.1</td><td>7.2</td></tr><tr><td>70</td><td>73</td><td>94</td><td>12.7</td><td>8.2</td></tr><tr><td>80</td><td>66</td><td>97</td><td>20.4</td><td>12.6</td></tr><tr><td>90</td><td>50</td><td>99.6</td><td>138.2</td><td>49.4</td></tr></table>
<p>PPV basis as printed: Positive predictive value (PPV; post-test probability) for MODY0(sensitivity×prevalence)/[(sensitivity×prevalence)+([1–specificity]×[1−prevalence])], assuming prevalences for MODY of 4.6% for the T2D vs MODY and 0.7% for T1D vs MODY models, respectively</p>
<p>Recommended testing thresholds, quoted: &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Stated limitation, quoted: &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'report.md': """\
# Diabetes clinical workup: demo

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

Five synthetic clinical cases, each written as a workup: data entered, clinical assessment, gate decision, genetics, interpretation. technical_report.md in each folder holds the module-by-module output.

| Case | Workup |
|---|---|
| Case 1: 24-year-old woman, mild stable fasting hyperglycaemia | [report](gck_mody/report.md) |
| Case 2: 19-year-old man, diabetes since 17 | [report](hnf1a_mody/report.md) |
| Case 3: 14-year-old girl presenting in ketoacidosis | [report](type_1/report.md) |
| Case 4: 52-year-old man with obesity and insulin-resistance features | [report](type_2/report.md) |
| Case 5: 28-year-old Qatari woman, gestational diabetes that persisted | [report](qatari_ambiguous/report.md) |

## Published evidence: Shields 2012 MODY probability model

Shields BM, McDonald TJ, Ellard S, Campbell MJ, Hyde C, Hattersley AT. Diabetologia 2012;55:1265-1272. doi:10.1007/s00125-011-2418-8. Open access, CC BY-NC; quoted from an excerpt pinned by hash. MODY probability cannot be computed exactly: the paper prints the beta coefficients but not the intercept, and no intercept is derived or assumed here. The extracted text of the open-access PDF has 0 matches for 'intercept' and for 'constant'; Table 1 prints log OR, SE, z, p, OR and 95% CI only. The ESM supplement was not read. The calculator is therefore marked not computable from open sources.

### Table 1: beta coefficients as published (one unit increase in the variable)

Type 2 diabetes vs MODY model (not treated with insulin within 6 months of diagnosis)

| Predictor | Log OR (beta) | SE | z | p | OR |
|---|---|---|---|---|---|
| Age at diagnosis (years) | -0.32 | 0.03 | -9.27 | <0.0001 | 0.73 |
| BMI (kg/m2) | -0.23 | 0.03 | -7.29 | <0.0001 | 0.79 |
| HbA1c (%) | -0.63 | 0.13 | -4.89 | <0.0001 | 0.53 |
| Parent diabetic | 1.74 | 0.42 | 4.21 | <0.0001 | 5.74 |
| Age (years) | -0.04 | 0.01 | -2.64 | 0.008 | 0.97 |
| Insulin or OHA treated | -1 | 0.44 | -2.26 | 0.024 | 0.37 |
| Sex (male=1, female=2) | 0.69 | 0.34 | 2.05 | 0.04 | 2 |

Type 1 diabetes vs MODY model (treated with insulin within 6 months of diagnosis)

| Predictor | Log OR (beta) | SE | z | p | OR |
|---|---|---|---|---|---|
| Parent diabetic | 3.14 | 0.34 | 9.12 | <0.0001 | 23.11 |
| Age (years) | -0.08 | 0.01 | -6.86 | <0.0001 | 0.92 |
| HbA1c (%) | -0.66 | 0.1 | -6.31 | <0.0001 | 0.52 |
| Age at diagnosis (years) | 0.1 | 0.02 | 4.25 | <0.0001 | 1.11 |
| Sex (male=1, female=2) | 1.31 | 0.35 | 3.71 | 0.0002 | 3.72 |

### Table 2: performance at each probability cut-off, as published

Type 2 diabetes vs MODY model (not treated with insulin within 6 months of diagnosis)

| Cut-off (%) | Sensitivity (%) | Specificity (%) | LR+ | PPV (%) |
|---|---|---|---|---|
| 10 | 99 | 73 | 3.7 | 15.1 |
| 20 | 97 | 82 | 5.5 | 21 |
| 30 | 97 | 86 | 6.7 | 24.4 |
| 40 | 96 | 91 | 10.2 | 32.9 |
| 50 | 94 | 92 | 11.6 | 35.8 |
| 60 | 92 | 95 | 17.3 | 45.5 |
| 70 | 90 | 97 | 28.6 | 58 |
| 80 | 86 | 98 | 34.4 | 62.4 |
| 90 | 80 | 99 | 63.9 | 75.5 |

Type 1 diabetes vs MODY model (treated with insulin within 6 months of diagnosis)

| Cut-off (%) | Sensitivity (%) | Specificity (%) | LR+ | PPV (%) |
|---|---|---|---|---|
| 10 | 96 | 65 | 2.8 | 1.9 |
| 20 | 94 | 76 | 3.8 | 2.6 |
| 30 | 91 | 85 | 5.9 | 4 |
| 40 | 87 | 88 | 7.3 | 4.9 |
| 50 | 83 | 91 | 9.6 | 6.4 |
| 60 | 80 | 93 | 11.1 | 7.2 |
| 70 | 73 | 94 | 12.7 | 8.2 |
| 80 | 66 | 97 | 20.4 | 12.6 |
| 90 | 50 | 99.6 | 138.2 | 49.4 |

PPV basis as printed: Positive predictive value (PPV; post-test probability) for MODY0(sensitivity×prevalence)/[(sensitivity×prevalence)+([1–specificity]×[1−prevalence])], assuming prevalences for MODY of 4.6% for the T2D vs MODY and 0.7% for T1D vs MODY models, respectively

Recommended testing thresholds, quoted: "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Stated limitation, quoted: "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'result.json': """\
{
  "data": {
    "runs": [
      "gck_mody",
      "hnf1a_mody",
      "qatari_ambiguous",
      "type_1",
      "type_2"
    ]
  },
  "disclaimer": "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.",
  "skill": "diabetes-reclassifier",
  "summary": {
    "scenarios": [
      "gck_mody",
      "hnf1a_mody",
      "qatari_ambiguous",
      "type_1",
      "type_2"
    ]
  },
  "version": "0.1.0"
}
""", 'type_1/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_type_1.vcf",
  "input_sha256": "ef4b6f3abe9ca56fda4da5559f1c6841dad34eda6b796c5e2f558a870abfb9af",
  "kind": "vcf",
  "monogenic_build": null,
  "monogenic_notes": [
    "Monogenic testing is not indicated on these inputs: positive islet autoantibodies; undetectable C-peptide; a high calibrated type 1 GRS."
  ],
  "n_calls_read": 127,
  "n_no_call": 0,
  "n_vcf_records_kept": 127,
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
""", 'type_1/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: Case 3: 14-year-old girl presenting in ketoacidosis</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>1. Data entered</h2>
<p>Case 3: 14-year-old girl presenting in ketoacidosis. Case as written (synthetic): 14F, BMI 19. Three weeks of polyuria and polydipsia with 6 kg weight loss, presenting in DKA. GAD and IA-2 positive. C-peptide undetectable. No family history of diabetes.</p>
<table><tr><th>Field</th><th>Supplied</th></tr><tr><td>Age at diagnosis</td><td>14 years</td></tr><tr><td>BMI</td><td>19</td></tr><tr><td>Family history</td><td>none reported</td></tr><tr><td>Autoantibodies</td><td>positive</td></tr><tr><td>C-peptide</td><td>undetectable (undetectable)</td></tr><tr><td>Treatment</td><td>not supplied</td></tr><tr><td>HbA1c</td><td>not supplied</td></tr><tr><td>Genetic data</td><td>provided (VCF, synthetic)</td></tr></table>
<p>HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.</p>
<h2>2. Clinical assessment</h2>
<p>MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).</p>
<p>Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Published limitation (Shields et al. 2012): &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<p>Published criteria for considering a monogenic cause, each against the information supplied:</p>
<table><tr><th>Criterion</th><th>Result</th><th>Source</th></tr><tr><td>Diagnosis before 6 months of age</td><td>not met</td><td>&quot;All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Family history in a parent and that parent&#x27;s first-degree relatives</td><td>not met</td><td>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Islet autoantibodies absent</td><td>not met</td><td>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Preserved beta-cell function (detectable C-peptide)</td><td>not met</td><td>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Body weight (obesity does not exclude a monogenic cause; shown, never counted against)</td><td>context</td><td>&quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr></table>
<h2>3. Gate decision</h2>
<p>Monogenic testing is not indicated because of positive islet autoantibodies; undetectable C-peptide; a high calibrated type 1 GRS.</p>
<p>What would change this: a repeat islet autoantibody result that is negative; or a detectable C-peptide, particularly years after diagnosis; or a type 1 genetic risk score that is not high, or an ancestry the score is not calibrated for. A clinician can also request the screen despite this decision (--override-monogenic-triage); the override is then stated in the report. No variant analysis is shown.</p>
<h2>6. Interpretation</h2>
<p>Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):</p>
<table><tr><th>Rank</th><th>Possibility</th><th>Evidence for</th><th>Evidence against</th></tr><tr><td>1</td><td>Type 1</td><td>islet autoantibodies positive; C-peptide undetectable; type 1 genetic risk score high (interval wholly above the published median-case row)</td><td>none identified from the inputs</td></tr><tr><td>2</td><td>Type 2</td><td>none identified from the inputs</td><td>islet autoantibodies positive; C-peptide undetectable</td></tr><tr><td>3</td><td>Monogenic (subtype undetermined)</td><td>none identified from the inputs</td><td>islet autoantibodies positive; C-peptide undetectable; high type 1 genetic risk score</td></tr></table>
<p>Most likely: the findings are consistent with Type 1, because the published pattern is matched: &quot;If autoantibodies for diabetes are found in your blood, you may have type 1 diabetes.&quot; (https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis). If confirmed by the treating team, the published context is:</p>
<ul><li>No verified published context is available in this run.</li></ul>
<p>Confirmatory test: no further classification test is prioritised by these inputs; the treating team&#x27;s own clinical confirmation stands.</p>
<p>This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'type_1/report.md': """\
# Diabetes clinical workup: Case 3: 14-year-old girl presenting in ketoacidosis

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## 1. Data entered

Case 3: 14-year-old girl presenting in ketoacidosis. Case as written (synthetic): 14F, BMI 19. Three weeks of polyuria and polydipsia with 6 kg weight loss, presenting in DKA. GAD and IA-2 positive. C-peptide undetectable. No family history of diabetes.

| Field | Supplied |
|---|---|
| Age at diagnosis | 14 years |
| BMI | 19 |
| Family history | none reported |
| Autoantibodies | positive |
| C-peptide | undetectable (undetectable) |
| Treatment | not supplied |
| HbA1c | not supplied |
| Genetic data | provided (VCF, synthetic) |

HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.

## 2. Clinical assessment

MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).

Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Published limitation (Shields et al. 2012): "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

Published criteria for considering a monogenic cause, each against the information supplied:

| Criterion | Result | Source |
|---|---|---|
| Diagnosis before 6 months of age | not met | "All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Family history in a parent and that parent's first-degree relatives | not met | "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Islet autoantibodies absent | not met | "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Preserved beta-cell function (detectable C-peptide) | not met | "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Body weight (obesity does not exclude a monogenic cause; shown, never counted against) | context | "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |

## 3. Gate decision

Monogenic testing is not indicated because of positive islet autoantibodies; undetectable C-peptide; a high calibrated type 1 GRS.

What would change this: a repeat islet autoantibody result that is negative; or a detectable C-peptide, particularly years after diagnosis; or a type 1 genetic risk score that is not high, or an ancestry the score is not calibrated for. A clinician can also request the screen despite this decision (--override-monogenic-triage); the override is then stated in the report. No variant analysis is shown.

## 6. Interpretation

Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):

| Rank | Possibility | Evidence for | Evidence against |
|---|---|---|---|
| 1 | Type 1 | islet autoantibodies positive; C-peptide undetectable; type 1 genetic risk score high (interval wholly above the published median-case row) | none identified from the inputs |
| 2 | Type 2 | none identified from the inputs | islet autoantibodies positive; C-peptide undetectable |
| 3 | Monogenic (subtype undetermined) | none identified from the inputs | islet autoantibodies positive; C-peptide undetectable; high type 1 genetic risk score |

Most likely: the findings are consistent with Type 1, because the published pattern is matched: "If autoantibodies for diabetes are found in your blood, you may have type 1 diabetes." (https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis). If confirmed by the treating team, the published context is:

- No verified published context is available in this run.

Confirmatory test: no further classification test is prioritised by these inputs; the treating team's own clinical confirmation stands.

This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'type_1/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'type_1/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 'type_1/tables/pgs_candidates.tsv': """\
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
""", 'type_1/technical_report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>No further classification test is prioritised by these inputs.</p>
<p>The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.</p>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Conditional clinical synthesis</h2>
<p>Findings are consistent with Type 1. If confirmed by the clinical team, the published implications are listed below.</p>
<p>Clinical context: “If autoantibodies for diabetes are found in your blood, you may have type 1 diabetes.” (https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis)</p>
<p>No verified source is available in this run for: individual treatment and prognosis.</p>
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
<p>Monogenic testing is not indicated on these inputs: positive islet autoantibodies; undetectable C-peptide; a high calibrated type 1 GRS.</p>
<p>No finding is not a negative result here: the screen did not look.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>14</td></tr><tr><td>bmi</td><td>19</td></tr><tr><td>autoantibodies</td><td>positive</td></tr><tr><td>c_peptide</td><td>undetectable</td></tr><tr><td>family_history</td><td>none</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>False</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'type_1/technical_report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

No further classification test is prioritised by these inputs.

The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Conditional clinical synthesis

Findings are consistent with Type 1. If confirmed by the clinical team, the published implications are listed below.

Clinical context: “If autoantibodies for diabetes are found in your blood, you may have type 1 diabetes.” (https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis)

No verified source is available in this run for: individual treatment and prognosis.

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

Monogenic testing is not indicated on these inputs: positive islet autoantibodies; undetectable C-peptide; a high calibrated type 1 GRS.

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
| age_at_diagnosis | 14 |
| bmi | 19 |
| autoantibodies | positive |
| c_peptide | undetectable |
| family_history | none |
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
""", 'type_2/input_qc.json': """\
{
  "build_conflict": false,
  "build_used_by_t1d_panel": "GRCh38",
  "declared_build": "GRCh38",
  "flipped_strand_sites": 0,
  "format": "vcf",
  "input_file": "synthetic_type_2.vcf",
  "input_sha256": "91aa59ec456302abd9986c56ee2877200333077a1ed5fe4519f7d10debfbb7cd",
  "kind": "vcf",
  "monogenic_build": null,
  "monogenic_notes": [
    "Monogenic testing is not indicated on these inputs: an insulin-resistance pattern with negative autoantibodies and detectable C-peptide."
  ],
  "n_calls_read": 127,
  "n_no_call": 0,
  "n_vcf_records_kept": 127,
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
""", 'type_2/report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes clinical workup: Case 4: 52-year-old man with obesity and insulin-resistance features</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>1. Data entered</h2>
<p>Case 4: 52-year-old man with obesity and insulin-resistance features. Case as written (synthetic): 52M, BMI 34, waist 112 cm, acanthosis nigricans, hypertension and dyslipidaemia. HbA1c 8.2% (66 mmol/mol) at diagnosis. Autoantibodies negative. C-peptide 1.6 nmol/L (elevated). Both parents developed diabetes in their fifties.</p>
<table><tr><th>Field</th><th>Supplied</th></tr><tr><td>Age at diagnosis</td><td>52 years</td></tr><tr><td>BMI</td><td>34</td></tr><tr><td>Family history</td><td>not supplied</td></tr><tr><td>Autoantibodies</td><td>negative</td></tr><tr><td>C-peptide</td><td>detectable (1.6 nmol/L (elevated))</td></tr><tr><td>Treatment</td><td>not supplied</td></tr><tr><td>HbA1c</td><td>8.2% (66 mmol/mol) at diagnosis</td></tr><tr><td>Genetic data</td><td>provided (VCF, synthetic)</td></tr></table>
<p>HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.</p>
<h2>2. Clinical assessment</h2>
<p>MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).</p>
<p>Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): &quot;In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of &gt;25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of &gt;10% could be considered appropriate&quot;</p>
<p>Published limitation (Shields et al. 2012): &quot;The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably&quot;</p>
<p>Published criteria for considering a monogenic cause, each against the information supplied:</p>
<table><tr><th>Criterion</th><th>Result</th><th>Source</th></tr><tr><td>Diagnosis before 6 months of age</td><td>not met</td><td>&quot;All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Family history in a parent and that parent&#x27;s first-degree relatives</td><td>not assessable</td><td>&quot;A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Islet autoantibodies absent</td><td>met</td><td>&quot;Absence of islet autoantibodies, especially if checked at diagnosis.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Preserved beta-cell function (detectable C-peptide)</td><td>met</td><td>&quot;Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr><tr><td>Body weight (obesity does not exclude a monogenic cause; shown, never counted against)</td><td>context</td><td>&quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</td></tr></table>
<h2>3. Gate decision</h2>
<p>Monogenic testing is not indicated because of an insulin-resistance pattern with negative autoantibodies and detectable C-peptide.</p>
<p>What would change this: a clinician-assessed phenotype without the insulin-resistance pattern, or a family history in a parent and that parent&#x27;s first-degree relatives. A clinician can also request the screen despite this decision (--override-monogenic-triage); the override is then stated in the report. No variant analysis is shown.</p>
<h2>6. Interpretation</h2>
<p>Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):</p>
<table><tr><th>Rank</th><th>Possibility</th><th>Evidence for</th><th>Evidence against</th></tr><tr><td>1</td><td>Type 2</td><td>insulin-resistance pattern supplied by the clinician; autoantibodies negative with detectable C-peptide; BMI 34 (shown; not used as evidence against a monogenic cause)</td><td>none identified from the inputs</td></tr><tr><td>2</td><td>Monogenic (subtype undetermined)</td><td>islet autoantibodies negative; C-peptide detectable (preserved beta-cell function)</td><td>insulin-resistance pattern with negative autoantibodies and detectable C-peptide</td></tr><tr><td>3</td><td>Type 1</td><td>none identified from the inputs</td><td>islet autoantibodies negative; C-peptide detectable; insulin-resistance pattern</td></tr></table>
<p>Most likely: the findings are consistent with Type 2, because the published pattern is matched: &quot;In type 2 diabetes, your body doesn’t make enough insulin or doesn’t use insulin well.&quot; (https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-2-diabetes). If confirmed by the treating team, the published context is:</p>
<ul><li>No verified published context is available in this run.</li></ul>
<p>Confirmatory test: no further classification test is prioritised by these inputs; the treating team&#x27;s own clinical confirmation stands.</p>
<p>This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.</p>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'type_2/report.md': """\
# Diabetes clinical workup: Case 4: 52-year-old man with obesity and insulin-resistance features

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## 1. Data entered

Case 4: 52-year-old man with obesity and insulin-resistance features. Case as written (synthetic): 52M, BMI 34, waist 112 cm, acanthosis nigricans, hypertension and dyslipidaemia. HbA1c 8.2% (66 mmol/mol) at diagnosis. Autoantibodies negative. C-peptide 1.6 nmol/L (elevated). Both parents developed diabetes in their fifties.

| Field | Supplied |
|---|---|
| Age at diagnosis | 52 years |
| BMI | 34 |
| Family history | not supplied |
| Autoantibodies | negative |
| C-peptide | detectable (1.6 nmol/L (elevated)) |
| Treatment | not supplied |
| HbA1c | 8.2% (66 mmol/mol) at diagnosis |
| Genetic data | provided (VCF, synthetic) |

HbA1c, treatment and the C-peptide value are recorded for the reader; the rules use only the categories above.

## 2. Clinical assessment

MODY probability: not computed. The published model (Shields et al. 2012) prints its beta coefficients but not its intercept, so the probability cannot be computed exactly from open sources; no intercept is derived or guessed. Its coefficients and cut-offs are in the index report at the top of this demo output, as published evidence (search record: clinical_cases/mody_calculator_search.md).

Published testing thresholds (Shields et al. 2012, quoted; not applied here because no probability is computed): "In patients who are not treated with insulin within 6 months of diagnosis, post-test probabilities of >25% would be appropriate to trigger genetic testing. In patients who are treated with insulin within 6 months of diagnosis, a lower post-test probability of >10% could be considered appropriate"

Published limitation (Shields et al. 2012): "The model should be validated in different settings and populations, particularly as our dataset comprised solely white Europeans. The performance of the model in other populations could vary considerably"

Published criteria for considering a monogenic cause, each against the information supplied:

| Criterion | Result | Source |
|---|---|---|
| Diagnosis before 6 months of age | not met | "All infants diagnosed under 6 months should have genetic testing for a monogenic cause, regardless of islet autoantibody status." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Family history in a parent and that parent's first-degree relatives | not assessable | "A family history of diabetes in a parent and first‐degree relatives of that affected parent in persons with diabetes who lack the characteristics of T1D and T2D" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Islet autoantibodies absent | met | "Absence of islet autoantibodies, especially if checked at diagnosis." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Preserved beta-cell function (detectable C-peptide) | met | "Preserved β‐cell function, with low insulin requirements and detectable C‐peptide (either in blood or urine) over an extended partial remission phase (at least 5 years after diagnosis)" (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |
| Body weight (obesity does not exclude a monogenic cause; shown, never counted against) | context | "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426)) |

## 3. Gate decision

Monogenic testing is not indicated because of an insulin-resistance pattern with negative autoantibodies and detectable C-peptide.

What would change this: a clinician-assessed phenotype without the insulin-resistance pattern, or a family history in a parent and that parent's first-degree relatives. A clinician can also request the screen despite this decision (--override-monogenic-triage); the override is then stated in the report. No variant analysis is shown.

## 6. Interpretation

Prioritised differential, most to least supported by the information supplied (conditional; not a diagnosis):

| Rank | Possibility | Evidence for | Evidence against |
|---|---|---|---|
| 1 | Type 2 | insulin-resistance pattern supplied by the clinician; autoantibodies negative with detectable C-peptide; BMI 34 (shown; not used as evidence against a monogenic cause) | none identified from the inputs |
| 2 | Monogenic (subtype undetermined) | islet autoantibodies negative; C-peptide detectable (preserved beta-cell function) | insulin-resistance pattern with negative autoantibodies and detectable C-peptide |
| 3 | Type 1 | none identified from the inputs | islet autoantibodies negative; C-peptide detectable; insulin-resistance pattern |

Most likely: the findings are consistent with Type 2, because the published pattern is matched: "In type 2 diabetes, your body doesn’t make enough insulin or doesn’t use insulin well." (https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-2-diabetes). If confirmed by the treating team, the published context is:

- No verified published context is available in this run.

Confirmatory test: no further classification test is prioritised by these inputs; the treating team's own clinical confirmation stands.

This is a conditional interpretation for a clinician to weigh. It is not a diagnosis and does not advise starting, stopping or changing any medicine.

## Disclaimer

ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.
""", 'type_2/tables/monogenic_findings.tsv': 'gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity\n', 'type_2/tables/partitioned_scores.tsv': """\
process	known	lo	hi	share_lo	share_hi	n_variants
Beta-cell	0.0	0.0	0.0	0.0	0.0	30
Proinsulin	0.0	0.0	0.0	0.0	0.0	7
Obesity	0.0	0.0	0.0	0.0	0.0	5
Lipodystrophy	0.0	0.0	4.213905	0.0	0.072939	20
Liver/lipid	0.0	0.0	0.0	0.0	0.0	5
""", 'type_2/tables/pgs_candidates.tsv': """\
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
""", 'type_2/technical_report.html': """\
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Diabetes reclassification report</title>
<style>body{font-family:system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:.3rem .6rem;text-align:left}.banner{background:#fff3cd;padding:.6rem;border:1px solid #e0c36a}</style></head><body>
<h1>Diabetes reclassification report</h1>
<p class="banner"><strong>SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.</strong></p>
<h2>Ancestry</h2>
<p>Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.</p>
<h2>Confirm next</h2>
<p>No further classification test is prioritised by these inputs.</p>
<p>The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.</p>
<p>Context: &quot;highlighting the importance of considering a monogenic cause even when obesity may be present.&quot; (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))</p>
<h2>Conditional clinical synthesis</h2>
<p>Findings are consistent with Type 2. If confirmed by the clinical team, the published implications are listed below.</p>
<p>Clinical context: “In type 2 diabetes, your body doesn’t make enough insulin or doesn’t use insulin well.” (https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-2-diabetes)</p>
<p>No verified source is available in this run for: individual treatment and prognosis.</p>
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
<p>Status: NOT_INDICATED (CLINICAL_TRIAGE).</p>
<p>Monogenic testing is not indicated on these inputs: an insulin-resistance pattern with negative autoantibodies and detectable C-peptide.</p>
<p>No finding is not a negative result here: the screen did not look.</p>
<h2>Partitioned polygenic scores (Udler 2018)</h2>
<p>Reported: the person&#x27;s ancestry is the population the score was built and calibrated in. Reason: DISCOVERY_MATCH. ancestry EUR from self_report; source: loci chosen in DIAGRAMv3 &#x27;study populations of mostly European ancestry&#x27;</p>
<table><tr><th>Process</th><th>Weighted score</th><th>Interval</th><th>Share of maximum</th></tr><tr><td>Beta-cell</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Proinsulin</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Obesity</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr><tr><td>Lipodystrophy</td><td>0.00</td><td>0.00 to 4.21</td><td>0.00 to 0.07</td></tr><tr><td>Liver/lipid</td><td>0.00</td><td>0.00 to 0.00</td><td>0.00 to 0.00</td></tr></table>
<p>No process is named dominant: the intervals of the leading processes overlap or too much is unmeasured.</p>
<p>Descriptive only. The dominance rule (leader&#x27;s lowest share above every other process&#x27;s highest) is this skill&#x27;s own choice, not a published ranking. A partitioned score is not a treatment indication.</p>
<h2>Clinical inputs</h2>
<table><tr><th>Input</th><th>Value</th></tr><tr><td>age_at_diagnosis</td><td>52</td></tr><tr><td>bmi</td><td>34</td></tr><tr><td>autoantibodies</td><td>negative</td></tr><tr><td>c_peptide</td><td>detectable</td></tr><tr><td>family_history</td><td>unknown</td></tr><tr><td>diabetes_duration_years</td><td>None</td></tr><tr><td>insulin_resistance_pattern</td><td>True</td></tr></table>
<h2>Not confirmed</h2>
<ul><li>Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.</li><li>For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell &#x27;reference&#x27; from &#x27;not sequenced&#x27;; the number of assumed sites is in input_qc.json.</li><li>Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.</li><li>Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.</li><li>The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.</li><li>Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue&#x27;s own records.</li><li>The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.</li><li>The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.</li><li>Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.</li><li>ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.</li></ul>
<h2>Disclaimer</h2>
<p>ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions.</p>
</body></html>
""", 'type_2/technical_report.md': """\
# Diabetes reclassification report

> **SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. It shows the pipeline working, nothing more.**

## Ancestry

Used: EUR (method: self_report). Ancestry inference failed: only 0 high-Fst marker(s) matched, 30 are required. Self-reported ancestry used as a stated fallback.

## Confirm next

No further classification test is prioritised by these inputs.

The monogenic diabetes screen was not screened or not assessable for this input: its absence of findings is not a negative result.

Context: "highlighting the importance of considering a monogenic cause even when obesity may be present." (ISPAD 2022 (Greeley et al., doi:10.1111/pedi.13426))

## Conditional clinical synthesis

Findings are consistent with Type 2. If confirmed by the clinical team, the published implications are listed below.

Clinical context: “In type 2 diabetes, your body doesn’t make enough insulin or doesn’t use insulin well.” (https://www.niddk.nih.gov/health-information/diabetes/overview/what-is-diabetes/type-2-diabetes)

No verified source is available in this run for: individual treatment and prognosis.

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

Status: NOT_INDICATED (CLINICAL_TRIAGE).

Monogenic testing is not indicated on these inputs: an insulin-resistance pattern with negative autoantibodies and detectable C-peptide.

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
| age_at_diagnosis | 52 |
| bmi | 34 |
| autoantibodies | negative |
| c_peptide | detectable |
| family_history | unknown |
| diabetes_duration_years | None |
| insulin_resistance_pattern | True |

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
"""})
