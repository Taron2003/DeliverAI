# Final assessment checklist

I and II refer to the two executed notebooks. Evidence paths start at the submission root. The professor’s Machine Learning brief and the Design Thinking screenshot govern. The screenshot lists artifacts without specifying counts or a research method. Separate rows identify project-plan expectations, missing primary evidence and unresolved approvals. The status count covers these audit rows and is not a grade.

Verified means that evidence exists and passed the stated check. Partially completed identifies unfinished work. Missing means no evidence of that activity. Requires professor approval marks an unresolved policy or substitution decision. Examples of algorithms, plot types and regression metrics do not create separate requirements for this classification task.

Requires professor approval 5 • Partially completed 6 • Verified 58 • Missing 4

## Machine Learning

Requirement | Evidence | Assessment | Status
---|---|---|---
§1 Individual authorship and permitted assistance | Tools used.docx | Substantial AI help disclosed. Only the professor can confirm compliance with the individual-work rule. | Requires professor approval
§1 Independent explanation and live defense | Defense/ | Rehearsal materials exist. No student performance assessed. | Partially completed
§1 Written work and executed notebooks | reports/ and notebooks/ | Content complete. Five title-page fields and individual review remain. | Partially completed
§2 Part I objective | Notebook I | Source records become an order-level analytical table before modeling. | Verified
§4 Part II objective | Notebook II | Chronological supervised evaluation, comparison and interpretation. | Verified
§3.1 Collect and justify source | data/REPRODUCE.md and data/manifest.json | Official archive, source rationale, hashes and schema audit | Verified
§3.2 Observation counts, fields and structure | reports/schema_audit.md and data/manifest.json | Counts, ordered names and relationships for nine tables | Verified
§3.2 Descriptions, types, numeric and categorical variables | I | Data dictionary and type checks. See dictionary.csv and reports/data_dictionary.md | Verified
§3.2 Target, statistics and potential quality issues | I | Eligibility, development profiles and issue log. See order_statistics.csv and eligibility.csv | Verified
§3.3 Missing values and duplicates | I | Justified handling and before/after counts. See cleaning.csv, profile.csv and order_missing.csv | Verified
§3.3 Types, formats and categorical inconsistencies | I | Conversion checks and category mappings. See dictionary.csv and joins.csv | Verified
§3.3 Invalid values, entry errors and outliers | I | Explain rules, alternatives and impact. See chronology.csv, quality_sensitivity.csv and outliers.csv | Verified
§3.4 Dates, transformation, aggregation and derived variables | I | Document units, date boundaries and order grain. See date_boundary.csv and feature_dictionary.csv | Verified
§3.4 Selection, irrelevant variables and optional text | I | Justify exclusions and applicability. See calendar_inputs.parquet and the Part I allowlist | Verified
§3.4 Encoding, scaling, normalization and imbalance as applicable | I and II | Train-only calendar imputation, one-hot weekdays and logistic scaling. Natural prevalence preserved. See preprocessing.csv | Verified
§3.5 Univariate and distribution analysis | I | Labeled charts and anomaly discussion. See figures 01 and 07 | Verified
§3.5 Bivariate and group analysis | I | Group sizes, relationships and plots. See figures 03 and 04 | Verified
§3.5 Multivariate and correlation analysis | I | Heatmap and conditional comparisons. See figures 05 and 06 | Verified
§3.5 Trend analysis | I | Development time plots with interpretation. See figure 02 and by_period.csv | Verified
§3.6 Analytical findings | I | Characteristics, important variables, relationships, unusual patterns, quality concerns and implications for II. See reports/phase2.md | Verified
§5.1 Problem, inputs, target, task, expected output and evaluation | ../FINAL_SUBMISSION/FINAL_AUDIT.md and II | II sections 1–4, binary checkout target, ranking and reference decision | Verified
§5.2 Feature selection and engineering | II | II sections 1 and 7. Baseline calendar audit, conditional state and ETA evidence, sensitivity.csv and lock.json. | Verified
§5.2 Encoding, scaling and imbalance | II | Training-only pipelines, class weights, natural validation mix, test_phase3.py and test_phase4.py. | Verified
§5.2 Train, validation and test split and leakage control | II and tests/ | Frozen hash verification, label maturity and temporal assertions in tests/test_phase3.py | Verified
§5.3 Multiple algorithms and rationale | II | Five implemented algorithms. II section 3 explains mathematics, advantages and limits | Verified
§5.4 Training, baseline and cross-validation | II | 15 pipeline fits on the same three windows. See fold_metrics.csv and run.json | Verified
§5.4 Hyperparameters and optimization | II | grid.json, cv.csv and sensitivity.csv. 14 common-protocol configurations plus separate checks. | Verified
§5.5 Evaluation and metric justification | II | II sections 8–11. search.csv, final.json, curves, errors, calibration and prior reference. | Verified
§5.6 Systematic comparison table | II and outputs/tables/ | Phase 3 and 4 comparisons. search.csv and reports/phase4.md cover performance, stability, cost and limitations. | Verified
§5.7 Best model selection | II | User authorized autonomous lock and evaluation. lock.json, manifest.json and holdout_started.json preserve sequence. | Verified
§5.8 Interpretation and practical meaning | II | II sections 9–11 and app/app.py model analytics. permutation.csv, model_terms.csv, errors.csv, groups.csv and implications. | Verified
§6.1 Complete Jupyter workflow | I and II | Part I and completed Part II executed. Final evaluation archived and guarded against replay. | Verified
§6.2 APA 7 technical report | reports/technical_report.docx and PDF | 17 headings, four tables, five figures, author and course. Fill department, university, course number, instructor and due date. | Partially completed
§6.3 Final presentation | reports/presentation.pptx | Motivation, dataset, preprocessing, EDA, approaches, comparison, best model, performance, interpretation and conclusions. 15 PowerPoint slides with notes | Verified
§6.2 1. Introduction | Technical report, p. 2 | Heading and content located in Word and PDF. | Verified
§6.2 2. Problem Statement | Technical report, p. 2 | Heading and content located in Word and PDF. | Verified
§6.2 3. Objectives | Technical report, p. 2 | Heading and content located in Word and PDF. | Verified
§6.2 4. Data Sources | Technical report, p. 3 | Heading and content located in Word and PDF. | Verified
§6.2 5. Dataset Description | Technical report, p. 4 | Heading and content located in Word and PDF. | Verified
§6.2 6. Data Preprocessing | Technical report, p. 5 | Heading and content located in Word and PDF. | Verified
§6.2 7. Exploratory Data Analysis | Technical report, p. 6 | Heading and content located in Word and PDF. | Verified
§6.2 8. Machine Learning Methodology | Technical report, p. 8 | Heading and content located in Word and PDF. | Verified
§6.2 9. Model Development | Technical report, p. 9 | Heading and content located in Word and PDF. | Verified
§6.2 10. Model Evaluation | Technical report, p. 10 | Heading and content located in Word and PDF. | Verified
§6.2 11. Model Comparison | Technical report, p. 11 | Heading and content located in Word and PDF. | Verified
§6.2 12. Best Model Selection | Technical report, p. 12 | Heading and content located in Word and PDF. | Verified
§6.2 13. Model Interpretation | Technical report, p. 13 | Heading and content located in Word and PDF. | Verified
§6.2 14. Conclusions | Technical report, p. 16 | Heading and content located in Word and PDF. | Verified
§6.2 15. Limitations | Technical report, p. 16 | Heading and content located in Word and PDF. | Verified
§6.2 16. Future Work | Technical report, p. 16 | Heading and content located in Word and PDF. | Verified
§6.2 17. References | Technical report, p. 17 | Heading and content located in Word and PDF. | Verified
§3.3 Justification for each cleaning action | I and reports/phase2.md | Eligibility accounting, date correction, duplicate locations, missingness and tail sensitivity. | Verified
§3.5 Appropriate visual evidence | outputs/figures/ | Distributions, group contrasts, time series and correlation plots. Listed examples are alternatives. | Verified
§5.4 Regularization, selection and class balancing | outputs/tables/phase4/ | L2 settings, constrained tree complexity, ablations and inverse-frequency comparisons. | Verified
§6.1 Readable, structured and reproducible workflow | notebooks/ and src/ | Fresh kernels executed 12 and 14 cells. Separate development replay verifies 57 historical validation fits. | Verified
§6.3 Oral delivery by student | Defense/ | The deck and notes support rehearsal. The live presentation has not taken place. | Missing
Combined submission for both assignments | Original ML brief §1 and Design Thinking screenshot | No documented agreement on sharing one project. | Requires professor approval

## Design Thinking

Requirement | Evidence | Assessment | Status
---|---|---|---
1. Research | 1. Research/ | Evidence register, public reviews and synthesis. Secondary evidence only. | Verified
2. Survey instrument and analysis protocol | 2. Survey/ | Questionnaire, published studies and administration plan. | Verified
Original DeliverAI survey responses | 2. Survey/ | Zero responses. No participant data or invented results. | Missing
Secondary survey substitution | 2. Survey/Published-surveys.md | Professor has not approved the alternative. | Requires professor approval
3. Interview instrument | 3. Interviews/ | Guide, session template and secondary alternative. | Verified
Original participant interviews | 3. Interviews/ | Zero interviews. No transcripts or quotations. | Missing
Secondary interview substitution | 3. Interviews/Secondary-alternative.md | Review analysis cannot establish operator needs. | Requires professor approval
4. Empathy maps | 4. Canvases (Empathy Map, Persona)/ | Two provisional maps based on indirect evidence. No participant validation. | Partially completed
4. Personas | 4. Canvases (Empathy Map, Persona)/ | Two role composites. Real user validation remains absent. | Partially completed
5. Five Whys | 5. 5 Whys/ | Two hypotheses and potential disconfirming evidence. No causal claim. | Verified
6. Idea and features | 6. Idea & Features/ | Priorities and acceptance evidence. Batch upload deliberately deferred. | Verified
7. Prototype | app/ and 7. Prototype/ | Browser checks, real predictions and working screens. | Verified
Operator usability evidence under the implementation plan | 7. Prototype/Operator-study.md | Protocol available. No real sessions. | Missing
8. Pitch video | 8. Pitch video/ | 2:33 narrated demonstration, script and captions. The student recording remains outstanding under the project plan. | Partially completed
Use of synthetic narration for assessment | 8. Pitch video/Storyboard.md | Confirm acceptance or record the pitch personally. | Requires professor approval
Tools used.docx | Tools used.docx | Methods, technical tools and assistance disclosed through Phase 7. | Verified
