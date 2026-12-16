# Phase 2 working record, 16 December 2026

Protocol v0.1.0 is frozen at DOI 10.5281/zenodo.25245783. Implementation is on the GitHub main branch and does not modify the tagged protocol.

## Completed

- Verified GitHub tag v0.1.0 against the Zenodo archive (99,061 bytes; matching MD5).
- Verified the Study 36 v1.1.0 Parquet SHA-256 values before importing the registered note fields.
- Applied the frozen rule coder to 958 eligible first reports (8,622 domain fields). One first report has no readable text; it is excluded from the readable coding frame.
- Completed the independent Claude Haiku 5.5 read. Of 957 readable first reports, 955 have valid initial AI output and two remain failed after the registered read/recovery workflow. The exact-agreement stratum contains 186 reports; the disagreement/failed-read stratum contains 771.
- Completed fresh label-blind adjudication on the disagreement/failed-read stratum. There are valid adjudication reads for 761 reports and ten unresolved reads. The pre-check frame has 8,613 readable-report-by-domain cells, including 28 missing fields after the correction described in DEV-05.
- Read the ten later appearances for the prespecified same-disease sensitivity: nine structured outputs succeeded and one failed. These remain local.
- Built the blinded author-check workbook with 60 readable first reports, sampled 30 from the exact-agreement stratum and 30 from the disagreement/failed-read stratum (seed 13013). The workbook contains cleared report text and blank fields only. Its ID crosswalk and inclusion probabilities are stored separately in ignored local files.
- Created two pre-outcome figures for guidance expectations and cohort eligibility. They contain no action outcome estimates.

## Author check and reliability screen

- The returned 60-row workbook was validated against the issued tokens/text and locked locally as `data_local/hold2_return_locked.xlsx` (SHA-256 `c4b2cf3300acdf642270652d89727d8be7c53b6f241d9427298051f5b2b188d1`). All 540 domain/trigger/action cells were completed with valid values; no formulas or external links were present.
- Author weighted accuracy passed 0.90 for notification (1.000), participation (0.994), enquiry (0.938), and generic human action (0.942). Signal failed (0.862). Control, joint follow-up, animal-death, and bite-event checks lacked both author classes and cannot enter their registered models. Author labels replace automated values for checked fields.
- Accordingly, fit only the reliability-passing routine domains notification, participation, and enquiry. Do not fit Q3 signal/action, its human-action negative control, or conditional trigger-dependent cells. These are unavailable under the frozen screen, not null results.

## Analyses completed

- The corrected primary documentation mean was 3.19% (95% bootstrap interval 2.21–4.15%) across 757 reports. Before applying the locked author answers it was 3.28%. The pooled proportion was 52/1,830 (2.84%). The equal-disease mean was 5.14%. There were 1,862 applicable entries, including 31 unclear and one missing answer. The scored entries comprised 52 ongoing or completed actions, nine plans, 1,769 silent fields and no explicit negatives.
- Of 780 reports with expectations, 23 could not be scored, all for Japanese encephalitis. Of 748 completely scored reports, 43 recorded any action and 11 recorded all. Each of the latter had one expectation.
- Coverage was 3.70% for the three action fields passing the screen, 2.83% for reconciled reports, 3.09% excluding 2026 and 3.68% counting plans. Assigning every unscored applicable entry zero or one gave 3.01% and 6.30%. Unknown triggers remain excluded.
- The multilevel model used 1,312 routine observations. Estimated probabilities and 95% credible intervals were enquiry 6.87% (4.16–10.21%), notification 4.40% (2.82–6.30%) and participation 2.37% (1.37–3.58%). Doubled-prior estimates were 6.93%, 4.32% and 2.28%. Routine enquiry was observed only for Japanese encephalitis. Across four fits, maximum R-hat was 1.0063, minimum bulk and tail effective sample sizes exceeded 601 and 1,401 and there were zero divergences.
- The enquiry–participation residual association was above the predictive interval. The item-response model also underpredicted the observed totals for CCHF and rabies. The common scale is withheld. Both multilevel fits reproduced the domain and disease totals within their intervals.
- The linked groups included eight diseases listed on both sides, five on one side and one on neither. Report means were 3.97%, 0.66% and zero respectively (579, 177 and one scorable report). No causal or historical listing effect is estimated.

## Manuscript assets

The working files are under the portfolio manuscript directory, 13_zoonotic_outbreak_response/IJMR. The blinded article has three tables and two statistical figures. A web supplement includes the reporting pilot. The editor file is a draft pending personal declarations. No journal submission or results DOI has been made.

## Deviations and privacy

See `docs/DEVIATIONS.md` for the record of implementation deviations, including the missed pre-transmission redaction inspection and retry handling. Row-level text, coding, evidence spans, crosswalks, and reader outputs remain in ignored `data_local/` files and are not to be committed or released.
