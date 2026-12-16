"""A dispute in one field must never replace an agreed neighbouring field."""
import json
from pathlib import Path
import runpy

import pandas as pd
import pytest

from zoor import imports
from zoor.coder import VALUES


@pytest.mark.parametrize("success", [True, False])
def test_mixed_report_keeps_agreement(tmp_path, monkeypatch, success):
    monkeypatch.setattr(imports, "ROOT", tmp_path)
    data = tmp_path / "data_local"
    data.mkdir()
    disputed, *agreed = VALUES
    (data / "cleared_first_reports.csv").write_text("id,cleared\nr1,example\n")
    (data / "reader_agreement.csv").write_text(
        f"id,agreement,disagreement_fields\nr1,False,{disputed}\n")
    pd.DataFrame([{"id": "r1", "domain": key, "value": "original"}
                  for key in VALUES]).to_csv(data / "rule_first_reports.csv", index=False)

    def record(label):
        return {key: dict(value=label, start=None, end=None, reason=label) for key in VALUES}

    (data / "claude_first_reports.jsonl").write_text(
        json.dumps(dict(id="r1", fields=record("original"))))
    (data / "adjudication_haiku.jsonl").write_text(
        json.dumps(dict(id="r1", success=success, fields=record("fresh"))))
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "src/14_lock_precheck.py"),
                   run_name="__main__")
    result = pd.read_csv(data / "precheck_adjudicated.csv").set_index("domain")
    assert result.loc[agreed, "value"].eq("original").all()
    assert result.loc[agreed, "source"].eq("initial_exact_agreement").all()
    assert result.at[disputed, "value"] == ("fresh" if success else "missing")
