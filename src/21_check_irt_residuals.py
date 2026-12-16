"""Check item-response score predictions and residual domain associations."""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.analysis import model_cells, coassessment
from zoor.models import fit, irt
from zoor.imports import ROOT

LOCAL = ROOT / "data_local"
OUT = ROOT / "outputs"


def corr(x, y):
    if np.std(x) == 0 or np.std(y) == 0:
        return np.nan
    return float(np.corrcoef(x, y)[0, 1])


if __name__ == "__main__":
    cells = pd.read_csv(LOCAL / "analysis_cells.csv", keep_default_na=False)
    reliability = pd.read_csv(LOCAL / "reliability_decisions.csv", keep_default_na=False)
    checks = {r.domain: {"usable": str(r.usable_for_model).lower() == "true"}
              for r in reliability.itertuples(index=False)}
    f = model_cells(cells, checks)
    components = coassessment(f)
    if len(components) != 1 or len(components[0]) < 2:
        raise ValueError("Expected one connected item-response component")
    f = f[f.domain.isin(components[0])].copy().reset_index(drop=True)
    summary, samples = fit(irt, f, seed=13100, scale=1.0)
    if summary.get("pass") is not True:
        summary, samples = fit(irt, f, seed=13100, scale=1.0, warmup=1800, draws=3000, target=.98)
    if summary.get("pass") is not True:
        raise ValueError("Base item-response fit no longer passes diagnostics")
    logits = np.asarray(samples["logits"])
    if logits.ndim != 2 or logits.shape[1] != len(f):
        raise ValueError("Unexpected posterior logit layout")
    y = f.y.to_numpy(dtype=float)
    ids = sorted(f.id.unique())
    id_positions = {ident: np.flatnonzero(f.id.to_numpy() == ident) for ident in ids}
    row_lookup = {(r.id, r.domain): i for i, r in enumerate(f.itertuples(index=False))}
    domain_order = sorted(f.domain.unique())
    rng = np.random.default_rng(13150)
    n_draws = min(1200, logits.shape[0])
    take = rng.choice(logits.shape[0], size=n_draws, replace=False)
    score_reps = np.zeros((n_draws, len(domain_order) + 1), dtype=int)
    domain_reps = np.zeros((n_draws, len(domain_order)), dtype=int)
    pair_obs = {pair: [] for pair in itertools.combinations(domain_order, 2)}
    pair_rep = {pair: [] for pair in itertools.combinations(domain_order, 2)}

    for k, draw in enumerate(take):
        p = expit(logits[draw])
        yrep = rng.binomial(1, p).astype(float)
        totals = {ident: int(yrep[pos].sum()) for ident, pos in id_positions.items()}
        score_reps[k] = np.bincount(list(totals.values()), minlength=len(domain_order) + 1)[:len(domain_order) + 1]
        for j, domain in enumerate(domain_order):
            ix = np.flatnonzero(f.domain.to_numpy() == domain)
            domain_reps[k, j] = int(yrep[ix].sum())
        for pair in pair_obs:
            left, right = pair
            shared = sorted(set(f.loc[f.domain.eq(left), "id"]) & set(f.loc[f.domain.eq(right), "id"]))
            li = np.asarray([row_lookup[(ident, left)] for ident in shared])
            ri = np.asarray([row_lookup[(ident, right)] for ident in shared])
            pair_obs[pair].append(corr(y[li] - p[li], y[ri] - p[ri]))
            pair_rep[pair].append(corr(yrep[li] - p[li], yrep[ri] - p[ri]))

    observed_score = np.bincount(
        f.groupby("id").y.sum().astype(int).to_numpy(), minlength=len(domain_order) + 1)[:len(domain_order) + 1]
    score_check = []
    for n_score, observed in enumerate(observed_score):
        vals = score_reps[:, n_score]
        score_check.append({"score": n_score, "observed_reports": int(observed),
                            "predictive_low_95": int(np.quantile(vals, .025)),
                            "predictive_median": float(np.median(vals)),
                            "predictive_high_95": int(np.quantile(vals, .975)),
                            "inside_interval": bool(np.quantile(vals, .025) <= observed <= np.quantile(vals, .975))})
    domain_check = []
    for j, domain in enumerate(domain_order):
        vals = domain_reps[:, j]
        observed = int(f.loc[f.domain.eq(domain), "y"].sum())
        domain_check.append({"domain": domain, "observed_documented": observed,
                             "predictive_low_95": int(np.quantile(vals, .025)),
                             "predictive_median": float(np.median(vals)),
                             "predictive_high_95": int(np.quantile(vals, .975)),
                             "inside_interval": bool(np.quantile(vals, .025) <= observed <= np.quantile(vals, .975))})
    residual_check = []
    for pair in pair_obs:
        obs = np.asarray(pair_obs[pair], dtype=float)
        rep = np.asarray(pair_rep[pair], dtype=float)
        obs, rep = obs[np.isfinite(obs)], rep[np.isfinite(rep)]
        residual_check.append({"domain_a": pair[0], "domain_b": pair[1],
                               "shared_reports": len(set(f.loc[f.domain.eq(pair[0]), "id"]) &
                                                       set(f.loc[f.domain.eq(pair[1]), "id"])),
                               "observed_residual_corr_median": float(np.median(obs)) if len(obs) else None,
                               "predictive_residual_corr_low_95": float(np.quantile(rep, .025)) if len(rep) else None,
                               "predictive_residual_corr_high_95": float(np.quantile(rep, .975)) if len(rep) else None,
                               "observed_median_within_predictive_interval": bool(
                                   len(obs) and len(rep) and np.quantile(rep, .025) <= np.median(obs) <= np.quantile(rep, .975))})
    result = {"seed": 13150, "posterior_draws_used": n_draws,
              "score_distribution": score_check, "domain_totals": domain_check,
              "residual_domain_associations": residual_check}
    (OUT / "irt_residual_checks.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(result)
