# Study 13 deviations

**Protocol v0.1.0 frozen 15 December 2026.** The published protocol remains unchanged. Record implementation deviations here and retain the detailed local attempt ledgers in ignored `data_local/` files.

## DEV-01 — Pre-transmission redaction inspection omitted

- **Date:** 16 December 2026
- **Decision/departure:** Cleared report text was sent to the Claude Haiku reader after applying the automated redaction function, without the protocol's required separate local inspection of the cleared text before transmission.
- **Reason:** The implementation treated the automated redaction pass as sufficient when resuming the authorized reader workflow. This did not meet the additional manual inspection step in `docs/CODING_MANUAL.md`.
- **Affected material:** First-report reads, later-appearance reads, and fresh adjudication reads from the Study 36 public NCDC report notes. The sent text was the locally redacted note text; IDs, disease mappings, expectation tables, and other reader answers were not included in the prompt.
- **Results seen:** Coded reader outputs only. No action outcome summaries or inferential estimates have been generated.
- **Impact/handling:** The transmission cannot be reversed, and a missed incidental identifier cannot be ruled out. The source reports are public documents. Note text, evidence spans, identifiers, crosswalks, and row-level results remain local and will not be committed or released. This deviation must be disclosed in the study reporting and considered when interpreting privacy limitations.

## DEV-02 — Recovery retries after CLI failures

- **Date:** 16 December 2026
- **Decision/departure:** Incomplete reader jobs were resumed from saved successful outputs after CLI-level failures. Some failed rows were submitted again beyond the protocol's single retry for format failures.
- **Reason:** The CLI process exited during the adjudication run and left unfinished IDs. Resumption avoided rerunning successfully saved rows. Failed outputs were retained as failures; they were not converted to negative observations.
- **Affected material:** Two initial first-report reads remain failed; one later appearance remains failed; ten adjudication reads remain failed. Their rows/cells remain missing in the pre-check frame. Full attempts and error types are in ignored local ledgers.
- **Results seen:** Reader labels and the seeded agreement/disagreement sample frame. No outcome summaries or inferential estimates have been generated.
- **Impact/handling:** Successful saved outputs were retained; failed attempts are tracked separately. Report the number of failures and include missing-value sensitivity bounds as registered. The published protocol and frozen analysis rules were not edited.
