"""Independent checks on the executed Part I outputs for the pinned snapshot."""
import csv
from datetime import date
import hashlib
import json
import math
from collections import defaultdict
from decimal import Decimal
import pandas as pd
import numpy as np
from src.phase2 import ROOT, RAW, OUT, TAB, FIG, ID


def get(name):
    return pd.read_parquet(OUT/(name+'.parquet'))


def test_split_and_maturity():
    membership = get('membership')
    assert set(membership)=={ID,'day','partition'}
    assert len(membership)==99441 and membership.order_id.is_unique
    policy = json.loads((OUT/'split.json').read_text())
    assert hashlib.sha256(membership.to_csv(index=False,lineterminator='\n').encode()).hexdigest()==policy['membership_hash']
    pool = membership[membership.day<=pd.Timestamp('2018-05-27')]
    test = membership[membership.partition=='holdout']
    assert set(test.day)==set(sorted(pool.day.unique())[-math.ceil(.2*pool.day.nunique()):])
    assert test.day.min()==pd.Timestamp('2018-02-12') and test.day.min()>pd.Timestamp('2017-03-31')
    x = get('development_eda')
    assert set(x.order_id)<=set(membership.loc[membership.partition=='development',ID])
    assert (x.actual_day<test.day.min()).all()
    assert x.order_id.is_unique and len(x)==49791
    assert list(get('calendar_inputs'))==[ID,'month','weekday']
    pd.testing.assert_frame_equal(get('calendar_inputs'),x[[ID,'month','weekday']])


def test_raw_labels_and_basket_reconciliation():
    x = get('development_eda').set_index(ID)
    allowed = set(x.index)
    labels, totals = {}, defaultdict(lambda:[0,Decimal(0),Decimal(0)])
    with (RAW/'olist_orders_dataset.csv').open(encoding='utf8',newline='') as stream:
        for row in csv.DictReader(stream):
            key = row[ID]
            if key in allowed:
                assert row['order_status']=='delivered'
                receipt = date.fromisoformat(row['order_delivered_customer_date'][:10])
                eta = date.fromisoformat(row['order_estimated_delivery_date'][:10])
                labels[key] = (receipt-eta).days
    assert labels==x.delay_days.to_dict()
    assert ((x.delay_days>0)==x.late).all() and x.late.sum()==2487
    with (RAW/'olist_order_items_dataset.csv').open(encoding='utf8',newline='') as stream:
        for row in csv.DictReader(stream):
            key = row[ID]
            if key in allowed:
                t=totals[key]
                t[0]+=1
                t[1]+=Decimal(row['price'])
                t[2]+=Decimal(row['freight_value'])
    assert set(totals)==allowed
    np.testing.assert_allclose(x[['item_count','price_brl','freight_brl']],
                               np.array([totals[k] for k in x.index],dtype=float),atol=1e-8,rtol=0)
    assert (x.distance_mean_km.dropna()>=0).all()
    assert (x.distance_max_km.fillna(0)>=x.distance_mean_km.fillna(0)-1e-8).all()
    assert x.distance_coverage.between(0,1).all()
    log=pd.read_csv(TAB/'joins.csv')
    assert log.left_rows.eq(log.result_rows).all()


def test_expanding_windows():
    indices=get('folds')
    x=get('development_eda')
    assert not indices.duplicated(['fold',ID]).any()
    prev=set()
    for row in pd.read_csv(TAB/'fold_summary.csv').itertuples():
        part=indices.loc[indices.fold==row.fold]
        train=set(part.loc[part.role=='train',ID])
        valid=set(part.loc[part.role=='validation',ID])
        assert train==set(x.loc[(x.day<row.validation_start)&(x.actual_day<row.validation_start),ID])
        assert valid==set(x.loc[(x.day>=row.validation_start)&(x.day<row.exclusive_end),ID])
        assert prev<train and not train.intersection(valid)
        assert len(train)==row.train==row.candidates-row.purged and len(valid)==row.validation
        prev=train


def test_notebook_exports():
    nb=json.loads((ROOT/'notebooks/01_data_preprocessing_eda.ipynb').read_text(encoding='utf8'))
    cells=[c for c in nb['cells'] if c['cell_type']=='code']
    assert [c['execution_count'] for c in cells]==list(range(1,len(cells)+1))
    out=[o for c in cells for o in c['outputs']]
    assert not any(o['output_type']=='error' for o in out)
    assert sum('image/png' in o.get('data',{}) for o in out)==7
    for fmt in ('png','svg'):
        assert len(list(FIG.glob('0*.'+fmt)))==7
    assert pd.read_csv(TAB/'dictionary.csv').parse_errors.sum()==0
    for path in TAB.glob('by_*.csv'):
        t=pd.read_csv(path)
        assert t.orders.sum()==49791 and t.late.sum()==2487
        assert t.rate.between(0,1).all()
