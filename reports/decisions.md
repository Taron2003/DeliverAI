# Decision log • 2026-12-20

Student approval pending for all proposed methods. Only acquisition, setup and structural checks have run. Evidence comes from the [audit](schema_audit.md), [manifest](../data/manifest.json) and [source notes](../data/README.md).

## What the model would predict

At order confirmation, flag risk of arrival after the original customer promise. Use purchase timestamp as the provisional checkout proxy because payment approval can occur later. Verify the event definition and whether confirmation and purchase differ before freezing the design. If the proxy fails, revise the prediction event and recheck all feature timing before any analysis. Historical Brazil coverage limits transfer.

One example per order prevents large baskets receiving extra weight. For orders marked delivered with valid purchase, actual customer delivery and original promised dates, define late as date(order_delivered_customer_date) > date(order_estimated_delivery_date). Treat source timestamps as recorded calendar values pending timezone confirmation. Equality is on time. Comparing full timestamps could misclassify delivery on a promise date stored at midnight. Verify original versus revised ETA, timestamp semantics and impossible sequences before labeling. If only revised estimates exist, revisit the research question. Report sequential exclusion counts for invalid dates, inconsistent chronology, missing, cancelled and undelivered records. Completed orders can systematically differ from all checkouts.

## Candidate input availability

Field | Decision at prediction | Reason or required evidence
---|---|---
Purchase month and weekday | Provisional | Available at checkout if the timestamp proxy holds
Promised calendar days from purchase | Conditional | Require original checkout ETA. Exclude from core if uncertain and isolate any justified sensitivity run
Item count, distinct products and sellers, price and freight sums, freight/price | Conditional | Verify basket, assignment and quote were fixed. Undefined ratio for nonpositive price
Category, grams, dimensions in cm and volume in cm³ | Conditional | Verify units and historical catalog availability. For dominant category count items then break ties lexically
Origin and destination state, same-state share, distance | Conditional | Require known seller and destination plus time-appropriate reference coordinates. Geography may proxy disadvantages
Payment type and installments | Omit initially | Settlement details may arrive after checkout
Identifiers, raw ZIPs, historical delay rates | Exclude | Join keys or memorization risks. Seller history would require mature past labels only
Approval, shipping limit, carrier handoff, delivery, actual duration, days late, final status, reviews | Exclude | Timing uncertain or downstream. Outcomes for eligibility, maturity and labels only. Reviews limited to retrospective development EDA

Default to omission without timing evidence. Keep an explicit allowlist and test against the exclusion list before fitting.

## Relational plan

- Join orders to customers 1:1 on customer_id. customer_unique_id repeats and cannot serve as this lookup.
- Enrich items many-to-one on product_id and seller_id. Left join category translations for display, retaining original categories and flagging gaps. Validate keys and count unmatched rows at each step.
- ZIP prefixes repeat up to 1,146 times. Preserve leading zeros. Check geographic validity and conflicts before computing median latitude and longitude per prefix from an as-of reference or training-only mapping. Leave unmatched prefixes missing. Haversine estimates straight-line distance, not road distance. Summarize max and item-weighted mean per order plus seller count.
- Aggregate items, optional payments and retrospective reviews independently by order_id before any order join. Otherwise two items and three payments would yield six rows. Review IDs repeat, though the order/review pair is unique here. Left join to the order spine and assert unchanged counts and unique order_id. Flag absent children instead of assuming zero.

## Chronological protocol proposed for later approval

1. Verify an observation end E from source documentation, independent of test labels. The archive update date is insufficient. Predeclare a follow-up horizon H covering supported promise lengths plus a justified late allowance using external evidence. Restrict purchase dates to at most E minus H and require promises within the supported horizon. Record exclusions. If E or H cannot be defended, pause split approval. Very late unresolved orders can still bias completed-order estimates.
2. Before checking final status or actual deliveries, sort distinct eligible purchase dates using only prediction-time constraints. Reserve the last ceil(0.20 × number of dates) as test. Keep same-day orders together. The fraction of rows may differ. Freeze IDs, cutoff, source hashes and rules. Restrict analysis to development. Random splitting would let future patterns inform earlier predictions.
3. Divide development dates into five consecutive near-equal blocks. Start with two blocks and validate on each next block, expanding the training prefix. For each validation start S, require training purchase date < S and actual customer delivery date < S. Apply the same purge at test start for development labels used in selection and refitting. Use stricter availability if reporting lag exists. Exclude validation labels unavailable by lock time. Report purged counts and possible underrepresentation of long delays.
4. Assert disjoint IDs within each split, strict date order, label maturity and one row per order. Fit imputation, encoding, scaling, feature selection and any balancing on each training fold only. Use identical folds and seed 42 where applicable. Leave evaluation prevalence unchanged.
5. Compare a dummy baseline and multiple models on development. Average precision summarizes precision over recall increments when positive alerts matter. Check prevalence, ROC-AUC, precision, recall, F1, accuracy, confusion counts, variability, runtime and interpretability. Select a threshold from chronological out-of-fold scores using a documented tradeoff. Report 0.5 for context. Check calibration before probability claims.
6. Freeze features, transformations, model, hyperparameters, threshold and evaluation code with student approval. Refit eligible development once and run the sealed evaluation once in 4b. No test-driven revisions. No split, labels or model results exist yet.

## Accountability

Codex assisted with interpreting supplied requirements, Git and Python setup, Kaggle retrieval, Python verification code, documentation and methodological proposals. PowerShell ran local commands. Jupyter is for reproducible execution. Installed libraries are dependencies, not evidence of experiments. Keep this log current for Tools used.docx. Student review, independent execution, research, defense and professor confirmation of combined scope and AI policy remain outstanding.

## Phase 1 • 20 December 2026

Decision | Alternatives and justification | Evidence, limitation and approval
---|---|---
Secondary-first research | Compare published surveys and studies with real public comments to reduce student workload. A primary study would directly test preferences. | User authorized this scope. No permission yet to replace formal fieldwork. Zero surveys returned and zero interviews. See phase1.md.
Development reservation | Use Q1 2017 for both purchases and answers. A random all-years sample would risk exposing later reviews. | Rechecked raw hashes. 5,262 purchases, 3,886 eligible review records and 1,694 nonblank messages. No outcome inspection. Force future test start on or after 2017-04-01 and assert no research purchases in holdout. No split frozen.
Transparent text screen | Portuguese word stems and deterministic rank sampling keep the method inspectable. Add a separate delay-focused sample after positive timing cases. | 40 original and 8 supplementary texts, all distinct. AI paraphrases may misinterpret tone. No independent coding. Counts cannot measure delivery performance.
Staff-first concept | Prefer reversible record checking over automatic warnings. Public shopper and merchant accounts describe discrepancies. | No evidence of staff capacity, preventive effect or customer preference. Scope provisional pending approval and human validation.
Automation | Codex searched and synthesized web sources, wrote and ran Python and pytest, charted counts, drafted instruments, requirements and provisional canvases, and generated the Word disclosure. | Source register in 1. Research/Evidence.md. Student must independently verify. Professor confirmation of AI, combined scope and substitutes pending. No authority for Phase 2 yet.

## Phase 2 • 20 December 2026

The user approved Phase 1 to the extent feasible and authorized Part I only. Earlier approval notes are historical. Secondary research substitution and the university AI policy remain unconfirmed.

Choice | Reason and comparison | Evidence and remaining risk | Consequence
---|---|---|---
Reserve last 105 eligible purchase days | Fixed-date grouping preserves chronology without selecting outcomes. Random rows could place future events in training. | Purchase-only volume fell sharply after August 2018. Treat August 31 as provisional. Original policy required evidence of completeness which the source lacks. Use this reproducible analytical boundary without claiming a certified snapshot date. | Freeze 2018-02-12 start. Confirm follow-up assumption before final evaluation.
Bound promise support and follow-up | 65 days covers the early development 99th percentile. Add 31 days for delayed arrivals. More buffer reduces sample size. | 38 observed development durations exceeded 96 days. No empirical guarantee. Longer promises and unresolved orders fall outside the intended cohort. | Report censoring and completed-order selection. Never use the test set to revise the horizon.
Calendar target and maturity | Receipt after promised day. Avoid time-of-day false positives. Purge receipt on or after each boundary. | 450 same-day errors avoided. 3,223 globally purged. No audit log of reporting lag. | Development summaries near the cutoff underrepresent long deliveries. Report restricted follow-up sensitivity.
Retain valid outcomes despite ancillary conflicts | Approval and carrier events do not define the target. Dropping every apparent anomaly would select on unnecessary fields. | 118 retained conflicts and 5 late. No material change to overall rate on exclusion. | Block operational dates. Revisit chronology if the task changes.
Aggregate at order grain | Separate child aggregates avoid cross-products. A modal category simplifies mixed baskets but obscures minority items. | 56,798 item rows for 49,791 orders. Separate payments disagree by more than one cent in 178 matched orders. | No substitution of settlement for quote. Verify basket snapshot before predictor use.
Geographic median per prefix and state | State resolves ambiguous prefixes. Coordinate medians reduce extreme point leverage relative to arithmetic means. | Rectangle check cannot validate addresses. Straight-line distance is approximate. Eight orders have partial coverage. | Keep missing distance. Require an as-of lookup before modeling.
Tails and nulls | Retain plausible costly and slow cases. Tukey fences would remove all multi-item orders. | Summaries in outliers.csv and order_missing.csv. Null physical totals avoid understatement. | Compare train-only transformations later. Never fit imputation on development plus validation.
Calendar-only conservative allowlist | Snapshot does not prove immutable ETA, quotes, historical attributes, locations or seller assignments. | Approval follows purchase for 53,744 development records. Calendar alone may be weak. | Exclude keys and downstream outcomes. Require documented as-of evidence before expanding.
Descriptive inference | Wilson intervals, rank correlations and crossed groups show denominator and nonlinearity. | Temporal and geographic clustering, selective reviewing and multiple comparisons limit inference. | No causal claims or performance claims. Assess AP and alert tradeoffs later under identical folds.

Codex implemented the pipeline, notebook, charts, tests, documentation and execution checks. See reports/phase2.md and the updated tools disclosure. Student review remains outstanding. No authorization for Phase 3.

## Phase 3 • 20 December 2026

The user approved Part I and requested baseline training and chronological validation only. This supersedes earlier phase-specific stop notes. No permission for Phase 4.

Choice | Rationale and alternative | Evidence and consequence
---|---|---
Preserve calendar allowlist | A larger matrix might contain revised seller, price, promise or location data. Independent as-of evidence is missing. | Rechecked 27 fields and all four input hashes. Only month and weekday enabled. Limited to 84 calendar combinations.
Cyclic month, one-hot weekday | Smooth month coordinates preserve December–January proximity and handle unseen months. One-hot month is more flexible but cannot learn levels absent from a fold. | Fold 1 has 7,746 validation orders from unseen months. A single annual harmonic can miss sharp peaks. Weekday treated as unordered.
Fold-local preprocessing | Median and mode guards are trained only inside each fit. Continuous coordinates standardized for logistic regularization. Tree splits do not require scaling. | Zero missing calendar inputs. Automated tests verify fitted means and held-out transform behavior. No global fitting.
Five fixed estimators | Prior, regularized linear log odds, limited-depth partitions, bootstrap averaging and sequential residual correction compare increasing flexibility. | Seed 42 and one thread. No hyperparameter search, resampling or threshold optimization. Default complexity is a starting point only.
Preserve base rates | Average precision relative to fold prevalence and ROC AUC distinguish ranking from decisions. Report 0.50 as reference, no inferred cost rule. | Every validation score below 0.044. Zero alerts. Precision undefined and recorded as zero. All models miss 2,026 late cases.
Compare periods individually | Separate curves avoid mixing predicted scores across different training histories. Equal-weight fold mean and sample standard deviation summarize variation. | Learned AP exceeded the dummy in folds 1–2 but fell below it in fold 3. No reliable improvement. Review maturity selection before optimization.
Follow-up sensitivity | Restrict existing predictions to validation purchases with 96 complete days before global cutoff. No refitting. | Zero eligible fold 3 cases under this rule. Future work should investigate a predeclared purchase-age gap. No changes made to frozen folds.

Codex implemented pipelines, timing, validation, plots, notebook, independent score checks, HTML and documentation. The student still needs to review and defend results. The professor's AI and primary research permissions remain open. See reports/phase3.md. No model or operating threshold was selected.

## Phase 4a • 20 December 2026 • Pre-holdout decision

The student explicitly authorized all of Phase 4 including autonomous selection, lock, refit and one final test in the current request. This supersedes the earlier separate permission step. No separate after-selection student sign-off is claimed. No application work is authorized.

- Baseline review. Calendar-only models missed all 2,026 positive validation orders at 0.50 and reversed ranking in fold 3. Use weekday but omit annual seasonality. Within the approved research question, test promised calendar days and destination state as conditional purchase inputs. The [field descriptions](https://github.com/aduverger/olist/blob/master/data/README.md) identify the purchase estimate and delivery location. [Olist freight guidance](https://ajuda.olist.com/gestao-das-formas-de-entrega/ecommerce-calculo-de-frete-por-correios) describes destination-dependent quoting. Current platform guidance cannot prove that historical snapshots were never revised. Require original checkout values at inference. No shipment fields, payment, identifiers, raw ZIP, stale catalog or undated distance maps. Product category is for analysis only.
- Keep the three frozen validation sets. Require receipt before each cutoff and purchase strictly more than 45 calendar days before it, rounding above the 43-day development p99. This is a maturity safeguard with a cost in data and recency. No-gap AP 0.08648 versus 0.08523 with the gap. Retain the common gap to avoid selecting a maturity policy for higher scores. Fold 3 validation itself still has incomplete follow-up.
- Compare 14 configurations including the prior, two logistic penalties with and without balance, two constrained trees, three forests and four boosting variants. Penalize complexity through bounded depth, minimum leaf sizes and small grids. Weight classes inversely within training only. Avoid resampling. Choose unweighted logistic alpha 1 based on mean AP 0.08523, ROC AUC 0.63119, interpretability, recall and modest runtime. Balanced logistic AP 0.08522 is effectively tied but Brier 0.25391 versus 0.04757 is worse. Balanced forest F1 0.12835 slightly exceeds 0.12533, with lower AP 0.06992 and more computation.
- Set score threshold 0.04068013550187844 by pooled validation F1, breaking ties toward fewer alerts. No cost or staffing assumptions. Mean per-fold and pooled F1 differ. Threshold metrics are selection estimates. Permutation importance is on held-out validation folds only. Omission checks show state is influential. Report subgroup limitations.
- Final protocol. Use the unchanged 24,764 candidate purchases. Require delivered status, known timestamps, valid chronology, 0–65 day promise and receipt through the provisional observation boundary 31 August 2018. This excludes unresolved and long-tail cases. Evaluate one locked pipeline once including a fixed development-prior comparison, 0.50 score reference, reliability bins and Brier. Output is a risk score. Do not recalibrate or refit after access.

## Phase 4b • 20 December 2026 • Evaluation complete

Locked at 00:05:27 UTC, refit on 43,289 orders at 00:05:32 UTC, initiated the single holdout evaluation at 00:05:48 UTC and finished at 00:05:52 UTC. The full saved pipeline reproduced all 49,791 development scores exactly. No subsequent changes to model, schema, eligibility or threshold. Results, time records, subgroup checks, caveats and file links are in reports/phase4.md. Model and output checksums are in reports/phase4_sha256.json.

The 24,174 eligible cases yielded AP 0.22140, ROC AUC 0.67010, precision 0.14599, recall 0.76256 and F1 0.24507. All ten reliability bins understated observed risk. Treat output as an academic risk score. Misclassification burden and state-level disparities limit practical use. Codex executed selection, serialization, evaluation, charts, notebook and tests. The combined assignment, secondary research and AI policy questions remain outstanding. Stop before Phase 5.

## Phase 5 • Local prototype

The student approved the locked results and authorized application development. Codex implemented the four views, browser automation and documentation. Streamlit and Plotly keep Python inference local and avoid a separate API. Links reload each view so session filters and order entries are transient. No batch upload, identifying information or dispatch actions. See [startup and evidence](../7.%20Prototype/README.md).

Default to 2017 to avoid sparse boundary years while retaining all development records as an option. Rank categories and states by volume to avoid elevating unstable extremes. Rates remain descriptive. Use a weekly trend and monthly summary traces. The overall historical data are broader than the eligible final training subset. Read only archived aggregate evaluation outputs and verify against checksums. Never refit on launch.

Require all three original fields even though the pipeline includes imputation. A silent default would obscure uncertainty about the checkout facts. Display a rounded score, classify at the full frozen threshold and show the historical cost of errors. Global importance cannot identify an individual cause. Verified files are local prerequisites. Untrusted joblib files are unsafe. No human testing has taken place. Stop before Phase 6.

## 20 December 2026 • Phase 6 academic drafts

The student approved Phase 5 and requested academic production. Codex prepared the paper, presentation, defense practice, secondary research addenda, narration and verification. No Phase 7 work or external submission is authorized. The report follows the instructor’s 17 topics in order, with the explicit Introduction heading retained. Missing identity and course details remain bracketed. The original notebook counts and stored results were read without changing the model.

Use the common 14-run validation table instead of combining calendar and checkout experiments. Explain their different support. Present final test counts separately. Use original analytical figures in the paper, editable PowerPoint charts and genuine prototype captures. The design interpretation is a hypothesis about an internal review step. No intervention benefit, satisfaction improvement or staff capacity is claimed.

The MP4 uses Microsoft Zira narration and actual captured application states. It supplements the script and storyboard while preserving the student recording requirement. Neither secondary evidence nor the generated rehearsal file establishes professor approval. Both checklists distinguish completed materials from fieldwork, title details, individual review and live defense. See reports/phase6.md and reports/phase6-checks.txt.


## Phase 7 review copy

[Assessment guide](../FINAL_SUBMISSION/START_HERE.md) and [itemized audit](../FINAL_SUBMISSION/FINAL_CHECKLIST.md) supersede earlier readiness notes. Preserve the original evaluation. Use development replay and archived test aggregates for verification. Raw sources and private test predictions remain local. The packaged app now handles a missing checksum register inside its error boundary. Academic approvals and personal work remain open. No submission has been made.
