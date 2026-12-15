"""One observation per first-report ID and domain. No file IO."""
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.special import expit


def score(cells,plans=False,missing=None,unclear=None):
    c=cells.copy()
    if c.duplicated(['id','domain']).any():
        raise ValueError('Duplicate report-domain')
    c['eligible']=c.status.eq('routine') | (c.status.eq('conditional') & c.trigger.eq('present'))
    c['y']=c.value.map({'done':1,'planned':int(plans),'silent':0,'not_done':0,
                        'missing':missing,'unclear':unclear}).astype(float)
    c.loc[~c.eligible,'y']=np.nan
    return c


def combine(first,appearances):
    # Later evidence never supplies a new trigger, ID, disease or expectation.
    f=score(first)
    keys=['id','disease','domain']
    later=appearances.copy()
    later['later']=later.value.map({'done':1.,'planned':0.,'not_done':0.,'silent':0.})
    best=later.groupby(keys,as_index=False).later.max()
    c=f.merge(best,on=keys,how='left',validate='one_to_one')
    c['gained']=c.eligible & c.later.eq(1) & c.y.ne(1)
    c['y']=c[['y','later']].max(axis=1).where(c.eligible)
    return c


def coverage(cells,draws=2000,seed=13031,appearances=None,**opts):
    s=score(cells,**opts) if appearances is None else combine(cells,appearances)
    gains=s.loc[s.gained,'id'].nunique() if appearances is not None else None
    g=s[s.eligible].groupby(['disease','id']).y.agg(['mean','size','count','sum'])
    a=g.dropna(subset=['mean'])
    complete=a[a['size']==a['count']]
    if a.empty:
        return dict(n=0,mean=None,pooled=None,complete=0,any=None,all=None,draws=0,gained_ids=gains)
    rng=np.random.default_rng(seed)
    boot=np.zeros(draws)
    for _,values in a['mean'].groupby(level='disease'):
        boot+=rng.choice(values.to_numpy(),size=(draws,len(values))).sum(axis=1)
    lo,hi=np.quantile(boot/len(a),[.025,.975])
    return dict(n=len(a),gained_ids=gains,mean=a['mean'].mean(),pooled=a['sum'].sum()/a['count'].sum(),
                equal_disease=a['mean'].groupby(level='disease').mean().mean(),
                complete=len(complete),any=complete['sum'].gt(0).mean() if len(complete) else None,
                all=complete['sum'].eq(complete['size']).mean() if len(complete) else None,
                low=lo,high=hi,draws=draws,denominators=a['count'].value_counts().to_dict())


def sensitivities(c,appearances):
    filters={'national':c.national,'routine':c.status.eq('routine'),'reconciled':c.reconciled,
             'no_2026':c.year.ne(2026),'unchanged':~(c.changed|c.suspected),
             'geography':~c.ambiguous_geo,'no_follow_up_start':~c.follow_up_start}
    out={k:coverage(c.loc[v]) for k,v in filters.items()}
    for arg in ['missing','unclear']:
        for name,val in [('low',0),('high',1)]:
            out[arg+'_'+name]=coverage(c,**{arg:val})
    out['plans']=coverage(c,plans=True)
    out['all_appearances']=coverage(c,appearances=appearances)
    return out


def secondary_keys(names):
    # Produce a separate key only. Never append listing fields to the coding frame.
    return names.replace({'CCHF':'Crimean Congo haemorrhagic fever'}).str.lower().str.replace(' ','_',regex=False)


def listing(human,animal):
    flags={'yes':True,'no':False,'true':True,'false':False,'1':True,'0':False}
    human,animal=[flags.get(str(v).strip().lower()) for v in (human,animal)]
    if human is None or animal is None:
        return 'unmatched'
    if human and animal:
        return 'both'
    return 'one' if human or animal else 'neither'


def model_cells(cells,checks):
    c=score(cells)
    allowed={key for key,result in checks.items() if result.get('usable') is True}
    triggers=c.domain.map({'control':'animal_death','enquiry':'bite_event'})
    c['screened']=c.domain.isin(allowed) & (c.status.eq('routine') | triggers.isin(allowed))
    return c[c.eligible & c.screened & c.y.notna()].copy()


def paired(cells,checks,preceding=False,severity=False,length=False):
    c=model_cells(cells,checks)
    if not all(checks.get(k,{}).get('usable') is True for k in ['signal','human']):
        return c.iloc[:0].copy(),c.iloc[:0].copy()
    c['x']=c.signal.map({'before':1,'timing_unknown':np.nan if preceding else 1,'silent':0})
    c=c[c.status.eq('routine') & c.human.isin([0,1]) & c.x.notna() & c.y.notna()].copy()
    if severity:
        c=c.dropna(subset=['cases','deaths'])
        c['any_death']=c.deaths.gt(0).astype(int)
    if length:
        c=c.dropna(subset=['words'])
    c=c[c.groupby(['disease','domain']).x.transform('nunique').eq(2)].copy()
    for field in (['words'] if length else [])+(['cases'] if severity else []):
        v=np.log1p(c[field]) if field=='words' else c[field]
        u=v.loc[~c.id.duplicated()]
        c['z_'+field]=(v-u.mean())/(u.std(ddof=0) or 1)
    human=c.drop_duplicates('id').copy()
    human['domain']='generic human action'
    human['y']=human.human
    return c,human


def contrast(frame,posterior,diagnostics):
    if diagnostics.get("pass") is not True:
        return None
    if frame.empty or frame.y.nunique()<2 or frame.x.nunique()<2:
        return None
    beta=np.asarray(posterior['beta_x'])[:,None]
    base=np.asarray(posterior['logits'])-beta*frame.x.to_numpy()
    delta=expit(base+beta)-expit(base)
    weights=1/frame.groupby('id').id.transform('size').to_numpy()
    return np.quantile(100*np.average(delta,axis=1,weights=weights),[.025,.5,.975])


def coassessment(observed):
    groups={d:set(g.id) for d,g in observed.dropna(subset=['y']).groupby('domain') if g.y.nunique()>1}
    components=[]
    while groups:
        d,ids=groups.popitem()
        part={d:ids}
        while True:
            linked=[k for k,v in groups.items() if any(len(v&t)>=2 for t in part.values())]
            if not linked:
                break
            for k in linked:
                part[k]=groups.pop(k)
        if len(part)>1:
            components.append(sorted(part))
    return sorted(components)
