"""Score the locked blind author check and apply author overrides."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from zoor.imports import ROOT

LOCAL = ROOT / "data_local"
SEED = 13032
BOOTSTRAPS = 2000
ACTION = {"done": 1, "planned": 0, "not_done": 0, "silent": 0}
TRIGGER = {"present": 1, "absent": 0}
SIGNAL = {"before": 1, "timing_unknown": 1, "silent": 0}
DOMAINS = ["notification", "participation", "enquiry", "control", "joint follow-up",
           "human", "animal_death", "bite_event", "signal"]


def binary(domain, value):
    if domain in ("animal_death", "bite_event"):
        return TRIGGER.get(value, np.nan)
    if domain == "signal":
        return SIGNAL.get(value, np.nan)
    return ACTION.get(value, np.nan)


def metrics(author, predicted, weights):
    a = np.asarray(author, dtype=float)
    p = np.asarray(predicted, dtype=float)
    w = np.asarray(weights, dtype=float)
    keep = np.isfinite(a) & np.isfinite(p) & np.isfinite(w) & (w > 0)
    a, p, w = a[keep], p[keep], w[keep]
    if not len(a):
        return {"pairs": 0, "weighted_accuracy": None, "positive_agreement": None,
                "negative_agreement": None, "weighted_kappa": None,
                "author_positive": 0, "author_negative": 0, "usable": False}
    agree = float(np.average(a == p, weights=w))
    both1 = float(w[(a == 1) & (p == 1)].sum())
    both0 = float(w[(a == 0) & (p == 0)].sum())
    pos_den = float(w[a == 1].sum() + w[p == 1].sum())
    neg_den = float(w[a == 0].sum() + w[p == 0].sum())
    pos = 2 * both1 / pos_den if pos_den else None
    neg = 2 * both0 / neg_den if neg_den else None
    pa = float(np.average(a, weights=w))
    pp = float(np.average(p, weights=w))
    expected = pa * pp + (1 - pa) * (1 - pp)
    kappa = (agree - expected) / (1 - expected) if expected < 1 else None
    npos, nneg = int((a == 1).sum()), int((a == 0).sum())
    return {"pairs": len(a), "weighted_accuracy": agree, "positive_agreement": pos,
            "negative_agreement": neg, "weighted_kappa": kappa,
            "author_positive": npos, "author_negative": nneg,
            "usable": bool(npos > 0 and nneg > 0 and agree >= 0.90)}


def bootstrap_accuracy(frame, field, predicted_col, seed=SEED, draws=BOOTSTRAPS):
    rng = np.random.Generator(np.random.PCG64(seed))
    group_ids = {s: g.index.to_numpy() for s, g in frame.groupby("stratum")}
    estimates = []
    for _ in range(draws):
        picked = []
        for ids in group_ids.values():
            if len(ids):
                picked.extend(rng.choice(ids, size=len(ids), replace=True).tolist())
        b = frame.loc[picked]
        a = np.asarray([binary(field, v) for v in b.author])
        p = np.asarray([binary(field, v) for v in b[predicted_col]])
        w = b.weight.to_numpy(dtype=float)
        keep = np.isfinite(a) & np.isfinite(p)
        if keep.any():
            estimates.append(float(np.average(a[keep] == p[keep], weights=w[keep])))
    if not estimates:
        return [None, None]
    return [float(np.quantile(estimates, .025)), float(np.quantile(estimates, .975))]


if __name__ == "__main__":
    keys = pd.read_csv(LOCAL / "hold2_key_local.csv", keep_default_na=False)
    author = pd.read_csv(LOCAL / "hold2_author_locked.csv", keep_default_na=False)
    author["value"] = author.value.astype(str).str.strip()
    author_map = {(r.id, r.domain): r.value for r in author.itertuples(index=False)}
    strata = {r.id: str(r.agreement).strip().lower() in {"true", "1"}
              for r in keys.itertuples(index=False)}
    weights = keys.set_index("id").weight.astype(float).to_dict()

    rules_df = pd.read_csv(LOCAL / "rule_first_reports.csv", keep_default_na=False)
    rule = {(r.id, r.domain): r.value for r in rules_df.itertuples(index=False)}
    initial = {}
    for line in (LOCAL / "claude_first_reports.jsonl").read_text(encoding="utf8").splitlines():
        if line:
            row = json.loads(line)
            initial[row["id"]] = row["fields"]
    pre = pd.read_csv(LOCAL / "precheck_adjudicated.csv", keep_default_na=False)
    status = pd.read_csv(LOCAL / "reader_agreement.csv", keep_default_na=False)
    for ident in status.loc[status.disagreement_fields.isin(["invalid_read","failed_read"]), "id"]:
        initial.pop(ident, None)
    pre_map = {(r.id, r.domain): r.value for r in pre.itertuples(index=False)}

    samples = []
    comparison_sources = {"rule": rule, "initial_ai": {}, "precheck_adjudicated": pre_map}
    for ident, fields in initial.items():
        for domain, value in fields.items():
            comparison_sources["initial_ai"][(ident, domain)] = value["value"]

    for (ident, domain), value in author_map.items():
        row = {"id": ident, "domain": domain, "author": value,
               "stratum": bool(strata[ident]), "weight": float(weights[ident])}
        for source, mapping in comparison_sources.items():
            row[source] = mapping.get((ident, domain), "missing")
        samples.append(row)
    sample = pd.DataFrame(samples)

    reports = []
    confusion = []
    reliability_rows = []
    for domain in DOMAINS:
        d = sample[sample.domain.eq(domain)].copy().reset_index(drop=True)
        for source in comparison_sources:
            raw = d[d.author.ne("missing") & d[source].ne("missing")]
            raw_exact = float(raw.author.eq(raw[source]).mean()) if len(raw) else None
            a = np.asarray([binary(domain, x) for x in d.author])
            p = np.asarray([binary(domain, x) for x in d[source]])
            m = metrics(a, p, d.weight)
            m.update({"domain": domain, "comparison": source,
                      "raw_category_pairs": len(raw), "raw_category_exact_agreement": raw_exact,
                      "weighted_accuracy_95ci": bootstrap_accuracy(d, domain, source) if source == "precheck_adjudicated" else None})
            reports.append(m)
            for av in (0, 1):
                for pv in (0, 1):
                    mask = np.isfinite(a) & np.isfinite(p) & (a == av) & (p == pv)
                    confusion.append({"domain": domain, "comparison": source,
                                      "author_binary": av, "reader_binary": pv,
                                      "n": int(mask.sum()),
                                      "weighted_n": float(d.weight.to_numpy()[mask].sum())})
        pre_metrics = next(r for r in reports if r["domain"] == domain and r["comparison"] == "precheck_adjudicated")
        reason = "passes" if pre_metrics["usable"] else (
            "fails: author sample lacks both binary classes" if not (pre_metrics["author_positive"] and pre_metrics["author_negative"])
            else "fails: weighted binary agreement below 0.90")
        reliability_rows.append({"domain": domain, "usable_for_model": pre_metrics["usable"],
                                 "reason": reason, "weighted_accuracy": pre_metrics["weighted_accuracy"],
                                 "ci_low": pre_metrics["weighted_accuracy_95ci"][0] if pre_metrics["weighted_accuracy_95ci"] else None,
                                 "ci_high": pre_metrics["weighted_accuracy_95ci"][1] if pre_metrics["weighted_accuracy_95ci"] else None})

    corrected = pre.copy()
    corrected["source_after_author_check"] = "precheck_adjudicated"
    author_idx = {(r.id, r.domain): r.value for r in author.itertuples(index=False)}
    corrected["value"] = [author_idx.get((r.id, r.domain), r.value)
                           for r in corrected.itertuples(index=False)]
    corrected["source_after_author_check"] = [
        "author_check" if (r.id, r.domain) in author_idx else "precheck_adjudicated"
        for r in corrected.itertuples(index=False)]
    checked = corrected.source_after_author_check.eq("author_check")
    corrected.loc[checked, ["start", "end"]] = None
    corrected.loc[checked, "reason"] = "Locked author reading (no span collected)"

    pd.DataFrame(reports).to_csv(LOCAL / "hold2_reliability.csv", index=False)
    pd.DataFrame(confusion).to_csv(LOCAL / "hold2_confusion.csv", index=False)
    pd.DataFrame(reliability_rows).to_csv(LOCAL / "reliability_decisions.csv", index=False)
    corrected.to_csv(LOCAL / "author_corrected_coding.csv", index=False)
    summary = {
        "locked_author_sha256": json.loads((LOCAL / "hold2_author_validation.json").read_text())["sha256"],
        "sample_reports": int(sample.id.nunique()),
        "seed": SEED,
        "bootstrap_draws": BOOTSTRAPS,
        "reliability_decisions": reliability_rows,
        "model_usable_domains": [r["domain"] for r in reliability_rows if r["usable_for_model"]],
        "model_excluded_domains": [r["domain"] for r in reliability_rows if not r["usable_for_model"]],
    }
    (LOCAL / "hold2_scoring_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print(summary)
