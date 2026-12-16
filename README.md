# Study 13. Animal-side response recorded in India's zoonotic outbreak reports, 2017-2026

**Protocol v0.1.0 frozen 15 December 2026.** [Author hold 1](docs/HOLD1.md) accepted all eight items without amendments. The public version DOI is recorded in CITATION.cff and the portfolio tracker. The [protocol](docs/ANALYSIS_PLAN.md) and [pre-registration review](docs/PREFREEZE.md) describe prior feasibility work and the checks completed before release.

The [analysis record](docs/PHASE2.md) reports a corrected equal-report estimate of 3.19% across 757 reports. See the [correction and departures](docs/DEVIATIONS.md) before using earlier summaries. The registered protocol remains at v0.1.0. Local source extracts, reports, author workbooks, evidence spans and unit-level readings are excluded.

## Verification

The [registered release](https://github.com/hssling/india-zoonotic-outbreak-response/tree/v0.1.0) contains synthetic checks. Later reader scripts on main can send text externally. The correction and audit use saved readings locally.

## Inputs

The import uses [study 36 v1.1.0](https://doi.org/10.5281/zenodo.25198583) and the secondary comparison uses [study 12 v1.0.0](https://doi.org/10.5281/zenodo.24996850). Their source Parquets and crosswalk remain external to this release.

## Reproduction

Use data/input_manifest.csv and the sibling checkouts specified in the plan. With the original locked reading ledgers and author return, run scripts 14, 17, 18, 19, 21, 20, 23, 24 and 25 in that order. Script 19 retains estimates under both prior widths. Script 22 is an optional recovery utility. Scripts 20, 23–25 export to the portfolio manuscript directory. Python 3.14, NumPyro 0.19.0 and JAX 0.8.1 on CPU were used. The local derivatives and adjudication records are required for exact reproduction. Public files alone cannot reconstruct those readings.

## Licence

Code: MIT (LICENSE). Derived aggregate outputs: CC BY 4.0 (LICENSE-DATA).
