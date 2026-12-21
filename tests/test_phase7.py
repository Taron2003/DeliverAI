"""Independent checks on aggregate metrics, feature timing and failure states."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

from src.optimization import ROOT, M, T, OUT, FEATURES, GAP, development, eligible, sha
from src.predict import load_pipeline

sys.path.insert(0, str(ROOT/'app'))
import evidence
from streamlit.testing.v1 import AppTest


def test_holdout_aggregates_only():
    h=json.loads((T/'final.json').read_text())['locked']
    pr=pd.read_csv(T/'pr.csv')
    roc=pd.read_csv(T/'roc.csv')
    assert np.all(np.diff(pr.recall)<=0) and np.all(np.diff(roc.fpr)>=0)
    assert -np.dot(np.diff(pr.recall),pr.precision.to_numpy()[:-1])==pytest.approx(h['ap'],abs=1e-12)
    assert np.trapezoid(roc.tpr,roc.fpr)==pytest.approx(h['roc_auc'],abs=1e-12)
    periods=pd.read_csv(T/'groups.csv').query("dimension=='period'")
    for key in ['n','tp','fp','tn','fn','late','alerts']:
        assert periods[key].sum()==h[key]
    assert np.average(periods.brier,weights=periods.n)==pytest.approx(h['brier'],abs=1e-12)


def test_inputs_and_cutoffs():
    model,policy=load_pipeline()
    assert list(model.feature_names_in_)==FEATURES==policy['features']==['promised_days','customer_state','weekday']
    assert GAP==policy['maturity_days']==45
    X,labels,windows=development()
    for fold,(tr,va) in windows.items():
        start=labels.loc[va,'day'].min()
        ids=eligible(labels,tr,start,GAP)
        assert (labels.loc[ids,'actual_day']<start).all()
        assert (start-labels.loc[ids,'day']).dt.days.min()>45
        assert len(ids)==[6728,15908,27225][fold-1]
    assert set(X.customer_state)<=set(policy['schema']['customer_state']['values'])
    assert X.weekday.eq(labels.day.dt.day_of_week).all()
    assert sha(M/'pipeline.joblib')==policy['pipeline_sha256']


def test_ui_when_register_missing(monkeypatch,tmp_path):
    monkeypatch.setattr(evidence,'DIGEST_FILE',tmp_path/'missing.json')
    app=AppTest.from_file(str(ROOT/'app/app.py'),default_timeout=40)
    app.query_params['page']='Assess order'
    app.run()
    assert not app.exception and app.error and not app.button


def test_no_results_and_reset():
    app=AppTest.from_file(str(ROOT/'app/app.py'),default_timeout=40).run()
    app.selectbox[0].select('2016 (partial)')
    app.selectbox[1].select('AC')
    app.selectbox[2].select('Bed bath table').run()
    assert app.info and not app.get('plotly_chart')
    app.button[0].click().run()
    assert len(app.get('plotly_chart'))==2 and not app.error


def test_corrupt_binary(monkeypatch,tmp_path):
    file=tmp_path/'pipeline.joblib'
    file.write_bytes(b'invalid archive')
    monkeypatch.setattr(evidence,'MODEL',tmp_path)
    monkeypatch.setattr(evidence,'manifest',lambda:load_pipeline()[1])
    monkeypatch.setattr(evidence,'ROOT',tmp_path)
    register=tmp_path/'checks.json'
    register.write_text(json.dumps({'pipeline.joblib':load_pipeline()[1]['pipeline_sha256']}))
    monkeypatch.setattr(evidence,'DIGEST_FILE',register)
    with pytest.raises(ValueError,match='Archived file changed'):
        evidence.assess('SP',4,'20')

