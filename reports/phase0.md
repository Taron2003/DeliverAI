# Phase 0 verification • 2026-12-20

Read the full master plan, original ML markdown and Design Thinking screenshot. Get-FileHash confirmed the stored copies match both originals. Initialized Git on main with git init -b main. No commit or remote publication. Git status excluded the virtual environment, source data, metadata, archive and local install.log.

Created .venv with python -m venv .venv using Python 3.12.4. Installed pandas numpy scikit-learn matplotlib seaborn jupyterlab ipykernel plotly streamlit joblib pytest with the environment's python -m pip install. Captured 121 package versions via python -m pip freeze. Network acquisition and Git initialization required permissions outside the default sandbox.

- python -m pip check reported no broken requirements. python -m jupyterlab --version returned 4.7.0.
- python src/data.py verified the [manifest](../data/manifest.json) against the archive and read-only CSVs. See [all counts](schema_audit.md). The verifier checks structure, not feature semantics or outcome values.
- python -m pytest -q checked snapshot consistency and executed Python and imports in a live kernel. The sandbox initially reported two passes followed by a Windows invalid-handle exit (-1073741816). During troubleshooting a missing Path import caused a failed kernel assertion and was corrected. Graceful kernel shutdown still gave an abnormal sandbox exit. Final run outside the sandbox passed both tests in 14.03 seconds with exit 0. The exact shutdown cause remains unresolved. No browser UI or second clean environment was tested.
- No analysis notebook, labels, split, EDA, training, survey or prototype. No final outcomes inspected. Review the [decision log](decisions.md) and confirm assignment and AI policy with the instructor.

Files include the root guides, ignore rules and requirements, both briefs, reports, source verifier, test, data notes and manifest. Empty .gitkeep files preserve data/raw, data/processed, notebooks, src, tests, app, reports, outputs/{figures,tables,models} and each of the eight numbered Design Thinking directories. Local-only data/metadata.json, data/olist.zip and the nine data/raw files are documented in data/README.md and the manifest.
