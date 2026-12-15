import openpyxl
import pytest
from zoor.approval import ROOT, check_return, verify_hashes, digest, eligibility

@pytest.fixture(scope='module')
def packet():
    return openpyxl.load_workbook(ROOT/'data_local/hold1.xlsx')

def test_accept(packet):
    assert len(check_return(packet))==8

@pytest.mark.parametrize('sheet,address,value',[
    ('Review','F13',None),('Review','F7','Revise'),('Review','G9','exception'),
    ('Actions','B6',None),('Actions','B7','A001'),('Actions','G6','routine'),
    ('Labels','F6','include'),('Labels','J7','change')])
def test_bad_return(packet,sheet,address,value):
    cell=packet[sheet][address]
    old=cell.value
    try:
        cell.value=value
        with pytest.raises(ValueError):
            check_return(packet)
    finally:
        cell.value=old

def test_stale(tmp_path):
    p=tmp_path/'file'
    p.write_bytes(b'a')
    hashes={'file':digest(p)}
    verify_hashes(tmp_path,hashes)
    p.write_bytes(b'b')
    with pytest.raises(ValueError):
        verify_hashes(tmp_path,hashes)

def test_empty_mask():
    import pandas as pd
    m=pd.read_csv(ROOT/'data/expected_actions.csv',keep_default_na=False)
    with pytest.raises(ValueError):
        eligibility(m.assign(status='insufficient',trigger=''))
