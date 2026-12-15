import numpy as np
from zoor.models import irt, multilevel, synthetic, design, diagnostics
from numpyro.handlers import seed,trace


def test_synthetic_models():
    f=synthetic()
    for model in [irt,multilevel]:
        t=trace(seed(model,0)).get_trace(f)
        assert t['obs']['value'].shape==(len(f),)
        assert t['obs']['is_observed']
    t=trace(seed(multilevel,1)).get_trace(f,scale=2)
    assert float(t['intercept']['fn'].scale)==4
    assert all('sd_'+k in t for k in ('id','year','domain','district','state','disease'))
    single=f.drop_duplicates('id').assign(year=2022)
    d=design(single)
    assert 'year' not in d and 'id' not in d
    assert len(set(d['district']))>f.district.nunique()


def test_gates():
    rng=np.random.default_rng(5)
    draws={'x':rng.normal(size=(4,1000))}
    assert diagnostics(draws,0)['pass']
    assert not diagnostics(draws,1)['pass']
    draws['x'][0]+=4
    assert not diagnostics(draws,0)['pass']
