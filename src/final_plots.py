"""Render from archived summaries only. No model or row-level test data access."""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from src.optimization import T,F,M

INK, GREEN, RUST, GRAY='#173550','#007368','#b34323','#8196ad'


def render():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.edgecolor':'#94a6b5','axes.labelcolor':INK,'text.color':INK,
        'xtick.color':INK,'ytick.color':INK,'axes.titleweight':'bold','axes.titlelocation':'left',
        'axes.titlepad':12,'axes.axisbelow':True,'svg.fonttype':'none','svg.hashsalt':'deliverai4'})
    paths=[]
    def save(fig,key,title,caption):
        fig.suptitle(title,x=.035,y=.98,ha='left',fontsize=17,weight='bold')
        fig.text(.035,.025,caption,fontsize=9)
        fig.tight_layout(rect=[.025,.08,.985,.905],w_pad=2)
        for ext in ['png','svg']:
            path=F/(key+'.'+ext)
            fig.savefig(path,dpi=300,facecolor='white',metadata={'Date':None} if ext=='svg' else {})
            if ext=='png':
                paths.append(path)
        plt.close(fig)
    final=json.loads((T/'final.json').read_text())
    m=final['locked']
    policy=json.loads((M/'lock.json').read_text())
    cutoff=policy['threshold']
    cv=pd.read_csv(T/'cv.csv')
    summary=pd.read_csv(T/'search.csv').sort_values('ap')
    fig,(a,b)=plt.subplots(1,2,figsize=(12,6.2))
    for i,code in enumerate(summary.code):
        v=cv[cv.code==code].ap
        col=GREEN if code==policy['code'] else GRAY
        a.plot([v.min(),v.max()],[i,i],color=col)
        a.scatter(v,[i]*3,facecolor='white',edgecolor=col,s=30)
        a.scatter(v.mean(),i,c=col,marker='D',s=27)
    a.set_yticks(range(len(summary)),summary.code)
    a.set(title='Fold AP and mean (diamond)',xlabel='Average precision')
    a.grid(axis='x',alpha=.2)
    t=pd.read_csv(T/'thresholds.csv')
    for field,color in [('precision',INK),('recall',GREEN),('f1',RUST)]:
        b.plot(t.threshold,t[field],label=field.upper() if field=='f1' else field.title(),color=color,lw=2)
    b.axvline(cutoff,color=GRAY,ls='--',label=f'Locked {cutoff:.5f}')
    b.set(xlim=(0,.15),ylim=(0,1),xlabel='Score threshold',ylabel='Metric',title='Pooled validation decisions')
    b.legend(frameon=False)
    save(fig,'01_selection','Development search and threshold trade-off',
         'Three expanding windows. A w suffix indicates class balancing. Threshold detail covers 0–0.15. Selection used all distinct scores.')

    fig,axes=plt.subplots(1,2,figsize=(11,5))
    roc=pd.read_csv(T/'roc.csv')
    pr=pd.read_csv(T/'pr.csv')
    a,b=axes
    a.plot([0,1],[0,1],ls='--',color=GRAY)
    a.plot(roc.fpr,roc.tpr,color=GREEN,lw=2)
    a.scatter(m['fp']/(m['fp']+m['tn']),m['recall'],c=RUST,zorder=4)
    a.set(title=f"ROC   ·   AUC {m['roc_auc']:.3f}",xlabel='False positive rate',ylabel='True positive rate')
    b.axhline(m['prevalence'],color=GRAY,ls='--')
    b.step(pr.recall,pr.precision,where='post',color=GREEN,lw=1.7)
    b.scatter(m['recall'],m['precision'],c=RUST,zorder=4)
    b.set(title=f"Precision–recall   ·   AP {m['ap']:.3f}",xlabel='Recall',ylabel='Precision')
    for ax in axes:
        ax.set(xlim=(0,1),ylim=(0,1.01))
        ax.grid(alpha=.18)
    save(fig,'02_curves','Ranking on the final chronological holdout',
         'Red points show the frozen operating threshold. Dashed lines indicate chance discrimination and the observed late share.')

    fig,(a,b)=plt.subplots(1,2,figsize=(11,5.4))
    z=np.array([[m['tn'],m['fp']],[m['fn'],m['tp']]])
    q=z/z.sum(axis=1,keepdims=True)
    a.imshow(q,cmap='Blues',vmin=0,vmax=1)
    for (i,j),n in np.ndenumerate(z):
        a.text(j,i,f'{n:,}\n{q[i,j]:.1%}',ha='center',va='center',fontsize=13,
               color='white' if q[i,j]>.53 else INK)
    a.set_xticks([0,1],['No alert','Alert'])
    a.set_yticks([0,1],['On time','Late'])
    a.set(title='Decisions by actual class',ylabel='Observed outcome',xlabel='Model decision')
    c=pd.read_csv(T/'calibration.csv')
    b.plot([0,.32],[0,.32],ls='--',color=GRAY)
    b.plot(c.mean_score,c.observed,color=RUST,marker='o')
    b.set(title=f"Reliability   ·   Brier {m['brier']:.4f}",xlabel='Mean score',ylabel='Observed late share',xlim=(0,.32),ylim=(0,.32))
    b.set_aspect('equal')
    b.grid(alpha=.2)
    save(fig,'03_decisions','Final decisions and calibration',
         'Holdout only. Percentages are within each row. Each reliability point represents roughly one tenth of orders. Diagonal indicates agreement.')

    fig,(a,b)=plt.subplots(1,2,figsize=(11.5,4.9))
    d=pd.read_csv(T/'permutation.csv')
    fields=['weekday','promised_days','customer_state']
    for i,k in enumerate(fields):
        v=d.loc[d.field==k].groupby('fold').ap_drop.mean()
        a.plot([v.min(),v.max()],[i,i],color=GRAY)
        a.scatter(v,[i]*3,c=GREEN,s=45)
    a.set_yticks(range(3),['Weekday','Promised days','Destination state'])
    a.axvline(0,color=GRAY,ls=':')
    a.set(title='Validation permutation importance',xlabel='Decrease in AP')
    a.margins(y=.3)
    g=pd.read_csv(T/'sensitivity.csv').groupby('variant').ap.mean()
    order=['selected','no_gap','no_eta','no_state','weekday_only']
    b.barh(['Selected','No gap','Without ETA','Without state','Weekday only'],g[order],color=[GREEN]+[GRAY]*4)
    b.invert_yaxis()
    b.set(title='Sensitivity checks',xlabel='Mean validation AP',xlim=(0,.10))
    save(fig,'04_importance','Which inputs helped the model rank late orders?',
         'Development only. Each point averages eight shuffles in one fold. Dependence between predictors limits causal interpretation.')

    fig,axes=plt.subplots(1,2,figsize=(13,5.8))
    groups=pd.read_csv(T/'groups.csv')
    for ax,key,title in zip(axes,['customer_state','category'],['Destination state','Dominant category']):
        sub=groups[groups.dimension==key].nlargest(8,'n').sort_values('recall')
        y=np.arange(len(sub))
        ax.scatter(sub.recall,y,color=GREEN,label='Recall',s=48)
        ax.scatter(sub.precision,y,color=RUST,marker='D',label='Precision',s=32)
        ax.set_yticks(y,[f"{k.replace('_',' ')}  ({n:,})" for k,n in zip(sub.group,sub.n)])
        ax.set(title=title,xlim=(-.02,1.03),xlabel='Metric value')
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(axis='x',alpha=.2)
        ax.margins(y=.15)
    fig.legend(*axes[0].get_legend_handles_labels(),ncol=2,loc='upper right',bbox_to_anchor=(.98,.978),frameon=False)
    save(fig,'05_groups','Performance varied across groups',
         'Final holdout. Eight largest groups in each panel by order count. Category was used only for retrospective reporting.')
    return paths
