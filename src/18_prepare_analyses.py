"""Assemble author-corrected first-report cells and registered Q1/model masks."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.imports import ROOT, S, lock, LOCAL
from zoor.analysis import score, coverage, sensitivities, model_cells, coassessment
from zoor.coder import code, redact

LOCAL_OUT = ROOT / "data_local"
DOMAINS = ["notification", "participation", "enquiry", "control", "joint follow-up"]


if __name__ == "__main__":
    first = pd.read_csv(LOCAL_OUT / "first_reports.csv", keep_default_na=False)
    first = first[first.decision.eq("include")].copy()
    first = first.rename(columns={"status": "report_status"})
    first["period"] = first.report_year.astype(int) * 100 + first.report_week.astype(int)
    masks = pd.read_csv(ROOT / "data/expected_actions.csv", keep_default_na=False)
    mask = first.merge(masks, on="canonical", validate="many_to_many")
    mask = mask[mask.period.between(mask.start.astype(int), mask.end.astype(int))].copy()
    if len(mask) != len(first) * len(DOMAINS) or mask.duplicated(["id", "domain"]).any():
        raise ValueError("Expected-action period join did not produce five unique cells per report")

    corrected = pd.read_csv(LOCAL_OUT / "author_corrected_coding.csv", keep_default_na=False)
    wide = corrected.pivot(index="id", columns="domain", values="value")
    action = mask.merge(corrected[corrected.domain.isin(DOMAINS)][["id", "domain", "value"]],
                        on=["id", "domain"], how="left", validate="one_to_one")
    action["trigger"] = ""
    for domain, trigger_domain in (("control", "animal_death"), ("enquiry", "bite_event")):
        idx = action.domain.eq(domain) & action.status.eq("conditional")
        action.loc[idx, "trigger"] = action.loc[idx, "id"].map(wide[trigger_domain]).fillna("missing")

    human_raw = action.id.map(wide.human)
    action["human"] = human_raw.map({"done": 1, "planned": 0, "not_done": 0, "silent": 0}).astype("float")
    action["signal"] = action.id.map(wide.signal).fillna("missing")
    action["value"] = action.value.fillna("missing")
    action["disease"] = action.canonical
    audit_path = S / "outputs/parse_audit.csv"
    audit_raw = audit_path.read_bytes()
    audit = pd.read_csv(audit_path, keep_default_na=False)
    audit["year"] = audit.year.astype(int)
    audit["week"] = audit.week.astype(int)
    action = action.merge(audit[["year", "week", "match"]],
                          left_on=["report_year", "report_week"], right_on=["year", "week"],
                          how="left", validate="many_to_one")
    if action.match.isna().any():
        raise ValueError("Study 36 parse audit did not cover all eligible report weeks")
    action["reconciled"] = action.match.eq("yes")
    action["national"] = True  # All currently expected cells cite Indian national guidance; OH23 is NCDC with WHO India.
    action["ambiguous_geo"] = (action.unknown_geo.astype(bool) | action.state_conflict.astype(bool) |
                               action.multi_district.astype(bool))
    action["state"] = action.state.replace("", pd.NA)
    action["district"] = action.district.replace("", pd.NA)
    for col in ("cases", "deaths"):
        action[col] = pd.to_numeric(action[col], errors="coerce")

    word_path = pd.read_csv(LOCAL_OUT / "cleared_first_reports.csv", keep_default_na=False)
    word_map = word_path.set_index("id").words.to_dict()
    readable_ids = set(word_path.loc[word_path.cleared.astype(str).str.strip().ne(""), "id"])
    action["words"] = pd.to_numeric(action.id.map(word_map), errors="coerce")
    # Preserve the single eligible but unreadable report as missing in the action frame.
    action["source_match"] = action.match
    action.to_csv(LOCAL_OUT / "analysis_cells.csv", index=False)

    scored = score(action)
    full = coverage(action)
    reliable_domains = ["notification", "participation", "enquiry"]
    reliable = coverage(action[action.domain.isin(reliable_domains)])
    q1 = pd.DataFrame([{"analysis": "all five animal-side domains", **full},
                       {"analysis": "reliability-passing animal domains only", **reliable}])
    q1.drop(columns=["denominators"], errors="ignore").to_csv(ROOT / "outputs/q1_coverage.csv", index=False)

    observed = scored[scored.eligible].copy()
    domain_rows = []
    for disease in sorted(first.canonical.unique()):
        for domain in DOMAINS:
            group = observed[observed.disease.eq(disease) & observed.domain.eq(domain)]
            valid = group.y.notna()
            domain_rows.append({"disease": disease, "domain": domain,
                                "applicable_reports": int(group.id.nunique()),
                                "applicable_cells": int(len(group)),
                                "scored_cells": int(valid.sum()),
                                "unclear_or_missing": int((~valid).sum()),
                                "documented": int(group.loc[valid, "y"].sum()),
                                "coverage": float(group.loc[valid, "y"].mean()) if valid.any() else None})
    pd.DataFrame(domain_rows).to_csv(ROOT / "outputs/q1_disease_domain.csv", index=False)

    checks_df = pd.read_csv(LOCAL_OUT / "reliability_decisions.csv", keep_default_na=False)
    checks = {r.domain: {"usable": str(r.usable_for_model).lower() == "true"}
              for r in checks_df.itertuples(index=False)}
    m = model_cells(action, checks)
    components = coassessment(m)
    support = {"candidate_model_cells": len(m), "candidate_ids": int(m.id.nunique()),
               "domains": sorted(m.domain.unique().tolist()),
               "domain_counts": m.groupby("domain").agg(n=("id", "nunique"), positives=("y", "sum"),
                                                            states=("state", "nunique")).reset_index().to_dict("records"),
               "coassessment_components": components,
               "parse_audit_sha256": __import__("hashlib").sha256(audit_raw).hexdigest(),
               "reconciled_week_counts": audit.match.value_counts().to_dict()}
    (LOCAL_OUT / "model_support.json").write_text(json.dumps(support, indent=2) + "\n", encoding="utf8")

    appearances = pd.read_csv(LOCAL_OUT / "appearances.csv", keep_default_na=False)
    eligible_ids = set(first.id)
    diseases = first.set_index("id").canonical.to_dict()
    appearances = appearances[appearances.id.isin(eligible_ids)].copy()
    # Check the later disease independently. Only agreed later labels can add evidence.
    dictionary = pd.read_csv(ROOT / "data/disease_dictionary.csv", keep_default_na=False).set_index("name").canonical
    parts = []
    for filename in ("notes_dev.parquet", "notes_study.parquet"):
        path = S / "data_local" / filename
        lock(path.read_bytes(), LOCAL[filename])
        parts.append(pd.read_parquet(path, columns=["note"]))
    notes = pd.concat(parts, ignore_index=True)
    later_rows = []
    for line in (LOCAL_OUT / "claude_later_appearances.jsonl").read_text(encoding="utf8").splitlines():
        if not line:
            continue
        item = json.loads(line)
        if item.get("success") is True:
            a = appearances[(appearances.id==item["id"]) & (appearances.report_year==item["year"]) &
                            (appearances.report_week==item["week"]) & (appearances.section==item["section"])]
            if len(a)!=1:
                raise ValueError("Non-unique appearance")
            if dictionary[a.iloc[0].disease]!=diseases[item["id"]]:
                continue
            rules = code(redact(notes.iloc[int(a.iloc[0].source_row)-1].note))
            for domain in DOMAINS:
                if rules[domain]["value"] != item["fields"][domain]["value"]:
                    continue
                later_rows.append({"id": item["id"], "disease": diseases[item["id"]],
                                   "domain": domain, "value": item["fields"][domain]["value"]})
    later = pd.DataFrame(later_rows, columns=["id", "disease", "domain", "value"])
    if not later.empty:
        all_sens = sensitivities(action, later)
        rows = [{"analysis": name, **{k: v for k, v in result.items() if k != "denominators"}}
                for name, result in all_sens.items()]
        rows.extend([
            {"analysis": "unusable_cells_all_zero", **{k: v for k, v in coverage(action, missing=0, unclear=0).items() if k != "denominators"}},
            {"analysis": "unusable_cells_all_one", **{k: v for k, v in coverage(action, missing=1, unclear=1).items() if k != "denominators"}},
        ])
        pd.DataFrame(rows).to_csv(ROOT / "outputs/q1_sensitivities.csv", index=False)

    print({"first_reports": len(first), "action_cells": len(action), "readable_reports": len(readable_ids),
           "q1_all": full, "q1_reliability_passing": reliable,
           "model_support": support})
