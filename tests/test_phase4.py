"""Check the archive and validation results without reopening raw test outcomes."""
import base64
import json
from xml.etree import ElementTree as ET
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score
from src.final_evaluation import LOCK, START, FINAL, ARTIFACT, evaluate_once
from src.optimization import T,M,F,L,ROOT,OUT,ID,GRID,sha,choose_threshold
from src.predict import predict_orders


def test_freeze_and_once():
    lock=json.loads(LOCK.read_text())
    manifest=json.loads((M/'manifest.json').read_text())
    stamp=json.loads(START.read_text())
    final=json.loads(FINAL.read_text())
    assert lock['locked_utc']<manifest['refit_utc']<stamp['started_utc']<final['completed_utc']
    assert sha(LOCK)==manifest['lock_sha256']==final['lock_sha256']
    assert sha(M/'manifest.json')==stamp['manifest']
    assert sha(ARTIFACT)==stamp['model']==manifest['pipeline_sha256']
    assert all(sha(ROOT/p)==v for p,v in lock['hashes'].items())
    for k in lock:
        assert manifest[k]==lock[k]
    with pytest.raises(RuntimeError,match='already initiated'):
        evaluate_once()


def test_private_score_digest():
    assert sha(L/'heldout_scores.parquet')==json.loads(FINAL.read_text())['scores_sha256']


def test_development_search():
    folds=pd.read_parquet(OUT/'folds.parquet')
    meta=pd.read_parquet(OUT/'development_eda.parquet',columns=[ID,'day','actual_day','late']).set_index(ID)
    cv=pd.read_csv(T/'cv.csv',float_precision='round_trip')
    assert len(cv)==42 and set(cv.code)==set(GRID)
    for code in GRID:
        o=pd.read_parquet(L/(code+'.parquet'))
        assert o.order_id.is_unique and len(o)==38069
        assert np.array_equal(o.late,meta.loc[o.order_id,'late'])
        threshold=choose_threshold(o.late,o.score)
        for f,g in o.groupby('fold'):
            assert set(g.order_id)==set(folds.loc[(folds.fold==f)&(folds.role=='validation'),ID])
            row=cv.loc[(cv.code==code)&(cv.fold==f)].iloc[0]
            assert threshold==row.threshold
            assert np.isclose(row.ap,average_precision_score(g.late,g.score))
            assert np.isclose(row.roc_auc,roc_auc_score(g.late,g.score))
            boundary=meta.loc[g.order_id,'day'].min()
            assert row.train_n==((meta.day<boundary-pd.Timedelta(days=45))&(meta.actual_day<boundary)).sum()
    assert cv.groupby('code').ap.mean().idxmax()==json.loads(LOCK.read_text())['code']
    perm=pd.read_csv(T/'permutation.csv')
    assert len(perm)==72 and perm.groupby(['field','fold']).size().eq(8).all()


def test_archive_arithmetic():
    final=json.loads(FINAL.read_text())
    m=final['locked']
    assert m['n']==sum(m[k] for k in ['tn','fp','fn','tp'])==final['eligibility']['observed']
    assert m['alerts']==m['fp']+m['tp'] and m['late']==m['fn']+m['tp']
    assert np.isclose(m['precision'],m['tp']/m['alerts'])
    assert np.isclose(m['recall'],m['tp']/m['late'])
    assert np.isclose(m['f1'],2*m['tp']/(m['alerts']+m['late']))
    assert np.isclose(final['prior']['ap'],m['prevalence'])
    errors=pd.read_csv(T/'errors.csv')
    assert all(m[r.kind.lower()]==r.n for r in errors.itertuples())
    cal=pd.read_csv(T/'calibration.csv')
    assert len(cal)==10 and cal.n.sum()==m['n']
    assert np.isclose(np.average(cal.observed,weights=cal.n),m['prevalence'])
    assert np.isclose(np.average(abs(cal.observed-cal.mean_score),weights=cal.n),final['ece'])
    groups=pd.read_csv(T/'groups.csv')
    assert groups.n.min()>=200 and groups.loc[groups.dimension=='period','n'].sum()==m['n']


def test_prediction_boundary():
    policy=json.loads(LOCK.read_text())
    X=pd.read_parquet(OUT/'development_eda.parquet',columns=policy['features']).head(30)
    p=predict_orders(X)
    assert np.array_equal(p.alert,p.risk_score>=policy['threshold'])
    assert p.risk_score.between(0,1).all()
    for bad in [X.assign(customer_state='XX'),X.assign(weekday=7),X.assign(promised_days=-1),
                X.assign(weekday=np.nan),X.assign(late=0),X.drop(columns='weekday')]:
        with pytest.raises(ValueError):
            predict_orders(bad)
    assert json.loads((M/'parity.json').read_text())=={'development_rows':49791,'max_absolute_error':0.0}


def test_final_notebook():
    nb=json.loads((ROOT/'notebooks/02_machine_learning.ipynb').read_text(encoding='utf8'))
    imgs=[base64.b64decode(o['data']['image/png']) for c in nb['cells'] for o in c.get('outputs',[])
          if 'image/png' in o.get('data',{})]
    assert len(imgs)==10 and set(imgs[5:])=={p.read_bytes() for p in F.glob('*.png')}
    for p in F.glob('*.svg'):
        ET.parse(p)
    assert all('evaluate_once(' not in ''.join(c['source']) for c in nb['cells'])
