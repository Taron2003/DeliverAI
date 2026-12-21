# DeliverAI

[Academic deliverables, evidence and outstanding student work](reports/phase6.md)

**Predicting E-commerce Delivery Delays Using Machine Learning and Explainable Data Analytics**

Can order-confirmation information flag completed historical orders that will arrive after their promised calendar date? The intended users are operations and customer support teams. [Phase 5 prototype and screenshots](7.%20Prototype/README.md) are available. See [the final report](reports/phase4.md) and [completed notebook](notebooks/02_machine_learning.html). The one-time holdout evaluation is archived. The model is an academic demonstration with substantial false alerts and calibration limitations.

## Launch the prototype

With the trusted local data and model archive restored and the environment installed, run from the repository root.

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run app/app.py --server.port 8502
~~~

Open http://127.0.0.1:8502/ and use Ctrl+C to stop. See the [artifact checklist](7.%20Prototype/README.md). Git alone excludes the model and development data.

## Run locally

Windows PowerShell, Python 3.12.4, Git. From the repository root on a fresh checkout, create the environment and restore the pinned packages. The snapshot targets Windows and Python 3.12.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
~~~

Follow [data acquisition](data/README.md) to restore the original local CSVs if missing. Then run the structural audit, tests and JupyterLab.

~~~powershell
.\.venv\Scripts\python.exe src/data.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_phase0.py
.\.venv\Scripts\python.exe -m jupyterlab
~~~

Use the environment's Python 3 kernel. Tests compare the raw audit with the saved report and execute imports in a real kernel. No global kernel registration is required. The audit rewrites reports/schema_audit.md after integrity checks. Review changes before accepting a new snapshot.

## Review before proceeding

- [Requirements and assumptions](PROJECT_REQUIREMENTS.md) and [two checklists](reports/requirements_traceability.md)
- [Source headers and hashes](data/manifest.json) and [row and relationship checks](reports/schema_audit.md)
- [Feature timing, joins, target, split, maturity and AI contributions](reports/decisions.md)
- [Phase gates](DELIVERAI_CODEX_MASTER_PLAN.md) and [working rules](AGENTS.md)

The student must confirm AI policy and combined submission with the instructor. Keep survey and interview records private and separate from Olist. Empty directories reserve future work. See [Phase 1 findings, commands and remaining approvals](reports/phase1.md). Phase 5 approved. Phase 6 approved. Phase 7 technical audit complete. See FINAL_SUBMISSION/FINAL_AUDIT.md. See [Part I evidence and eligibility](reports/phase2.md).

## Reproduce Part I

Run these commands after restoring the original CSVs and running the Phase 1 screen if its outputs are absent. The executed notebook rebuilds processed records locally. Keep the pinned archive and split unchanged.

~~~powershell
$env:MPLCONFIGDIR = "$PWD/.venv/mpl-cache"
$env:JUPYTER_RUNTIME_DIR = "$PWD/.venv/jupyter-runtime"
$env:IPYTHONDIR = "$PWD/.venv/ipython"
.\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=360 notebooks/01_data_preprocessing_eda.ipynb
.\.venv\Scripts\python -m pytest -q tests/test_phase2.py
~~~

See [the notebook](notebooks/01_data_preprocessing_eda.ipynb), [data dictionary](reports/data_dictionary.md) and [findings](reports/phase2.md). The full suite additionally requires the archived Phase 3 and Phase 4 outputs. On a fresh checkout use tests/test_phase0.py for the initial setup check.



## Verify the completed Part II

Keep the original local data/processed, outputs/tables, outputs/figures and outputs/models directories. They are excluded from Git. A fresh checkout alone cannot recover the one-time evaluation. Preserve the entire workspace privately. Do not delete the model lock, execution marker or score archives. Never run a new final evaluation to recreate missing results.

~~~powershell
.\.venv\Scripts\python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=360 notebooks/02_machine_learning.ipynb
.\.venv\Scripts\python reports/export_part2.py
.\.venv\Scripts\python -m pytest -q
~~~

The notebook reads historical baselines and the frozen search, reproduces only the selected development validation fits and verifies archived metrics. Re-run individual development comparisons in memory with src.optimization.compare. The full original protocol and file index are in [Phase 4](reports/phase4.md). The inference function in src/predict.py accepts checkout features only and the archived model must remain unchanged. Use the environment pinned in requirements.txt. Never load an untrusted joblib file.


## Phase 7 review copy

[Assessment guide](FINAL_SUBMISSION/START_HERE.md) and [itemized audit](FINAL_SUBMISSION/FINAL_CHECKLIST.md) supersede earlier readiness notes. Preserve the original evaluation. Use development replay and archived test aggregates for verification. Raw sources and private test predictions remain local. The packaged app now handles a missing checksum register inside its error boundary. Academic approvals and personal work remain open. No submission has been made.
