"""Export field definitions with availability and the analytical grain."""
import pandas as pd
from src.phase2 import ROOT, TAB, table

FIELDS = {
'order_id': ('key','Alignment and duplicate checks only'),
'day': ('split','Purchase date as recorded, local calendar assumed'),
'actual_day': ('blocked','Receipt date for eligibility and maturity only'),
'late': ('target','1 if actual day exceeds promise day, otherwise 0'),
'delay_days': ('blocked','Receipt minus promised date in signed calendar days'),
'delivery_days': ('blocked','Receipt minus purchase date in calendar days'),
'promised_days': ('ETA','Promised date minus purchase date, calendar days'),
'customer_state': ('destination','Two-letter destination state'),
'item_count': ('basket','Count of item rows, including repeated products'),
'product_count': ('basket','Distinct products in order'),
'seller_count': ('seller','Distinct sellers in order'),
'distance_mean_km': ('geography','Item-weighted mean among located lines, km'),
'distance_max_km': ('geography','Largest located line distance, km'),
'located_items': ('audit','Number of lines with both endpoints'),
'same_state_share': ('seller','Fraction of lines with seller state equal to destination'),
'origin_states': ('seller','Distinct seller states'),
'price_brl': ('basket','Total line prices, excluding freight, BRL'),
'freight_brl': ('basket','Total allocated freight on all lines, BRL'),
'weight_g': ('catalog','Sum of line weights in grams, missing if incomplete'),
'volume_cm3': ('catalog','Sum of length × height × width in cubic cm, missing if incomplete'),
'freight_ratio': ('basket','Freight divided by positive price, unitless'),
'category': ('catalog','Modal known line category, alphabetical tie break, English when mapped'),
'origin_state': ('seller','Modal seller state by line, alphabetical tie break'),
'month': ('calendar','Purchase month 1–12'),
'weekday': ('calendar','Purchase weekday, Monday 0 through Sunday 6'),
'period': ('audit','Purchase year-month for trend summaries'),
'distance_coverage': ('audit','Located lines divided by item count')}


def catalog(x):
    assert set(FIELDS)==set(x.columns)
    features = table('feature_dictionary',pd.DataFrame([
        [col,str(x[col].dtype),*FIELDS[col],x[col].isna().sum()] for col in x
    ], columns=['field','dtype','availability','definition','missing']))
    fields = pd.read_csv(TAB/'dictionary.csv')
    lines = ['# DeliverAI data dictionary','',
             'All CSVs are ingested as strings to preserve prefixes and original spelling. Dtypes below follow explicit conversion. Currency is interpreted as BRL. Timestamp fields have no timezone offset. Counts refer to development-linked records before eligibility screening, except that reviews must be answered before the cutoff. Geography and translation are reference tables. See schema_audit.md for full raw dimensions.',
             '', 'A blocked field may be inspected retrospectively but must never enter prediction. Conditional fields need independent as-of evidence. Keys align records only. Missing counts are before learned preprocessing.']
    def section(name,frame):
        lines.extend(['','## '+name,'',' | '.join(frame.columns),' | '.join(['---']*len(frame.columns))])
        lines.extend(' | '.join(map(str,row)) for row in frame.itertuples(index=False,name=None))
    for name,part in fields.groupby('source',sort=False):
        section(name,part.drop(columns='source'))
    section('Development order records',features)
    lines.extend(['','Calendar is the only enabled predictor group. Destination, ETA, basket, seller, catalog and geography are conditional. No dated catalog or coordinate history establishes their availability. Audit, key, split, target and blocked columns cannot become direct predictors. Membership contains order key, purchase day and partition. Fold indices contain order key, fold number and train or validation role.'])
    (ROOT/'reports/data_dictionary.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    return features
