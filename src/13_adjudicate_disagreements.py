"""Run the registered fresh, label-blind adjudication reading."""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module
m = import_module("09_claude_reader")
from zoor.coder import read
from zoor.imports import ROOT


if __name__ == "__main__":
    local = ROOT / "data_local"
    text = pd.read_csv(local / "cleared_first_reports.csv", keep_default_na=False)
    strata = pd.read_csv(local / "reader_agreement.csv", keep_default_na=False)
    ids = set(strata.loc[strata.agreement.eq(False), "id"])
    frame = text[text.id.isin(ids)].copy()
    if len(frame) != len(ids):
        raise ValueError("Disagreement text alignment failed")

    out = local / "adjudication_haiku.jsonl"
    ledger = local / "adjudication_haiku_ledger.csv"
    done = set()
    if out.exists():
        done = {json.loads(x)["id"] for x in out.read_text(encoding="utf8").splitlines()
                if x and json.loads(x).get("success")}
    todo = frame[~frame.id.isin(done)]

    def process(row):
        try:
            result = read(row.cleared, m.run_reader)
            if result is None:
                raise ValueError("Reader schema or evidence offsets invalid after format retry")
            payload = {"id": row.id, "success": True, "fields": result}
            entry = {"id": row.id, "model": m.MODEL, "input_sha256": row.input_sha256,
                     "word_count": int(row.words), "success": True}
        except Exception as exc:
            payload = {"id": row.id, "success": False, "error_type": type(exc).__name__}
            entry = {"id": row.id, "model": m.MODEL, "input_sha256": row.input_sha256,
                     "word_count": int(row.words), "success": False,
                     "error_type": type(exc).__name__}
        return payload, entry

    completed = 0
    with ThreadPoolExecutor(max_workers=24) as pool:
        futures = [pool.submit(process, row) for row in todo.itertuples(index=False)]
        for future in as_completed(futures):
            payload, entry = future.result()
            with out.open("a", encoding="utf8") as stream:
                stream.write(json.dumps(payload, ensure_ascii=False) + "\n")
            pd.DataFrame([entry]).to_csv(ledger, mode="a" if ledger.exists() else "w",
                                         header=not ledger.exists(), index=False)
            completed += 1
            if completed % 25 == 0 or completed == len(futures):
                print(f"adjudicated {completed} of {len(futures)} remaining; initial disagreement stratum={len(ids)}",
                      flush=True)
