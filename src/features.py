"""Deterministic development transforms. No learned preprocessing."""
import pandas as pd
import numpy as np
from src.phase2 import table, STATES, ID, OUT


def integrate(raw, o, start):
    joins, clean = [], []

    def merge(left, right, key, label, how='many_to_one'):
        x = left.merge(right,on=key,how='left',validate=how,indicator=True)
        assert len(x)==len(left)
        joins.append([label,how,len(left),len(right),len(x),x._merge.eq('left_only').sum()])
        return x.drop(columns='_merge')

    def count(name, before, after):
        clean.append([name, int(before), int(after)])

    def group_keys(df, prefix):
        state, zipcode = prefix+'_state', prefix+'_zip_code_prefix'
        x = df.rename(columns={state:'state',zipcode:'zip'}).copy()
        valid = x.state.str.strip().str.upper()
        x['state'] = valid.where(valid.isin(STATES))
        x['zip'] = x.zip.where(x.zip.str.fullmatch('[0-9]{5}'))
        for k,old in [('state',state),('zip',zipcode)]:
            count(prefix+' '+k+' missing or invalid after check',df[old].isna().sum(),x[k].isna().sum())
        return x

    g = group_keys(raw['geolocation'],'geolocation')
    initial = len(g)
    g = g.drop_duplicates()
    count('geo rows after exact deduplication',initial,len(g))
    valid = (g.geolocation_lat.between(-34,6) & g.geolocation_lng.between(-74,-28)
             & g.state.notna() & g.zip.notna())
    count('geo rows after bounding box and key checks',len(g),valid.sum())
    g = g.loc[valid]
    geo = g.groupby(['zip','state'],as_index=False).agg(lat=('geolocation_lat','median'),lon=('geolocation_lng','median'))
    count('geo prefixes to prefix-state pairs',g.zip.nunique(),len(geo))

    def location(role):
        key = role+'_id'
        x = group_keys(raw[role+'s'],role)
        loc = merge(x[[key,'zip','state']],geo,['zip','state'],role+' geography')
        return loc.drop(columns='zip').rename(columns={k:role+'_'+k for k in ['lat','lon','state']})

    spine = merge(o,location('customer'),'customer_id','orders to customers','one_to_one')
    items = raw['order_items']
    items = items.loc[items[ID].isin(o[ID])].copy()
    assert not items.duplicated([ID,'order_item_id']).any()
    p = raw['products'].copy()
    for col in ['product_weight_g','product_length_cm','product_width_cm','product_height_cm']:
        n = p[col].isna().sum()
        p[col] = p[col].where(p[col]>0)
        count(col+' missing',n,p[col].isna().sum())
    p['volume_cm3'] = p.product_length_cm*p.product_height_cm*p.product_width_cm
    for col in ['price','freight_value']:
        n = items[col].isna().sum()
        items[col] = items[col].where(items[col]>=0)
        count(col+' missing',n,items[col].isna().sum())
    cat = 'product_category_name'
    category = p[cat].str.strip().str.lower().replace('',pd.NA)
    count('category strings changed (then remaining noncanonical)',(category!=p[cat]).sum(),0)
    p[cat] = category
    p = merge(p,raw['translation'],cat,'product translations')
    count('category missing before and after English fallback',p.product_category_name_english.isna().sum(),p[cat].isna().sum())
    p['category'] = p.product_category_name_english.fillna(p[cat])
    items = merge(items,p[['product_id','category','product_weight_g','volume_cm3']],'product_id','items to products')
    items = merge(items,location('seller'),'seller_id','items to sellers')
    items = merge(items,spine[[ID,'customer_lat','customer_lon','customer_state']],ID,'items to destinations')
    la,lo,lb,lob = [np.radians(items[c]) for c in ('customer_lat','customer_lon','seller_lat','seller_lon')]
    h = np.sin((lb-la)/2)**2 + np.cos(la)*np.cos(lb)*np.sin((lob-lo)/2)**2
    items['km'] = 2*6371.0088*np.arcsin(np.sqrt(h.clip(0,1)))
    items['same'] = items.customer_state.eq(items.seller_state).astype(float)
    groups = items.groupby(ID)
    agg = groups.agg(item_count=('order_item_id','size'),product_count=('product_id','nunique'),
                     seller_count=('seller_id','nunique'),distance_mean_km=('km','mean'),
                     distance_max_km=('km','max'),located_items=('km','count'),
                     same_state_share=('same','mean'),origin_states=('seller_state','nunique'))
    for source, name in [('price','price_brl'),('freight_value','freight_brl'),
                         ('product_weight_g','weight_g'),('volume_cm3','volume_cm3')]:
        agg[name] = groups[source].sum().where(groups[source].count()==agg.item_count)
    agg['freight_ratio'] = agg.freight_brl/agg.price_brl.where(agg.price_brl>0)
    for source,name in [('category','category'),('seller_state','origin_state')]:
        freq = items.groupby([ID,source]).size().rename('n').reset_index()
        freq = freq.sort_values(['n',source],ascending=[False,True])
        agg[name] = freq.drop_duplicates(ID).set_index(ID)[source]
    x = merge(spine,agg.reset_index(),ID,'orders to basket','one_to_one')
    x = x.drop(columns=['customer_id','customer_lat','customer_lon'])
    x['month'] = x.day.dt.month
    x['weekday'] = x.day.dt.dayofweek
    x['period'] = x.day.dt.strftime('%Y-%m')
    x['distance_coverage'] = x.located_items/x.item_count
    # Payments and reviews are retrospective checks only. Never persist with inputs.
    pay = raw['order_payments'].groupby(ID).payment_value.sum(min_count=1).rename('paid').reset_index()
    pay = merge(x[[ID,'price_brl','freight_brl']],pay,ID,'audit payments','one_to_one')
    count('orders with payment then discrepancy above BRL 0.01',pay.paid.count(),
          ((pay.paid-pay.price_brl-pay.freight_brl).abs().round(2)>.01).sum())
    reviews = raw['order_reviews']
    valid = (reviews.review_score.between(1,5) & (reviews.review_answer_timestamp<start)
             & (reviews.review_creation_date<=reviews.review_answer_timestamp))
    count('review records after scale and timestamp checks',len(reviews),valid.sum())
    ratings = reviews.loc[valid].groupby(ID).review_score.mean().reset_index()
    r = merge(x[[ID,'late']],ratings,ID,'retrospective ratings','one_to_one')
    table('ratings',r.groupby('late').agg(orders=(ID,'size'),rated=('review_score','count'),
                                        mean_score=('review_score','mean')).reset_index())
    table('joins',pd.DataFrame(joins,columns='relationship validation left_rows right_rows result_rows unmatched_left'.split()))
    table('cleaning',pd.DataFrame(clean,columns=['measure','before','after']))
    assert x[ID].is_unique and set(x[ID])==set(o[ID])
    assert not np.isinf(x.select_dtypes('number').to_numpy(dtype=float)).any()
    x = x.sort_values(['day',ID]).reset_index(drop=True)
    x.to_parquet(OUT/'development_eda.parquet',index=False)
    x[[ID,'month','weekday']].to_parquet(OUT/'calendar_inputs.parquet',index=False)
    return x
