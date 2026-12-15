import pandas as pd
import pytest
from zoor.imports import align, weeks, run, lock, ROOT, KEY


def test_order_and_collision():
    a = pd.DataFrame([['A', 2025, 1, 'current']]*2 + [['B', 2024, 2, 'late']], columns=KEY)
    assert align(a, a).source_row.tolist() == [1, 2, 3]
    with pytest.raises(ValueError):
        align(a, a.iloc[::-1])


def test_lock():
    with pytest.raises(ValueError):
        lock(b'changed', '0'*64)


def test_weeks():
    m = pd.DataFrame([[2018,36,'ok'],[2017,4,'error']], columns=['year','week','status'])
    a = pd.DataFrame([[2018,36,0,'no']], columns=['year','week','parsed_ids','match'])
    e = pd.DataFrame(columns=KEY)
    w = weeks(m,a,e)
    assert set(w.coverage) == {'absent','failed','empty'}
    with pytest.raises(ValueError):
        weeks(m,a.assign(parsed_ids=1),e)


def test_import():
    e = run()
    assert len(e)==15920 and e.id.nunique()==15730 and 'note' not in e
    assert e.duplicated(KEY,keep=False).sum()==2
    w = pd.read_csv(ROOT/'outputs/week_audit.csv')
    assert w.coverage.value_counts().to_dict()==dict(rows=499,empty=4,absent=2,failed=2)
    assert w.query('year==2023 and week==15').coverage.item()=='rows'
    assert w.match.value_counts().to_dict()=={'yes':394,'no':53}
    assert len(pd.read_csv(ROOT/'data/input_manifest.csv')) == 11
