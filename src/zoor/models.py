"""Bernoulli models on observed eligible cells. Never impute inapplicable cells."""
from .analysis import coassessment
import numpy as np
import pandas as pd
import jax.numpy as jnp
from jax import random
import numpyro as npy
import numpyro.distributions as dist
from numpyro.infer import MCMC,NUTS,Predictive
import arviz_stats as az


def synthetic(seed=13060):
    rng=np.random.default_rng(seed)
    rows=[]
    for i in range(48):
        shift=rng.normal()*.7
        for j in range(4):
            if j==3 and i%3==0:
                continue
            p=1/(1+np.exp(-(shift+.4*(i%2)-.35*j)))
            rows.append([i,'Z'+str(i%3),'D'+str(j),'S'+str(i%4),'K'+str(i//4%3),
                         2021+(i//5)%4,i//3%2,int(rng.random()<p)])
    return pd.DataFrame(rows,columns=['id','disease','domain','state','district','year','x','y'])


def design(f):
    groups={}
    for k in ('disease','domain','state','district','year','id'):
        if k not in f or (k=='id' and not f.id.duplicated().any()):
            continue
        v=f[k].replace('',None)
        if k=='district':
            state=f.state.replace('',None)
            v=(state.astype('string')+' / '+v.astype('string')).where(state.notna() & v.notna())
        codes,levels=pd.factorize(v,sort=True)
        if len(levels)>1:
            groups[k]=codes
    return groups


def bernoulli(logits,f,simulate):
    npy.deterministic('logits',logits)
    npy.sample('obs',dist.Bernoulli(logits=logits).to_event(1),
               obs=None if simulate else jnp.asarray(f.y.to_numpy(),dtype=float))


def irt(observed,scale=1.,simulate=False):
    f=observed
    ids,items=(pd.factorize(f[k],sort=True) for k in ('id','domain'))
    theta=npy.sample('theta',dist.Normal(0,1).expand([len(ids[1])]).to_event(1))
    b=npy.sample('b',dist.Normal(0,2*scale).expand([len(items[1])]).to_event(1))
    bernoulli(theta[ids[0]]-b[items[0]],f,simulate)


def multilevel(observed,scale=1.,simulate=False,slopes=()):
    f=observed
    eta=npy.sample('intercept',dist.Normal(0,2*scale))+jnp.zeros(len(f))
    for k,idx in design(f).items():
        sd=npy.sample('sd_'+k,dist.HalfNormal(scale))
        z=npy.sample('z_'+k,dist.Normal(0,1).expand([int(idx.max()+1)]).to_event(1))
        eta=eta+sd*jnp.where(idx<0,0,z[idx])
    for k in slopes:
        eta=eta+npy.sample('beta_'+k,dist.Normal(0,scale))*jnp.asarray(f[k].to_numpy(),dtype=float)
    bernoulli(eta,f,simulate)


def diagnostics(samples,divergences):
    stats=[]
    for name,arr in samples.items():
        if name=='logits':
            continue
        for x in np.asarray(arr).reshape(*arr.shape[:2],-1).transpose(2,0,1):
            stats.append([az.rhat(x),az.ess(x,method='bulk'),az.ess(x,method='tail',prob=.05)])
    v=np.array(stats)
    r,b,t=float(v[:,0].max()),float(v[:,1].min()),float(v[:,2].min())
    return {'max_rhat':r,'min_bulk':b,'min_tail':t,'divergences':int(divergences),
            'pass':bool(np.isfinite(v).all() and r<1.01 and min(b,t)>=400 and divergences==0)}


def predictive(f,y):
    y=np.asarray(y).reshape(-1,len(f))
    totals={}
    for key in ['domain','disease','id']:
        count=pd.get_dummies(f[key]).to_numpy(dtype=float)
        values=y@count
        if key=='id':
            totals['all_zero']=np.quantile((values==0).sum(axis=1),[.025,.5,.975]).tolist()
            totals['scores']=np.mean(np.stack([(values==j).sum(axis=1) for j in range(values.shape[1]+1)
                                              if j<=int(count.sum(axis=0).max())]),axis=1).tolist()
        else:
            totals[key]=np.quantile(values,[.025,.5,.975],axis=0).tolist()
    return totals


def fit(model,f,seed,scale=1.,warmup=1000,draws=1500,slopes=(),target=.93):
    if not f.y.isin([0,1]).all() or f.empty or f.duplicated(['id','domain']).any():
        raise ValueError('Expected unique, scored binary cells')
    if 'eligible' in f or 'status' in f:
        if any(k not in f or not f[k].eq(True).fillna(False).all() for k in ('eligible','screened')):
            raise ValueError('Unscreened or ineligible cells')
    if model is irt and coassessment(f)!=[sorted(f.domain.unique())]:
        raise ValueError('Expected one connected component of varying domains')
    if f.y.nunique()<2 or f[['id','domain']].isna().any().any():
        raise ValueError('Missing keys or constant outcome')
    kwargs=dict(scale=scale)
    if model is multilevel:
        kwargs['slopes']=slopes
    a,b,c=random.split(random.PRNGKey(seed),3)
    prior=Predictive(model,num_samples=200,return_sites=['obs'])(a,f,simulate=True,**kwargs)
    summary={'seed':seed,'scale':scale,'chains':4,'warmup':warmup,'draws':draws,'target':target,
             'prior':predictive(f,prior['obs']),'observed':predictive(f,f.y.to_numpy())}
    runner=MCMC(NUTS(model,target_accept_prob=target),num_warmup=warmup,num_samples=draws,
                num_chains=4,chain_method='sequential',progress_bar=False)
    runner.run(b,f,**kwargs)
    posterior=runner.get_samples(group_by_chain=True)
    summary.update(diagnostics(posterior,np.asarray(runner.get_extra_fields()['diverging']).sum()))
    samples=runner.get_samples()
    thin={k:v[::max(1,len(v)//400)] for k,v in samples.items() if k!='logits'}
    pred=Predictive(model,posterior_samples=thin,return_sites=['obs'])(c,f,simulate=True,**kwargs)
    summary['posterior']=predictive(f,pred['obs'])
    return summary,samples
