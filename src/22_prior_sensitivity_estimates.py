"""Retain standardized domain estimates from the registered doubled-prior fit."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.analysis import model_cells
from zoor.imports import ROOT
from zoor.models import fit, multilevel

LOCAL = ROOT / "data_local"
OUT = ROOT / "outputs"

if __name__ == "__main__":
    cells = pd.read_csv(LOCAL / "analysis_cells.csv", keep_default_na=False)
    reliability = pd.read_csv(LOCAL / "reliability_decisions.csv", keep_default_na=False)
    checks = {r.domain: {"usable": str(r.usable_for_model).lower() == "true"}
              for r in reliability.itertuples(index=False)}
    frame = model_cells(cells, checks)
    summary, samples = fit(multilevel, frame, seed=13103, scale=2.0)
    if not summary.get("pass") or "logits" not in samples:
        raise RuntimeError(f"Registered prior sensitivity failed: {summary}")
    logits = np.asarray(samples["logits"])
    estimates = []
    for domain in sorted(frame.domain.unique()):
        ix = np.flatnonzero(frame.domain.to_numpy() == domain)
        draws = expit(logits[:, ix]).mean(axis=1)
        estimates.append({"model": "multilevel", "prior_scale": 2.0, "domain": domain,
                          "standardized_probability": {
                              "mean": float(draws.mean()),
                              "median": float(np.median(draws)),
                              "low_95": float(np.quantile(draws, .025)),
                              "high_95": float(np.quantile(draws, .975))},
                          "n_cells": int(len(ix)),
                          "n_reports": int(frame.iloc[ix].id.nunique())})
    path = OUT / "model_domain_estimates.json"
    current = json.loads(path.read_text(encoding="utf8"))
    current = [x for x in current if not (x.get("model") == "multilevel" and
                                           x.get("prior_scale") == 2.0)]
    current.extend(estimates)
    path.write_text(json.dumps(current, indent=2) + "\n", encoding="utf8")
    (OUT / "prior_sensitivity_diagnostics.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8")
    print({"estimates": estimates, "max_rhat": summary["max_rhat"],
           "min_bulk": summary["min_bulk"], "min_tail": summary["min_tail"],
           "divergences": summary["divergences"]})
