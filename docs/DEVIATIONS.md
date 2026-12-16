# Study 13 deviations

**Protocol v0.1.0 frozen 15 December 2026.** The published protocol remains unchanged. Record implementation deviations here and retain the detailed local attempt ledgers in ignored `data_local/` files.

## DEV-01 — Pre-transmission redaction inspection omitted

- **Date:** 16 December 2026
- **Decision/departure:** Cleared report text was sent to the Claude Haiku reader after applying the automated redaction function, without the protocol's required separate local inspection of the cleared text before transmission.
- **Reason:** The implementation treated the automated redaction pass as sufficient when resuming the authorized reader workflow. This did not meet the additional manual inspection step in `docs/CODING_MANUAL.md`.
- **Affected material:** First-report reads, later-appearance reads, and fresh adjudication reads from the Study 36 public NCDC report notes. The sent text was the locally redacted note text; IDs, disease mappings, expectation tables, and other reader answers were not included in the prompt.
- **Results seen:** Coding summaries and the registered analyses were generated after the transmission. No identifying text or row-level results were released. The coding outputs are used only in this public-document study.
- **Impact/handling:** The transmission cannot be reversed, and a missed incidental identifier cannot be ruled out. The source reports are public documents. Note text, evidence spans, identifiers, crosswalks, and row-level results remain local and will not be committed or released. This deviation must be disclosed in the study reporting and considered when interpreting privacy limitations.

## DEV-02 — Recovery retries after CLI failures

- **Date:** 16 December 2026
- **Decision/departure:** Incomplete reader jobs were resumed from saved successful outputs after CLI-level failures. Some failed rows were submitted again beyond the protocol's single retry for format failures.
- **Reason:** The CLI process exited during the adjudication run and left unfinished IDs. Resumption avoided rerunning successfully saved rows. Failed outputs were retained as failures; they were not converted to negative observations.
- **Affected material:** Two initial first-report reads remain failed; one later appearance remains failed; ten adjudication reads remain failed. Missing adjudications affect disputed fields only. Initial failures were eligible for adjudication. Full attempts and error types are in ignored local ledgers.
- **Results seen:** Reader labels, seeded author-check results, and registered outcome summaries/model estimates. Failed outputs remained missing throughout; analysis and privacy handling are described in `docs/PHASE2.md`.
- **Impact/handling:** Successful saved outputs were retained; failed attempts are tracked separately and failed reads remain missing. Report the number of failures and include missing-value sensitivity bounds as registered. The published protocol and frozen analysis rules were not edited.

## DEV-03 (registered analytical decision) — Item-response common scale withheld after residual checks

- **Date:** 16 December 2026
- **Decision/departure:** The registered item-response fit passed chain diagnostics and score/domain-total predictive checks, but after DEV-05 one of three associations exceeded its predictive interval and two disease totals exceeded predictive limits. The original report-wide run had two residual departures. Following the registered rule to give domain estimates alone when the common scale fits poorly, no latent outbreak tendency or item-difficulty estimates are interpreted.
- **Reason:** Residual association indicates the one-parameter common-scale model does not capture all dependence among the three eligible domains.
- **Affected material:** Item-response interpretation only. The independently prespecified multilevel Bernoulli estimates passed convergence and predictive checks and are reported with prior-scale sensitivity. Descriptive Q1 estimates are unaffected.
- **Impact/handling:** The three-domain connection is shown as a model-support fact, not evidence that a single latent scale is adequate. The observed associations and predictive intervals are retained in aggregate diagnostics. No protocol rules were changed.

## DEV-04 (registered analytical decision) — Signal and conditional model contrasts unavailable after author check

- **Date:** 16 December 2026
- **Decision/departure:** No signal/action contrast or negative-control contrast was fit. The signal field did not pass the registered 0.90 weighted-accuracy threshold; the animal-death and bite-event trigger checks lacked both author classes, so conditional control and enquiry cells were omitted from models.
- **Reason:** Prespecified blind author reliability screen.
- **Affected material:** Q3 animal-signal association and its paired generic-human-action negative control; conditional triggered model cells. Descriptive action-domain summaries retain their registered coverage and are flagged as not model-eligible where reliability failed.
- **Impact/handling:** These estimates are unavailable, not null. No causal claim is made about an animal signal leading to field action. The descriptive results and reliability table remain reportable under the frozen plan.

## DEV-05 — Corrected adjudication after initial results were seen

On 16 December 2026 the review found that the first implementation had applied the fresh reading to all fields of any report with disagreement. The frozen reconciliation function retains exact agreement by field. The original run gave 4.10% among 748 reports and is superseded. The original files were preserved locally. The corrected run restored agreed fields using the saved independent readings and retained fresh decisions for disputed or failed fields only. Of 8,613 pre-author fields, 360 changed category and 28 remained missing. The 60 locked author reports and sample weights were unchanged. No additional AI reading was requested. All four fits, sensitivity summaries, diagnostics and manuscript tables were rebuilt. The corrected estimate was 3.19% among 757 reports. The signal agreement rose from 65.9% to 86.2%, still below the registered threshold. No model eligibility decision changed.

## DEV-06 — Later appearance review

The original later-appearance sensitivity used AI readings alone. In review, the registered rule reader was applied locally to the ten later appearances. Each later disease was independently mapped to the same canonical disease. All six later action fields with first-report expectations agreed. Five disputed fields and five fields in the failed later read were outside the applicable mask and did not undergo additional adjudication. The stricter agreement-only sensitivity still added one scorable report, no new affirmative action and gave 3.19% among 758 reports.

## Exploratory analyses added on review

The co-documentation counts, human action and word bands, restrictions on broad guidance interpretations, omission of enquiry and 2021 onwards analysis were devised after initial results. They are descriptive. They cannot replace the unavailable signal contrast or establish whether public summaries reflect field practice.
