# DeliverAI review desk

Run from the project root with the trusted local archive. For a fresh Windows environment, install Python 3.12.4 and run the first two commands once. In the existing workspace use only the last command.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/app.py --server.port 8502
~~~

Open http://127.0.0.1:8502/ and stop with Ctrl+C. The server binds to loopback. Keep the repository layout. A source checkout alone omits local artifacts. Restore these from the trusted project archive without retraining or reopening the holdout.

- data/processed/development_eda.parquet
- outputs/models/deliverai_v1/manifest.json and pipeline.joblib
- outputs/tables/phase4/ with final.json, search.csv, importance.csv, roc.csv and pr.csv
- reports/phase4_sha256.json and src/predict.py

Only load the original trusted joblib. Checksums detect accidental changes against this local archive. If a view fails, check the files and pinned versions, restart and reload. Never replace an unavailable score with an estimate.

## Demonstration

[Overview](screenshots/overview.png) · [Assessment](screenshots/assessment.png) · [Analytics](screenshots/model.png) · [Methodology](screenshots/methodology.png) · [Mobile overview](screenshots/mobile.png) · [Mobile assessment](screenshots/mobile-order.png) · [Mobile analytics](screenshots/mobile-model.png)

1. The default 2017 cohort has 43,335 completed orders and 2,413 delays. Switch to Late rate, inspect November and try All dates. The 49,791 development rows include partially observed periods. Select RJ and Bed bath table for 775 orders, 96 late. Reset restores 2017. Navigation starts a fresh view.
2. Assess two combinations observed in development. Choose SP, Friday and 20 calendar days for a flagged score of 0.047150. Tuesday with the other fields unchanged yields 0.039552, below threshold. The full rule is score ≥ 0.04068013550187844. Inputs refer to original checkout values. Submit again after editing. The score ranks risk and cannot confirm delivery status.
3. Compare holdout confusion counts with the 14 development configurations. Inspect the precision–recall curve and validation permutation importance. Read Methodology before considering any action.

## Verification and evidence

Run .venv/Scripts/python.exe -m pytest -q at the root. tests/test_phase5.py checks Streamlit screens, filters, missing and invalid values, artifact failure and agreement with direct pipeline inference. The earlier Phase 4 parity record covers 49,791 development rows. Phase 5 uses the same prediction function. No model fitting or new holdout evaluation is needed.

Optional screenshot check with Chrome and Node plus Playwright available to Node via NODE_PATH or local installation. Run node tests/prototype.cjs against port 8502 to refresh screenshots. It checks navigation, filters, visible reset state, errors, decisions and horizontal overflow on selected desktop and mobile surfaces. Screenshots are viewport captures.

The prototype is local and single-order only. Never enter identifying details. It stores no order history and sends no alerts. Geographic disparities, false alerts and underestimation prevent operational use. Operator feedback is still missing. With consent, ask staff to interpret both examples, identify a safe action and explain a false alert. Record actual observations separately from academic data. No feedback is claimed.

[Design rationale](DESIGN.md) · [Model report](../reports/phase4.md) · [Decisions](../reports/decisions.md)

## Phase 5 test record

- Final Python run passed 31 tests in 64.71 seconds. One existing pandas float_precision warning remains. The first full run caught a pending prototype guide link. The completed guide resolved it.
- Chrome exercised all four routes, filters, reset, missing fields, a 66-day rejection and both decisions above. Browser checks passed at 1440 and 390 pixels. A separate 320-pixel check confirmed that the navigation, four links, main content and summary fit after adding two-column navigation. Seven viewport screenshots are included.
- All 29 checksums in reports/phase4_sha256.json matched. The locked pipeline and experimental outputs were unchanged.
- The sandboxed server could not be reached by external Chrome. The verified loopback server used port 8502. Browser review revealed stripped inline graphics and stale displayed selections after Reset. Embedded local image data and explicit widget resets resolved these issues.
- Automated design review returned GATE: FAIL 22 (round 1 of 3). Examples include an expected .wrap container, KPI type scale and Plotly's off-screen measurement SVG. Impeccable also flagged tight padding. We retained Streamlit layout, prominent figures and Plotly internals. The gate remains unresolved. These checks and screenshot review do not certify accessibility or usability.

## Focused final review

Impeccable Doctor reports zero findings after the schema update and project-level Codex hook installation. Reload the project and check hook trust via /hooks. The local consent file is excluded from Git.

The full suite passed 31 tests with one existing pandas warning. AppTest rendered both dashboard charts for all six periods and returned an empty-state message for the early Acre filter with Bed bath table selected. Chrome verified visible focus for navigation and the three named filters. The automated browser test now checks those controls and intermediate viewport widths. The review included no new training or test-set evaluation.

[Design Taste final output](design-review.txt) records 21 open findings and nine warnings. No waivers were applied. The detector still flags generated Streamlit focus rules and label markup. The tested filters have visible labels and accessible names. The other findings concern repeated dropdown actions, marketing layout and motion conventions, figure scale and Plotly measurement geometry. We kept the existing dashboard layout and avoided promotional effects. These checks do not establish screen reader support, physical device compatibility or WCAG conformance.
