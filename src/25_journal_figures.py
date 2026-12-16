"""Build journal figures from corrected aggregate counts and fit summaries."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from zoor.imports import ROOT
import json,shutil
P=ROOT.parents[1]/'manuscripts/13_zoonotic_outbreak_response/IJMR'
A=P/'support'
F=P/'figures'
F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Arial','font.size':11,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,n):
    fig.savefig(F/f'Fig{n}.pdf')
    fig.savefig(F/f'Fig{n}.jpg',dpi=1200,format='jpeg',pil_kwargs={'quality':95})
    with Image.open(F/f'Fig{n}.jpg') as im:
        gray=im.convert('L')
    gray.save(F/f'Fig{n}.jpg',dpi=(1200,1200),quality=95)
    gray.thumbnail((1100,1100))
    gray.save(ROOT/'data_local'/f'review_fig{n}.png')
    plt.close(fig)
v=pd.read_csv(A/'disease_domain_categories.csv')
v['scored']=v.eligible-v.unclear-v.missing
order=['notification','participation','enquiry','control','joint follow-up']
fig,ax=plt.subplots(figsize=(8.4,6.2))
fig.subplots_adjust(left=.005,right=.995,top=.99,bottom=.01)
ax.set(xlim=(-2.75,5.15),ylim=(-1.55,13.7))
ax.invert_yaxis()
ax.axis('off')
for j,col in enumerate(['Notification','Veterinary\nparticipation','Animal\nenquiry','Animal\ncontrol','Joint\nfollow-up']):
    ax.text(j+.46,-1.02,col,ha='center',va='center',weight='bold',fontsize=10)
ax.text(-2.62,-1.02,'Disease',ha='left',va='center',weight='bold')
for i,(name,g) in enumerate(v.groupby('disease')):
    if i%2==0:ax.axhspan(i-.5,i+.5,color='.95',lw=0)
    ax.text(-2.62,i,name,ha='left',va='center',fontsize=11)
    for j,d in enumerate(order):
        r=g.loc[g.domain==d].iloc[0]
        value=f'{r.done}/{r.scored}' if r.scored else ('?' if r.unknown or r.eligible else '–')
        if r.done:
            ax.add_patch(plt.Rectangle((j+.015,i-.44),.89,.88,color='.19',lw=0))
        ax.text(j+.46,i,value,ha='center',va='center',color='white' if r.done else '.15',weight='bold' if r.done else 'normal')
ax.hlines([-.5,13.5],-2.65,5,colors='.25',lw=1)
save(fig,1)
results=json.loads((ROOT/'outputs/model_results.json').read_text())
assert results['candidate_cells']==1312
m=pd.read_csv(P.parent/'tables/table6_multilevel_estimates.csv')
assert m.n_cells.sum()==1312
fig,ax=plt.subplots(figsize=(7.6,5.1))
fig.subplots_adjust(left=.31,bottom=.19,right=.96,top=.96)
y=np.arange(3)[::-1]
for offset,k,s,label in [(.095,'base','o','Registered priors'),(-.095,'double_prior','s','Doubled prior widths')]:
    mean=m[k+'_mean']*100
    ax.errorbar(mean,y+offset,xerr=[mean-100*m[k+'_low_95'],m[k+'_high_95']*100-mean],
                fmt=s,ms=7,c='black',mfc='white' if offset<0 else 'black',capsize=4,label=label)
ax.set_yticks(y,['Animal enquiry\n16 of 219','Notification\n19 of 446','Veterinary participation\n14 of 647'])
ax.set_xlim(left=0)
ax.set_ylim(-.65,2.45)
ax.grid(axis='x',color='.87')
ax.set_axisbelow(True)
ax.legend(frameon=False,loc='lower right',fontsize=10)
ax.set_xlabel('Estimated probability of documentation (%)',labelpad=8)
save(fig,2)
for p in (P.parent/'tables').glob('*.csv'): shutil.copy2(p,A/p.name)
for n in ['irt_residual_checks.json','model_results.json','domain_overlap_observed.csv','q1_coverage.csv','week_audit.csv']:
    shutil.copy2(ROOT/'outputs'/n,A/n)
for n in ['disease_dictionary.csv','sources.csv','search_log.csv']:
    df=pd.read_csv(ROOT/'data'/n,keep_default_na=False).drop(columns=['location'],errors='ignore')
    df.to_csv(A/n,index=False)
names=sorted(v.loc[v.domain.isin(order[:3])&v.scored.gt(0),'disease'].unique())
rows=[]
for a in results['models']:
    s=a['attempts'][-1]['summary']
    assert len(names)==len(s['observed']['disease'][1])
    for i,name in enumerate(names):
        obs=s['observed']['disease'][1][i]
        lo,mid,hi=[x[i] for x in s['posterior']['disease']]
        rows.append([a['model'],a['prior_scale'],name,obs,lo,mid,hi,lo<=obs<=hi])
pd.DataFrame(rows,columns=['model','scale','disease','observed','lo','median','hi','inside']).to_csv(A/'disease_predictive_checks.csv',index=False)
print([r for r in rows if not r[-1]])
