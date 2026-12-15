# Phase 2 working record, 16 December 2026

Protocol v0.1.0 is frozen at DOI 10.5281/zenodo.25245783. Implementation is on the GitHub main branch and does not modify the tagged protocol.

## Completed

- Verified GitHub tag v0.1.0 against the Zenodo archive (99,061 bytes; matching MD5).
- Verified the Study 36 v1.1.0 Parquet SHA-256 values before importing the registered note fields.
- Applied the frozen rule coder to 958 eligible first reports (8,622 domain fields). One first report has no readable text; it is excluded from the readable coding frame.
- Completed the independent Claude Haiku 5.5 read. Of 957 readable first reports, 955 have valid initial AI output and two remain failed after the registered read/recovery workflow. The exact-agreement stratum contains 186 reports; the disagreement/failed-read stratum contains 771.
- Completed fresh label-blind adjudication on the disagreement/failed-read stratum. There are valid adjudication reads for 761 reports and ten unresolved reads. The pre-check frame has 8,613 readable-report-by-domain cells, including 91 cells coded missing.
- Read the ten later appearances for the prespecified same-disease sensitivity: nine structured outputs succeeded and one failed. These remain local.
- Built the blinded author-check workbook with 60 readable first reports, sampled 30 from the exact-agreement stratum and 30 from the disagreement/failed-read stratum (seed 13013). The workbook contains cleared report text and blank fields only. Its ID crosswalk and inclusion probabilities are stored separately in ignored local files.
- Created two pre-outcome figures for guidance expectations and cohort eligibility. They contain no action outcome estimates.

## Current author hold

The next step is the author's blind coding of the 60 reports in `data_local/hold2.xlsx`, using `docs/CODING_MANUAL.md`. Do not add machine labels, expectations, disease listing status, or IDs to the returned workbook. Keep the filled workbook separate until it is locked for comparison.

## Analysis and manuscript status

No outcome analysis or inferential model has been run. After the author workbook is returned, apply the registered reliability rules, then run the prespecified Bayesian analyses and complete the results, discussion, and manuscript assets. The existing manuscript contains only the cohort/guidance results and clearly marked outcome placeholders. Funding and competing-interest statements still require author confirmation before journal submission.

## Deviations and privacy

See `docs/DEVIATIONS.md` for the record of implementation deviations, including the missed pre-transmission redaction inspection and retry handling. Row-level text, coding, evidence spans, crosswalks, and reader outputs remain in ignored `data_local/` files and are not to be committed or released.
