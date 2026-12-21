# DeliverAI product requirements

**Proposed decision.** Help an operations specialist decide whether to verify an order’s original delivery promise before dispatch. Staff remain responsible for checking records and acting. The shopper is affected by that decision. No one has validated this workflow yet.

## User stories and acceptance tests

ID | Priority and user need | Evidence or assumption | Future acceptance test
---|---|---|---
R1 | Must — staff enter one order using confirmation-time details | C1 and academic leakage controls. Actual fields conditional | Reject impossible values and downstream fields. Use the same approved schema as training.
R2 | Must — staff distinguish elevated risk from confirmed late delivery | I3, N5, M1 and survey Q9 hypothesis | Show risk score, locked threshold and model version. Do not present a probability without calibration. No delivery status claim.
R3 | Must — staff can check the reference promise and decline to act | D5 and D8. Authority remains unknown | Present original promise only if verified, a check-records prompt and uncertainty. Send nothing.
R4 | Must — analyst can review historical scope | P1, P2 and academic requirements | Show measured cohort, time window, exclusions and group sizes. Distinguish development and held-out evidence.
R5 | Must — evaluator can audit predictions | ML §§5.5–5.8 | Verify notebook and app agreement, comparison table, confusion counts and limitations. Missing artifact disables scoring.
R6 | Must — no participant or personal data in prediction flow | Research separation and privacy | Reject identifiers, omit review input, avoid persistent order storage. No retraining during requests.
R7 | Should — analyst can inspect drivers | Operator question about useful evidence, unvalidated | Use validated attribution only. Label global versus individual evidence and avoid causal language.
R8 | Could — supervisor reviews multiple cases | Capacity unknown | Defer until core parity, approved workflow and safe CSV handling are established.

**Outside scope.** Live tracking, automatic customer warnings, dispatch changes, refunds, seller penalties, claims of savings and product-quality predictions. Reviews help identify boundaries only.

## Concept walkthrough

Illustrative flow, no prediction generated. A staff member enters permitted order facts. The application validates them and would call a locked local pipeline. A flagged result would invite verification of the promise and information source. An unflagged result would still acknowledge missed delays. Without a verified pipeline the application must withhold the result.

Page | Necessary content | Failure to prevent
---|---|---
Overview | Historical cohort and trends | Presenting historical estimates as live KPIs
Predict order | Validated inputs, score, flag and caveat | Mistaking a warning for carrier confirmation
Model analytics | Validation comparison, locked evaluation and errors | Optimizing on test results
About | Sources, timing assumptions, ethics and limits | Overgeneralizing to new markets or incomplete orders

## How to decide whether to keep the concept

- Scientific check — compare average precision against the dummy model across chronological folds, then consider error tradeoffs, stability and runtime. No required improvement has been observed or assumed.
- Functional check — all agreed parity cases must match the saved pipeline, including unknown categories and missing optional inputs. Invalid orders must fail safely.
- Human check — record whether each operator can distinguish a flag from a confirmed delay, identify a permitted action and describe the cost of a false alarm. A misconception warrants revision. Without operators, report this as unvalidated.
- Decision rule — if staff cannot intervene before dispatch, narrow the product to historical analysis. If false alarms overwhelm available review capacity, revisit the threshold on development data before lock. Do not tune using test feedback.

[Research register](../1.%20Research/Evidence.md) and [review codes](../1.%20Research/review-notes.md). Phase 5 implements R1 through R7. See [prototype checks](../7.%20Prototype/README.md). R8 remains deferred. The original walkthrough and criteria above describe the concept before implementation.
