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

## Author check and reliability screen

- The returned 60-row workbook was validated against the issued tokens/text and locked locally as `data_local/hold2_return_locked.xlsx` (SHA-256 `c4b2cf3300acdf642270652d89727d8be7c53b6f241d9427298051f5b2b188d1`). All 540 domain/trigger/action cells were completed with valid values; no formulas or external links were present.
- Author weighted accuracy passed 0.90 for notification (1.000), participation (0.993), enquiry (0.932), and generic human action (0.942). Signal failed (0.659). Control, joint follow-up, animal-death, and bite-event checks lacked both author classes and cannot enter their registered models. Author labels replace automated values for checked fields.
- Accordingly, fit only the reliability-passing routine domains notification, participation, and enquiry. Do not fit Q3 signal/action, its human-action negative control, or conditional trigger-dependent cells. These are unavailable under the frozen screen, not null results.

## Analyses completed

- Q1 equal-report documentation fraction: 4.10% (95% within-disease bootstrap interval 2.97%–5.29%; 748 reports). The pooled cell fraction was 3.60%; the equal-disease mean was 6.85%. Of 1,863 applicable cells, 1,805 were scored, 58 unclear/missing, 65 documented, and 1,740 not documented. Thirty-two routine-expectation reports had no scored applicable cells and are excluded from the equal-report estimand.
- Prespecified sensitivities include reliability-passing domains only (4.86%), reconciled reports (3.40%), no 2026 (4.01%), plans included (4.70%), and unclear cells assigned low/high (3.82%/8.62%). Full rows are in `outputs/q1_sensitivities.csv` and manuscript Table 4.
- Multilevel base-prior standardized estimates: enquiry 9.6% (95% CrI 6.3%–13.4%), notification 5.3% (3.6%–7.2%), participation 2.7% (1.6%–3.9%). Doubled-prior estimates are 9.8% (6.6%–13.3%), 5.2% (3.6%–7.1%), and 2.6% (1.6%–3.7%), respectively. All four registered model fits passed convergence checks (max R-hat <=1.01; bulk/tail ESS >=400; zero divergences).
- Item-response score and domain-total predictive checks passed, but two of three residual domain associations fell just outside 95% predictive intervals. Under the registered poor-fit rule, latent scale and item-difficulty estimates are withheld; domain estimates are shown alone. Details are in `outputs/irt_residual_checks.json` and manuscript Table 9.
- The Study 12 listing comparison is descriptive only: eight diseases listed on both sides, three human-only, two animal-only, one neither. It does not define expected actions or enter models.

## Manuscript assets and remaining author items

The working manuscript and aggregate assets are in `../../manuscripts/13_zoonotic_outbreak_response/`: Tables 1–9, Supplementary Table S1 (expectations without source quotations), Figures 1–5, and `ASSET_INDEX.md`. Tables and figures contain disease-level/aggregate results only. No report-level outcome data, raw notes, evidence spans, or author crosswalks are released. The manuscript includes the protocol deviations and limitations. Funding and competing-interest statements remain for author confirmation before journal submission; no journal submission or new DOI has been made.

## Deviations and privacy

See `docs/DEVIATIONS.md` for the record of implementation deviations, including the missed pre-transmission redaction inspection and retry handling. Row-level text, coding, evidence spans, crosswalks, and reader outputs remain in ignored `data_local/` files and are not to be committed or released.
