"""Create aggregate manuscript tables, figures, and the secondary listing comparison."""
import shutil
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zoor.analysis import score, secondary_keys
from zoor.imports import ROOT, T

LOCAL = ROOT / "data_local"
OUT = ROOT / "outputs"
MANUSCRIPT = ROOT.parent.parent / "manuscripts" / "13_zoonotic_outbreak_response"
TABLES = MANUSCRIPT / "tables"
FIGURES = MANUSCRIPT / "figures"


def DOMAINS_INDEX(domain):
    return ["notification", "participation", "enquiry", "control", "joint follow-up"].index(domain)


if __name__ == "__main__":
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    cells = pd.read_csv(LOCAL / "analysis_cells.csv", keep_default_na=False)
    scored = score(cells)
    applicable = scored[scored.eligible].copy()
    domain_table = pd.read_csv(OUT / "q1_disease_domain.csv", keep_default_na=False)
    reliability = pd.read_csv(LOCAL / "reliability_decisions.csv", keep_default_na=False)

    report = applicable.groupby(["disease", "id"], as_index=False).agg(
        report_coverage=("y", "mean"), scored_domains=("y", "count"),
        applicable_domains=("domain", "size"), documented_domains=("y", "sum"))
    disease_summary = report.groupby("disease").agg(
        applicable_reports=("id", "nunique"), scored_reports=("report_coverage", "count"),
        report_coverage=("report_coverage", "mean"),
        scored_cells=("scored_domains", "sum"), applicable_cells=("applicable_domains", "sum"),
        documented=("documented_domains", "sum")).reset_index()
    cohort = cells.groupby("disease").id.nunique().rename("cohort_reports").reset_index()
    disease_summary = cohort.merge(disease_summary, on="disease", how="left", validate="one_to_one")
    for col in ("applicable_reports", "scored_reports", "scored_cells", "applicable_cells", "documented"):
        disease_summary[col] = disease_summary[col].fillna(0).astype(int)
    low_high = []
    for disease, group in report.dropna(subset=["report_coverage"]).groupby("disease"):
        vals = group.report_coverage.to_numpy()
        rng = np.random.default_rng(13031 + sorted(report.disease.unique()).index(disease))
        boots = rng.choice(vals, size=(2000, len(vals)), replace=True).mean(axis=1)
        low_high.append({"disease": disease, "low_95": float(np.quantile(boots, .025)),
                         "high_95": float(np.quantile(boots, .975))})
    disease_summary = disease_summary.merge(pd.DataFrame(low_high), on="disease", how="left")
    disease_summary["coverage_percent"] = disease_summary.report_coverage * 100
    disease_summary.to_csv(OUT / "q1_disease_summary.csv", index=False)
    domain_table.to_csv(TABLES / "table2_disease_domain.csv", index=False)
    disease_summary.to_csv(TABLES / "table1_disease_summary.csv", index=False)
    pd.read_csv(OUT / "q1_sensitivities.csv").to_csv(TABLES / "table4_sensitivity.csv", index=False)

    # Study 12 list labels are a secondary, disease-level description only.
    crosswalk = pd.read_csv(T / "outputs/full/p1_crosswalk.csv", keep_default_na=False)
    all_diseases = sorted(cells.disease.unique())
    study12_ids = secondary_keys(pd.Series(all_diseases))
    mapping = pd.DataFrame({"disease": all_diseases, "disease_id": study12_ids})
    listing = mapping.merge(crosswalk, on="disease_id", how="left", validate="one_to_one")
    if not listing.in_scope.eq("yes").all() or listing.disease_id.isna().any() or listing.disease_id.isin(crosswalk.disease_id).sum() != len(mapping):
        raise ValueError("Study 12 listing crosswalk did not match all Study 13 diseases")
    listing = listing.merge(disease_summary, on="disease", validate="one_to_one")
    listing["human_listed"] = listing[["on_idsp_p", "on_idsp_l"]].eq("yes").any(axis=1)
    listing["animal_listed"] = listing.on_animal_schedule.eq("yes")
    listing["listing_class"] = np.select(
        [listing.human_listed & listing.animal_listed, listing.human_listed, listing.animal_listed],
        ["both", "human only", "animal only"], default="neither")
    listing.to_csv(OUT / "q1_listing_comparison.csv", index=False)
    listing.to_csv(TABLES / "table3_listing_comparison_secondary.csv", index=False)

    # Figure 3: equal-report documentation coverage by disease.
    plot = disease_summary.dropna(subset=["report_coverage"]).sort_values("report_coverage")
    fig, ax = plt.subplots(figsize=(9.5, 6.2), layout="constrained")
    y = np.arange(len(plot))
    ax.errorbar(plot.report_coverage * 100, y,
                xerr=[(plot.report_coverage - plot.low_95) * 100,
                      (plot.high_95 - plot.report_coverage) * 100],
                fmt="o", color="#126e68", ecolor="#6e9e9a", capsize=2)
    ax.axvline(float(pd.read_csv(OUT / "q1_coverage.csv").iloc[0]["mean"]) * 100,
               color="#9b4d36", linestyle="--", linewidth=1,
               label="Equal-report mean")
    ax.set_yticks(y, [f"{r.disease} (n={int(r.scored_reports)})" for r in plot.itertuples()])
    ax.set_xlabel("Expected action domains documented (%)")
    ax.set_title("Documentation coverage by disease")
    ax.legend(frameon=False)
    fig.savefig(OUT / "figure3_coverage_by_disease.png", dpi=300)
    fig.savefig(FIGURES / "figure3_coverage_by_disease.png", dpi=300)
    plt.close(fig)

    # Figure 4: pooled cell proportions, with reliability failures flagged.
    domain_rows = []
    for domain, group in applicable.groupby("domain"):
        observed = group[group.y.notna()]
        per_report = observed.groupby(["disease", "id"], as_index=False).y.mean()
        n = len(per_report)
        estimate = float(observed.y.mean()) if len(observed) else np.nan
        # Bootstrap reports within disease; aggregate domains by their valid report cells.
        rng = np.random.default_rng(13131 + DOMAINS_INDEX(domain))
        strata = [g.y.to_numpy() for _, g in per_report.groupby("disease") if len(g)]
        sims = np.empty(2000)
        for i in range(2000):
            samples = [rng.choice(g, size=len(g), replace=True) for g in strata]
            sims[i] = sum(a.sum() for a in samples) / sum(len(a) for a in samples)
        decision = reliability.loc[reliability.domain.eq(domain), "usable_for_model"].iloc[0]
        domain_rows.append({"domain": domain, "estimate": estimate, "n_cells": int(len(observed)),
                            "n_reports": int(per_report.id.nunique()), "low_95": float(np.quantile(sims, .025)),
                            "high_95": float(np.quantile(sims, .975)),
                            "reliability_pass": str(decision).lower() == "true"})
    domain_frame = pd.DataFrame(domain_rows).sort_values("estimate")
    domain_frame.to_csv(OUT / "q1_domain_summary.csv", index=False)
    domain_frame.to_csv(TABLES / "table5_domain_summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.7), layout="constrained")
    y = np.arange(len(domain_frame))
    colors = ["#126e68" if x else "#ad7257" for x in domain_frame.reliability_pass]
    for i, row in enumerate(domain_frame.itertuples()):
        ax.errorbar(row.estimate * 100, i,
                    xerr=[[(row.estimate - row.low_95) * 100], [(row.high_95 - row.estimate) * 100]],
                    fmt="o", color=colors[i], capsize=2)
    ax.set_yticks(y, [f"{r.domain} (n={r.n_cells})" for r in domain_frame.itertuples()])
    ax.set_xlabel("Documented among applicable, scored cells (%)")
    ax.set_title("Observed action-domain documentation")
    ax.text(.01, -.19, "Brown markers failed the author reliability screen; descriptive estimates only.",
            transform=ax.transAxes, fontsize=8)
    fig.savefig(OUT / "figure4_domain_coverage.png", dpi=300)
    fig.savefig(FIGURES / "figure4_domain_coverage.png", dpi=300)
    plt.close(fig)
    print({"diseases": len(disease_summary), "listing_rows": len(listing),
           "figures": ["figure3_coverage_by_disease.png", "figure4_domain_coverage.png"]})
