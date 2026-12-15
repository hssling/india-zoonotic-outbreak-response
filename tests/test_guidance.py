import pandas as pd
import pytest
from zoor.guidance import matrix, opportunities, verify_cells, sources, DOMAINS
from zoor.imports import ROOT
from zoor.cohort import GROUPS


def test_periods():
    t=matrix()
    verify_cells(t)
    assert set(t.canonical)==set(GROUPS)
    for _,g in t.groupby('canonical'):
        for d in DOMAINS:
            s=g[g.domain==d].sort_values('start')
            assert s.start.iloc[0]==201701 and s.end.iloc[-1]==202638
    with pytest.raises(ValueError):
        verify_cells(t.iloc[1:])
    with pytest.raises(ValueError):
        verify_cells(pd.concat([t,t.iloc[:1]]))


def test_evidence():
    t=matrix()
    reg=sources()
    assert reg.sha256.str.fullmatch('[0-9a-f]{64}').all() and reg.source.is_unique
    assert set(t.source)<=set(reg.source)
    assert t.loc[t.status.isin(['routine','conditional']),['actor','locator','passage','reason']].ne('').all().all()
    assert t[t.status=='conditional'].trigger.ne('').all()
    with pytest.raises(ValueError):
        verify_cells(t.assign(trigger=''))
    assert not t.loc[(t.start==201701)&(t.domain=='participation'),'status'].eq('routine').any()
    assert t.loc[(t.canonical=='Japanese encephalitis')&(t.domain=='enquiry'),'status'].eq('routine').all()
    assert t.loc[(t.start==202001)&(t.domain=='participation'),'status'].eq('insufficient').all()


def test_opportunities():
    first=pd.read_csv(ROOT/'data_local/first_reports.csv')
    t=matrix()
    out=opportunities(first,t)
    assert out[['routine','conditional_only','neither']].sum().sum()==first.decision.eq('include').sum()
    assert out.routine.sum()>0
    assert opportunities(first,t.assign(status='insufficient',trigger='')).routine.sum()==0
    with pytest.raises(ValueError):
        opportunities(first,t.iloc[1:])

def test_positive_passage_locators():
    import fitz
    import re
    from zoor.imports import T
    reg=sources().set_index('source')
    m=matrix()
    positive=m.loc[m.status.isin(['routine','conditional'])].drop_duplicates('passage')
    for r in positive.itertuples():
        path=T/reg.loc[r.source,'location'].removeprefix('study12/')
        with fitz.open(path) as doc:
            pages=[int(n) for n in re.findall(r'\d+',r.locator.split(',')[0].split(' sec')[0])]
            assert any(r.passage.casefold() in ' '.join(doc[n-1].get_text().split()).casefold() for n in pages)
