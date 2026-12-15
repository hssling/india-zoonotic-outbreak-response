# Phase 2 working record, 15 December 2026

Protocol v0.1.0 is frozen at DOI 10.5281/zenodo.25245783. Subsequent implementation is kept on the GitHub main branch and does not alter the tagged protocol.

## Completed after release verification

- Matched the public Zenodo record to GitHub tag v0.1.0. The archive contains 99,061 bytes and its MD5 matches the Zenodo file checksum.
- Read only the three columns needed to align the two registered Study 36 note extracts after the DOI was verified. Both Parquets matched their registered SHA-256 values.
- Applied the frozen rule coder to each eligible first report. There are 958 records, 8,622 fields, and one unreadable first note. Output, unit IDs, and evidence spans remain in ignored data_local/rule_first_reports.csv.
- Created the first manuscript draft and two pre-outcome figures. They summarize approved guidance and label-only eligibility. Neither reports coded action outcomes.

## Pending gates

- The external OpenAI API credential returned HTTP 401. The authenticated Codex CLI can execute isolated prompts, but its model route does not expose a fixed model build and its tools cannot be disabled through the available interface. It does not meet the frozen reader setup. No real note was sent to an AI reader.
- The automatic redaction function is not a complete name and address scrubber. No independent local redaction review has been completed. Do not transmit note text until a reader with the registered isolation settings and a cleared text workflow is available.
- Do not analyse outcome labels until the AI pass, disagreement adjudication, and blinded author check are completed and the reliability rules are applied.
- Record the exact model and generation settings, input and output hashes, failures, and time in the local reading ledger. Keep all note text and row-level results ignored by Git.

The manuscript is in the portfolio at manuscripts/13_zoonotic_outbreak_response/draft.md. Its outcome sections are placeholders. Funding and competing-interest declarations need author confirmation before journal submission.
