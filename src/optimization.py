"""Phase 4a. Development-only chronological model comparison."""
from time import perf_counter
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.inspection import permutation_importance
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.metrics import (precision_recall_curve, confusion_matrix, average_precision_score,
                             roc_auc_score, brier_score_loss)
from threadpoolctl import threadpool_limits
from src.modeling import ROOT, OUT, TAB, FIG, ID, SEED, CUTOFF, load_dev, sha

T=TAB/'phase4'
F=FIG/'phase4'
L=OUT/'phase4'
M=ROOT/'outputs/models/deliverai_v1'
FEATURES=['promised_days','customer_state','weekday']
GAP=45
# (family, hyperparameters, balanced sample weights)
GRID={'prior':('Dummy',{},False)}
for a in (1,30):
    for bal in (False,True):
        GRID[f'lr{a}'+('w' if bal else '')]=('Logistic',dict(alpha=a,max_iter=1000),bal)
for depth,leaf in [(3,150),(6,80)]:
    GRID[f'tree{depth}']=('Tree',dict(max_depth=depth,min_samples_leaf=leaf),False)
for leaf,bal in [(40,False),(150,False),(150,True)]:
    GRID[f'rf{leaf}'+('w' if bal else '')]=('Forest',dict(n_estimators=80,min_samples_leaf=leaf,
                                                          max_depth=9,n_jobs=1),bal)
for depth,stages,bal in [(1,60,False),(2,60,False),(2,100,False),(2,60,True)]:
    GRID[f'gb{depth}_{stages}'+('w' if bal else '')]=('Boosting',dict(n_estimators=stages,max_depth=depth,
        learning_rate=.08,min_samples_leaf=75),bal)
TYPES={'Dummy':DummyClassifier,'Logistic':LogisticRegression,'Tree':DecisionTreeClassifier,
       'Forest':RandomForestClassifier,'Boosting':GradientBoostingClassifier}


def development():
    for folder in (T,F,L,M):
        folder.mkdir(exist_ok=True,parents=True)
    cal,meta,windows,_=load_dev()
    # Explicit projection, no direct use of the analytical frame as predictors.
    state=pd.read_parquet(OUT/'development_eda.parquet',columns=[ID,'customer_state']).set_index(ID)
    X=pd.concat([meta.promised_days,state.customer_state,cal.weekday],axis=1)
    assert list(X)==FEATURES and X.index.equals(meta.index) and not X.isna().any().any()
    assert X.promised_days.between(0,65).all()
    return X,meta,windows


def eligible(meta,keys,boundary,gap):
    d=meta.loc[keys]
    ok=(d.day<boundary-pd.Timedelta(days=gap)) & (d.actual_day<boundary)
    return d.index[ok]


def pipeline(code,features):
    family,params,_=GRID[code]
    num=[k for k in features if k=='promised_days']
    cat=[k for k in features if k not in num]
    prep=ColumnTransformer([
        ('lead',Pipeline([('median',SimpleImputer(strategy='median')),
                          ('scale',StandardScaler() if family=='Logistic' else 'passthrough')]),num),
        ('categories',Pipeline([('mode',SimpleImputer(strategy='most_frequent')),
                                ('onehot',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),cat)])
    return Pipeline([('prepare',prep),('estimator',TYPES[family](random_state=SEED,**params))])


def fit(code,X,y):
    model=pipeline(code,list(X))
    t=perf_counter()
    weights={'estimator__sample_weight':compute_sample_weight('balanced',y)} if GRID[code][2] else {}
    with threadpool_limits(limits=1):
        model.fit(X,y,**weights)
    return model,perf_counter()-t


def metrics(y,s,threshold):
    tn,fp,fn,tp=map(int,confusion_matrix(y,s>=threshold,labels=[0,1]).ravel())
    return dict(n=len(y),late=tp+fn,prevalence=float(np.mean(y)),alerts=tp+fp,
                tn=tn,fp=fp,fn=fn,tp=tp,accuracy=(tp+tn)/len(y),precision=tp/max(tp+fp,1),
                recall=tp/max(tp+fn,1),f1=2*tp/max(2*tp+fp+fn,1),
                ap=float(average_precision_score(y,s)) if tp+fn else None,
                roc_auc=float(roc_auc_score(y,s)) if 0<tp+fn<len(y) else None,
                brier=float(brier_score_loss(y,s)))


def choose_threshold(y,s):
    p,r,t=precision_recall_curve(y,s)
    f=2*p[:-1]*r[:-1]/np.maximum(p[:-1]+r[:-1],1e-15)
    return float(t[np.flatnonzero(f==f.max())[-1]])


def compare(code,X,meta,windows,gap=GAP,importance=False):
    frames,perm=[],[]
    for fold,(tr,va) in windows.items():
        start=meta.loc[va,'day'].min()
        tr=eligible(meta,tr,start,gap)
        assert not set(tr).intersection(va) and meta.loc[tr,'actual_day'].max()<start
        model,wall=fit(code,X.loc[tr],meta.loc[tr,'late'])
        s=model.predict_proba(X.loc[va])[:,1]
        train_ap=average_precision_score(meta.loc[tr,'late'],model.predict_proba(X.loc[tr])[:,1])
        frames.append(pd.DataFrame(dict(order_id=va,fold=fold,late=meta.loc[va,'late'].to_numpy(),score=s,
                                      train_n=len(tr),train_ap=train_ap,fit_s=wall)))
        if importance:
            result=permutation_importance(model,X.loc[va],meta.loc[va,'late'],scoring='average_precision',
                                          n_repeats=8,random_state=SEED,n_jobs=1)
            for field,drops in zip(X,result.importances):
                for i,value in enumerate(drops):
                    perm.append(dict(fold=fold,field=field,repeat=i,ap_drop=value))
    pred=pd.concat(frames,ignore_index=True)
    threshold=choose_threshold(pred.late,pred.score)
    rows=[]
    for fold,g in pred.groupby('fold'):
        row=metrics(g.late,g.score,threshold)
        row.update(fold=fold,train_n=g.train_n.iloc[0],train_ap=g.train_ap.iloc[0],fit_s=g.fit_s.iloc[0],
                   threshold=threshold,code=code,family=GRID[code][0],gap=gap)
        rows.append(row)
    return pd.DataFrame(rows),pred,pd.DataFrame(perm)


def search():
    if (M/'lock.json').exists():
        raise RuntimeError('Already locked. Use saved development results.')
    X,meta,windows=development()
    all_rows=[]
    for code in GRID:
        folds,pred,_=compare(code,X,meta,windows)
        pred.to_parquet(L/(code+'.parquet'),index=False)
        all_rows.append(folds)
    cv=pd.concat(all_rows,ignore_index=True)
    cv.to_csv(T/'cv.csv',index=False)
    summary=cv.groupby(['family','code'],sort=False).agg(
        ap=('ap','mean'),ap_sd=('ap','std'),ap_min=('ap','min'),auc=('roc_auc','mean'),
        auc_sd=('roc_auc','std'),precision=('precision','mean'),recall=('recall','mean'),
        f1=('f1','mean'),accuracy=('accuracy','mean'),brier=('brier','mean'),
        fit_s=('fit_s','mean'),threshold=('threshold','first')).reset_index()
    summary.to_csv(T/'search.csv',index=False)
    (T/'grid.json').write_text(json.dumps(GRID,indent=2))
    return summary


def diagnostics(code):
    if (M/'lock.json').exists():
        raise RuntimeError('Use the frozen validation diagnostics')
    X,meta,windows=development()
    rows=[]
    for label,fields,gap in [('selected',FEATURES,GAP),('no_gap',FEATURES,0),
                             ('no_eta',['customer_state','weekday'],GAP),
                             ('no_state',['promised_days','weekday'],GAP),
                             ('weekday_only',['weekday'],GAP)]:
        folds,pred,perm=compare(code,X[fields],meta,windows,gap,label=='selected')
        rows.append(folds.assign(variant=label))
        if label=='selected':
            stored=pd.read_parquet(L/(code+'.parquet'))
            np.testing.assert_array_equal(stored.score,pred.score)
            perm.to_csv(T/'permutation.csv',index=False)
            perm.groupby('field').ap_drop.agg(['mean','std']).to_csv(T/'importance.csv')
            curve=[]
            for t in np.unique(np.r_[np.linspace(0,1,101),folds.threshold.iloc[0]]):
                curve.append(dict(threshold=t,**metrics(pred.late,pred.score,t)))
            pd.DataFrame(curve).to_csv(T/'thresholds.csv',index=False)
    result=pd.concat(rows,ignore_index=True)
    result.to_csv(T/'sensitivity.csv',index=False)
    return result
