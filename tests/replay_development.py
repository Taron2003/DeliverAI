"""Audit only. Refit prespecified development pipelines in memory. Never write model artifacts."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.modeling import load_dev, build, NAMES, LOCAL, CUTOFF
from src.optimization import development, compare, GRID, M, T, L, fit, eligible, sha, ROOT
from src.predict import predict_orders


def replay():
    policy = json.loads((M/'lock.json').read_text())
    assert all(sha(ROOT/k)==v for k,v in policy['hashes'].items())
    x,meta,windows,_=load_dev()
    ref=pd.read_parquet(LOCAL/'validation_scores.parquet')
    with threadpool_limits(limits=1):
        for fold,(tr,va) in windows.items():
            assert meta.loc[tr,'actual_day'].max()<meta.loc[va,'day'].min()
            for name in NAMES:
                model=build(name).fit(x.loc[tr],meta.loc[tr,'late'])
                previous=ref[(ref.fold==fold)&(ref.model==name)].set_index('order_id')
                np.testing.assert_array_equal(model.predict_proba(x.loc[va])[:,1],previous.loc[va,'score'])
    print('All 15 baseline fits reproduce',len(ref),'validation scores exactly.',flush=True)
    X,labels,wins=development()
    assert list(X)==policy['features']
    cv=pd.read_csv(T/'cv.csv')
    for code in GRID:
        actual,pred,_=compare(code,X,labels,wins)
        original=pd.read_parquet(L/(code+'.parquet'))
        print(code, 'maximum difference',abs(pred.score-original.score).max(),flush=True)
        np.testing.assert_allclose(pred.score,original.score,rtol=0,atol=1e-14)
        np.testing.assert_array_equal(pred.score>=actual.threshold.iloc[0],original.score>=actual.threshold.iloc[0])
        for key in ['order_id','late','fold']:
            np.testing.assert_array_equal(pred[key],original[key])
        for k in ['ap','roc_auc','precision','recall','f1','accuracy','brier','threshold','train_n']:
            np.testing.assert_allclose(actual[k],cv.loc[cv.code==code,k],rtol=0,atol=1e-12)
    print('All 42 candidate fits reproduce',len(GRID)*len(pred),'validation scores within 1e-14.',flush=True)
    keys=eligible(labels,labels.index,CUTOFF,policy['maturity_days'])
    assert len(keys)==policy['train_n']
    refit,_=fit(policy['code'],X.loc[keys],labels.loc[keys,'late'])
    expected=refit.predict_proba(X)[:,1]
    result=predict_orders(X)
    np.testing.assert_array_equal(result.risk_score,expected)
    np.testing.assert_array_equal(result.alert,expected>=policy['threshold'])
    print('Independent development fit matches the saved pipeline on',len(expected),'rows. Maximum absolute difference',abs(result.risk_score-expected).max())


if __name__=='__main__':
    replay()

