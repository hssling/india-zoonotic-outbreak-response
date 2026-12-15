import pandas as pd
import pytest
from zoor.validate import draw, reliability

@pytest.mark.parametrize('a,b,n,agreed',[(90,60,60,30),(10,100,60,10),(100,5,60,55),(5,3,8,5),(79,0,60,60)])
def test_draw(a,b,n,agreed):
    f=pd.DataFrame({'id':[f'ID{i}' for i in range(a+b)],'agreement':[True]*a+[False]*b,
                    'text':['Synthetic']*(a+b),'listing':['hidden']*(a+b)})
    key,blank=draw(f)
    assert len(key)==n and key.id.is_unique and key.agreement.sum()==agreed
    assert set(blank.columns)=={'token','text'} and blank.token.is_unique
    assert key.weight.sum()==pytest.approx(a+b)
    assert key.equals(draw(f.iloc[::-1])[0])

def test_threshold():
    assert reliability([1,0,0],[1,0,1],[1,8,1])['usable']
    assert not reliability([1,0,0],[1,0,1],[1,7,2])['usable']
    assert not reliability([1,1],[1,1],[1,1])['usable']
