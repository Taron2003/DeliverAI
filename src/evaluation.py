"""One fixed specification per model. No search, model persistence or test scoring."""
import json
from time import perf_counter
import platform
import sklearn
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             average_precision_score, roc_auc_score, confusion_matrix)
from threadpoolctl import threadpool_limits
from src.modeling import (NAMES, SEED, REFERENCE, TABLES, LOCAL, CUTOFF, HASHES,
                          build, estimators, sha, ROOT)

METRICS=['accuracy','precision','recall','f1','ap','roc_auc','fit_seconds']


def score(y,s):
    pred=s>=REFERENCE
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(n=len(y),positives=y.sum(),prevalence=y.mean(),
                accuracy=accuracy_score(y,pred),precision=precision_score(y,pred,zero_division=0),
                recall=recall_score(y,pred,zero_division=0),f1=f1_score(y,pred,zero_division=0),
                ap=average_precision_score(y,s),roc_auc=roc_auc_score(y,s),tn=tn,fp=fp,fn=fn,tp=tp,
                alerts=pred.sum(),max_score=s.max(),distinct_scores=np.unique(s).size)


def experiment(X,meta,windows):
    if list(X)!=['month','weekday'] or not X.index.equals(meta.index) or not (meta.actual_day<CUTOFF).all():
        raise ValueError('Unsupported features or population')
    rows,checks,predictions,follow=[],[],[],[]
    y=meta.late
    with threadpool_limits(limits=1):
        for fold,(tr,va) in windows.items():
            assert meta.loc[tr,'actual_day'].max()<meta.loc[va,'day'].min()
            train_x,train_y=X.loc[tr],y.loc[tr]
            for name in NAMES:
                pipe=build(name)
                t=perf_counter()
                pipe.fit(train_x,train_y)
                elapsed=perf_counter()-t
                prep=pipe.named_steps['prepare'].named_transformers_
                month=prep['month'].named_steps
                weekday=prep['weekday'].named_steps
                assert month['impute'].statistics_[0]==train_x.month.median()
                assert set(weekday['encode'].categories_[0])==set(train_x.weekday)
                if name=='Logistic regression':
                    assert month['scale'].n_samples_seen_==len(tr)
                checks.append(dict(fold=fold,model=name,fit_rows=len(tr),
                    month_median=month['impute'].statistics_[0],weekday_mode=weekday['impute'].statistics_[0],
                    columns=pipe.named_steps['classifier'].n_features_in_,scaled=name=='Logistic regression'))
                for role,keys in [('train',tr),('validation',va)]:
                    s=pipe.predict_proba(X.loc[keys])[:,1]
                    assert np.isfinite(s).all() and ((s>=0)&(s<=1)).all()
                    rows.append(dict(fold=fold,model=name,role=role,fit_seconds=elapsed,**score(y.loc[keys],s)))
                    if role=='validation':
                        predictions.append(pd.DataFrame(dict(order_id=keys,fold=fold,model=name,
                                                             late=y.loc[keys].to_numpy(),score=s)))
                        keep=(meta.loc[keys,'day']<CUTOFF-pd.Timedelta(days=96)).to_numpy()
                        extra=score(y.loc[keys].to_numpy()[keep],s[keep]) if keep.any() else dict(n=0)
                        follow.append(dict(fold=fold,model=name,**extra))
    scores=pd.DataFrame(rows)
    oof=pd.concat(predictions,ignore_index=True)
    assert not oof.duplicated(['order_id','model']).any()
    oof.to_parquet(LOCAL/'validation_scores.parquet',index=False)
    pd.DataFrame(checks).to_csv(TABLES/'preprocessing.csv',index=False)
    pd.DataFrame(follow).to_csv(TABLES/'followup96.csv',index=False)
    scores['ap_above_prevalence']=scores.ap-scores.prevalence
    scores.to_csv(TABLES/'fold_metrics.csv',index=False)
    v=scores[scores.role=='validation'].set_index(['model','fold'])
    t=scores[scores.role=='train'].set_index(['model','fold'])
    summary=v.groupby(level='model',sort=False)[METRICS+['ap_above_prevalence']].agg(['mean','std'])
    summary.columns=['_'.join(pair) for pair in summary.columns]
    summary=summary.loc[NAMES]
    summary.to_csv(TABLES/'comparison.csv')
    gaps=pd.DataFrame({metric+'_train_minus_validation':t[metric]-v[metric] for metric in ['ap','roc_auc','accuracy']})
    gaps['adjusted_ap_gap']=t.ap_above_prevalence-v.ap_above_prevalence
    gaps.to_csv(TABLES/'generalization.csv')
    v.groupby(level='model',sort=False)[['tn','fp','fn','tp']].sum().to_csv(TABLES/'confusion_totals.csv')
    monthly=oof.join(meta.day.dt.strftime('%Y-%m').rename('period'),on='order_id')
    monthly.groupby(['fold','period','model']).agg(orders=('late','size'),observed=('late','mean'),
                                                 mean_score=('score','mean')).to_csv(TABLES/'validation_months.csv')
    manifest=dict(seed=SEED,threshold_reference=REFERENCE,inputs=['month','weekday'],input_hashes=HASHES,
                  versions=dict(python=platform.python_version(),sklearn=sklearn.__version__,
                                numpy=np.__version__,pandas=pd.__version__),threads=1,
                  parameters={k:e.get_params() for k,e in estimators().items()},
                  source_hashes={k:sha(ROOT/'src'/k) for k in ['modeling.py','evaluation.py']},
                  predictions_sha256=sha(LOCAL/'validation_scores.parquet'))
    (TABLES/'run.json').write_text(json.dumps(manifest,indent=2))
    return scores,summary,oof,gaps
