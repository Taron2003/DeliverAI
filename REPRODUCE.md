# Reproduce the assessment

Extract to a short writable location. Open PowerShell in FINAL_SUBMISSION. Use a fresh working copy for reruns. Preserve the original archive. Tested with Windows x64 and Python 3.12.4. Use only a trusted copy of pipeline.joblib.

~~~powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
& $py -m pytest -q -rs
& $py -m streamlit run app/app.py --server.port 8517 --server.address 127.0.0.1
~~~

Open http://127.0.0.1:8517 and stop with Ctrl+C. Choose SP, 20 days and Friday, then Tuesday. Expect flagged then below threshold. With Chrome, Node and the playwright module resolvable, optionally run in another terminal from the same location.

~~~powershell
$env:DELIVERAI_PORT="8517"
$env:DELIVERAI_SHOTS="$env:TEMP\DeliverAI-check"
node tests/prototype.cjs
~~~

## Research replay

The app and development replay need no original CSVs. In the first terminal run the following to compare development predictions in memory. Keep default thread settings outside the script. Tiny floating-point differences can occur across libraries and processors.

~~~powershell
& $py tests/replay_development.py
~~~

Follow [source restoration](data/README.md) for the nine original CSVs before Part I. Activate the environment so the python3 kernel resolves locally. Check that the kernel uses this environment. Stop on any mismatch or failed command.

~~~powershell
$env:Path="$PWD\.venv\Scripts;$env:Path"
& $py src/data.py
& $py -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=480 notebooks/01_data_preprocessing_eda.ipynb
& $py -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=480 notebooks/02_machine_learning.ipynb
& $py -m pytest -q -rs
~~~

Part II uses archived comparisons and verifies development fits. Reruns may change execution metadata and timings. Three source tests skip without CSVs. One private score digest check remains unavailable in the distribution. Use the stored curves, confusion counts and final.json to check evaluation. Never remove the evaluation marker, rerun final evaluation or tune against the test period.
