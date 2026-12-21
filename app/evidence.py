"""Read the frozen local evidence. No training or holdout record access."""
from pathlib import Path
import hashlib
import json
import sys
from io import BytesIO

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.predict import MODEL, predict_orders

TABLES = ROOT / "outputs/tables/phase4"
DIGEST_FILE = ROOT / "reports/phase4_sha256.json"


def verified(path, digest=None):
    payload = path.read_bytes()
    expected = digest or json.loads(DIGEST_FILE.read_text())[path.relative_to(ROOT).as_posix()]
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError(f"Archived file changed: {path.name}")
    return payload


def manifest():
    return json.loads(verified(MODEL / "manifest.json"))


@st.cache_data(show_spinner=False)
def history(digest):
    path = ROOT / "data/processed/development_eda.parquet"
    df = pd.read_parquet(BytesIO(verified(path, digest)), columns=[
        "day", "late", "delivery_days", "category", "customer_state",
        "promised_days", "weekday"])
    df["category"] = df.category.fillna("Unclassified").str.replace("_", " ").str.capitalize()
    return df


def assess(state, weekday, lead):
    if state is None or weekday is None or lead is None or not lead.strip():
        raise ValueError("Complete all three checkout fields.")
    if not lead.strip().isascii() or not lead.strip().isdigit():
        raise ValueError("Enter the promised window in whole calendar days.")
    rule = manifest()["schema"]["promised_days"]
    digits = lead.strip().lstrip("0") or "0"
    if len(digits) > len(str(rule["max"])):
        raise ValueError(f"Enter a window from {rule['min']} to {rule['max']} days.")
    days = int(digits)
    if not rule["min"] <= days <= rule["max"]:
        raise ValueError(f"Enter a window from {rule['min']} to {rule['max']} days.")
    verified(MODEL / "pipeline.joblib")
    return predict_orders(pd.DataFrame([dict(customer_state=state, weekday=weekday,
                                              promised_days=days)])).iloc[0]


def table(name):
    return pd.read_csv(BytesIO(verified(TABLES / (name + ".csv"))))


def final():
    return json.loads(verified(TABLES / "final.json"))["locked"]

