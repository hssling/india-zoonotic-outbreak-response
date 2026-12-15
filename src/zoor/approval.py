"""Verify the unamended hold 1 return. No publication or reading of note text."""
import hashlib
import itertools
import json
from functools import lru_cache
from pathlib import Path
import openpyxl
import pandas as pd
from .imports import ROOT, git, require
from .guidance import DOMAINS, opportunities

BASE='87a73ed334a2a90f0f8922e8ab53d8f0002d56bf'
EXPORT='604fd779e9fe416f336c1714fcd948e2eed2989486f9b2ab78d1b58f0f53e656'
RETURN='08ba0aa130d5014479166e378e70520d95e4682fdde043d0b1992e41b7cc6642'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hashes(root, expected):
    for name,value in expected.items():
        require(digest(root/name)==value,'Changed file: '+name)


@lru_cache(maxsize=1)
def original():
    path=ROOT/'data_local/review-export.xlsx'
    require(digest(path)==EXPORT,'Blank export changed')
    return openpyxl.load_workbook(path)


def check_return(book):
    ref=original()
    require(book.sheetnames==ref.sheetnames,'Sheet mismatch')
    decisions={}
    for w in ref:
        other=book[w.title]
        require(w.dimensions==other.dimensions,w.title)
        for row in w:
            for c in row:
                got=other[c.coordinate].value
                if w.title=='Review' and c.column==6 and 6<=c.row<=13:
                    require(str(got).strip().lower() in ('y','accept'),'Missing or revised decision')
                    decisions[w.cell(c.row,2).value]=got
                else:
                    require(c.value==got,f'Unexpected change {w.title}!{c.coordinate}')
    require(set(decisions)=={f'R{k}' for k in range(1,9)},'Review keys')
    return decisions


def eligibility(cells):
    frame=pd.read_csv(ROOT/'data_local/first_reports.csv',keep_default_na=False)
    o=opportunities(frame,cells)
    require(o.routine.sum()+o.conditional_only.sum()>0,'Empty opportunity set')
    f=frame.loc[frame.decision=='include',['id','canonical','report_year','report_week']]
    w=f.merge(cells,on='canonical')
    w=w[(w.report_year*100+w.report_week).between(w.start,w.end)]
    counts=[]
    for a,b in itertools.combinations(DOMAINS,2):
        def pair(states):
            keep=w[w.status.isin(states)]
            return len(set(keep[keep.domain==a].id)&set(keep[keep.domain==b].id))
        counts.append([a,b,pair(['routine']),pair(['routine','conditional'])])
    return o,pd.DataFrame(counts,columns=['domain_1','domain_2','routine_both','potential_both'])


def lock(return_path):
    p=Path(return_path)
    require(digest(p)==RETURN,'Expected the saved, author-confirmed return')
    marks=check_return(openpyxl.load_workbook(p))
    files=['data/'+name+'.csv' for name in ['disease_dictionary','expected_actions','sources',
          'search_log','input_manifest']]+['outputs/'+n+'.csv' for n in ('flow','opportunities','week_audit')]
    hashes={}
    for name in files:
        blob=git(ROOT,'show',BASE+':'+name)
        require((ROOT/name).read_bytes().replace(b'\r\n',b'\n')==blob.replace(b'\r\n',b'\n'),name)
        hashes[name]=hashlib.sha256(blob).hexdigest()
    cells=pd.read_csv(ROOT/'data/expected_actions.csv',keep_default_na=False)
    o,pairs=eligibility(cells)
    pd.testing.assert_frame_equal(o,pd.read_csv(ROOT/'outputs/opportunities.csv'))
    result={'decision':'accepted without amendments','date':'2026-12-15','items':marks,
        'interpretation':'Author confirmed all eight yes marks in chat. No exceptions.',
        'proposal_commit':BASE,'return_sha256':RETURN,'original_export_sha256':EXPORT,
        'git_blob_sha256':hashes,'coverage':o.sum(numeric_only=True).to_dict(),
        'release_authority':False}
    manifest=ROOT/'data/approval_manifest.json'
    if manifest.exists():
        require(json.loads(manifest.read_text())==result,'Approval already exists with different inputs')
    copy=ROOT/'data_local/hold1_return.xlsx'
    if not copy.exists():
        with copy.open('xb') as stream:
            stream.write(p.read_bytes())
    verify_hashes(copy.parent,{copy.name:RETURN})
    pairs.to_csv(ROOT/'outputs/domain_overlap.csv',index=False)
    if not manifest.exists():
        manifest.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    return result
