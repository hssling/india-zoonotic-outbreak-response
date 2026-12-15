"""Validate reader outputs and build the local blinded author check workbook."""
import json,sys
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font,PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
sys.path.insert(0,str(Path(__file__).resolve().parent))
from zoor.imports import ROOT
from zoor.coder import VALUES,validator
from zoor.validate import draw

if __name__=="__main__":
    local=ROOT/"data_local"
    text=pd.read_csv(local/"cleared_first_reports.csv",keep_default_na=False)
    rule=pd.read_csv(local/"rule_first_reports.csv",keep_default_na=False)
    rule_map={(r.id,r.domain):r.value for r in rule.itertuples()}
    model={}
    for line in (local/"claude_first_reports.jsonl").read_text(encoding="utf8").splitlines():
        if not line: continue
        row=json.loads(line); model[row["id"]]=row["fields"]
    records=[];bad=[]
    schema=validator()
    clear_map=text.set_index("id").cleared.to_dict()
    readable=[]
    for ident,cleared in clear_map.items():
        if not str(cleared).strip():
            continue
        readable.append(ident)
        fields=model.get(ident)
        if fields is None:
            bad.append(ident)
            records.append({"id":ident,"agreement":False,"disagreement_fields":"failed_read"})
            continue
        try:
            schema.validate(fields)
            for field,item in fields.items():
                a,b=item["start"],item["end"]
                if a is None and b is None and item["value"] in ("silent","unknown","missing"): continue
                if not isinstance(a,int) or not isinstance(b,int) or not 0<=a<b<=len(cleared):
                    raise ValueError("offset")
            diffs=[d for d in VALUES if fields[d]["value"]!=rule_map.get((ident,d))]
            records.append({"id":ident,"agreement":not diffs,"disagreement_fields":"|".join(diffs)})
        except Exception:
            bad.append(ident)
            records.append({"id":ident,"agreement":False,"disagreement_fields":"invalid_read"})
    statuses=pd.DataFrame(records)
    statuses.to_csv(local/"reader_agreement.csv",index=False)
    (local/"reader_validation.json").write_text(json.dumps({
        "saved_reader_outputs":len(model),"readable_reports":len(readable),"valid_reader_rows":len(readable)-len(bad),
        "failed_or_invalid_reads":len(bad),"full_agreement":int(statuses.agreement.sum()),
        "any_disagreement_or_failed_read":int((~statuses.agreement).sum()),
        "domain_disagreements":{d:sum(i in model and d in model[i] and model[i][d]["value"]!=rule_map.get((i,d)) for i in readable) for d in VALUES}
    },indent=2)+"\n",encoding="utf8")
    frame=text[text.id.isin(readable)][["id","cleared"]].rename(columns={"cleared":"text"}).merge(
        statuses[["id","agreement"]],on="id",validate="one_to_one")
    keys,blank=draw(frame.rename(columns={"cleared":"text"}))
    token_map=dict(zip(keys.id,keys.token))
    book=openpyxl.Workbook()
    ins=book.active;ins.title="Instructions"
    ins.append(["Study 13 blind check","Do not use machine answers."])
    ins.append(["Review each report independently and record all fields using the study coding manual."])
    ins.append(["No disease expectation, listing status, or reader answers are shown."])
    ins.append(["Use docs/CODING_MANUAL.md. Choose only a listed value. Leave evidence spans blank in this check."])
    ws=book.create_sheet("Review")
    ws.append(["Blind token","Cleared report text",*VALUES.keys()])
    for row in blank.itertuples(index=False):
        ws.append([row.token,row.text,*([None]*len(VALUES))])
    for sh in book:
        sh.freeze_panes="A2"
        sh.auto_filter.ref=sh.dimensions
        for c in sh[1]:
            c.font=Font(bold=True,color="FFFFFF")
            c.fill=PatternFill("solid",fgColor="146860")
    ws.column_dimensions["A"].width=18
    ws.column_dimensions["B"].width=95
    for j in range(3,3+len(VALUES)): ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width=20
    action="done,planned,not_done,silent,unclear,missing"
    trigger="present,absent,unknown,missing"
    signal="before,timing_unknown,denied,response,unclear,silent,missing"
    for j,field in enumerate(VALUES,start=3):
        options=trigger if field in ("animal_death","bite_event") else signal if field=="signal" else action
        dv=DataValidation(type="list",formula1='"'+options+'"',allow_blank=False)
        ws.add_data_validation(dv)
        dv.add(f"{openpyxl.utils.get_column_letter(j)}2:{openpyxl.utils.get_column_letter(j)}{ws.max_row}")
    book.save(local/"hold2.xlsx")
    keys.to_csv(local/"hold2_key_local.csv",index=False)
    print({"validated":len(records),"blind_sample":len(blank),"agreement_strata":statuses.agreement.value_counts().to_dict()})
