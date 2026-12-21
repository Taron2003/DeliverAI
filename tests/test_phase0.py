"""Recheck the acquired snapshot and execute a real Python kernel without loading data."""
import os
import sys


from src.data import ROOT, audit


def test_snapshot():
    assert audit() == (ROOT / "reports/schema_audit.md").read_text(encoding="utf-8")


def test_kernel(tmp_path, monkeypatch):
    for key in ("JUPYTER_RUNTIME_DIR", "JUPYTER_CONFIG_DIR", "IPYTHONDIR", "MPLCONFIGDIR"):
        monkeypatch.setenv(key, str(tmp_path / key))
    from jupyter_client import KernelManager

    manager = KernelManager(kernel_name="python3")
    manager.start_kernel(cwd=str(tmp_path), env=os.environ.copy())
    try:
        client = manager.blocking_client()
        client.start_channels()
        try:
            client.wait_for_ready(timeout=90)
            code = f"""
import sys

from pathlib import Path
assert Path(sys.executable).resolve() == Path({sys.executable!r}).resolve()
import numpy, pandas, sklearn, matplotlib, seaborn, joblib, plotly, streamlit
assert 6 * 7 == 42
"""
            reply = client.execute(code, reply=True, timeout=150)
            assert reply["content"]["status"] == "ok", reply["content"]
        finally:
            client.stop_channels()
    finally:
        manager.shutdown_kernel(now=False)
