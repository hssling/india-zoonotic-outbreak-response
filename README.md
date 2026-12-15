# Study 13. Animal-side response recorded in India's zoonotic outbreak reports, 2017-2026

**Protocol v0.1.0 frozen 15 December 2026.** [Author hold 1](docs/HOLD1.md) accepted all eight items without amendments. The public version DOI is recorded in CITATION.cff and the portfolio tracker. The [protocol](docs/ANALYSIS_PLAN.md) and [pre-registration review](docs/PREFREEZE.md) describe prior feasibility work and the checks completed before release.

No outbreak outcome fields have been coded. This repository holds protocol and software. Local source extracts, reports, author workbooks, text, evidence spans and unit-level data are excluded.

## Verification

The protocol and analysis code are archived at [release v0.1.0](https://github.com/hssling/india-zoonotic-outbreak-response/tree/v0.1.0) and the corresponding Zenodo version record. Run the synthetic check with python src/06_synthetic.py in Python 3.14 using NumPyro 0.19.0 and JAX 0.8.1. The checked synthetic results are in outputs/synthetic_checks.json. No script transmits note text or initiates an AI reader.

## Inputs

The import uses [study 36 v1.1.0](https://doi.org/10.5281/zenodo.25198583) and the secondary comparison uses [study 12 v1.0.0](https://doi.org/10.5281/zenodo.24996850). Their source Parquets and crosswalk remain external to this release.

## Reproduction

Use the manifest and hashes in data/input_manifest.csv to verify locally available study 36 inputs. The import reads only identifying keys from the Parquets. Study 12 listing information remains a secondary comparison and is excluded from outcome coding. Review the analysis plan, coding manual and deviations register before Phase 2.

## Licence

Code: MIT (LICENSE). Derived aggregate outputs: CC BY 4.0 (LICENSE-DATA).
