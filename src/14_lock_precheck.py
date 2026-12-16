"""Freeze pre-author-check row coding from agreement or blind adjudication."""
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.coder import VALUES
from zoor.imports import ROOT


if __name__ == "__main__":
    local = ROOT / "data_local"
    text = pd.read_csv(local / "cleared_first_reports.csv", keep_default_na=False)
    text = text[text.cleared.astype(str).str.strip().ne("")].copy()
    statuses = pd.read_csv(local / "reader_agreement.csv", keep_default_na=False)
    initial = {}
    for line in (local / "claude_first_reports.jsonl").read_text(encoding="utf8").splitlines():
        if line:
            row = json.loads(line)
            initial[row["id"]] = row["fields"]
    adjudication = {}
    for line in (local / "adjudication_haiku.jsonl").read_text(encoding="utf8").splitlines():
        if line:
            row = json.loads(line)
            adjudication[row["id"]] = row

    if len(statuses) != len(text) or statuses.id.duplicated().any():
        raise ValueError("Reader status frame does not match the readable report frame")
    status_map = statuses.set_index("id").agreement.to_dict()
    differences = statuses.set_index("id").disagreement_fields.to_dict()
    rules = pd.read_csv(local / "rule_first_reports.csv", keep_default_na=False).set_index(["id", "domain"])
    rows = []
    sources = Counter()
    for r in text.itertuples(index=False):
        if bool(status_map[r.id]):
            fields = initial.get(r.id)
            source = "initial_exact_agreement"
        else:
            result = adjudication.get(r.id, {})
            fields = result.get("fields") if result.get("success") is True else None
            source = "fresh_blind_read" if fields else "failed_adjudication_missing"
        sources[source] += 1
        third, third_source = fields, source
        for domain in VALUES:
            # Match the frozen zoor.coder.reconcile field-wise decision.
            diff = differences[r.id].split("|")
            if domain not in diff and not {"failed_read", "invalid_read"}.intersection(diff):
                fields, source = initial[r.id], "initial_exact_agreement"
                if fields[domain]["value"] != rules.at[(r.id, domain), "value"]:
                    raise ValueError("Reader agreement ledger mismatch")
            else:
                fields, source = third, third_source
            if fields is None or domain not in fields:
                rows.append({"id": r.id, "domain": domain, "value": "missing", "start": None,
                             "end": None, "reason": "Unresolved after registered adjudication read",
                             "source": source})
                continue
            item = fields[domain]
            rows.append({"id": r.id, "domain": domain, "value": item["value"],
                         "start": item["start"], "end": item["end"],
                         "reason": item["reason"], "source": source})
    frame = pd.DataFrame(rows)
    expected = len(text) * len(VALUES)
    if len(frame) != expected or frame.duplicated(["id", "domain"]).any():
        raise ValueError("Pre-check frame is not one row per readable report and domain")
    frame.to_csv(local / "precheck_adjudicated.csv", index=False)
    summary = {
        "readable_reports": len(text), "domains": len(VALUES), "coding_cells": len(frame),
        "source_reports": dict(sources),
        "missing_cells": int(frame.value.eq("missing").sum()),
        "source_domain_counts": {
            source: int(group.domain.count()) for source, group in frame.groupby("source")
        },
    }
    (local / "precheck_adjudicated_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print(summary)
