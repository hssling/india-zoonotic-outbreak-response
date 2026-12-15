"""Validate, lock, and unmask the returned blind author check."""
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "data_local"
RETURN = LOCAL / "hold2_return.xlsx"
LOCKED = LOCAL / "hold2_return_locked.xlsx"
ACTION = {"done", "planned", "not_done", "silent", "unclear", "missing"}
TRIGGER = {"present", "absent", "unknown", "missing"}
SIGNAL = {"before", "timing_unknown", "denied", "response", "unclear", "silent", "missing"}

if __name__ == "__main__":
    if not RETURN.exists():
        raise FileNotFoundError(RETURN)
    shutil.copy2(RETURN, LOCKED)
    digest = hashlib.sha256(LOCKED.read_bytes()).hexdigest()

    original = openpyxl.load_workbook(LOCAL / "hold2.xlsx", read_only=False, data_only=False)
    returned = openpyxl.load_workbook(LOCKED, read_only=False, data_only=False)
    if returned.sheetnames != original.sheetnames or returned._external_links:
        raise ValueError("Returned workbook structure or links changed")
    original_ws, ws = original["Review"], returned["Review"]
    orig_headers = [c.value for c in original_ws[1]]
    headers = [c.value for c in ws[1]]
    if headers != orig_headers or ws.max_row != 61 or ws.max_column != 11:
        raise ValueError("Returned author sheet does not match the issued workbook")
    if any(c.data_type == "f" for row in ws.iter_rows() for c in row):
        raise ValueError("Unexpected formulas in author return")

    key = pd.read_csv(LOCAL / "hold2_key_local.csv", keep_default_na=False)
    token_to_key = key.set_index("token").to_dict("index")
    if key.token.duplicated().any() or key.id.duplicated().any():
        raise ValueError("The local blind-key crosswalk is not unique")
    original_rows = {original_ws.cell(r, 1).value: original_ws.cell(r, 2).value for r in range(2, 62)}
    if len(original_rows) != 60 or set(token_to_key) != set(original_rows):
        raise ValueError("The returned tokens do not match the issued sample")

    author_rows = []
    values_by_domain = {}
    seen = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        token, text, *answers = row
        if token not in token_to_key or token in seen or text != original_rows[token]:
            raise ValueError("A token, text, or row was altered or duplicated")
        seen.add(token)
        if len(answers) != 9:
            raise ValueError("Expected nine coded domains")
        for domain, raw in zip(headers[2:], answers):
            value = str(raw).strip() if raw is not None else ""
            allowed = TRIGGER if domain in ("animal_death", "bite_event") else SIGNAL if domain == "signal" else ACTION
            if value not in allowed:
                raise ValueError(f"Missing or invalid value in {domain} for blind token {token}")
            values_by_domain.setdefault(domain, Counter())[value] += 1
            author_rows.append({"id": token_to_key[token]["id"], "domain": domain, "value": value})
    if seen != set(token_to_key):
        raise ValueError("The returned workbook omitted sample rows")

    pd.DataFrame(author_rows).to_csv(LOCAL / "hold2_author_locked.csv", index=False)
    summary = {
        "locked_file": LOCKED.name,
        "sha256": digest,
        "rows": len(seen),
        "coding_cells": len(author_rows),
        "strata": key.agreement.value_counts().to_dict(),
        "values_by_domain": {k: dict(v) for k, v in values_by_domain.items()},
        "text_unchanged": True,
        "tokens_complete_and_unique": True,
        "formulas": 0,
        "author_answers_locked_utc_date": "2026-12-16",
    }
    (LOCAL / "hold2_author_validation.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print(summary)
