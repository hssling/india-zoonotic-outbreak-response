"""Pre-registration smoke tests. Generated IDs and domains only."""
import json
import platform
import jax,numpyro
from zoor.models import synthetic,irt,multilevel,fit
from zoor.imports import ROOT

if __name__=='__main__':
    f=synthetic()
    report=dict(source='synthetic only',seed=13060,ids=f.id.nunique(),cells=len(f),
                python=platform.python_version(),numpyro=numpyro.__version__,jax=jax.__version__,
                backend=jax.default_backend(),runs=[])
    for i,(model,scale) in enumerate([(irt,1.),(multilevel,1.),(irt,2.),(multilevel,2.)]):
        for attempt in range(2):
            settings={} if not attempt else dict(warmup=1800,draws=3000,target=.98)
            result,_=fit(model,f,13061+i+10*attempt,scale=scale,**settings)
            result['model']=model.__name__
            report['runs'].append(result)
            print({k:v for k,v in result.items() if not isinstance(v,dict)},flush=True)
            (ROOT/'outputs/synthetic_checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
            if result['pass']:
                break
