"""Build a local, text-free provenance manifest for the three reader passes."""
import hashlib
import importlib
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
m = importlib.import_module("09_claude_reader")
from zoor.imports import ROOT, S, LOCAL, KEY, lock


def sha(data):
    return hashlib.sha256(data).hexdigest()


def output_hash(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False,
                          separators=(",", ":")).encode("utf8"))


def load_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines() if line]


if __name__ == "__main__":
    local = ROOT / "data_local"
    first = pd.read_csv(local / "cleared_first_reports.csv", keep_default_na=False)
    input_hashes = first.set_index("id").input_sha256.to_dict()
    initial = {row["id"]: row["fields"] for row in load_jsonl(local / "claude_first_reports.jsonl")}

    adj_attempts = load_jsonl(local / "adjudication_haiku.jsonl")
    adj_latest = {}
    adj_attempt_counts = {}
    for row in adj_attempts:
        adj_latest[row["id"]] = row
        adj_attempt_counts[row["id"]] = adj_attempt_counts.get(row["id"], 0) + 1

    later = load_jsonl(local / "claude_later_appearances.jsonl")
    apps = pd.read_csv(local / "appearances.csv", keep_default_na=False)
    wanted = {row["appearance_id"]: row for row in later}
    parts = []
    for name in ("notes_dev.parquet", "notes_study.parquet"):
        path = S / "data_local" / name
        lock(path.read_bytes(), LOCAL[name])
        parts.append(pd.read_parquet(path, columns=KEY + ["note"]))
    notes = pd.concat(parts, ignore_index=True).sort_values(KEY, kind="stable").drop_duplicates(KEY)
    app_notes = apps[apps.id.isin({r["id"] for r in later})].merge(
        notes, on=KEY, validate="one_to_one")
    app_input = {}
    for row in app_notes.itertuples(index=False):
        appearance_id = row.id + "|" + str(row.report_year) + "|" + str(row.report_week) + "|" + row.section
        app_input[appearance_id] = sha(m.redact(row.note).encode("utf8"))

    records = {
        "first_report": {
            ident: {"input_sha256": input_hashes.get(ident), "success": ident in initial,
                    "output_sha256": output_hash(initial[ident]) if ident in initial else None}
            for ident in input_hashes
        },
        "adjudication": {
            ident: {"input_sha256": input_hashes.get(ident), "success": row.get("success") is True,
                    "output_sha256": output_hash(row["fields"]) if row.get("success") is True else None,
                    "error_type": row.get("error_type"), "attempts": adj_attempt_counts[ident]}
            for ident, row in adj_latest.items()
        },
        "later_appearance": {
            row["appearance_id"]: {"input_sha256": app_input.get(row["appearance_id"]),
                                   "success": row.get("success") is True,
                                   "output_sha256": output_hash(row["fields"]) if row.get("success") is True else None,
                                   "error_type": row.get("error_type")}
            for row in later
        },
    }
    files = ["src/09_claude_reader.py", "src/11_later_appearance_reader.py",
             "src/13_adjudicate_disagreements.py", "docs/CODING_MANUAL.md",
             "docs/reader_prompt.txt", "data/reader_schema.json"]
    manifest = {
        "model": m.MODEL,
        "claude_cli_version": "2.1.251",
        "python": sys.version,
        "reader_process": {"tools": "disabled", "session_persistence": "disabled",
                           "setting_sources": "none", "explicit_sampling_parameters": "none; CLI/model defaults"},
        "rows": records,
        "source_files_sha256": {name: sha((ROOT / name).read_bytes()) for name in files},
        "jsonl_file_sha256": {
            name: sha((local / name).read_bytes()) for name in (
                "claude_first_reports.jsonl", "adjudication_haiku.jsonl", "claude_later_appearances.jsonl")
        },
        "note": "No raw text, IDs-to-tokens crosswalk, or coding labels are included outside ignored data_local/.",
    }
    (local / "reader_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    print({name: len(value) for name, value in records.items()})
