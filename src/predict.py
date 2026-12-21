"""Inference on confirmed order inputs using the trusted local Phase 4 export."""
from pathlib import Path
from functools import lru_cache
import hashlib
import json
import joblib
import numpy as np
import pandas as pd

MODEL=Path(__file__).resolve().parents[1]/'outputs/models/deliverai_v1'


@lru_cache(maxsize=1)
def load_pipeline():
    # Only open the trusted locally generated artifact. Joblib may execute code.
    manifest=json.loads((MODEL/'manifest.json').read_text())
    binary=MODEL/'pipeline.joblib'
    if hashlib.sha256(binary.read_bytes()).hexdigest()!=manifest['pipeline_sha256']:
        raise ValueError('Unexpected model file')
    return joblib.load(binary),manifest


def predict_orders(frame):
    """Return an uncalibrated risk score and the frozen alert decision per row."""
    model,manifest=load_pipeline()
    fields=manifest['features']
    if not isinstance(frame,pd.DataFrame) or frame.empty or not frame.columns.is_unique or set(frame)!=set(fields):
        raise ValueError(f'Provide only these fields: {fields}')
    x=frame[fields].copy()
    for c in fields:
        rule=manifest['schema'][c]
        if 'values' in rule:
            if not x[c].isin(rule['values']).all():
                raise ValueError('Unsupported destination state')
        else:
            if not pd.api.types.is_numeric_dtype(x[c]) or pd.api.types.is_bool_dtype(x[c]):
                raise ValueError(f'{c} must be numeric')
            if x[c].isna().any() or not (x[c].between(rule['min'],rule['max']) & x[c].mod(1).eq(0)).all():
                raise ValueError(f'Invalid calendar value for {c}')
    score=model.predict_proba(x)[:,1]
    return pd.DataFrame({'risk_score':score,'alert':score>=manifest['threshold'],
                         'version':manifest['version']},index=frame.index)
