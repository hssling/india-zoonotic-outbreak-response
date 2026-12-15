import pandas as pd
import numpy as np
import pytest
from zoor.analysis import coverage, sensitivities, paired, listing, coassessment, score


def sample():
    return pd.DataFrame(dict(id=list('abbbcd'),disease=['z']*6,domain=list('aabcaa'),
       status=['routine']*5+['insufficient'],value=['done','done','silent','planned','missing','done'],
       trigger=['unknown']*6,national=True,reconciled=True,year=[2026,2025,2025,2025,2024,2024],
       suspected=False,changed=False,ambiguous_geo=False,follow_up_start=False))


def test_scores():
    f=sample()
    s=coverage(f)
    assert s['mean']==pytest.approx(2/3) and s['pooled']==.5
    assert s['n']==2 and s['any']==1 and s['all']==.5 and s['complete']==2
    assert s['draws']==2000 and s['low']<=s['mean']<=s['high']
    assert coverage(f.iloc[-2:])['mean'] is None
    f.loc[2,'value']='unclear'
    assert coverage(f)['complete']==1
    f.loc[2,'status']='conditional'
    assert not score(f).loc[2,'eligible']
    f.loc[2,'trigger']='present'
    assert score(f).loc[2,'eligible']


def test_sensitivities():
    f=sample()
    s=sensitivities(f,f.iloc[:0])
    assert s['missing_high']['mean']==pytest.approx(7/9)
    assert s['missing_low']['mean']==pytest.approx(4/9)
    assert s['plans']['mean']==pytest.approx(5/6)
    assert s['no_2026']['n']==1
    assert {'national','routine','reconciled','unchanged','geography','all_appearances','no_follow_up_start','unclear_low','unclear_high'}<=s.keys()


def test_paired():
    f=sample().assign(signal=['before','silent','silent','silent','silent','denied'],human=[1,0,0,0,1,0])
    f.loc[1,'value']='silent'
    checks={k:{'usable':True} for k in ('signal','human','a')}
    a,h=paired(f,checks)
    assert a.id.tolist()==h.id.tolist()==['a','b']
    assert h.y.tolist()==[1,0]
    f.loc[1,'status']='conditional'
    assert paired(f,checks)[0].empty
    assert listing(None,None)=='unmatched' and listing(False,False)=='neither'


def test_components():
    f=pd.DataFrame([(str(i)+x,d,i%2) for i in range(4) for x in ['a','c'] for d in (x,chr(ord(x)+1))],columns=['id','domain','y'])
    assert coassessment(f)==[['a','b'],['c','d']]
    assert coassessment(f.assign(y=1))==[]
