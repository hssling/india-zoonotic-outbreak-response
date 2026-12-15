"""Generate pre-outcome cohort and expected-action figures."""
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'
OUT.mkdir(exist_ok=True)

if __name__=='__main__':
    flow=pd.read_csv(OUT/'flow.csv')
    opp=pd.read_csv(OUT/'opportunities.csv').set_index('canonical')
    counts=opp.routine+opp.conditional_only+opp.neither
    diseases=opp.index.tolist()
    fig,ax=plt.subplots(figsize=(9,5.6),layout='constrained')
    names=['routine','conditional','insufficient','not applicable']
    cells=pd.read_csv(ROOT/'data/expected_actions.csv',keep_default_na=False)
    dom=['notification','participation','enquiry','control','joint follow-up']
    mat=pd.DataFrame(0,index=diseases,columns=dom,dtype=int)
    for d in diseases:
        subset=cells[cells.canonical.eq(d)]
        for j,domain in enumerate(dom):
            statuses=set(subset.loc[subset.domain.eq(domain),'status'])
            mat.loc[d,domain]=3 if 'routine' in statuses else 2 if 'conditional' in statuses else 1 if 'insufficient' in statuses else 0
    sns.heatmap(mat,ax=ax,cmap=sns.color_palette(['#f1f3f4','#d9eaf7','#f8d58b','#167d78'],as_cmap=True),
                vmin=0,vmax=3,cbar_kws={'ticks':[0.35,1.1,2,2.8]})
    ax.set_title('Action expectations present in the approved guidance table')
    ax.set_xlabel('Action domain')
    ax.set_ylabel('Disease')
    ax.set_xticklabels(['Notification','Veterinary\nparticipation','Animal\nenquiry','Animal\ncontrol','Joint follow-up'],rotation=0)
    ax.set_yticklabels([f'{d}  (n={int(counts.get(d,0))})' for d in diseases],rotation=0)
    cbar=ax.collections[0].colorbar
    cbar.set_ticklabels(['No established\nexpectation','Evidence\ninsufficient','Conditional','Routine'])
    fig.savefig(OUT/'figure1_expected_actions.png',dpi=240)
    plt.close(fig)
    n=int(opp.routine.sum()+opp.conditional_only.sum()+opp.neither.sum())
    fig,ax=plt.subplots(figsize=(8,3.4),layout='constrained')
    ax.axis('off')
    boxes=[('958','eligible first reports\n14 diseases'),('780','with ≥1 routine\naction expectation'),('178','without routine\nexpectation')]
    xs=[.15,.5,.85]
    for i,(v,label) in enumerate(boxes):
        ax.text(xs[i],.55,f'{v}\n{label}',ha='center',va='center',fontsize=10,
                bbox={'boxstyle':'round,pad=.75','facecolor':'#e8f2f5' if i<2 else '#d7eee9','edgecolor':'#1b5360'})
        if i==0:
            ax.annotate('',xy=(xs[1]-.09,.55),xytext=(xs[0]+.1,.55),arrowprops={'arrowstyle':'->','lw':1.4})
            ax.annotate('',xy=(xs[2]-.1,.55),xytext=(xs[0]+.1,.55),arrowprops={'arrowstyle':'->','lw':1.4})
    ax.text(.5,.12,'Label and guidance eligibility only. No outbreak outcome fields included.',ha='center',fontsize=9)
    fig.savefig(OUT/'figure2_cohort.png',dpi=240)
    plt.close(fig)
    print({'files':['figure1_expected_actions.png','figure2_cohort.png'],'cohort':n,
           'matrix':mat.shape,'routine_domains':int((mat==3).sum().sum())})
