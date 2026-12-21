"""Phase 3 only. Use the frozen calendar export and development labels."""
import hashlib
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.phase2 import ROOT, OUT, TAB, FIG, ID
from src.catalog import FIELDS

TABLES = TAB/'phase3'
FIGURES = FIG/'phase3'
LOCAL = OUT/'phase3'
SEED = 42
REFERENCE = .5
CUTOFF = pd.Timestamp('2018-02-12')
HASHES = {
    'calendar_inputs':'a3e368b4c016ad7700cc27fa92790df0c3531d706fcd6034ee3c31e9bed8d59b',
    'development_eda':'e7f32f72384ffb501718cba3d0b35e66aba2d88ea13d5c313ef72d0f4febbbc1',
    'folds':'798c2b1668becfd5919cce4e3db8409b5568c0d02a9fc1845f2ac813b7bf8243',
    'membership':'13caea51480756a92f507603d098041c5cb4b618c1728d46b9bd9a51fd8b30eb'}
NAMES = ['Dummy','Logistic regression','Decision tree','Random forest','Gradient boosting']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_dev():
    for path in (TABLES,FIGURES,LOCAL):
        path.mkdir(exist_ok=True,parents=True)
    for name,expected in HASHES.items():
        if sha(OUT/(name+'.parquet')) != expected:
            raise ValueError(f'Phase 2 snapshot changed: {name}')
    policy=json.loads((OUT/'split.json').read_text())
    assert pd.Timestamp(policy['test_start'])==CUTOFF and policy['seed']==SEED
    members=pd.read_parquet(OUT/'membership.parquet')
    assert set(members)=={ID,'day','partition'} and members[ID].is_unique
    assert hashlib.sha256(members.to_csv(index=False,lineterminator='\n').encode()).hexdigest()==policy['membership_hash']
    assert members.loc[members.partition.eq('holdout'),'day'].min()==CUTOFF
    allowed=members.loc[members.partition.eq('development')].set_index(ID)
    meta=pd.read_parquet(OUT/'development_eda.parquet',
                         columns=[ID,'day','actual_day','promised_days','late']).set_index(ID)
    assert meta.index.is_unique and len(meta)==49791 and meta.index.isin(allowed.index).all()
    assert meta.day.equals(allowed.loc[meta.index,'day'])
    assert (meta.day<=meta.actual_day).all() and (meta.actual_day<CUTOFF).all()
    assert ((meta.actual_day-meta.day).dt.days>meta.promised_days).eq(meta.late).all()
    X=pd.read_parquet(OUT/'calendar_inputs.parquet').set_index(ID)
    assert X.index.equals(meta.index) and list(X)==['month','weekday']
    assert X.month.eq(meta.day.dt.month).all() and X.weekday.eq(meta.day.dt.day_of_week).all()
    assert meta.late.sum()==2487 and meta.late.isin([0,1]).all()
    fields=pd.read_csv(TAB/'feature_dictionary.csv')
    assert dict(zip(fields.field,fields.availability))=={k:v[0] for k,v in FIELDS.items()}
    fields['use_in_fit']=fields.availability.eq('calendar')
    assert fields.loc[fields.use_in_fit,'field'].tolist()==list(X)
    fields.to_csv(TABLES/'leakage_audit.csv',index=False)
    indices=pd.read_parquet(OUT/'folds.parquet')
    assert not indices.duplicated(['fold',ID]).any()
    assert indices[ID].isin(meta.index).all()
    assert set(indices.role)=={'train','validation'} and set(indices.fold)=={1,2,3}
    windows,rows={},[]
    previous,seen=set(),set()
    for f in pd.read_csv(TAB/'fold_summary.csv',parse_dates=['validation_start','exclusive_end']).itertuples():
        subset=indices[indices.fold==f.fold]
        train=subset.loc[subset.role.eq('train'),ID].to_list()
        val=subset.loc[subset.role.eq('validation'),ID].to_list()
        assert previous<set(train) and not seen.intersection(val)
        assert set(train)==set(meta.index[(meta.day<f.validation_start)&(meta.actual_day<f.validation_start)])
        assert set(val)==set(meta.index[(meta.day>=f.validation_start)&(meta.day<f.exclusive_end)])
        assert len(train)==f.train and len(val)==f.validation
        assert meta.loc[train,'actual_day'].max()<meta.loc[val,'day'].min()
        previous=set(train)
        seen.update(val)
        windows[f.fold]=(train,val)
        for role,keys in [('train',train),('validation',val)]:
            m=meta.loc[keys]
            assert m.late.nunique()==2
            rows.append(dict(fold=f.fold,role=role,first=m.day.min(),last=m.day.max(),
                orders=len(keys),positives=m.late.sum(),prevalence=m.late.mean(),
                unique_patterns=len(X.loc[keys].drop_duplicates()),
                unseen_month_rows=(~X.loc[keys,'month'].isin(X.loc[train,'month'])).sum(),
                full_followup=(m.day<CUTOFF-pd.Timedelta(days=96)).sum()))
    assert list(windows)==[1,2,3]
    balance=pd.DataFrame(rows)
    balance.to_csv(TABLES/'cohorts.csv',index=False)
    periods=indices.join(meta[['day','late']],on=ID)
    periods['period']=periods.day.dt.strftime('%Y-%m')
    periods.groupby(['fold','role','period']).late.agg(['size','sum','mean']).to_csv(TABLES/'label_history.csv')
    return X,meta,windows,balance


def calendar_cycle(month):
    angle=2*np.pi*(month-1)/12
    return np.column_stack([np.sin(angle),np.cos(angle)]).round(12)


def estimators():
    return dict(zip(NAMES,[
        DummyClassifier(strategy='prior',random_state=SEED),
        LogisticRegression(alpha=1,max_iter=1000,solver='lbfgs',random_state=SEED),
        DecisionTreeClassifier(max_depth=5,min_samples_leaf=50,random_state=SEED),
        RandomForestClassifier(n_estimators=100,min_samples_leaf=25,n_jobs=1,random_state=SEED),
        GradientBoostingClassifier(n_estimators=100,learning_rate=.1,max_depth=2,
                                   min_samples_leaf=25,random_state=SEED)
    ],strict=True))


def build(name):
    numeric=Pipeline([('impute',SimpleImputer(strategy='median')),
                      ('cycle',FunctionTransformer(calendar_cycle)),
                      ('scale',StandardScaler() if name=='Logistic regression' else 'passthrough')])
    categorical=Pipeline([('impute',SimpleImputer(strategy='most_frequent')),
                          ('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))])
    prep=ColumnTransformer([('month',numeric,['month']),('weekday',categorical,['weekday'])],
                           remainder='drop')
    return Pipeline([('prepare',prep),('classifier',estimators()[name])])


