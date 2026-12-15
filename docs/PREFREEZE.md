# Study 13 pre-registration checks, 15 December 2026

**Author hold 1 is complete. The protocol remains unpublished.** This record covers local preparation only.
There is no registration DOI, authorisation to publish or permission to start real-note coding.

## Decisions and provenance

The eight yes marks in Review F6 through F13 were the only changed cell values on six sheets. The author
confirmed them together. The blank formatted file had been saved over. The separately preserved blank export
provided the comparison, with all 39 source links checked against the register. The returned workbook and its
archived copy have identical SHA-256 hashes. See [the approval record](../data/approval_manifest.json) for
the hashes of the return, comparison export and unchanged proposed tables at commit 87a73ed.

The 480 label decisions and 370 dated action rows are unchanged. Of 958 eligible first reports across 14
diseases, 780 have a routine expectation, none has only conditional expectations and 178 have neither.
These counts precede any assessment of readability or recorded actions. Control has no routine pairs in
[the overlap table](../outputs/domain_overlap.csv). Recheck connectivity on observed, reliable cells.
The study 36 release fixes the code and released tables. The two local Parquet extracts are pinned separately.
Reproduction needs those exact local files. Only identifying table keys were projected from the Parquets.
No new note reading, AI extraction, author validation sample or study inference took place.

## Synthetic checks

Run `python src/06_synthetic.py` using C:\Python314. The [diagnostic record](../outputs/synthetic_checks.json)
contains 48 artificial IDs and 176 binary cells in aggregate, generated with seed 13060. Python 3.14.0,
NumPyro 0.19.0 and JAX 0.8.1 ran on CPU. Four sequential chains used 1,000 warm-up and 1,500 retained
iterations with target acceptance 0.93. A single retry used 1,800 and 3,000 respectively with target 0.98.
Require R-hat below 1.01, both effective sample sizes at least 400 and zero divergences.

| Model | Prior width | Seed | Max R-hat | Min bulk ESS | Min tail ESS | Divergences | Decision |
|---|---|---|---:|---:|---:|---:|---|
| Item response | Base | 13061 | 1.0035 | 8590 | 3518 | 0 | Pass |
| Multilevel | Base | 13062 | 1.0037 | 1672 | 1650 | 1 | Retry |
| Multilevel | Base | 13072 | 1.0019 | 4811 | 4752 | 0 | Pass |
| Item response | Double | 13063 | 1.0035 | 10488 | 3637 | 0 | Pass |
| Multilevel | Double | 13064 | 1.0306 | 89 | 26 | 330 | Retry |
| Multilevel | Double | 13074 | 1.0016 | 3262 | 3343 | 1 | Withhold |

The eight artificial IDs with all-zero scores fell within the prior and posterior 95% predictive intervals
of all three passing runs. The JSON also records score frequencies and domain and disease totals. Retain
failed runs for diagnosis only. The wider multilevel sensitivity failed the preset rule even after retry.
Do not infer prior robustness or use its estimates. These checks establish neither real-data fit nor
measurement accuracy.

## Review and release boundary

- The protocol covers the questions, population and week gaps, first-report rule, eligibility, blind
  reading, validation, models, causal diagram, human control, listing comparison, sensitivities and reporting.
  It records prior feasibility reading, public-document ethics scope, single authorship, AI disclosure,
  journal constraints and the deviations procedure.
- Independent review led to tests for human versus animal events, veterinary requests, later readable
  appearances under the same disease, listing flags, component separation, reliability and diagnostic checks.
  The example with 1/1 and 1/3 yields 2/3 per outbreak and 1/2 pooled. Tests verify the secondary disease
  keys separately without adding listing status to the coding frame. The full local suite passed 56 tests.
- Workbook generation now checks for existing workbooks before export. A separate test directory with a
  sentinel blank export confirmed that the builder stopped and preserved it. Approval checks rehash the
  blank export on each invocation.
- Only repository metadata, licences, documentation, source, tests, public crosswalks, source registers,
  hashes and aggregate checks belong in a release. Keep local data, evidence, workbooks, reviewed copies,
  dependencies and unit-level outputs outside the archive.
- Before release, confirm the reader identifier and settings to record, review the archive again and obtain
  explicit publishing authority. Registration checks are a separate task. Verify the published version DOI
  and release bytes before either reader sees a real note. Author hold 2 remains pending.


## Post registration update, 15 December 2026

Protocol v0.1.0 was published at https://doi.org/10.5281/zenodo.25245783. The public version record reports
10.5281/zenodo.25245783 and archive MD5 d41f2f4a3c7e3bb3ccafba6ef1b94022, matching the locally built tagged
archive. The concept DOI is 10.5281/zenodo.25245782. GitHub repository and release v0.1.0 are public.
The outcomes workflow is now in Phase 2. A first report rule pass was run locally for all 958 eligible reports
using the two hash verified study 36 extracts. It produced 8,622 field rows and identified one empty note.
The rows and evidence offsets stay under ignored data_local/. No independent AI pass, author check or inferential
analysis is yet represented by that pass. The draft manuscript and figures describe eligibility and guidance
only. Outcome result sections remain placeholders pending independent coding and hold 2.
