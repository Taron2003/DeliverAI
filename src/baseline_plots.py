"""Validation curves stay within folds so shifts in prevalence do not mix scores."""
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
from sklearn.metrics import precision_recall_curve, roc_curve
from src.modeling import NAMES, FIGURES

COLORS=['#505c70','#006e72','#c55220','#7544a5','#2263b4']
INK='#193652'
SHORT=['Dummy','Logistic','Tree','Forest','Boosting']


def render(scores,oof):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.edgecolor':'#9aabbd','axes.labelcolor':INK,'text.color':INK,
        'xtick.color':INK,'ytick.color':INK,'axes.titleweight':'bold','axes.titlelocation':'left',
        'axes.titlepad':12,'axes.axisbelow':True,'svg.fonttype':'none','svg.hashsalt':'deliverai3'})
    files=[]
    val=scores[scores.role=='validation']
    def save(fig,key,title,note,legend=False):
        fig.suptitle(title,x=.035,y=.974,ha='left',fontsize=17,weight='bold')
        if legend:
            fig.legend(*fig.axes[0].get_legend_handles_labels(),loc='upper center',
                       bbox_to_anchor=(.5,.89),frameon=False,ncol=5)
        fig.text(.035,.035,'DeliverAI   /   Development only     '+note,fontsize=9)
        fig.tight_layout(rect=[.02,.09,.985,.81 if legend else .89],w_pad=2)
        for ext in ('png','svg'):
            path=FIGURES/(key+'.'+ext)
            fig.savefig(path,dpi=300,facecolor='white',metadata={'Date':None} if ext=='svg' else {})
            if ext=='png':
                files.append(path)
        plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(13,4.6),sharey=True)
    for ax,field,title in zip(axes,['ap','roc_auc','fit_seconds'],['Average precision','ROC AUC','Fit time (seconds)']):
        for j,name in enumerate(NAMES):
            vals=val.loc[val.model==name,field]
            ax.plot([vals.min(),vals.max()],[j,j],lw=2,color=COLORS[j],alpha=.6)
            ax.scatter(vals,[j]*3,facecolor='white',edgecolor=COLORS[j],s=42,zorder=3)
            ax.scatter(vals.mean(),j,c=COLORS[j],marker='D',s=30,zorder=4)
        ax.set_yticks(range(5),NAMES)
        ax.set_title(title)
        ax.margins(y=.18,x=.1)
        ax.grid(axis='x',alpha=.2)
        if field=='ap':
            ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=1))
        elif field=='fit_seconds':
            ax.set_xscale('log')
            ax.set_xlabel('Log scale')
        else:
            ax.axvline(.5,ls=':',color=INK)
    axes[0].invert_yaxis()
    save(fig,'01_comparison','Baseline performance across three chronological folds',
         'Open circles show individual folds. Diamonds show arithmetic means. Fit time includes preprocessing.')

    for pr in [True,False]:
        fig,axes=plt.subplots(1,3,figsize=(13,5.3))
        for f,ax in enumerate(axes,1):
            data=oof[oof.fold==f]
            for j,name in enumerate(NAMES):
                g=data[data.model==name]
                kw=dict(color=COLORS[j],label=name,lw=1.55,alpha=.88,ls='--' if not j else '-',
                        zorder=6 if not j else j)
                if pr:
                    p,r,_=precision_recall_curve(g.late,g.score)
                    ax.step(r[::-1],np.r_[p[-2],p[-2::-1]],where='pre',**kw)
                else:
                    fp,tp,_=roc_curve(g.late,g.score)
                    ax.plot(fp,tp,**kw)
            ax.grid(alpha=.18)
            ax.set(xlim=(0,1),xlabel='Recall' if pr else 'False positive rate',
                   ylabel='Precision' if pr else 'True positive rate',
                   title=f'Fold {f}   ·   {g.late.mean():.2%} late')
            if pr:
                ax.set_ylim(bottom=0)
                ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=1))
            else:
                ax.set_ylim(0,1)
        save(fig,'02_precision_recall' if pr else '03_roc',
             'Precision and recall by validation period' if pr else 'ROC curves by validation period',
             'Dashed lines show the prior-only baseline. Each panel uses the original class mix.',True)

    fig,axes=plt.subplots(1,5,figsize=(13,3.9))
    for ax,name in zip(axes,NAMES):
        matrix=val.loc[val.model==name,['tn','fp','fn','tp']].sum().to_numpy().reshape(2,2)
        rates=matrix/matrix.sum(axis=1,keepdims=True)
        ax.imshow(rates,cmap='Blues',vmin=0,vmax=1)
        for (i,j),v in np.ndenumerate(matrix):
            ax.text(j,i,f'{v:,}\n{rates[i,j]:.1%}',ha='center',va='center',
                    color='white' if rates[i,j]>.6 else INK)
        ax.set_xticks([0,1],['On time','Late'])
        ax.set_yticks([0,1],['On time','Late'] if ax==axes[0] else ['',''])
        ax.set(xlabel='Predicted',title=name)
    axes[0].set_ylabel('Actual')
    save(fig,'04_confusion','Validation decisions at the 0.50 reference threshold',
         'Counts sum disjoint validation windows. Percentages are conditional on the actual class.')

    fig,axes=plt.subplots(1,3,figsize=(13,5.1),sharey=True)
    for f,ax in enumerate(axes,1):
        for j,name in enumerate(NAMES):
            a=scores[(scores.fold==f)&(scores.model==name)].set_index('role').roc_auc
            ax.plot([a.train,a.validation],[j,j],color=COLORS[j],alpha=.6,lw=2)
            ax.scatter(a.train,j,s=60,facecolors='white',edgecolors=COLORS[j],zorder=3)
            ax.scatter(a.validation,j,s=35,color=COLORS[j],zorder=4)
        ax.set_yticks(range(5),NAMES)
        ax.margins(y=.18)
        ax.set(xlim=(.25,.75),xlabel='ROC AUC',title=f'Fold {f}')
        ax.axvline(.5,color=INK,ls=':',alpha=.6)
        ax.grid(axis='x',alpha=.18)
    axes[0].invert_yaxis()
    save(fig,'05_generalization','Training and validation discrimination',
         'Open circles show training. Filled circles show validation. The dotted line marks 0.50.')
    return files

