"""One-off Phase 4 protocol. Notebook replays only saved outputs after lock."""
from datetime import datetime,timezone
import csv
import json
import platform
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import precision_recall_curve,roc_curve
from src.phase2 import ID, OUT, ROOT, RAW, BUY, ETA, ACT, END, CAP, STATES, parse, read
from src.optimization import (T,L,M,GRID,FEATURES,GAP,CUTOFF,sha,fit,development,
                              eligible,metrics,pipeline,SEED)
from src.predict import predict_orders

SCHEMA={'promised_days':dict(min=0,max=65,unit='calendar days from checkout to original ETA'),
        'customer_state':dict(values=sorted(STATES),unit='Brazilian destination state abbreviation'),
        'weekday':dict(min=0,max=6,unit='purchase day, Monday=0')}
LOCK=M/'lock.json'
ARTIFACT=M/'pipeline.joblib'
START=M/'holdout_started.json'
FINAL=T/'final.json'


def now():
    return datetime.now(timezone.utc).isoformat()


def create(path,obj):
    with path.open('x',encoding='utf8') as f:
        json.dump(obj,f,indent=2,allow_nan=False,default=str)


def freeze(code,reason):
    if LOCK.exists() or START.exists():
        raise RuntimeError('Model already locked')
    X,meta,_=development()
    keys=eligible(meta,meta.index,CUTOFF,GAP)
    summary=pd.read_csv(T/'search.csv',float_precision='round_trip').set_index('code')
    cutoff=float(summary.at[code,'threshold'])
    family,params,balanced=GRID[code]
    policy=dict(version='deliverai-1.0',locked_utc=now(),code=code,family=family,reason=reason,
        features=FEATURES,schema=SCHEMA,threshold=cutoff,decision='alert when score >= threshold',
        threshold_method='maximize pooled chronological validation F1, higher cutoff breaks ties',
        preprocess='median lead, standardize for logistic only, mode and one-hot state and weekday, ignore unseen',
        parameters=pipeline(code,FEATURES).named_steps['estimator'].get_params(),balanced=balanced,
        weights='inverse class frequency within training' if balanced else 'uniform',seed=SEED,
        maturity_days=GAP,train_n=len(keys),last_purchase=str(meta.loc[keys,'day'].max().date()),
        max_receipt=str(meta.loc[keys,'actual_day'].max().date()),
        training_prevalence=float(meta.loc[keys,'late'].mean()),
        split=json.loads((OUT/'split.json').read_text()),
        eligibility='Frozen holdout purchases, delivered, known ETA and receipt, receipt >= purchase, promise 0..65 days, receipt day <= 2018-08-31',
        metrics='accuracy, precision, recall, F1, AP, ROC AUC, Brier, confusion, 0.50 reference, constant training prior, decile calibration, groups n>=200',
        environment=dict(python=platform.python_version(),sklearn=sklearn.__version__,pandas=pd.__version__,
                         numpy=np.__version__,joblib=joblib.__version__),
        hashes={str(p.relative_to(ROOT)):sha(p) for p in [T/'search.csv',T/'cv.csv',T/'sensitivity.csv',
            T/'permutation.csv',L/(code+'.parquet'),OUT/'membership.parquet',OUT/'split.json',
            OUT/'development_eda.parquet',ROOT/'src/optimization.py',ROOT/'src/final_evaluation.py',
            ROOT/'src/predict.py',ROOT/'src/phase2.py']})
    create(LOCK,policy)
    return policy


def refit():
    if ARTIFACT.exists() or START.exists():
        raise RuntimeError('Refit already performed')
    policy=json.loads(LOCK.read_text())
    X,meta,_=development()
    keys=eligible(meta,meta.index,CUTOFF,policy['maturity_days'])
    assert len(keys)==policy['train_n'] and list(X)==policy['features']
    model,seconds=fit(policy['code'],X.loc[keys],meta.loc[keys,'late'])
    before=model.predict_proba(X)[:,1]
    joblib.dump(model,ARTIFACT,compress=3)
    manifest=dict(policy,refit_utc=now(),fit_seconds=seconds,pipeline_sha256=sha(ARTIFACT),
                  lock_sha256=sha(LOCK))
    create(M/'manifest.json',manifest)
    after=predict_orders(X)
    np.testing.assert_array_equal(before,after.risk_score)
    assert np.array_equal(before>=policy['threshold'],after.alert)
    est=model.named_steps['estimator']
    names=model.named_steps['prepare'].get_feature_names_out()
    values=est.coef_[0] if hasattr(est,'coef_') else getattr(est,'feature_importances_',np.zeros(len(names)))
    pd.DataFrame({'encoded_input':names,'value':values}).to_csv(T/'model_terms.csv',index=False)
    create(M/'parity.json',dict(development_rows=len(X),max_absolute_error=float(np.max(abs(before-after.risk_score)))))
    return manifest


def cohort(ids):
    rows=[]
    allowed=set(ids)
    with (RAW/'olist_orders_dataset.csv').open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f):
            if row[ID] in allowed:
                rows.append(row)
    o=pd.DataFrame(rows,dtype='string')
    assert len(o)==len(allowed) and o[ID].is_unique
    for col in [BUY,ACT,ETA]:
        o[col]=parse(o[col])
    o['day']=o[BUY].dt.normalize()
    o['weekday']=o.day.dt.day_of_week
    o['promised_days']=(o[ETA].dt.normalize()-o.day).dt.days
    o['receipt']=o[ACT].dt.normalize()
    o['delay']=(o.receipt-o[ETA].dt.normalize()).dt.days
    counts={'candidate':len(o)}
    for step,mask in [('delivered',o.order_status.eq('delivered')),('dates',o[ETA].notna() & o[ACT].notna()),
                      ('chronology',o[ACT]>=o[BUY]),('supported',o.promised_days.between(0,CAP)),
                      ('observed',o.receipt<=END)]:
        o=o.loc[mask.reindex(o.index).fillna(False)].copy()
        counts[step]=len(o)
    o['late']=(o.delay>0).astype(int)
    customers=read('customers',['customer_id','customer_state'])
    o=o.merge(customers,on='customer_id',how='left',validate='one_to_one')
    o['customer_state']=o.customer_state.str.strip().str.upper()
    # Category is for retrospective group reporting only.
    items=read('order_items',[ID,'product_id'])
    cat='product_category_name'
    p=read('products',['product_id',cat])
    p[cat]=p[cat].str.strip().str.lower().replace('',pd.NA)
    p=p.merge(read('translation'),on=cat,how='left',validate='many_to_one')
    p['category']=p.product_category_name_english.fillna(p[cat])
    items=items.loc[items[ID].isin(o[ID])].merge(p,on='product_id',how='left',validate='many_to_one')
    freq=items.groupby([ID,'category']).size().rename('n').reset_index()
    dominant=freq.sort_values(['n','category'],ascending=[False,True]).drop_duplicates(ID)
    o=o.merge(dominant[[ID,'category']],on=ID,how='left',validate='one_to_one').set_index(ID)
    assert o.index.is_unique and len(o)==counts['observed']
    return o,counts


def summarize(o,threshold,prior):
    y,s=o.late,o.score
    result=dict(locked=metrics(y,s,threshold),reference=metrics(y,s,.5),
                prior=metrics(y,np.full(len(y),prior),.5),mean_score=float(s.mean()))
    fp,tp,_=roc_curve(y,s)
    p,r,_=precision_recall_curve(y,s)
    outputs={'roc':pd.DataFrame(dict(fpr=fp,tpr=tp)),'pr':pd.DataFrame(dict(precision=p,recall=r))}
    # Equal frequency as far as tied scores allow.
    bins=pd.qcut(s,10,duplicates='drop')
    cal=o.groupby(bins,observed=True).agg(n=('late','size'),mean_score=('score','mean'),
        observed=('late','mean'),low=('score','min'),high=('score','max')).reset_index(drop=True)
    outputs['calibration']=cal
    result['ece']=float(((cal.mean_score-cal.observed).abs()*cal.n).sum()/len(o))
    groups=[]
    o=o.assign(period=o.day.dt.strftime('%Y-%m'))
    for key in ['customer_state','category','period']:
        for group,d in o.groupby(key,dropna=False):
            if len(d)>=200 and pd.notna(group):
                groups.append(dict(dimension=key,group=group,**metrics(d.late,d.score,threshold)))
    outputs['groups']=pd.DataFrame(groups)
    kind=np.select([(s>=threshold)&(y==1),(s>=threshold)&(y==0),(s<threshold)&(y==1)],
                   ['TP','FP','FN'],default='TN')
    outputs['errors']=o.groupby(kind).agg(n=('late','size'),mean_score=('score','mean'),
        median_promise=('promised_days','median'),median_signed_delay=('delay','median'),
        p90_signed_delay=('delay',lambda x:x.quantile(.9))).rename_axis('kind').reset_index()
    return result,outputs


def evaluate_once():
    if START.exists() or FINAL.exists():
        raise RuntimeError('Holdout evaluation already initiated. Read the archived results.')
    manifest=json.loads((M/'manifest.json').read_text())
    assert sha(LOCK)==manifest['lock_sha256'] and sha(ARTIFACT)==manifest['pipeline_sha256']
    assert all(sha(ROOT/k)==v for k,v in manifest['hashes'].items())
    assert json.loads((M/'parity.json').read_text())['max_absolute_error']==0
    members=pd.read_parquet(OUT/'membership.parquet')
    test=members[members.partition.eq('holdout')].set_index(ID)
    assert test.day.min()==CUTOFF and len(test)==24764
    create(START,dict(started_utc=now(),model=sha(ARTIFACT),manifest=sha(M/'manifest.json')))
    o,counts=cohort(test.index)
    assert o.day.equals(test.loc[o.index,'day'])
    pred=predict_orders(o[manifest['features']])
    o['score']=pred.risk_score
    o[['late','score']].to_parquet(L/'heldout_scores.parquet')
    result,tables=summarize(o,manifest['threshold'],manifest['training_prevalence'])
    for key,df in tables.items():
        df.to_csv(T/(key+'.csv'),index=False)
    result.update(eligibility=counts,completed_utc=now(),lock_sha256=sha(LOCK),
                  scores_sha256=sha(L/'heldout_scores.parquet'))
    create(FINAL,result)
    return result

