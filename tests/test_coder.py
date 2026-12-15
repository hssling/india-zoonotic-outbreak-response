import pytest
from zoor.coder import code, redact, read, reconcile

@pytest.mark.parametrize('note,expected',[
 ('A veterinarian joined the investigation.','done'),
 ('A veterinarian will join the team.','planned'),
 ('The veterinarian did not join the team.','not_done'),
 ('The veterinarian was asked to join.','planned'),
 ('Veterinary participation was uncertain.','unclear'),
 ('The team visited the district.','silent'),
 ('   ','missing')])
def test_actions(note,expected):
    assert code(note)['participation']['value']==expected

def test_separate_evidence():
    x=code('Residents reported a dead animal before the team arrived. Animal health was notified. Patients were referred.')
    assert x['animal_death']['value']=='present' and x['signal']['value']=='before'
    assert x['notification']['value']==x['human']['value']=='done'
    assert x['signal']['end']<=x['notification']['start']
    assert code('The investigation revealed a dead animal.')['signal']['value']=='response'
    assert code('The animal was removed.')['animal_death']['value']=='unknown'
    assert code('A patient died after a dog bite.')['bite_event']['value']=='present'
    assert code('No animal deaths were reported.')['animal_death']['value']=='absent'
    assert code('No animal deaths were reported.')['signal']['value']=='denied'
    assert code('Rabies.')['signal']['value']=='silent'

def test_blind_and_retry():
    assert '1234567890' not in redact('Call 1234567890')
    note='Patients were referred.'
    calls=[]
    def fresh(text):
        calls.append(text)
        return {} if len(calls)==1 else code(text)
    assert read(note,fresh)==code(note) and calls==[note,note]
    assert read(note,lambda t:{}) is None
    bad=code(note)
    bad['human']['value']='silent'
    assert reconcile(note,bad,code(note),fresh)['human']['value']=='done'
    assert calls==[note]*3
    assert reconcile(note,bad,code(note),lambda t:{})['human']['value']=='missing'
