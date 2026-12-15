"""Build aggregate-only model, reliability, and diagnostic manuscript assets."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from zoor.imports import ROOT

OUT = ROOT / "outputs"
TABLES = ROOT.parent.parent / "manuscripts" / "13_zoonotic_outbreak_response" / "tables"
FIGURES = ROOT.parent.parent / "manuscripts" / "13_zoonotic_outbreak_response" / "figures"


if __name__ == "__main__":
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    estimates = pd.DataFrame(json.loads((OUT / "model_domain_estimates.json").read_text()))
    rows = []
    for domain in ["enquiry", "notification", "participation"]:
        vals = estimates[(estimates.model == "multilevel") & (estimates.domain == domain)]
        base = vals[vals.prior_scale == 1.0].iloc[0]
        wide = vals[vals.prior_scale == 2.0].iloc[0]
        rows.append({"domain": domain, "n_cells": int(base.n_cells),
                     "n_reports": int(base.n_reports),
                     "base_mean": base.standardized_probability["mean"],
                     "base_low_95": base.standardized_probability["low_95"],
                     "base_high_95": base.standardized_probability["high_95"],
                     "double_prior_mean": wide.standardized_probability["mean"],
                     "double_prior_low_95": wide.standardized_probability["low_95"],
                     "double_prior_high_95": wide.standardized_probability["high_95"]})
    model_table = pd.DataFrame(rows)
    model_table.to_csv(TABLES / "table6_multilevel_estimates.csv", index=False)

    reliability = pd.read_csv(ROOT / "data_local" / "reliability_decisions.csv", keep_default_na=False)
    reliability.rename(columns={"weighted_accuracy": "weighted_author_accuracy",
                                "usable_for_model": "model_eligible"}, inplace=True)
    reliability.to_csv(TABLES / "table7_author_reliability.csv", index=False)

    # Publish the reviewed expectation matrix without copying source quotations.
    expected = pd.read_csv(ROOT / "data" / "expected_actions.csv", keep_default_na=False)
    expected.drop(columns=["passage", "review", "cell_id"], errors="ignore").to_csv(
        TABLES / "tableS1_expected_actions.csv", index=False)

    results = json.loads((OUT / "model_results.json").read_text())
    diagnostic_rows = []
    for model in results["models"]:
        attempt = model["attempts"][-1]
        s = attempt["summary"]
        row = {"model": model["model"], "prior_scale": model["prior_scale"],
               "seed": s["seed"], "max_rhat": s["max_rhat"],
               "min_bulk_ess": s["min_bulk"], "min_tail_ess": s["min_tail"],
               "divergences": s["divergences"], "diagnostics_pass": s["pass"],
               "observed_all_zero_reports": s["observed"]["all_zero"][1],
               "ppc_all_zero_low": s["posterior"]["all_zero"][0],
               "ppc_all_zero_median": s["posterior"]["all_zero"][1],
               "ppc_all_zero_high": s["posterior"]["all_zero"][2]}
        for j, domain in enumerate(["enquiry", "notification", "participation"]):
            row[f"observed_{domain}"] = s["observed"]["domain"][1][j]
            row[f"ppc_{domain}_low"] = s["posterior"]["domain"][0][j]
            row[f"ppc_{domain}_median"] = s["posterior"]["domain"][1][j]
            row[f"ppc_{domain}_high"] = s["posterior"]["domain"][2][j]
        for score, observed, bounds in zip(range(4), s["observed"]["scores"],
                                           s["posterior"]["scores"]):
            row[f"observed_score_{score}"] = observed
            row[f"ppc_score_{score}_median"] = bounds
        diagnostic_rows.append(row)
    pd.DataFrame(diagnostic_rows).to_csv(TABLES / "table8_model_diagnostics.csv", index=False)

    residual = json.loads((OUT / "irt_residual_checks.json").read_text())
    pd.DataFrame(residual["score_distribution"]).to_csv(OUT / "irt_score_checks.csv", index=False)
    pd.DataFrame(residual["domain_totals"]).to_csv(OUT / "irt_domain_total_checks.csv", index=False)
    pd.DataFrame(residual["residual_domain_associations"]).to_csv(
        TABLES / "table9_irt_residual_checks.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.5, 4.5), layout="constrained")
    y = np.arange(len(model_table))
    ax.errorbar(model_table.base_mean * 100, y + .10,
                xerr=[(model_table.base_mean - model_table.base_low_95) * 100,
                      (model_table.base_high_95 - model_table.base_mean) * 100],
                fmt="o", color="#126e68", capsize=2, label="Base prior")
    ax.errorbar(model_table.double_prior_mean * 100, y - .10,
                xerr=[(model_table.double_prior_mean - model_table.double_prior_low_95) * 100,
                      (model_table.double_prior_high_95 - model_table.double_prior_mean) * 100],
                fmt="s", color="#ad7257", capsize=2, label="Doubled prior scale")
    ax.set_yticks(y, model_table.domain)
    ax.set_xlabel("Standardized documentation probability (%)")
    ax.set_title("Multilevel estimates by action domain")
    ax.legend(frameon=False)
    fig.savefig(FIGURES / "figure5_multilevel_estimates.png", dpi=300)
    fig.savefig(OUT / "figure5_multilevel_estimates.png", dpi=300)
    plt.close(fig)
    print({"model_rows": len(model_table), "diagnostic_rows": len(diagnostic_rows),
           "reliability_rows": len(reliability), "irt_residual_rows": len(residual["residual_domain_associations"])})
