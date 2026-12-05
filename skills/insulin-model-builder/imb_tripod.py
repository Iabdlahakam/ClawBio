"""imb_tripod.py: the TRIPOD+AI reporting checklist, filled in honestly for one run.

Source of the item list: Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting
clinical prediction models that use regression or machine learning methods. BMJ 2024;385:e078378,
doi:10.1136/bmj-2023-078378 (Table 2: 27 items, 52 with sub-items). The item numbers and section names follow that
table, which the author read on 2026-12-05. The requirement text below is a short paraphrase written for this skill,
not the official wording. (The article's licence text says CC BY 4.0 but its copyright line says "No commercial re-use", so the wording is paraphrased rather than copied.) Quote the article itself when you submit.

Each item gets one of four statuses:
    addressed            this run produced it, and `where` says which part of report.md or which file holds it
    partly               this run produced part of it; `note` says what is left
    authors_to_complete  only the study authors can supply it (title, ethics, funding, dates, setting, ...)
    not_applicable       does not apply to this kind of run; `note` says why
The tool never marks an item addressed because a section heading exists: nothing here is evidence of reporting quality
beyond what the run itself computed.

Public surface: ITEMS, STATUSES, checklist, render_markdown
"""

from __future__ import annotations

STATUSES = ("addressed", "partly", "authors_to_complete", "not_applicable")
CITATION = ("Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting clinical "
            "prediction models that use regression or machine learning methods. BMJ 2024;385:e078378. "
            "doi:10.1136/bmj-2023-078378")
DISCLAIMER = ("ClawBio is a research and educational tool. It is not a medical device and does not provide clinical "
              "diagnoses. Consult a healthcare professional before making any medical decisions.")

# (item, section, D/E, short paraphrase of what the item asks for)
ITEMS: list[tuple[str, str, str, str]] = [
    ("1", "Title", "D;E", "Say in the title that this develops or evaluates a prediction model, for whom, and of what outcome"),
    ("2", "Abstract", "D;E", "Provide a structured abstract (see the separate TRIPOD+AI for Abstracts list)"),
    ("3a", "Background", "D;E", "Healthcare context, why a model is needed, and the existing models it is compared with"),
    ("3b", "Background", "D;E", "Target population and intended use of the model, and who would use it"),
    ("3c", "Background", "D;E", "Known health inequalities between sociodemographic groups"),
    ("4", "Objectives", "D;E", "Study objectives, and whether this is model development, validation or both"),
    ("5a", "Data", "D;E", "Data sources for development and evaluation, why they were used, how representative they are"),
    ("5b", "Data", "D;E", "Dates of data collection (start and end of recruitment)"),
    ("6a", "Participants", "D;E", "Study setting, number and location of centres"),
    ("6b", "Participants", "D;E", "Eligibility criteria"),
    ("6c", "Participants", "D;E", "Treatments received and how they were handled"),
    ("7", "Data preparation", "D;E", "Pre-processing and quality checks, including across sociodemographic groups"),
    ("8a", "Outcome", "D;E", "Outcome definition, how and when it was assessed, why it was chosen, consistency across groups"),
    ("8b", "Outcome", "D;E", "Qualifications of outcome assessors when assessment needs judgement"),
    ("8c", "Outcome", "D;E", "Any blinding of outcome assessment"),
    ("9a", "Predictors", "D", "How the initial predictors were chosen and any pre-selection"),
    ("9b", "Predictors", "D;E", "Definition of every predictor, and how and when it was measured"),
    ("9c", "Predictors", "D;E", "Qualifications of predictor assessors when measurement needs judgement"),
    ("10", "Sample size", "D;E", "How the study size was arrived at and why it is enough"),
    ("11", "Missing data", "D;E", "How missing data were handled and why any data were left out"),
    ("12a", "Analytical methods", "D", "How the data were used for development and for evaluating performance"),
    ("12b", "Analytical methods", "D", "How predictors were handled: functional form, rescaling, transformation"),
    ("12c", "Analytical methods", "D", "Model type, rationale, all model-building steps, tuning, internal validation method"),
    ("12d", "Analytical methods", "D;E", "How heterogeneity across clusters (centres, countries) was handled and quantified"),
    ("12e", "Analytical methods", "D;E", "Performance measures and plots used, and how multiple models were compared"),
    ("12f", "Analytical methods", "E", "Any model updating (for example recalibration) after evaluation"),
    ("12g", "Analytical methods", "E", "How predictions were calculated for evaluation (formula, code, object, API)"),
    ("13", "Class imbalance", "D;E", "Class-imbalance methods, why and how, and any recalibration afterwards"),
    ("14", "Fairness", "D;E", "Approaches used to address model fairness and why"),
    ("15", "Model output", "D", "The model's output, and the rationale and source of any classification threshold"),
    ("16", "Training versus evaluation", "D;E", "Differences between development and evaluation data"),
    ("17", "Ethical approval", "D;E", "Ethics committee and consent or waiver"),
    ("18a", "Open science: funding", "D;E", "Funding source and the funders' role"),
    ("18b", "Open science: conflicts of interest", "D;E", "Conflicts of interest and financial disclosures"),
    ("18c", "Open science: protocol", "D;E", "Where the protocol can be found, or that none was prepared"),
    ("18d", "Open science: registration", "D;E", "Registry and number, or that the study was not registered"),
    ("18e", "Open science: data sharing", "D;E", "Availability of the study data"),
    ("18f", "Open science: code sharing", "D;E", "Availability of the analytical code"),
    ("19", "Patient and public involvement", "D;E", "Patient and public involvement, or that there was none"),
    ("20a", "Participants (results)", "D;E", "Flow of participants, with and without the outcome"),
    ("20b", "Participants (results)", "D;E", "Participant characteristics overall and by source or setting"),
    ("20c", "Participants (results)", "E", "Distribution of predictors and outcome in evaluation data against development data"),
    ("21", "Model development (results)", "D;E", "Number of participants and outcome events in each analysis"),
    ("22", "Model specification", "D", "The full model, so that others can predict in new people and evaluate it"),
    ("23a", "Model performance", "D;E", "Performance estimates with confidence intervals, including key subgroups"),
    ("23b", "Model performance", "D;E", "Heterogeneity in performance across clusters, if examined"),
    ("24", "Model updating (results)", "E", "Results of any model updating"),
    ("25", "Interpretation", "D;E", "Overall interpretation of the results, including fairness, against previous studies"),
    ("26", "Limitations", "D;E", "Limitations (sample, size, overfitting, missing data) and their effect on bias and generalisability"),
    ("27a", "Usability", "D", "How poor-quality or unavailable input data should be assessed and handled in use"),
    ("27b", "Usability", "D", "Whether users must interact with the input data, and what expertise is needed"),
    ("27c", "Usability", "D;E", "Next steps for research, with a view to applicability and generalisability"),
]


def _rule(item: str, ctx: dict) -> tuple[str, str, str]:
    """(status, where, note) for one item given what this run did."""
    syn = bool(ctx.get("synthetic"))
    grouped = bool(ctx.get("has_groups"))
    folds = f"{ctx.get('outer_folds')} outer x {ctx.get('inner_folds')} inner folds"
    authors = ("authors_to_complete", "", "")
    table: dict[str, tuple[str, str, str]] = {
        "1": ("authors_to_complete", "", "The report title names the tool, not your study; write the study title yourself."),
        "2": ("authors_to_complete", "", "The abstract is the authors' to write; report.md Summary gives the numbers."),
        "3a": ("partly", "report.md: Comparator indices",
               f"{ctx.get('comparators', 0)} published indices are computed as comparators, each with its source link in "
               "tables/comparators.csv. The clinical context and rationale are the authors' to write."),
        "3b": authors, "3c": authors,
        "4": ("partly", "report.md: Summary",
              "States development of a model of the clamp M value in cost tiers, with internal validation only. "
              "Clinical objectives are the authors' to write."),
        "5a": (("addressed", "report.md: Data and cohort",
                "Synthetic cohort generated by the skill with a planted formula; it represents no real population.")
               if syn else ("authors_to_complete", "report.md: Data and cohort",
                            "The report names the input file and counts rows; the source, rationale and representativeness "
                            "of the data are the authors' to describe.")),
        "5b": authors, "6a": authors, "6b": authors, "6c": authors,
        "7": ("partly", "report.md: Data and cohort; tables/data_quality.csv",
              "Unit conversion, plausibility limits and per-variable counts of missing, non-numeric and out-of-range "
              "values are reported. Checks are not stratified by sociodemographic group."),
        "8a": ("partly", "report.md: Outcome",
               f"Outcome is the clamp M value; insulin resistance is defined as {ctx.get('ir_rule', 'a configured rule')}. "
               "How and when the clamp was done, and why this outcome, are the authors' to describe."),
        "8b": authors, "8c": authors,
        "9a": ("addressed", "report.md: How the models were built",
               "Every variable in the data dictionary is a candidate, in cost tiers; there is no pre-selection."),
        "9b": ("partly", "report.md: Data and cohort", "Variable names, units and cost tiers come from the dictionary. "
                                                       "How and when each was measured is the authors' to describe."),
        "9c": authors,
        "10": ("partly", "report.md: Data and cohort",
               f"{ctx.get('n_participants')} participants and {ctx.get('n_events')} clamp-defined events are reported "
               "per tier. No sample-size calculation was run."),
        "11": ("addressed", "report.md: Data and cohort",
               "Complete cases per tier, no imputation; counts of rows lost to missing or invalid values are reported."),
        "12a": ("addressed", "report.md: How the models were built",
                f"All participants are used by nested cross-validation ({folds}); there is no separate hold-out set. "
                "A final model per tier is refitted on every participant for export and is not scored."),
        "12b": ("addressed", "report.md: How the models were built",
                "Elastic net sees x and ln(x) standardised inside each training fold; the symbolic search uses a fixed "
                "grammar (x, ln x, 1/x, sqrt x, x^2, products, ratios) and may fit ln(M)."),
        "12c": ("addressed", "report.md: How the models were built",
                f"Three methods ({', '.join(ctx.get('methods', []))}); inner cross-validation tunes alpha and l1 ratio, the "
                "number of terms and target, and boosting depth and rate; the outer loop gives the performance."),
        "12d": (("partly", "report.md: How the models were built",
                 "Folds keep each group whole. Performance is not estimated per cluster.")
                if grouped else ("authors_to_complete", "",
                                 "The dictionary has no `group` variable, so clusters were not respected and heterogeneity "
                                 "across centres was not examined.")),
        "12e": ("addressed", "report.md: Model performance by tier",
                "Pearson, Spearman, RMSE, R2, AUC for clamp-defined IR, calibration, Bland-Altman, bootstrap CIs, and paired "
                "DeLong and Williams tests against every comparator index."),
        "12f": ("not_applicable", "", "Development run; no model was updated after evaluation."),
        "12g": ("addressed", "exports/", "Predictions come from the exported scoring function, which reproduces the fitted "
                                          "model (checked at export)."),
        "13": ("not_applicable", "", "The outcome is continuous. No resampling or weighting for class imbalance was used; "
                                     "the IR classification is a threshold on a predicted M."),
        "14": (("partly", "report.md: Equity check; tables/equity.csv",
                "Performance of each tier's best model and of every comparator index is reported by sex and/or population "
                "label, with bootstrap CIs and a flag where a subgroup falls materially below the others. This is a "
                "descriptive screen: no fairness criterion is set, nothing is re-weighted or mitigated, and the authors "
                "must say why these subgroups matter.")
               if ctx.get("equity") else
               ("authors_to_complete", "", "No fairness analysis is run. The dictionary has neither SEX nor a population "
                                           "variable, so performance by sex or ancestry is not computed.")),
        "15": ("addressed", "report.md: Outcome",
               f"Output is a predicted M (unit stated). IR classification uses {ctx.get('ir_rule', 'the configured rule')}; "
               "a cut-off given by the user is taken as given, a sample quantile is data-dependent and said to be."),
        "16": ("partly", "report.md: How the models were built",
               "Internal validation only: development and evaluation data are the same cohort. No external validation."),
        "17": authors, "18a": authors, "18b": authors, "18c": authors, "18d": authors, "18e": authors,
        "18f": ("addressed", "reproducibility/", "Code is the ClawBio skill; reproducibility/commands.sh replays the run, "
                                                 "checksums.sha256 covers every output. Add the repository link when you publish."),
        "19": authors,
        "20a": ("addressed", "report.md: Data and cohort", "Rows read, rows with a usable M, and the cohort of each tier, "
                                                           "with the number of IR events."),
        "20b": ("addressed", "report.md: Data and cohort", "Per-variable n, median and IQR; no breakdown by data source."),
        "20c": ("not_applicable", "", "No separate evaluation dataset."),
        "21": ("addressed", "report.md: Data and cohort; tables/performance.csv",
               f"n and number of events per tier; {folds} for tuning and evaluation."),
        "22": ("addressed", "exports/model_T*.json", "Intercept, terms, units, plausible and training ranges, and a "
                                                     "standalone scoring function that refuses invalid input."),
        "23a": ("partly", "report.md: Model performance by tier; Equity check; tables/performance.csv; tables/equity.csv",
                f"Estimates with bootstrap 95% CIs ({ctx.get('n_boot')} resamples; participants resampled, models not "
                "refitted). " + ("Subgroup performance by sex and/or population is in the equity check; other key "
                                 "subgroups (age, centre) are not." if ctx.get("equity") else
                                 "Overall only; no subgroup performance.")),
        "23b": (("partly", "report.md: How the models were built", "Grouped folds; no per-cluster performance.")
                if grouped else ("authors_to_complete", "", "No group variable: not examined.")),
        "24": ("not_applicable", "", "No model updating."),
        "25": ("authors_to_complete", "", "The authors interpret the results; report.md states them and does not interpret clinically."),
        "26": ("partly", "report.md: Limitations", "Method limitations of the pipeline are listed. Study-specific "
                                                    "limitations (representativeness, bias) are the authors' to add."),
        "27a": ("addressed", "exports/imb_scoring.py", "The scoring function raises on a missing, non-numeric, non-finite, "
                                                       "unit-less, out-of-range or extrapolated value; there is no imputation."),
        "27b": ("partly", "exports/imb_scoring.py", "Users supply every value with its unit in a Python call. Required "
                                                    "expertise and workflow are the authors' to specify."),
        "27c": authors,
    }
    return table[item]


def checklist(ctx: dict) -> list[dict]:
    rows = []
    for item, topic, de, req in ITEMS:
        status, where, note = _rule(item, ctx)
        rows.append({"item": item, "topic": topic, "applies": de, "requirement": req, "status": status,
                     "where": where, "note": note})
    return rows


def render_markdown(rows: list[dict], ctx: dict) -> str:
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in STATUSES}
    lines = ["# TRIPOD+AI checklist", ""]
    if ctx.get("synthetic"):
        lines += ["> **SYNTHETIC RUN.** Every statement below describes a synthetic cohort with a planted formula. None of "
                  "it is evidence about real participants.", ""]
    lines += [f"Item numbers and sections follow Table 2 of {CITATION}. The requirement column is a short paraphrase "
              "written for this skill, not the official wording; quote the article itself in a manuscript. D = "
              "development, E = evaluation.", "",
              f"**Status:** {counts['addressed']} addressed, {counts['partly']} partly, {counts['authors_to_complete']} "
              f"for the authors to complete, {counts['not_applicable']} not applicable (of {len(rows)} items). "
              "\"Addressed\" means this run produced the content, not that the reporting is adequate.", "",
              "| Item | Section | D/E | What it asks (paraphrase) | Status | Where | Note |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        esc = lambda t: t.replace("|", "\\|")  # noqa: E731
        lines.append(f"| {r['item']} | {esc(r['topic'])} | {r['applies']} | {esc(r['requirement'])} | "
                     f"{r['status'].replace('_', ' ')} | {esc(r['where'])} | {esc(r['note'])} |")
    lines += ["", "---", "", DISCLAIMER, ""]
    return "\n".join(lines)
