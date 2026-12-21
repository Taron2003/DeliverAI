"""Development-only descriptive tables and publication figures."""
from src.phase2 import OUT, TAB, FIG, ID, table, pd, np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, FuncFormatter

BLUE, TEAL, RED, LIGHT = '#203958','#09756e','#b64324','#d9e5eb'
COLS = ['promised_days','delivery_days','delay_days','distance_mean_km','price_brl',
        'freight_brl','item_count','seller_count','volume_cm3','weight_g','late']
LABELS = ['Promise','Duration','Delay','Distance','Price','Freight','Items','Sellers','Volume','Weight','Late']


def breakdown(x, key):
    t = x.groupby(key,observed=True,dropna=False).agg(orders=(ID,'size'),late=('late','sum'),
        median_days=('delivery_days','median'),p90_days=('delivery_days',lambda a:a.quantile(.90)),
        median_freight=('freight_brl','median'),median_price=('price_brl','median')).reset_index()
    n = t.orders
    p = t.late/n
    t['rate'] = p
    z = 1.96
    mid = (p+z*z/(2*n))/(1+z*z/n)
    radius = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    t['lower'], t['upper'] = (mid-radius).clip(lower=0), (mid+radius).clip(upper=1)
    return t


def describe(x,start):
    d = x.copy()
    d['followup'] = np.where(d.day<=start-pd.Timedelta(days=97),'96+ full days','shorter')
    d['distance'] = pd.cut(d.distance_mean_km,[-1,100,500,1000,1500,2000,np.inf],
                           labels=['0–100','100–500','500–1k','1k–1.5k','1.5k–2k','>2k'])
    d['freight'] = pd.cut(d.freight_brl,[-1,10,20,30,50,100,np.inf],
                          labels=['0–10','10–20','20–30','30–50','50–100','>100'])
    d['promise'] = pd.cut(d.promised_days,[-1,14,21,28,65],labels=['0–14','15–21','22–28','29–65'])
    d['basket'] = pd.cut(d.item_count,[0,1,2,3,np.inf],labels=['1','2','3','4+'])
    d['same_state'] = d.same_state_share.eq(1)
    results = {}
    for key in ['period','month','weekday','customer_state','origin_state','category','distance','freight',
                'promise','basket','seller_count','followup','same_state',['distance','promise']]:
        name = key if isinstance(key,str) else 'interaction'
        t = breakdown(d,key)
        assert t.orders.sum()==len(d) and t.late.sum()==x.late.sum()
        results[name] = table('by_'+name,t)
    table('class_balance',d.late.value_counts().rename_axis('late').reset_index().assign(share=lambda a:a['count']/len(d)))
    table('delay_distribution',d.delay_days.value_counts().sort_index().rename_axis('days').reset_index())
    stats = d.select_dtypes('number').describe(percentiles=[.01,.25,.5,.75,.9,.95,.99]).T
    stats['missing'] = len(d)-stats['count']
    table('order_statistics',stats.rename_axis('feature').reset_index())
    table('order_missing',d[x.columns].isna().sum().rename_axis('field').reset_index(name='missing'))
    out = []
    for col in ['delivery_days','delay_days','weight_g','volume_cm3','freight_brl','price_brl',
                'item_count','distance_mean_km','freight_ratio']:
        a = d[col].dropna()
        q1,q3 = a.quantile([.25,.75])
        lo,hi = q1-1.5*(q3-q1),q3+1.5*(q3-q1)
        mask = (a<lo)|(a>hi)
        out.append([col,len(a),lo,hi,mask.sum(),a.median(),a.mean(),a[~mask].mean(),a.max()])
    results['outliers'] = table('outliers',pd.DataFrame(out,columns='field n lower upper flagged median mean mean_without_flags maximum'.split()))
    results['corr'] = d[COLS].corr(method='spearman')
    for name,arr in [('spearman',results['corr']),('pair_counts',d[COLS].notna().astype(int).T @ d[COLS].notna().astype(int))]:
        table(name,arr.rename_axis('field').reset_index())
    return results


def render(x, results, start):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.edgecolor':'#94a6b5','axes.labelcolor':BLUE,'text.color':BLUE,
        'xtick.color':BLUE,'ytick.color':BLUE,'axes.titleweight':'bold','axes.titlelocation':'left',
        'axes.titlepad':12,'axes.axisbelow':True,'svg.fonttype':'none','svg.hashsalt':'deliverai'})
    files = []

    def save(fig,name,title,note):
        fig.suptitle(title,x=.04,y=.98,ha='left',fontsize=17,weight='bold')
        fig.text(.04,.024,f'Olist  /  Mature development orders  ·  n = {len(x):,}     {note}',fontsize=9)
        fig.tight_layout(rect=[.025,.075,.98,.91],w_pad=2.3)
        for ext in ('png','svg'):
            path = FIG / (name+'.'+ext)
            fig.savefig(path,dpi=300,facecolor='white',metadata={'Date':None} if ext=='svg' else {})
            if ext=='png':
                files.append(path)
        plt.close(fig)

    fig,axes = plt.subplots(1,3,figsize=(13,4.8),gridspec_kw={'width_ratios':[1.4,1.4,1]})
    for ax,col,title,label in zip(axes[:2],['delivery_days','delay_days'],['Purchase to receipt','Receipt minus promise'],
                                  ['Calendar days','Days relative to promise']):
        a = x[col]
        v = a.value_counts().sort_index()
        ax.bar(v.index,v,width=1,color=np.where(v.index>0,RED,TEAL) if col=='delay_days' else BLUE)
        ax.set(title=title,xlabel=label,ylabel='Orders (log scale)',yscale='log')
        ax.grid(axis='y',alpha=.18)
        if col=='delay_days':
            ax.axvline(.5,color=BLUE,ls=':',lw=1)
    ax=axes[2]
    bars=ax.bar(['On time','Late'],x.late.value_counts().sort_index()/len(x),color=[TEAL,RED],width=.6)
    ax.set(title='Outcome balance',ylim=(0,1.15),ylabel='Share of orders')
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.bar_label(bars,labels=[f'{n:,}\n{n/len(x):.2%}' for n in x.late.value_counts().sort_index()],padding=3)
    save(fig,'01_outcomes','Delivery duration, signed delay and class balance','Same-day arrivals are on time. Empty days have no bar.')

    fig,axes=plt.subplots(2,1,figsize=(12,6.6),sharex=True)
    t=results['period'].query("period >= '2017-01' and orders >= 100")
    dates=pd.to_datetime(t.period)
    for ax in axes:
        ax.grid(axis='y',alpha=.2)
        ax.axvspan(start-pd.Timedelta(days=96),start,color=LIGHT,alpha=.65)
    axes[0].plot(dates,t.median_days,'o-',color=TEAL,label='Median')
    axes[0].plot(dates,t.p90_days,'o-',color=BLUE,label='90th percentile')
    axes[0].set_ylabel('Calendar days to receipt')
    axes[0].legend(ncol=2,frameon=False)
    axes[1].plot(dates,t.rate,'o-',color=RED)
    axes[1].fill_between(dates,t.lower,t.upper,color=RED,alpha=.13)
    axes[1].set_ylabel('Late share')
    axes[1].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set_xticks(dates,[s+'\n'+f'{n:,}' for s,n in zip(t.period,t.orders)],rotation=45,ha='right',fontsize=8)
    axes[1].set_xlabel('Purchase month and order count')
    save(fig,'02_trends','Monthly delivery experience from January 2017','Shading marks shorter follow-up. Band shows 95% Wilson intervals. February 2018 is partial.')

    fig,axes=plt.subplots(1,2,figsize=(13,6.4))
    for ax,key,title in zip(axes,['customer_state','category'],['Destination state','Dominant basket category']):
        t=results[key].dropna(subset=[key]).nlargest(10,'orders').sort_values('rate')
        ax.errorbar(t.rate,np.arange(len(t)),xerr=[t.rate-t.lower,t.upper-t.rate],fmt='o',color=TEAL,capsize=3)
        ax.axvline(x.late.mean(),ls='--',lw=1,color=RED)
        ax.set_yticks(range(len(t)),[f'{v.replace("_"," ")}  ({n:,})' for v,n in zip(t[key],t.orders)],fontsize=9)
        ax.set(title=title,xlabel='Late share')
        ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=1))
        ax.grid(axis='x',alpha=.2)
    save(fig,'03_groups','Ten largest groups by order count','Bars show 95% Wilson intervals. Dashed line is the overall late share.')

    fig,axes=plt.subplots(1,3,figsize=(15,5.5))
    for ax,key,title,label in zip(axes,['distance','freight','basket'],['Mean seller distance','Total freight','Basket size'],
                                  ['Kilometres','BRL','Items']):
        t=results[key].dropna(subset=[key])
        ax.bar(range(len(t)),t.rate,color=TEAL,width=.68)
        ax.errorbar(range(len(t)),t.rate,yerr=[t.rate-t.lower,t.upper-t.rate],fmt='none',color=BLUE,capsize=3)
        ax.set_xticks(range(len(t)),[f'{v}\n{n:,}' for v,n in zip(t[key],t.orders)],fontsize=8,rotation=25 if key!='basket' else 0,ha='center')
        ax.set(title=title,ylabel='Late share',xlabel=label+' and order count')
        ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=1))
        ax.grid(axis='y',alpha=.2)
    save(fig,'04_baskets','Late share by transport and basket characteristics','Upper endpoints included. Missing groups omitted. Whiskers show 95% Wilson intervals.')

    fig,ax=plt.subplots(figsize=(10,5.5))
    t=results['interaction'].dropna(subset=['distance'])
    mat=t.pivot(index='promise',columns='distance',values='rate')
    n=t.pivot(index='promise',columns='distance',values='orders')
    im=ax.imshow(mat.where(n>=100).to_numpy(dtype=float),cmap='YlGnBu',aspect='auto',vmin=0)
    ax.set_xticks(range(len(mat.columns)),mat.columns)
    ax.set_yticks(range(len(mat)),mat.index)
    ax.set(xlabel='Mean seller distance (km)',ylabel='Promised days')
    for i,j in np.ndindex(mat.shape):
        v=mat.iloc[i,j] if pd.notna(mat.iloc[i,j]) else 0
        count=n.fillna(0).iloc[i,j]
        ax.text(j,i,(f'{v:.1%}' if count>=100 else '—')+f'\nn={count:,.0f}',ha='center',va='center',
                color='white' if count>=100 and im.norm(v)>.58 else BLUE)
    fig.colorbar(im,ax=ax,format=PercentFormatter(1),label='Late share')
    save(fig,'05_interaction','Distance and the time allowed for delivery','Cells below 100 orders suppressed. Unknown distances omitted.')

    fig,ax=plt.subplots(figsize=(10,8.5))
    m=results['corr'].to_numpy()
    im=ax.imshow(np.tril(m),cmap='RdBu_r',vmin=-1,vmax=1)
    ax.set_xticks(range(len(m)),LABELS,rotation=36,ha='right')
    ax.set_yticks(range(len(m)),LABELS)
    for i,j in np.ndindex(m.shape):
        if j<=i:
            ax.text(j,i,f'{m[i,j]:.2f}',ha='center',va='center',fontsize=9,color='white' if abs(m[i,j])>.55 else BLUE)
    fig.colorbar(im,ax=ax,shrink=.75,label='Spearman rank correlation')
    save(fig,'06_correlations','Pairwise rank correlations','Duration means purchase to receipt. Outcome-derived fields are descriptive only.')

    fig,axes=plt.subplots(1,3,figsize=(12,4.6))
    for ax,col,title,unit in zip(axes,['price_brl','freight_brl','weight_g'],['Basket price','Freight','Total weight'],['BRL','BRL','g']):
        for k,color,label in [(0,TEAL,'On time'),(1,RED,'Late')]:
            v=x.loc[x.late==k,col].dropna().sort_values()
            ax.step(v,np.arange(len(v),0,-1)/len(v),where='pre',color=color,label=label)
        ax.set_xscale('symlog',linthresh=1)
        ax.set_yscale('log')
        ax.grid(axis='y',alpha=.2)
        ax.set(title=title,xlabel=unit+' (log above 1)',ylabel='Fraction at or above value')
    axes[0].legend(frameon=False)
    save(fig,'07_tails','Large orders and the tails of the cost distributions','Each curve uses its own nonmissing class denominator. Observed extremes retained.')
    return files

