# Assessment committee review | Phase 7

**Technical rehearsal passed. Academic submission remains conditional.** The [itemized checklist](FINAL_CHECKLIST.md) separates professor requirements from implementation commitments. Counts cover audit items, including approvals.

## Data and leakage

The local archive and nine CSVs passed manifest and structural checks. The orders table has 99,441 unique orders. One row per order survived aggregation and joins before eligibility filters. Of 55,121 development candidates, 49,791 qualified and 2,487 were late. Receipt after the promised calendar date defines late. The population excludes unresolved deliveries and cannot represent cancellations.

[Field audit](reports/feature_audit.csv) separates baseline from final use. Original promised days, destination state and purchase weekday must be known at checkout. Updated estimates would leak downstream information. The archive cannot certify immutable checkout values. Receipt is for eligibility and labels only. Purchase dates delimit partitions. Outcomes, IDs, reviews, downstream logistics and post-order updates are excluded from inference.

The final fifth of distinct purchase dates in the observation window begins 12 February 2018 and runs through 27 May. The follow-up buffer reduces censoring without eliminating it. Training required receipt before each boundary and purchase more than 45 days earlier. Fold training counts were 6,728, 15,908 and 27,225 against 10,177, 12,182 and 15,710 validation orders. Final refit used 43,289. The gap reduces maturity bias at the cost of recency.

## Selection and independent checks

Fourteen configurations used the same three chronological folds with training-only transforms. Unweighted L2 logistic regression lr1 led mean AP at 0.08523 (SD 0.02709) versus dummy 0.05006 and weighted logistic 0.08522. This narrow lead does not establish superiority. Calibration error, recall and cost supported the simpler choice. Pooled validation F1 set the inclusive threshold at 0.04068013550187844. Selection on these folds introduces optimism. See [comparison and limitations](reports/phase4.md).

The recorded UTC lock at 00:05:27 on 20 December 2026 preceded refit completion at 00:05:32 and evaluation start at 00:05:48. Code paths, hashes, membership and execution guard support separation. They cannot prove the absence of unrecorded historical access. All 29 frozen checksums matched. No test-set refitting or further evaluation occurred during audit.

[Archived holdout](outputs/tables/phase4/final.json) contains 24,174 eligible orders including 2,826 late. Of 14,761 alerts, 2,155 were correct and 12,606 false. There were 671 misses and 8,742 true negatives. Accuracy 0.45077, precision 0.14599, recall 0.76256, F1 0.24507, AP 0.22140, ROC AUC 0.67010 and Brier loss 0.10319. Curve integration, period totals and weighted Brier reconciliation passed. Prevalence reached 11.69% versus 4.99% in development. All ten bins understated risk. Recall varied from 33/310 in MG to 644/646 in RJ. Ranking associations do not establish causes or justify automatic interventions.

## Execution evidence

- Dependencies passed pip check. Two fresh kernels completed 12 and 14 code cells. All 50 checked Part I outputs matched byte for byte. Local kernel paths in distributed warning text were redacted where present. Platform event-loop and temporary-directory warnings did not stop execution.
- Replaying the five baselines matched 190,345 validation scores. All 532,966 grid scores and alerts matched under original settings. An initial thread override produced a 1.39e-17 difference in one score. Restoring original prediction settings removed it. A separate in-memory refit matched all 49,791 development scores from the export.
- Full workspace 37 passed in 66.04 s. Packaged copy 33 passed and four explicitly skipped in 24.40 s using the existing environment. A pandas deprecation warning remains. No clean-machine installation was witnessed.
- Fixed checksum loading so missing evidence reaches the error screen. Tests covered unavailable evidence, corrupted model rejection, empty results, reset and invalid or missing input. Chrome exercised all four pages and navigation. RJ and Bed bath table yielded 96/775 late. Direct inference and UI agreed for SP at 20 days on Friday (0.047150) and Tuesday (0.039552). Width checks from 320 to 1440 px found no tested horizontal overflow. Focus checks passed for sampled controls. Open design diagnostics remain in folder 7. Physical devices, assistive technology and WCAG conformance remain unverified.

## Academic files

Word and PowerPoint opened the revised documents. The 17-page paper has the 17 prescribed headings, four editable tables and five figures. Checked margins, double spacing, page numbers, reference indentation and [APA student title elements](https://apastyle.apa.org/style-grammar-guidelines/paper-format/title-page). Five fields remain editable placeholders. The explicit introduction heading follows the brief. Report references were checked against Olist, Ofcom, JMLR and PLOS records. External survey context and review material cannot establish local operator preferences. Dynamic web content can change.

The slide deck contains 15 notes sections. Four chart series and two prototype screenshots matched source evidence. Checks covered cohort counts, fold aggregates, comparison rows, final metrics, confusion arithmetic and calibration. These checks do not certify every narrative interpretation or independent authorship. The 2:33 demonstration decoded with audio and accompanying captions. The handbook contains 44 questions. Use the [entry guide](START_HERE.md) for outstanding student actions.
