import pandas as pd
from zoor.imports import S, ROOT
from zoor.cohort import dictionary, first_reports, run


def test_labels():
    d = dictionary(pd.read_csv(S/'data/disease_review.csv',keep_default_na=False)).set_index('name')
    assert len(d)==480 and d.index.is_unique and d.reason.ne('').all()
    assert d.loc['Suspected Human Rabies','suspected'] and d.loc['Suspected Human Rabies','decision']=='include'
    assert d.loc['Leptospirosis & Scrub typhus','decision']=='mixed'
    assert d.loc['Dog Bite','decision']=='exposure'
    assert d.loc['Chandipura Virus','decision']!='include'
    assert d.loc['AES/JE','decision']=='unresolved'


def test_first():
    e=pd.DataFrame(dict(id=['AA/K/2016/1/2']*3, report_year=[2018,2017,2017],report_week=[1]*3,
        disease=['Rabies','Anthrax','Brucellosis'],section=['current','late','current'],
        source_row=[1,2,3],state_col=['Goa']*3,district=['K; L']*3))
    d=dictionary(pd.read_csv(S/'data/disease_review.csv',keep_default_na=False))
    r=first_reports(e,d,{'AA':'Kerala'}).iloc[0]
    assert r.source_row==3 and r.changed and r.year_mismatch
    assert r.state=='Goa' and r.state_conflict and r.district=='K' and r.multi_district


def test_flow():
    f=run()
    assert len(f)==15729 and f.id.is_unique and 'TN/PUD/2025/02/29' not in set(f.id)
    assert f.report_year.min()==2017 and f.report_year.max()==2026
    assert f.decision.notna().all() and 'note' not in f
    assert pd.read_csv(ROOT/'outputs/flow.csv').ids.sum()==len(f)

def test_conjunctions():
    d=dictionary(pd.read_csv(S/'data/disease_review.csv',keep_default_na=False)).set_index('name')
    assert d.loc['Hand Foot and Mouth Disease','decision']=='exclude'
    assert d.loc['Fever & Headache','decision']=='exclude'
    assert d[d.index.str.contains('Chandipura Virus',case=False)].decision.eq('unresolved').all()
