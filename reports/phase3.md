# Phase 3 • Calendar baselines

**Decision.** None of the four learned models reliably outperformed a prior-only reference. All missed every late validation order at the unoptimized 0.50 threshold. These results do not support sending alerts, selecting a model or making a calibrated probability claim.

[Executed Part II](../notebooks/02_machine_learning.ipynb) · [Reading copy](../notebooks/02_machine_learning.html) · [Full comparison and fit times](../outputs/tables/phase3/comparison.csv) · [All fold results](../outputs/tables/phase3/fold_metrics.csv)

## Experimental design

Reuse the [Part I data](phase2.md). Purchase month and weekday are the only permitted predictors. Check the [27-field audit](../outputs/tables/phase3/leakage_audit.csv) before any extension. There are at most 84 combinations and no information distinguishing two orders with identical calendar inputs. Geography, catalog, ETA, price, quoted freight and seller allocation require evidence of availability at purchase. No actual outcomes or IDs enter the design matrix.

The purchase time is a proxy for checkout. On the original development cohort, 2,487 of 49,791 orders arrived late. The first chronological blocks serve as initial training history. Only 38,069 orders have out-of-fold scores. The 2,026 late orders among them represent 5.32%. In contrast, the unweighted average fold prevalence is 5.01%. The final holdout has no role in either number.

Fold | Validation purchases | Training orders | Training late | Purged | Validation orders | Validation late
---|---|---:|---:|---:|---:|---:
1 | 7 Jun – 29 Aug 2017 | 10,473 | 350 (3.34%) | 1,249 | 10,177 | 301 (2.96%)
2 | 30 Aug – 20 Nov 2017 | 20,498 | 600 (2.93%) | 1,401 | 12,182 | 586 (4.81%)
3 | 21 Nov 2017 – 11 Feb 2018 | 31,716 | 1,059 (3.34%) | 2,365 | 15,710 | 1,139 (7.25%)

Purges exclude orders delivered on or after each validation start. All validation outcomes are known by the global cutoff. Boundary dates denote allowed windows. The latest eligible purchase in fold 3 was February 8. The historical archive contains completed purchases only in this modeled cohort. There is no guarantee of immediate event reporting.

## Validation means and variability

Each value below is an arithmetic mean ± sample standard deviation across the same three folds. AP is non-interpolated average precision. The prior has one score within each fold. Consequently AP equals the fold's positive proportion, and tied pairs receive half credit for ROC AUC. Shared training histories mean that the standard deviations are descriptive.

Model | AP | ROC AUC | Mean training minus validation ROC AUC
---|---:|---:|---:
Dummy | 0.05006 ± 0.02153 | 0.5000 ± 0.0000 | 0.0000
Logistic regression | 0.04787 ± 0.01215 | 0.4736 ± 0.1091 | 0.1349
Decision tree | 0.04780 ± 0.01638 | 0.4529 ± 0.1093 | 0.1913
Random forest | 0.04781 ± 0.01432 | 0.4491 ± 0.1421 | 0.2113
Gradient boosting | 0.04563 ± 0.01274 | 0.4650 ± 0.1160 | 0.1836

At 0.50, accuracy for every model was 94.99% ± 2.15 percentage points. Recall and F1 were zero. Precision was undefined because no orders were flagged, recorded as zero by convention. Each [confusion matrix](../outputs/figures/phase3/04_confusion.png) has 36,043 TN, 2,026 FN, zero FP and zero TP. Pooled accuracy is 94.68%. The highest validation score was 0.04391. Changing the decision threshold would change the confusion counts but cannot improve the ranking metrics.

## Why performance deteriorated

- AP exceeded the dummy by small margins in the first two windows. In the third, all learned ROC AUCs fell below 0.35 and AP fell below the 0.07250 prior. The [curves](../outputs/figures/phase3/03_roc.png) show that the direction of the ranking changed.
- The [generalization chart](../outputs/figures/phase3/05_generalization.png) shows higher training than validation ROC AUC for every learned model in all three folds. The forest's third-fold gap was approximately 0.341. Greater flexibility can fit local variation, but common failure across all learned models also points to changing cohorts. The data cannot apportion the gap between overfitting, time shifts and censoring.
- In training for fold 3, the 1,008 November purchases with available outcomes included zero late deliveries. In validation the 4,027 other eligible November orders were 17.01% late and the forest assigned them mean score zero. January 2018 had a 1.19% observed late share and higher forest scores. The [monthly ledger](../outputs/tables/phase3/validation_months.csv) and [training history](../outputs/tables/phase3/label_history.csv) expose this reversal. Recent completed purchases can be strongly skewed toward quick receipt. A correctly purged split can still have selection bias.
- For the [96-day check](../outputs/tables/phase3/followup96.csv), keep existing validation scores only where at least 96 full calendar days precede the global cutoff. The counts are 10,177, 9,877 and 0. In the restricted second fold, prevalence falls to 4.21% and learned AP ranges from 4.39% to 4.66%. No third-fold estimate is possible. This cannot resolve training-side maturity selection.

## What remains open

Before any future optimization, examine a purchase-age gap for training and document the implications for data coverage. Seek trustworthy as-of evidence for any additional features. Compare alternatives against these frozen results on common windows. Selection, weighting, threshold choice, calibration, final interpretation and test scoring are outstanding. No model was persisted or approved.

## Reproduction and audit

Use [the README](../README.md) and [run manifest](../outputs/tables/phase3/run.json). The [model code](../src/modeling.py) creates a fresh pipeline for every fit. Month uses cyclic coordinates, scaled only for logistic regression. Weekday uses one-hot encoding. Imputers are fit within training and no calendar values are missing. No resampling or tuning. [Evaluation code](../src/evaluation.py) times each pipeline using a single CPU thread, excluding prediction and file I/O. Timings vary with system load. [Plot code](../src/baseline_plots.py) exports five SVGs and five 300 dpi PNGs. The [validation scores](../data/processed/phase3/validation_scores.parquet) are local and excluded from Git. The manifest records their digest. The analytical tables are [here](../outputs/tables/phase3/).

## Verification record

The eight code cells executed twice in fresh kernels with exit code 0. Scores from both notebook runs and the initial script run had identical SHA-256 digest `6df46d1331688827a8174999c67cc090595a30ff13c382863ac0d61611281845`. Times varied. In the final execution the mean fit times in seconds were 0.120 for the dummy, 0.051 for logistic regression, 0.053 for the decision tree, 1.355 for the random forest and 1.215 for boosting. These single-run fold means include overhead, so small differences are unreliable.

The first test pass had one numeric assertion error from mixed pandas row types. Converting the metric slice to numeric values fixed the test. The full suite passed 13 tests in 30.19 seconds with exit code 0. Tests check inputs, label maturity, preprocessing, saved predictions, recomputed metrics, fold variability, missing sensitivity estimates and notebook figures. Windows emitted local Jupyter event-loop and kernel transport warnings. The five embedded PNGs matched the chart files in both reading formats, and the SVG files parsed successfully.
