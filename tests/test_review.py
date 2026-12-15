from pathlib import Path
import csv
import openpyxl
from zoor.imports import ROOT


def rows(path):
    with (ROOT/path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def test_saved_review():
    b=openpyxl.load_workbook(ROOT/'data_local/hold1.xlsx')
    assert b.sheetnames==['Review','Coverage','Actions','Labels','Sources','Search']
    for sheet,path,key in [('Actions','data/expected_actions.csv','cell_id'),
                            ('Labels','data/disease_dictionary.csv','label_id'),
                            ('Sources','data/sources.csv','source')]:
        w=b[sheet]
        data=rows(path)
        assert [v[0] for v in w.iter_rows(min_row=6,min_col=2,max_col=2,values_only=True)]==[r[key] for r in data]
        assert w.freeze_panes and w.auto_filter.ref
        assert not {'id','note','signal','outcome','listing'}.intersection(str(c.value).lower() for c in w[5])
        if sheet=='Sources':
            assert [w.cell(i,6).hyperlink.target for i in range(6,len(data)+6)]==[r['url'] for r in data]
        else:
            assert all(w.cell(i,w.max_column).value is None for i in range(6,w.max_row+1))
    review=b['Review']
    assert len(review.data_validations.dataValidation)>0
    blank=openpyxl.load_workbook(ROOT/'data_local/review-export.xlsx')['Review']
    assert all(blank.cell(i,j).value is None for i in range(6,14) for j in (6,7))
    assert all(review.cell(i,6).value=='y' and review.cell(i,7).value is None for i in range(6,14))
    assert all(c.data_type!='e' for w in b for row in w for c in row)


def test_coverage_saved_values():
    b=openpyxl.load_workbook(ROOT/'data_local/hold1.xlsx',data_only=True)
    w=b['Coverage']
    assert [sum(w.cell(i,c).value for i in range(6,20)) for c in [3,4,5]]==[780,0,178]
    assert sum(v[0] for v in b['Labels'].iter_rows(min_row=6,min_col=4,max_col=4,values_only=True))==15920

def test_every_proposal_saved():
    book=openpyxl.load_workbook(ROOT/'data_local/hold1.xlsx')
    for name,path,fields in [
        ('Actions','data/expected_actions.csv','cell_id canonical start end domain status trigger source locator actor passage reason review'),
        ('Labels','data/disease_dictionary.csv','label_id name appearances canonical decision suspected reason source'),
        ('Sources','data/sources.csv','source issuer title edition'),
        ('Coverage','outputs/opportunities.csv','canonical routine conditional_only neither')]:
        fields=fields.split()
        expected=[[r[k] for k in fields] for r in rows(path)]
        saved=[['' if v is None else str(v) for v in row] for row in book[name].iter_rows(
            min_row=6,min_col=2,max_col=len(fields)+1,values_only=True)]
        assert saved==expected
    assert str(book['Review'].data_validations.dataValidation[0].sqref)=='F6:F13'
