# Study 13 coding manual v1

After registration only, use one cleared appearance per context. Neither the disease dictionary, expectation
table, listing, other answers nor the trigger mapping is reader input. Use the same cleared string for evidence
offsets in each pass. Measure word count on the whitespace-normalised original locally. Before any text leaves
the local environment remove incidental names, contacts, addresses and individual identifiers. Automated
redaction is a first pass. Inspect locally and withhold anything not cleared. Never publish raw text or offsets.

Record all five domains plus generic human action. Notification means contacting animal health about this
event. Participation requires actual veterinary involvement. A request records communication but cannot
prove participation. Enquiry means an assessment of animals or local hosts, beyond a person's history.
Control requires a measure directed at animals. Joint follow-up means a later two-sector review or update.
For human action look for case finding in people or referral for care. Do not infer activity from an agency
name, a general recommendation, background practice or an unspecified response team.

Each action has one value. Use done for accomplished or ongoing action, planned for intention only, not_done
for explicit nonperformance, silent for no mention, unclear for ambiguous or conflicting evidence and missing
for unreadable text or failed adjudication. Use the shortest supporting clause and a reason. Use zero-based
Unicode character offsets with the end excluded. A missing span has two null endpoints and an explanation.

Independently code animal_death and bite_event as present, absent (explicit negation), unknown or missing.
The first denotes an event-linked animal death. The second denotes neurological illness with a bite history
or a human death following an animal bite. Use history independently of action wording. For signal use before
for animal information explicitly known before team arrival, timing_unknown for other independent observations,
response for information learned through response only, denied for an explicit denial, silent for no mention,
unclear for conflicting accounts or missing for unreadable text. Do not reuse a response clause as evidence
of an independent signal. A disease label alone is silent.

For example, “A veterinarian was asked to join” establishes intent to participate. “The veterinarian joined”
records participation. “Residents reported an animal death before the team arrived” supplies a preceding
signal. “The investigation revealed an animal death” cannot establish that the signal preceded the visit.

Record model identifier, software version, fixed settings, time and input/output hashes in the local reading
ledger. Use a fresh, isolated context for every reader or adjudication attempt. Retry invalid structure once.
A failed pass routes all affected fields to blind adjudication. Preserve disagreements and the pre-author
reference. Only exact category matches carry forward automatically. Keep immutable pass files. Do not tune
the rules on the blind sample. The single blind author return overrides checked fields after scoring.
