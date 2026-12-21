"""Part I. Raw snapshot -> outcome-blind membership -> mature development orders."""
from pathlib import Path
import hashlib
import json
import math
import numpy as np
import pandas as pd
from src.data import ROOT, audit

RAW = ROOT / 'data/raw'
OUT = ROOT / 'data/processed'
TAB = ROOT / 'outputs/tables'
FIG = ROOT / 'outputs/figures'
END = pd.Timestamp('2018-08-31')
CAP, GRACE = 65, 31
LAST = END - pd.Timedelta(days=CAP + GRACE)
BUY = 'order_purchase_timestamp'
ETA = 'order_estimated_delivery_date'
ACT = 'order_delivered_customer_date'
APP = 'order_approved_at'
SHIP = 'order_delivered_carrier_date'
DTS = {BUY, ETA, ACT, APP, SHIP, 'shipping_limit_date', 'review_creation_date', 'review_answer_timestamp'}
ID = 'order_id'
STATES = set('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split())
DEFS = {
'orders': 'Order key|Order-specific customer key|Snapshot status|Checkout proxy|Payment approval|Carrier handoff|Customer delivery|Promised delivery',
'customers': 'Order-specific customer key|Persistent buyer key|Destination postal prefix|Destination city|Destination state',
'order_items': 'Parent order|Line sequence within order|Catalog key|Merchant key|Seller dispatch deadline|Line price (BRL)|Allocated line freight (BRL)',
'products': 'Catalog key|Portuguese category|Name length (characters)|Description length (characters)|Photo count|Weight (g)|Length (cm)|Height (cm)|Width (cm)',
'sellers': 'Merchant key|Origin postal prefix|Origin city|Origin state',
'geolocation': 'Postal prefix|Latitude (degrees)|Longitude (degrees)|City|State',
'order_payments': 'Parent order|Payment sequence|Method|Installment count|Payment amount (BRL)',
'order_reviews': 'Review identifier, may repeat|Parent order|Score (1–5)|Free-text heading|Free-text comment|Survey creation|Response time',
'translation': 'Portuguese category|English category'}
NUM = set('order_item_id payment_sequential payment_installments payment_value review_score price freight_value geolocation_lat geolocation_lng product_name_lenght product_description_lenght product_photos_qty product_weight_g product_length_cm product_height_cm product_width_cm'.split())


def table(name, frame):
    frame.to_csv(TAB / (name + '.csv'), index=False, float_format='%.8g')
    return frame


def read(name, columns=None):
    file = 'product_category_name_translation.csv' if name == 'translation' else f'olist_{name}_dataset.csv'
    return pd.read_csv(RAW / file, dtype='string', usecols=columns, keep_default_na=False, na_values=[''])


def parse(s):
    return pd.to_datetime(s, format='%Y-%m-%d %H:%M:%S', errors='coerce')


def partition():
    for folder in (OUT, TAB, FIG):
        folder.mkdir(exist_ok=True, parents=True)
    assert audit() == (ROOT/'reports/schema_audit.md').read_text(encoding='utf8')
    d = read('orders', [ID, BUY])
    d['day'] = parse(d.pop(BUY)).dt.normalize()
    assert d[ID].is_unique and d.day.notna().all()
    d = d.sort_values(['day', ID]).reset_index(drop=True)
    dates = d.day[d.day <= LAST].drop_duplicates().tolist()
    d['purchase_month'] = d.day.dt.strftime('%Y-%m')
    table('purchase_feed', d.groupby('purchase_month').size().reset_index(name='orders'))
    d = d.drop(columns='purchase_month')
    start = dates[-math.ceil(.2*len(dates))]
    assert start >= pd.Timestamp('2017-04-01')
    d['partition'] = np.select([d.day < start, d.day <= LAST], ['development','holdout'], default='followup_buffer')
    policy = dict(snapshot=json.loads((ROOT/'data/manifest.json').read_text())['archive_sha256'],
                  end=str(END.date()), last_purchase=str(LAST.date()), test_start=str(start.date()),
                  max_promise_days=CAP, grace_days=GRACE, seed=42,
                  membership_hash=hashlib.sha256(d.to_csv(index=False, lineterminator='\n').encode()).hexdigest())
    lock = OUT/'split.json'
    if lock.exists() and json.loads(lock.read_text()) != policy:
        raise ValueError('Frozen split mismatch. Investigate before changing membership.')
    lock.write_text(json.dumps(policy, indent=2))
    d.to_parquet(OUT/'membership.parquet', index=False)
    summary = d.groupby('partition', sort=False).agg(orders=(ID,'size'), dates=('day','nunique'),
                                                     first=('day','min'), last=('day','max')).reset_index()
    table('partition',summary)
    return d.loc[d.partition.eq('development'), ID], start, summary


def profile(ids, start):
    """Restrict transaction tables before profiling. Reference geography has no order key."""
    raw, dictionary, stats, sizes = {}, [], [], []
    for name, descriptions in DEFS.items():
        x = read(name)
        if ID in x:
            x = x.loc[x[ID].isin(ids)].copy()
        elif name == 'customers':
            x = x[x.customer_id.isin(raw['orders'].customer_id)].copy()
        elif name in ('products','sellers'):
            key = name[:-1]+'_id'
            x = x[x[key].isin(raw['order_items'][key])].copy()
        if name == 'order_reviews':
            x = x.loc[parse(x.review_answer_timestamp) < start].copy()
        sizes.append([name,len(x),x.shape[1],int(x.duplicated().sum())])
        for col, desc in zip(x.columns, descriptions.split('|'), strict=True):
            s = x[col]
            kind = 'timestamp' if col in DTS else 'numeric' if col in NUM else 'key' if col.endswith('_id') or col.endswith('_prefix') else 'text' if 'comment' in col else 'categorical'
            if col in DTS:
                x[col] = parse(s)
            elif col in NUM:
                x[col] = pd.to_numeric(s,errors='coerce').astype(float)
                stats.append(dict(source=name, field=col, **x[col].describe().to_dict()))
            use = 'blocked'
            if col == BUY:
                use = 'calendar only'
            elif name in ('products','order_items','customers','sellers','geolocation','translation') and kind not in ('key','timestamp'):
                use = 'conditional reference or basket'
            elif col == ETA:
                use = 'label and conditional lead time'
            elif kind == 'key':
                use = 'join only'
            dictionary.append([name,col,desc,kind,str(x[col].dtype),len(x),s.isna().sum(),
                               x[col].isna().sum()-s.isna().sum(),x[col].nunique(),use])
        raw[name] = x
    table('raw_numeric',pd.DataFrame(stats))
    table('dictionary',pd.DataFrame(dictionary,columns='source field definition role dtype rows blank parse_errors distinct availability'.split()))
    table('profile',pd.DataFrame(sizes,columns='source rows columns extra_duplicate_rows'.split()))
    return raw


def cohort(raw, start):
    o = raw['orders'].copy()
    o['day'] = o[BUY].dt.normalize()
    o['promised_days'] = (o[ETA].dt.normalize()-o.day).dt.days
    o['actual_day'] = o[ACT].dt.normalize()
    o['delivery_days'] = (o.actual_day-o.day).dt.days
    o['delay_days'] = (o.actual_day-o[ETA].dt.normalize()).dt.days
    early = o.loc[o.day < '2017-04-01','promised_days']
    table('horizon',pd.DataFrame([dict(early_orders=len(early), p95=early.quantile(.95),
                                       p99=early.quantile(.99), max_days=early.max(), grace=GRACE)]))
    checks = {'approval before purchase':o[APP]<o[BUY], 'carrier before approval':o[SHIP]<o[APP],
              'carrier before purchase':o[SHIP]<o[BUY], 'receipt before carrier':o[ACT]<o[SHIP],
              'receipt before approval':o[ACT]<o[APP], 'receipt before purchase':o[ACT]<o[BUY],
              'promise before purchase day':o.promised_days<0,
              'delivered without receipt':o.order_status.eq('delivered') & o[ACT].isna(),
              'approval later than purchase':o[APP]>o[BUY]}
    table('chronology',pd.DataFrame([(k,v.sum()) for k,v in checks.items()],columns=['check','rows']))
    table('dev_status',o.order_status.value_counts(dropna=False).rename_axis('status').reset_index())
    flow = []
    for reason,good in [
        ('delivered status',o.order_status.eq('delivered')),
        ('valid actual and promise',o[ACT].notna() & o[ETA].notna()),
        ('receipt after or at purchase',o[ACT]>=o[BUY]),
        ('promise 0 to 65 calendar days',o.promised_days.between(0,CAP)),
        ('label available before holdout',o.actual_day<start)]:
        before = len(o)
        o = o.loc[good.reindex(o.index).fillna(False)].copy()
        flow.append([reason,before,before-len(o),len(o)])
    o['late'] = (o.delay_days>0).astype(int)
    suspect = pd.DataFrame({k:v for k,v in checks.items() if 'before' in k}).any(axis=1)
    sensitivity = o.assign(ancillary_conflict=suspect.reindex(o.index))
    table('quality_sensitivity',sensitivity.groupby('ancillary_conflict').late.agg(['size','sum','mean']).reset_index())
    table('long_followup',pd.DataFrame([dict(more_than_96_days=(o.delivery_days>CAP+GRACE).sum(),
                                               more_than_31_days_late=(o.delay_days>GRACE).sum())]))
    assert o[ID].is_unique and o.actual_day.max()<start
    table('eligibility',pd.DataFrame(flow,columns=['rule','before','removed','after']))
    table('date_boundary',pd.DataFrame([dict(same_day=(o.delay_days==0).sum(),
          false_positive_if_time=((o[ACT]>o[ETA]) & o.late.eq(0)).sum(),
          eta_non_midnight=(o[ETA]!=o[ETA].dt.normalize()).sum())]))
    return o[[ID,'customer_id','day','actual_day','promised_days','delivery_days','delay_days','late']]


def folds(members, o, start):
    days = members.loc[members.partition.eq('development'),'day'].drop_duplicates()
    blocks = np.array_split(days.to_numpy(),5)
    records, indices = [], []
    for i in range(2,5):
        s = pd.Timestamp(blocks[i][0])
        e = pd.Timestamp(blocks[i+1][0]) if i<4 else start
        before = o.day<s
        train = before & (o.actual_day<s)
        valid = (o.day>=s) & (o.day<e)
        assert train.any() and valid.any() and o.loc[train,'actual_day'].max()<o.loc[valid,'day'].min()
        records.append([i-1,s,e,before.sum(),(before & ~train).sum(),train.sum(),valid.sum()])
        for role,mask in [('train',train),('validation',valid)]:
            indices.append(o.loc[mask,[ID]].assign(fold=i-1,role=role))
    pd.concat(indices).to_parquet(OUT/'folds.parquet',index=False)
    return table('fold_summary',pd.DataFrame(records,columns='fold validation_start exclusive_end candidates purged train validation'.split()))
