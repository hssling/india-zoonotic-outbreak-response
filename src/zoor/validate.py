"""Sampling and agreement on one row per readable first report."""
import numpy as np
import pandas as pd


def draw(frame,seed=13013):
    if not frame.id.is_unique or frame.id.isna().any() or not frame.agreement.isin([True,False]).all():
        raise ValueError('One ID and an explicit agreement flag required')
    if frame.empty or frame.text.fillna('').str.strip().eq('').any():
        raise ValueError('Require readable first reports')
    rng=np.random.Generator(np.random.PCG64(seed))
    pieces=[]
    for agrees in (True,False):
        group=frame[frame.agreement==agrees].sort_values('id')
        n=min(len(group),max(30,60-(len(frame)-len(group))))
        if n:
            pieces.append(group.iloc[rng.choice(len(group),n,replace=False)].assign(
                probability=n/len(group),weight=len(group)/n))
    selected=pd.concat(pieces)
    selected=selected.iloc[rng.permutation(len(selected))].reset_index(drop=True)
    selected['token']=[f'B{i:06d}' for i in rng.choice(1000000,len(selected),replace=False)]
    return selected[['token','id','agreement','probability','weight']],selected[['token','text']]


def reliability(author,predicted,weights):
    t=pd.DataFrame(dict(a=author,p=predicted,w=weights))
    if not (t.w.gt(0)&np.isfinite(t.w)).all() or not t[['a','p']].dropna().isin([0,1]).all().all():
        raise ValueError('Invalid accuracy input')
    pairs=t.dropna()
    n=len(pairs)
    accuracy=float(np.average(pairs.a==pairs.p,weights=pairs.w)) if n else None
    return dict(pairs=n,missing=len(t)-n,agreement=accuracy,
                usable=bool(n and pairs.a.nunique()==2 and accuracy>=.90))
