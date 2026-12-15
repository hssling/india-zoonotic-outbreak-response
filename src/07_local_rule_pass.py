"""Local Phase 2 rule pass. Unit-level text and spans stay ignored under data_local/."""
import hashlib
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.imports import ROOT, S, LOCAL, lock
from zoor.coder import code
from zoor.imports import KEY

if __name__ == "__main__":
    first = pd.read_csv(ROOT / "data_local/first_reports.csv", keep_default_na=False)
    keep = set(first.loc[first.decision.eq("include"), "id"])
    pieces = []
    for name in ("notes_dev.parquet", "notes_study.parquet"):
        path = S / "data_local" / name
        lock(path.read_bytes(), LOCAL[name])
        pieces.append(pd.read_parquet(path, columns=KEY + ["note"]))
    notes = pd.concat(pieces, ignore_index=True)
    notes = notes[notes.id.isin(keep)]
    notes = notes.sort_values(["id", "report_year", "report_week", "section"], kind="stable")
    notes = notes.drop_duplicates(KEY, keep="first")
    first = first[first.decision.eq("include")]
    chosen = first[["id", "report_year", "report_week", "section", "canonical"]].merge(
        notes, on=KEY, how="left", validate="one_to_one")
    if chosen.note.isna().any() or len(chosen) != len(first):
        raise ValueError("First report text alignment failed")
    outputs = [code(text) for text in chosen.note]
    records = []
    for keys, result in zip(chosen[["id", "report_year", "report_week", "section", "canonical"]].to_dict("records"), outputs):
        for field, value in result.items():
            records.append({**keys, "field": field, **value})
    out = ROOT / "data_local/rule_first_reports.csv"
    pd.DataFrame(records).to_csv(out, index=False)
    print({"reports": len(chosen), "fields": len(records),
           "unreadable": int(chosen.note.fillna("").str.strip().eq("").sum()),
           "sha256": hashlib.sha256(out.read_bytes()).hexdigest()})
