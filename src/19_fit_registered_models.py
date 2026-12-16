"""Fit only reliability-passing registered models; leave unsupported contrasts out."""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.analysis import model_cells, coassessment
from zoor.models import fit, irt, multilevel
from zoor.imports import ROOT

LOCAL = ROOT / "data_local"
OUT = ROOT / "outputs"


def py(value):
    if isinstance(value, dict):
        return {str(k): py(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [py(v) for v in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


def scalar_summary(values):
    x = np.asarray(values, dtype=float)
    return {"mean": float(x.mean()), "median": float(np.median(x)),
            "low_95": float(np.quantile(x, .025)), "high_95": float(np.quantile(x, .975))}


def run_with_retry(model, frame, seed, scale):
    summary, samples = fit(model, frame, seed=seed, scale=scale)
    attempts = [{"summary": summary, "diagnostics": summary["pass"]}]
    if summary.get("pass") is not True:
        summary, samples = fit(model, frame, seed=seed, scale=scale,
                               warmup=1800, draws=3000, target=.98)
        attempts.append({"summary": summary, "diagnostics": summary["pass"], "retry": True})
    return attempts, samples


if __name__ == "__main__":
    cells = pd.read_csv(LOCAL / "analysis_cells.csv", keep_default_na=False)
    reliability = pd.read_csv(LOCAL / "reliability_decisions.csv", keep_default_na=False)
    checks = {r.domain: {"usable": str(r.usable_for_model).lower() == "true"}
              for r in reliability.itertuples(index=False)}
    f = model_cells(cells, checks)
    if f.empty:
        raise ValueError("No reliability-passing outcome cells")
    components = coassessment(f)
    overlap = []
    for left, right in itertools.combinations(sorted(f.domain.unique()), 2):
        a, b = set(f.loc[f.domain.eq(left), "id"]), set(f.loc[f.domain.eq(right), "id"])
        overlap.append({"domain_a": left, "domain_b": right, "shared_reports": len(a & b),
                        "varies_in_both": bool(f[f.id.isin(a & b)].groupby("id").y.nunique().eq(2).any())})
    pd.DataFrame(overlap).to_csv(OUT / "domain_overlap_observed.csv", index=False)

    model_results = []
    domain_estimates = []
    seed = 13100
    for component_ix, component in enumerate(components):
        part = f[f.domain.isin(component)].copy()
        if len(component) < 2:
            continue
        attempts, samples = run_with_retry(irt, part, seed, 1.0)
        final = attempts[-1]["summary"]
        result = {"model": "item_response", "component": component_ix + 1,
                  "domains": component, "prior_scale": 1.0, "attempts": attempts}
        model_results.append(py(result))
        if final.get("pass") is True:
            order = sorted(component)
            b = np.asarray(samples["b"])
            for j, domain in enumerate(order):
                domain_estimates.append({"model": "item_response", "component": component_ix + 1,
                                         "prior_scale": 1.0, "domain": domain,
                                         "difficulty_b": scalar_summary(b[:, j])})
                ix = np.flatnonzero(part.domain.to_numpy() == domain)
                if "logits" in samples:
                    probs = expit(np.asarray(samples["logits"])[:, ix]).mean(axis=1)
                    domain_estimates[-1]["observed_combo_probability"] = scalar_summary(probs)
        seed += 1

    # Multilevel estimates are standardized over observed eligible combinations.
    attempts, samples = run_with_retry(multilevel, f, seed, 1.0)
    final = attempts[-1]["summary"]
    model_results.append(py({"model": "multilevel", "prior_scale": 1.0,
                             "domains": sorted(f.domain.unique()), "attempts": attempts}))
    if final.get("pass") is True and "logits" in samples:
        logits = np.asarray(samples["logits"])
        for domain in sorted(f.domain.unique()):
            ix = np.flatnonzero(f.domain.to_numpy() == domain)
            probability = expit(logits[:, ix]).mean(axis=1)
            domain_estimates.append({"model": "multilevel", "prior_scale": 1.0,
                                     "domain": domain, "standardized_probability": scalar_summary(probability),
                                     "n_cells": int(len(ix)), "n_reports": int(f.iloc[ix]["id"].nunique())})
    seed += 1

    # Registered doubled-prior-width sensitivity; the IRT latent scale stays fixed at one.
    for component_ix, component in enumerate(components):
        if len(component) < 2:
            continue
        part = f[f.domain.isin(component)].copy()
        attempts, samples = run_with_retry(irt, part, seed, 2.0)
        model_results.append(py({"model": "item_response", "component": component_ix + 1,
                                 "domains": component, "prior_scale": 2.0, "attempts": attempts}))
        seed += 1
    attempts, samples = run_with_retry(multilevel, f, seed, 2.0)
    if attempts[-1]["summary"]["pass"]:
        for domain, g in f.reset_index(drop=True).groupby("domain"):
            draws = expit(np.asarray(samples["logits"])[:, g.index]).mean(axis=1)
            domain_estimates.append({"model":"multilevel", "prior_scale":2.0, "domain":domain,
                "standardized_probability":scalar_summary(draws), "n_cells":len(g),
                "n_reports":g.id.nunique()})
    (OUT / "prior_sensitivity_diagnostics.json").write_text(
        json.dumps(py(attempts[-1]["summary"]), indent=2), encoding="utf8")
    model_results.append(py({"model": "multilevel", "prior_scale": 2.0,
                             "domains": sorted(f.domain.unique()), "attempts": attempts}))

    result = {"python": sys.version.split()[0], "numpyro": "0.19.0", "jax": "0.8.1",
              "device": "CPU", "candidate_cells": int(len(f)), "candidate_reports": int(f.id.nunique()),
              "domains": sorted(f.domain.unique()), "overlap_components": components,
              "models": model_results,
              "note": "No Q3 signal contrast was fitted because signal reliability failed the registered screen."}
    (OUT / "model_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    pd.DataFrame(domain_estimates).to_json(OUT / "model_domain_estimates.json", orient="records", indent=2)
    print({"cells": len(f), "reports": f.id.nunique(), "domains": sorted(f.domain.unique()),
           "components": components, "runs": [(x["model"], x.get("prior_scale"),
                x["attempts"][-1]["summary"]["pass"]) for x in model_results]})
