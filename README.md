# What animal-side response is recorded in India's zoonotic outbreak reports, 2017-2026?

Code and derived outputs for a study by Siddalingaiah H S.

**Status on 15 Dec 2026** — protocol draft at [author hold 1](docs/HOLD1.md).
The [analysis plan](docs/ANALYSIS_PLAN.md) and both crosswalks are proposals. No release, DOI or outcome coding.

## Inputs

The parse is from [study 36 v1.1.0](https://doi.org/10.5281/zenodo.25198583). Both original Parquets are
local derivatives outside Git. Verify the sibling study checkouts, tagged bytes and local hashes against
`data/input_manifest.csv`. [Study 12 v1.0.0](https://doi.org/10.5281/zenodo.24996850) supplies the later listing
comparison. Its archived public guidance is used separately. The listing class never enters the first-report frame.

## Rebuild the draft batch

Use Python 3.14 on Windows in this directory. Keep the two sibling repositories under their original names.
The import and cohort scripts require the local study 36 extracts. Source validation requires the study 12
archive and registered public captures under `data_raw/`. For a fresh local reproduction use the URLs and
byte hashes in `data/sources.csv`. Each local capture has a companion `<filename>.json` containing
`[url, HTTP status, byte count, sha256]`. Failed attempts are recorded in `data/search_log.csv`.
Source bytes and reviewed copies are not redistributed.

```powershell
C:\Python314\python.exe src/01_import.py
C:\Python314\python.exe src/02_cohort.py
C:\Python314\python.exe src/03_guidance.py
C:\Python314\python.exe src/04_review.py
node src/review.mjs
C:\Python314\python.exe -m pytest -q
```

For the workbook, make `@oai/artifact-tool` available to Node. With the Codex runtime, run a copy of
`src/review.mjs` from `data_local/` beside a junction to the runtime's node_modules, keeping the repository
as working directory. The builder invokes `src/finish_review.py` for Excel filters, frozen headings and native
links. It refuses to replace an existing `data_local/hold1.xlsx`. The delivered workbook also received
font and print formatting. Compare the keyed contents, as re-exporting may change file bytes.
The local integration tests require the inputs and saved workbook. The approval and registration steps
are intentionally pending. The phase plan lives in the portfolio at
`docs/superpowers/plans/2026-12-15-study13-phase1-to-registration.md`.

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan and data notes |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. The DOI is added at the first release.
