# DeliverAI • Part I findings and preprocessing record

**Development only.** Among 49,791 eligible orders with observed delivery before the cutoff, 2,487 arrived after the estimated day (4.99%). The median late order missed its promise by seven calendar days. A long trip did not necessarily mean a missed promise. Distance was also associated with the time allowed for delivery.

[Executed notebook](../notebooks/01_data_preprocessing_eda.ipynb) · [HTML reader](../notebooks/01_data_preprocessing_eda.html) · [Raw and derived dictionary](data_dictionary.md) · [Methods and alternatives](decisions.md)

## Population and split

The original nine [Olist tables](../data/README.md) contain 99,441 unique orders. [Raw structural audit](schema_audit.md) describes the complete inventory and relationships. Only order ID and purchase timestamp drive the split. Development-specific profiling restricts entities to linked records. Geolocation and category translations are undated lookups. Geographic results are exploratory.

Partition | Purchase window | Distinct dates | Candidate orders
---|---|---:|---:
Development | 4 Sep 2016 – 11 Feb 2018 | 418 | 55,121
Sealed holdout | 12 Feb – 27 May 2018 | 105 | 24,764
Follow-up buffer | 28 May – 17 Oct 2018 | 111 | 19,556

The holdout covers 105/523 eligible dates and approximately 31% of candidate orders because order volume grew. Its outcome eligibility and class mix are unknown. No holdout labels or predictors have been exported. The January–March 2017 research window cannot overlap it. Local membership SHA-256 over ordered CSV serialization with LF line endings is `0b5fca775e8d8d7c16b871767cecb2c0e67abfb0d169082f6aa87ba73a6817dc`.

Olist gives the years covered but no certified observation end. The [purchase feed](../outputs/tables/purchase_feed.csv) falls from 6,512 orders in August 2018 to 16 in September and four in October. August 31 is an analytical proxy only. The 65-day supported promise cap is the 99th percentile for 5,591 purchases before April 2017. The additional 31 days are a transparent design allowance, not a measured service guarantee. In development, 38 deliveries took over 96 days and 109 missed the promise by over 31 days. The buffer reduces but cannot eliminate censoring. Before 4b, document whether the provisional evidence is sufficient. Keep the test boundary fixed and do not inspect outcomes to refine it.

## Sequential cohort construction

Step | Removed at this step | Remaining
---|---:|---:
Development purchases | — | 55,121
Require delivered status | 1,996 | 53,125
Require actual delivery and promise | 2 | 53,123
Require receipt at or after purchase | 0 | 53,123
Support promises of 0–65 days | 109 | 53,014
Require actual delivery before 12 February 2018 | 3,223 | 49,791

The status exclusions include 356 cancellations. This is a completed-order study. Missing deliveries are not negative examples. Actual and estimated dates are compared using the recorded calendar. All retained promises are midnight timestamps. Comparing full timestamps would have counted 450 on-time deliveries as late. The [field description](https://github.com/aduverger/olist/blob/master/data/README.md) supports the checkout interpretation, but this secondary documentation cannot rule out later revisions. The snapshot contains no revision log.

## Cleaning and integration

- [Dictionary](../outputs/tables/dictionary.csv) covers all 52 original fields. No nonblank numeric or date parse failures in the profiled data. Use categorical state codes and postal strings, preserving zeros. No observed invalid state abbreviations or prefix formats. City spelling is unused. No state inference from free text.
- [Chronology](../outputs/tables/chronology.csv) includes 115 carrier events before approval, 23 receipts before carrier handoff and 12 receipts before approval. Flags can overlap. Of retained orders, 118 had at least one ancillary conflict. Five were late. Excluding all 118 would give 2,482/49,673 (5.00%). Keep legitimate purchase/receipt pairs and prevent operational dates from entering predictors.
- [Cleaning log](../outputs/tables/cleaning.csv) shows 261,831 exact geographic duplicates removed and 27 additional invalid rows dropped. The 738,305 surviving coordinate records give 19,019 prefix/state pairs. Medians reduce extremes and Haversine gives an approximate air distance. Eight orders have only partial coverage and 597 lack any distance. Neither a prefix nor a seller office identifies a warehouse.
- Of 20,103 linked products, 464 lack a category. One additional product has an untranslated category retained in Portuguese. Two lack physical measurements. At order level, 904 categories, 16 weights and 16 volumes are unknown. These fields remain missing for later fold-specific treatment.
- [Join audit](../outputs/tables/joins.csv) verifies all ten left joins. All 56,798 eligible lines matched product, seller and destination. Aggregation retained all 49,791 orders exactly once. One lacks a payment. In 178 matched cases summed payments differ from price plus freight by over BRL 0.01. No assumption that payment totals equal checkout price. These discrepancies do not change the label.
- [Tukey diagnostics](../outputs/tables/outliers.csv) flag 2,023 durations above 29.5 days and 3,917 high prices. Deleting flagged prices would reduce mean price from BRL 135.90 to BRL 93.75. A zero item-count IQR flags every multi-item order. Keep plausible extremes and investigate robust transformations within later folds.

## What the evidence suggests

1. **The positive class is uncommon.** The [duration and class charts](../outputs/figures/01_outcomes.png) show 47,304 on time and 2,487 late. Median receipt was 11 days after purchase, versus median promised lead of 25 days. The median paired difference was 13 days early. Among late orders the mean overrun was 10.84 days and maximum 181. Accuracy alone would reward ignoring positive cases. Compare AP, precision and recall later.
2. **Time matters.** [Monthly results](../outputs/tables/by_period.csv) show October 2017 at 4.18% late (187/4,475), November at 12.26% (892/7,274), December at 7.00% (383/5,475). Median duration rose from 10 to 13 days between October and November. Later cohorts are increasingly selected for short duration. The 31,776 orders with at least 96 full days before cutoff show 3.71% late versus 7.27% among the remaining 18,015. Calendar mix also changes, so this cannot isolate censoring. February 2018 is partial. Do not interpret the apparent decline as improvement.
3. **Differences by destination and category are descriptive.** [Group chart](../outputs/figures/03_groups.png) shows Rio de Janeiro state at 9.36% (621/6,633), São Paulo at 3.41% (687/20,137) and Minas Gerais at 2.41% (145/6,012). Furniture décor had 6.15% (215/3,495), compared with 3.73% for computers and accessories (113/3,027). The top ten by volume avoid ranking small groups by extreme rates. Group composition and service mix may differ.
4. **Distance and promise length should be read together.** Within 100 km the late share was 3.45% (297/8,611), versus 8.31% above 2,000 km (241/2,900). For distances above 2,000 km the [crossed analysis](../outputs/figures/05_interaction.png) gives 20.05% late for promises of 22–28 days (75/374), versus 6.50% for 29–65 days (162/2,492). The mix of purchases differs. This cannot show that changing a promise would improve service.
5. **Freight and distance overlap.** The [rank correlations](../outputs/tables/spearman.csv) of distance with delivery duration, promised time and freight were 0.525, 0.660 and 0.586. With binary lateness it was only 0.052. Freight above BRL 100 had 34/426 late (7.98%), versus 149/4,510 (3.30%) at BRL 10 or less. One-item baskets accounted for 44,799 orders. The 468 orders with four or more lines had 19 late arrivals. Do not infer a monotonic basket effect.
6. **Reviews provide hindsight only.** Among rated orders the mean was 2.31/5 for 2,411 late and 4.28/5 for 46,437 on time. Exclude all review information from predictive features. Selection, survey timing and other service failures may contribute to this difference.

All comparisons are exploratory. Wilson intervals ignore buyer, merchant and time dependence. Missing groups remain in the exported tables. There is no claim of statistical significance, causal effect, savings or predictive performance.

## Handoff and integrity

Validation purchase dates | Training rows after purge | Purged from mature candidate pool | Validation orders
---|---:|---:|---:
7 Jun – 29 Aug 2017 | 10,473 | 1,249 | 10,177
30 Aug – 20 Nov 2017 | 20,498 | 1,401 | 12,182
21 Nov 2017 – 11 Feb 2018 | 31,716 | 2,365 | 15,710

The folds expand over development dates. Purged counts are relative to the already globally screened population. They overlap across windows and should not be summed. No training record has receipt on or after its validation start. If operational reporting lag is known later, impose it before any fit. Validation near the end is disproportionately limited to observed deliveries. Include a longer-follow-up sensitivity comparison in Phase 3.

[Local processed files](../data/processed/) include development_eda.parquet for retrospective study, calendar_inputs.parquet for alignment and calendar fields only, membership.parquet for all IDs and dates, folds.parquet for training and validation indices, and split.json for frozen settings. Never fit directly from the EDA export. Drop the alignment key from model inputs. Month and weekday are the only currently enabled inputs. Richer features are conditional on evidence that they existed at checkout. Undated geography must not silently become a time-safe training lookup.

[Reproduction commands](../README.md) · [Statistical tables](../outputs/tables/) · [PNG and vector figures](../outputs/figures/) · [Independent checks](../tests/test_phase2.py). The notebook ran twice in fresh kernels. All 38 CSV and four Parquet hashes matched after rerun. Figures were inspected and monthly coverage revised for readability. HTML can be regenerated with `.venv\Scripts\python reports/export_part1.py`. Original and processed transaction data remain local. No model fit, holdout evaluation or application development occurred.

## Execution checks

Both fresh-kernel notebook runs exited successfully. All 12 code cells ran in sequence. An early exploratory heatmap render required explicit conversion from a nullable matrix to floating-point values. The corrected render passed. Windows emitted event-loop and local kernel transport warnings. The sandboxed full suite printed nine passes but returned a nonzero process exit. The full suite outside the sandbox passed nine tests in 17.93 seconds with exit 0. Independent checks recomputed each eligible order’s signed delay from raw calendar dates and reconciled item counts, price and freight using decimal arithmetic. Tests verified frozen membership, temporal separation, eligibility of each training label, export consistency and chart counts. No source CSV was modified.
