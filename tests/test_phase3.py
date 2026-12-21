"""Verify the fixed baselines without evaluating test outcomes."""
import base64
import json
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score
from src.modeling import (load_dev, build, NAMES, TABLES, FIGURES, LOCAL, ROOT,
                          CUTOFF, calendar_cycle, sha)
from src.evaluation import experiment, METRICS


@pytest.fixture(scope='module')
def population():
    return load_dev()


def test_input_gate_and_ordering(population):
    X,meta,windows,balance=population
    assert list(X)==['month','weekday']
    audit=pd.read_csv(TABLES/'leakage_audit.csv')
    assert len(audit)==27 and set(audit.loc[audit.use_in_fit,'field'])==set(X)
    assert (meta.actual_day<CUTOFF).all()
    assert balance.query("role=='validation'").positives.sum()==2026
    for tr,va in windows.values():
        assert meta.loc[tr,'actual_day'].max()<meta.loc[va,'day'].min()
    with pytest.raises(ValueError):
        experiment(X.assign(late=meta.late),meta,windows)


def test_training_only_transforms(population):
    X,m,w,_=population
    keys=w[1][0]
    d=X.loc[keys]
    p=build('Logistic regression').named_steps['prepare']
    a=p.fit_transform(d)
    assert a.shape==(len(d),9)
    mean=p.named_transformers_['month'].named_steps['scale'].mean_.copy()
    np.testing.assert_allclose(mean,calendar_cycle(d[['month']].to_numpy()).mean(axis=0))
    assert not np.allclose(mean,calendar_cycle(X[['month']].to_numpy()).mean(axis=0))
    # Isolated transform boundary checks, never used as observations.
    edge=pd.DataFrame({'month':[np.nan,12.0],'weekday':[np.nan,99.0]})
    result=p.transform(edge)
    assert np.isfinite(result).all() and not result[1,2:].any()
    np.testing.assert_array_equal(mean,p.named_transformers_['month'].named_steps['scale'].mean_)


def test_validation_metrics_and_splits(population):
    X,m,w,b=population
    pred=pd.read_parquet(LOCAL/'validation_scores.parquet')
    assert len(pred)==5*38069 and not pred.duplicated(['model','order_id']).any()
    scores=pd.read_csv(TABLES/'fold_metrics.csv')
    assert len(scores)==30 and scores.fit_seconds.gt(0).all()
    v=scores.query("role=='validation'").set_index(['model','fold'])
    assert set(pred.model)==set(NAMES)
    for (model,fold),group in pred.groupby(['model','fold']):
        assert set(group.order_id)==set(w[fold][1])
        y=m.loc[group.order_id,'late'].to_numpy()
        np.testing.assert_array_equal(y,group.late)
        s=group.score.to_numpy()
        assert np.isfinite(s).all() and ((s>=0)&(s<=1)).all()
        row=v.loc[(model,fold)]
        alert=s>=.5
        counts=np.bincount(2*y+alert.astype(int),minlength=4)
        np.testing.assert_array_equal(counts,row[['tn','fp','fn','tp']])
        tn,fp,fn,tp=counts
        expected=[(tp+tn)/len(y),tp/max(tp+fp,1),tp/(tp+fn),2*tp/max(2*tp+fp+fn,1),
                  average_precision_score(y,s),roc_auc_score(y,s)]
        np.testing.assert_allclose(expected,row[METRICS[:-1]].to_numpy(dtype=float))
        if model=='Dummy':
            assert np.allclose(s,m.loc[w[fold][0],'late'].mean())
            assert np.isclose(row.ap,y.mean()) and np.isclose(row.roc_auc,.5)
    summary=pd.read_csv(TABLES/'comparison.csv',index_col=0)
    for name in NAMES:
        for metric in METRICS:
            values=v.xs(name,level='model')[metric]
            assert np.isclose(summary.loc[name,metric+'_mean'],values.mean())
            assert np.isclose(summary.loc[name,metric+'_std'],values.std(ddof=1))


def test_maturity_and_exports():
    sensitivity=pd.read_csv(TABLES/'followup96.csv')
    for fold,n in enumerate([10177,9877,0],1):
        rows=sensitivity.loc[sensitivity.fold==fold]
        assert len(rows)==5 and rows.n.eq(n).all()
        if n==0:
            assert rows.ap.isna().all()
    run=json.loads((TABLES/'run.json').read_text())
    assert run['predictions_sha256']==sha(LOCAL/'validation_scores.parquet')
    assert run['seed']==42 and run['threshold_reference']==.5
    for file,digest in run['source_hashes'].items():
        assert sha(ROOT/'src'/file)==digest
    notebook=json.loads((ROOT/'notebooks/02_machine_learning.ipynb').read_text(encoding='utf8'))
    cells=[c for c in notebook['cells'] if c['cell_type']=='code']
    assert [c['execution_count'] for c in cells]==list(range(1,len(cells)+1))
    outputs=[o for c in cells for o in c['outputs']]
    assert not any(o['output_type']=='error' for o in outputs)
    images=[base64.b64decode(o['data']['image/png']) for o in outputs if 'image/png' in o.get('data',{})]
    assert len(images)==10  # five archived baselines followed by five Phase 4 figures
    for path,im in zip(sorted(FIGURES.glob('*.png')),images[:5],strict=True):
        assert path.read_bytes()==im
        ET.parse(path.with_suffix('.svg'))


