"""Code later appearances for the prespecified same-disease sensitivity."""
import json
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from importlib import import_module
m=import_module("09_claude_reader")
from zoor.imports import ROOT,S,LOCAL,KEY,lock
from zoor.coder import read

if __name__=="__main__":
    first=pd.read_csv(ROOT/"data_local/first_reports.csv",keep_default_na=False)
    eligible=first[first.decision.eq("include")]
    diseases=eligible.set_index("id").canonical.to_dict()
    primary=set(tuple(x) for x in eligible[KEY].itertuples(index=False,name=None))
    apps=pd.read_csv(ROOT/"data_local/appearances.csv",keep_default_na=False)
    apps=apps[apps.id.isin(diseases)].copy()
    if apps.duplicated(KEY).any(): raise ValueError("Duplicate appearance keys")
    parts=[]
    for name in ("notes_dev.parquet","notes_study.parquet"):
        p=S/"data_local"/name
        lock(p.read_bytes(),LOCAL[name])
        parts.append(pd.read_parquet(p,columns=KEY+["note"]))
    notes=(pd.concat(parts,ignore_index=True)
           .sort_values(KEY,kind="stable")
           .drop_duplicates(KEY))
    allrows=apps.merge(notes,on=KEY,validate="one_to_one")
    later=allrows[[tuple(x) not in primary for x in allrows[KEY].itertuples(index=False,name=None)]].copy()
    later["canonical"]=later.id.map(diseases)
    later["cleared"]=later.note.map(m.redact)
    later["appearance_id"]=later.id+"|"+later.report_year.astype(str)+"|"+later.report_week.astype(str)+"|"+later.section
    out=ROOT/"data_local/claude_later_appearances.jsonl"
    done=set()
    if out.exists():
        done={json.loads(x)["appearance_id"] for x in out.read_text(encoding="utf8").splitlines()
              if x and json.loads(x).get("success")}
    for n,row in enumerate(later.itertuples(),1):
        if row.appearance_id in done: continue
        try:
            result=read(row.cleared,m.run_reader)
            if result is None: raise ValueError("Reader schema or evidence offsets invalid after retry")
            payload={"appearance_id":row.appearance_id,"id":row.id,"year":row.report_year,
                     "week":row.report_week,"section":row.section,"success":True,"fields":result}
        except Exception as exc:
            payload={"appearance_id":row.appearance_id,"id":row.id,"year":row.report_year,
                     "week":row.report_week,"section":row.section,"success":False,
                     "error_type":type(exc).__name__}
        with out.open("a",encoding="utf8") as f: f.write(json.dumps(payload,ensure_ascii=False)+"\n")
        print(n,len(later),payload["success"],flush=True)
