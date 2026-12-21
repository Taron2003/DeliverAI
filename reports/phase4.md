# DeliverAI • Final model and evaluation

**Use as an academic ranking demonstration.** Locked logistic regression identified 2,155 of 2,826 late deliveries but generated 12,606 false alarms. The score understates observed late rates. The fixed decision rule also misses very different proportions of positive cases across states. These findings do not support automated messages or operational deployment.

[Executed notebook](../notebooks/02_machine_learning.ipynb) · [Reading copy](../notebooks/02_machine_learning.html) · [Search results](../outputs/tables/phase4/search.csv) · [Locked model](../outputs/models/deliverai_v1/manifest.json) · [Final metrics](../outputs/tables/phase4/final.json)

## Development and selection

The Phase 3 calendar models missed all 2,026 late validation orders at the reference threshold. Forest training ROC AUC exceeded validation AUC by 0.211 on average. In the last fold even the ordering reversed. Some November orders already delivered when training closed were unusually quick. This motivated an additional training gap, omitting month and testing a better-defined checkout scenario.

The [secondary dictionary](https://github.com/aduverger/olist/blob/master/data/README.md) describes the ETA shown at purchase and customer delivery location. [Olist's current quoting guidance](https://ajuda.olist.com/gestao-das-formas-de-entrega/ecommerce-calculo-de-frete-por-correios) shows why destination could be available. The historical archive does not guarantee immutable values. Use only original checkout estimates and destinations in any demonstration. Never substitute an updated ETA. These features address a conditional research question. Neither feature is proof of historical point-in-time integrity.

The three validation windows retain exactly 10,177, 12,182 and 15,710 orders. Training requires both receipt before validation and purchase more than 45 days before the cutoff, leaving 6,728, 15,908 and 27,225 orders. The gap rounds above the development 99th percentile of 43 days to limit recent-order selection. It trades off recency. The most recent validation cohort still has incomplete follow-up. Different features and training support prevent attributing changes from Phase 3 to tuning alone.

The [42 fold fits](../outputs/tables/phase4/cv.csv) compare the same inputs and partitions. Use a median-imputed standardized lead for logistic regression, modal imputation and one-hot state and weekday indicators. Tree models omit scaling. Weights, where used, are n divided by twice the training class count. No balancing touches validation. Use seed 42, one thread and [fixed grid](../outputs/tables/phase4/grid.json). Timing includes fit and preparation, excluding prediction. Short runs include startup overhead.

## All configurations

Fold means. AP variability is sample standard deviation. P, R and F1 refer to the candidate's pooled validation F1 threshold. The dummy is constant per fold, so this rule alerts on whole periods for that reference. Metrics used for selection are optimistic. Exact values are in search.csv. A w suffix denotes class weighting. Logistic numbers give L2 alpha. Tree numbers give depth, forest numbers give leaf minimum and boosting numbers give depth and stage count.

Model | Code | AP | AP SD | ROC AUC | Precision | Recall | F1 | Accuracy | Fit seconds | Cutoff
---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:
Dummy | prior | 0.05006 | 0.02153 | 0.50000 | 0.03403 | 0.66667 | 0.06422 | 0.35132 | 0.24071 | 0.03559
Logistic | lr1 | 0.08523 | 0.02709 | 0.63119 | 0.07460 | 0.59224 | 0.12533 | 0.58069 | 0.09763 | 0.04068
Logistic | lr1w | 0.08522 | 0.02646 | 0.62619 | 0.07760 | 0.51389 | 0.12634 | 0.65336 | 0.21302 | 0.54639
Logistic | lr30 | 0.07609 | 0.03381 | 0.62160 | 0.06932 | 0.77941 | 0.12262 | 0.38924 | 0.09460 | 0.03529
Logistic | lr30w | 0.08098 | 0.03100 | 0.62648 | 0.08644 | 0.32014 | 0.12459 | 0.79299 | 0.12351 | 0.59297
Tree | tree3 | 0.05310 | 0.02197 | 0.52413 | 0.05161 | 0.98638 | 0.09756 | 0.09238 | 0.09139 | 0.03233
Tree | tree6 | 0.05591 | 0.02153 | 0.54196 | 0.05266 | 0.96995 | 0.09940 | 0.12840 | 0.10199 | 0.02920
Forest | rf40 | 0.07160 | 0.03308 | 0.60627 | 0.06753 | 0.76660 | 0.12085 | 0.40064 | 1.15454 | 0.03271
Forest | rf150 | 0.06591 | 0.02822 | 0.59892 | 0.06343 | 0.81100 | 0.11494 | 0.34028 | 0.93999 | 0.03337
Forest | rf150w | 0.06992 | 0.03032 | 0.60599 | 0.07639 | 0.47375 | 0.12835 | 0.67605 | 1.22883 | 0.51933
Boosting | gb1_60 | 0.05779 | 0.02519 | 0.54364 | 0.05704 | 0.80025 | 0.10527 | 0.31315 | 0.76009 | 0.03353
Boosting | gb2_60 | 0.06692 | 0.02852 | 0.58333 | 0.06306 | 0.79377 | 0.11513 | 0.36220 | 1.19265 | 0.03283
Boosting | gb2_100 | 0.06817 | 0.03060 | 0.58981 | 0.06342 | 0.81610 | 0.11594 | 0.34905 | 1.95046 | 0.03132
Boosting | gb2_60w | 0.07027 | 0.03389 | 0.59841 | 0.06959 | 0.67365 | 0.12408 | 0.51032 | 1.23961 | 0.50226

[Development figure](../outputs/figures/phase4/01_selection.png). The selected unweighted logistic model has the largest mean AP and AUC under the common protocol. Its fold AP values are 0.05545, 0.09183 and 0.10841. Its ROC AUC values are 0.60925, 0.65352 and 0.63081. Training AP was 0.11911, 0.08614 and 0.09293 respectively. The early training gap warns against treating performance as uniform. Prevalence varies across periods.

Weighted logistic essentially ties on AP. It reduces recall and has a Brier error of 0.25391 versus 0.04757 without weights. A weighted forest has slightly better mean F1 (0.12835 versus 0.12533) with lower mean AP, greater fit cost and less direct interpretation. The unweighted logistic model is a defensible compromise. Small AP differences are not evidence of significance with three overlapping time windows.

The [sensitivity checks](../outputs/tables/phase4/sensitivity.csv) are separate from the common search. No-gap logistic has slightly higher mean AP (0.08648) and mean F1 (0.13341), but lower AUC (0.62630). Keep the maturity rule for the stated selection-bias reason. Removing the ETA reduces AP to 0.07817. Removing state reduces it to 0.05062. Weekday alone gives 0.04997.

## Decision, refit and independent evaluation

The user authorized the entire phase including autonomous selection and the final evaluation. There was no separate post-selection student signature. The [lock](../outputs/models/deliverai_v1/lock.json) at 00:05:27 UTC on 20 December 2026 records the features, transformation, parameters, threshold, data fingerprints and evaluation policy. The refit completed at 00:05:32 UTC. [Holdout access](../outputs/models/deliverai_v1/holdout_started.json) began at 00:05:48 UTC and evaluation completed at 00:05:52 UTC. No modification followed.

The decision is score ≥ 0.04068013550187844. This maximized pooled out-of-fold F1 across all distinct scores with higher thresholds breaking ties. The [threshold table](../outputs/tables/phase4/thresholds.csv) shows a plotting grid plus the actual optimum. Pooled validation counts give P 0.06883, R 0.51481, F1 0.12143. The fold averages above weight periods equally. No operational costs or staffing constraints were supplied. The cutoff is a risk-score rule.

Refit on 43,289 eligible development purchases through December 28, 2017. Training prevalence was 5.57%. The [pipeline](../outputs/models/deliverai_v1/pipeline.joblib) includes transforms and classifier. The [inference function](../src/predict.py) applies the frozen decision threshold rather than the pipeline's default class decision.

The frozen purchase window contains 24,764 orders from February 12 through May 27, 2018. Delivered status removed 581. Date and chronology checks removed none further. Seven promises exceeded the permitted support or were negative. Two receipts came after the provisional August 31 observation boundary. Final n = 24,174, including 2,826 late (11.69%). Historical noncompletion and the unverified observation end limit generalization.

Measure | Frozen rule | Same scores at 0.50 | Training-prior dummy at 0.50
---|---:|---:|---:
AP | 0.22140 | 0.22140 | 0.11690
ROC AUC | 0.67010 | 0.67010 | 0.50000
Accuracy | 0.45077 | 0.88310 | 0.88310
Precision | 0.14599 | undefined | undefined
Recall | 0.76256 | 0 | 0
F1 | 0.24507 | 0 | 0
Brier | 0.10319 | 0.10319 | 0.10698
Alerts | 14,761 | 0 | 0

[ROC and PR](../outputs/figures/phase4/02_curves.png). Precision is recorded as zero in machine-readable files when there are no alerts. AP is 1.89 times the same-period prior. Do not interpret the raw increase from development AP as a genuine improvement over time because the late share changed.

## Reliability and error analysis

[Confusion and calibration](../outputs/figures/phase4/03_decisions.png). The locked rule flags 61.06% of orders. True negatives 8,742, false positives 12,606, false negatives 671, true positives 2,155. Of actual on-time orders, 59.05% are flagged. [Errors](../outputs/tables/phase4/errors.csv) show a median receipt ten days early among false alarms and six days late among misses. This is a substantial review workload, with no verified benefit from intervention.

[Calibration](../outputs/tables/phase4/calibration.csv) uses ten approximately equal-count bins. Average score 0.05677 versus observed 0.11690. Every bin understates observed risk, including the highest (0.13616 versus 0.29788). Weighted absolute bin gap 0.06013. The modest Brier improvement over the training prior does not imply calibration. Use scores only. No holdout recalibration or threshold adjustment.

## Interpretation

[Permutation results](../outputs/figures/phase4/04_importance.png). Mean validation AP losses after shuffling one field eight times per fold were 0.03421 for state, 0.00833 for promised days and 0.00110 for weekday. Weekday's contribution is inconsistent. Correlations can produce unrealistic shuffled combinations. These measures describe model dependence. The [logistic terms](../outputs/tables/phase4/model_terms.csv) include a lead coefficient of −0.363 per training standard deviation, or approximately 0.70 times the odds holding the other inputs fixed. The promise is also part of the label definition. This is no evidence that changing the promise speeds up delivery.

[Subgroup results](../outputs/tables/phase4/groups.csv) cover groups with at least 200 records. In Rio de Janeiro state, 2,916/3,009 triggered alerts and 644/646 late orders were detected. In Minas Gerais, 230/2,790 triggered alerts and only 33/310 late orders were detected. São Paulo generated 5,163 false alerts and 264 misses. Dominant categories were used for auditing only. Health and beauty had 75.49% recall (306 late in 2,221 orders) and bed, bath and table 70.33% (300 late in 2,119). Housewares had 11.41% precision. March had 1,328 late deliveries in 7,001 orders, April 306 in 6,798. Service mix and cohort timing may matter. These observations do not justify geographic penalties. [Group figure](../outputs/figures/phase4/05_groups.png).

## Reuse and audit

From the repository root, import predict_orders from src.predict and pass a pandas DataFrame with exactly promised_days (integer 0–65), customer_state (valid uppercase Brazilian state abbreviation) and weekday (Monday 0 through Sunday 6). The return columns are risk_score, alert and version. The full schema, environment, fitted-file checksum and refit time are in the manifest. Use only trusted local joblib files.

[Verification commands](../README.md) · [Development search](../src/optimization.py) · [Single-use evaluation](../src/final_evaluation.py) · [Plot code](../src/final_plots.py) · [Tests](../tests/test_phase4.py). The completed notebook reads frozen comparison tables, refits only the selected development folds, confirms score equality and regenerates figures from archived summaries. The one-time evaluator refuses repeat access. Row-level archives remain local and excluded from Git. Preserve this workspace alongside the executed notebooks.


All 14 Part II code cells executed. Serialized and original development scores matched exactly on 49,791 records. All 18 tests passed, including archive chronology, fold identity, threshold reconstruction, aggregate arithmetic, rejection of invalid inputs and repeat-evaluation prevention. A pandas CSV precision deprecation warning and Windows Jupyter runtime warnings remain. Preflight corrected an order-key dtype mismatch on development records before the lock.
