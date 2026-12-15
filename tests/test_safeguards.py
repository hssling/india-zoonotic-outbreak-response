"""Independent review regressions on artificial inputs and local workbook guards."""
import pandas as pd
import pytest
from zoor import analysis as a, approval
from zoor.coder import code


def test_subject():
    assert code('After a dog bite the patient died.')['animal_death']['value']=='unknown'
    assert code('Patients were vaccinated after dog bites.')['control']['value']=='silent'
    assert code('A dog bit him before the team arrived.')['signal']['value']=='before'
    assert code('The veterinarian was asked to join.')['notification']['value']=='done'
    assert code('The dogs were vaccinated.')['control']['value']=='done'
    assert code('A dog died.')['animal_death']['value']=='present'


def test_listing():
    assert a.listing('no','no')=='neither'
    assert a.listing('yes','no')=='one'
    assert a.listing('ambiguous','yes')=='unmatched'


def test_later():
    first=pd.DataFrame(dict(id=[1,2,3],domain='control',disease='A',value='missing',
                            trigger='unknown',status='routine'))
    later=first.assign(value=['done','silent','done'],disease=['A','A','B'])
    s=a.combine(first,later)
    assert s.gained.sum()==1
    assert s.y[:2].tolist()==[1,0] and pd.isna(s.y.iloc[2])
    assert a.coverage(first,appearances=later)['gained_ids']==1


def test_screen():
    df=pd.DataFrame(dict(id=[1,2,3],domain=['control','control','enquiry'],disease='A',
                         status=['routine','conditional','routine'],trigger='present',value='done'))
    ok={'control':{'usable':True},'enquiry':{'usable':False}}
    assert a.model_cells(df,ok).id.tolist()==[1]
    ok['animal_death']={'usable':True}
    assert a.model_cells(df,ok).id.tolist()==[1,2]
    assert a.paired(df.assign(human=1,signal=['before','silent','silent']),checks=ok)[0].empty


def test_contrast():
    f=pd.DataFrame(dict(id=[1,2],x=[0,1],y=[1,0]))
    assert a.contrast(f,{},dict(pass_value=False)) is None
    draws={'beta_x':[1.],'logits':[[0.,1.]]}
    assert a.contrast(f,draws,{'pass':True})[1]>0


def test_fit(monkeypatch):
    from zoor import models as m
    monkeypatch.setattr(m,'Predictive',lambda *args,**kw:pytest.fail('Reached sampler'))
    s=m.synthetic()
    disconnected=s[s.domain.isin(['D0','D1'])==s.id.lt(24)]
    for bad in [s.assign(eligible=False),disconnected,s.assign(y=1),s.assign(eligible=True)]:
        with pytest.raises(ValueError):
            m.fit(m.irt,bad,1)


def test_export(monkeypatch):
    approval.original()
    monkeypatch.setattr(approval,'EXPORT','bad')
    with pytest.raises(ValueError):
        approval.original()


def test_secondary_keys():
    from zoor.imports import ROOT,git,T,PINS
    from io import BytesIO
    names=pd.read_csv(ROOT/'outputs/opportunities.csv').canonical
    keys=a.secondary_keys(names)
    tagged=git(T,'show',PINS[T][1]+':outputs/full/p1_crosswalk.csv')
    ids=pd.read_csv(BytesIO(tagged),usecols=['disease_id']).disease_id
    assert len(keys)==14 and keys.is_unique and keys.isin(ids).all()
    assert keys.loc[names.eq('Lyme disease')].item()=='lyme_disease'


def test_adjustments():
    f=pd.DataFrame(dict(id=[1,2,3],domain='control',disease='A',status='routine',trigger='unknown',
                        value=['done','silent','silent'],human=[0,1,0],signal=['before','silent','timing_unknown'],
                        words=[10,20,50],deaths=[0,1,0],cases=[1,5,6]))
    checks={k:{'usable':True} for k in ['signal','human','control']}
    animal,human=a.paired(f,checks,preceding=True,severity=True,length=True)
    assert animal.id.tolist()==human.id.tolist()==[1,2]
    assert human.any_death.tolist()==[0,1]
    assert animal.z_words.tolist()==pytest.approx([-1,1])
    assert human.z_cases.tolist()==pytest.approx([-1,1])
    assert a.paired(f.assign(cases=None),checks,severity=True)[0].empty
