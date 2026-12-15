# Study 13. Animal-side response recorded in India's zoonotic outbreak reports, 2017-2026

**Pre-registration draft, 15 December 2026. Author hold 1 completed. No protocol DOI has been issued.**

Siddalingaiah H S (single author), ORCID 0000-0002-4771-8285.

This protocol incorporates the approved design (portfolio commit 48c3f1d) and all eight [hold 1 decisions](HOLD1.md).
The author accepted the dictionary and expectation table without amendments. The immutable versions are the
Git blobs in `data/approval_manifest.json`. See `data/disease_dictionary.csv`, `data/expected_actions.csv`,
`data/sources.csv`, `data/search_log.csv` and `data/input_manifest.csv`. The document inventory and the
opportunity counts below were known before registration. The archive had previously been used in study 36.
Feasibility reading suggested about 700 notes and showed that some described animal-side actions. No real-note
reader, word count, outcome analysis or author coding check was run in this phase.

The label-only screen gives 958 eligible first reports across 14 diseases. Of these, 780 have at least one
routine expectation and 178 have no established expectation. None have conditional expectations alone.
Among the 780, 277 have only one routine domain. Joint follow-up stays in the first-report analysis for the
386 reports covered by that expectation, even though the report may precede the review. This is a measure of
documentation at that point in time. See `outputs/domain_overlap.csv` for pairwise opportunities. Conditional
counts are upper bounds until trigger coding. Check the actual graph again after the second author hold.

## 1. Intent and why

Study 12 found nine zoonoses on both India's human and animal reporting lists. That finding tells us little about what
a district team would be expected to do for a particular outbreak. A reference to the animal health department may
document notification, for instance, while leaving its participation in the investigation unclear.

The National Centre for Disease Control (NCDC) publishes weekly outbreak reports under the Integrated Disease
Surveillance Programme (IDSP). Study 36 has already extracted their free-text notes. For each zoonosis, take the
animal-side actions expected in the circumstances from Indian or WHO guidance, then ask which of them the note
records. The practical output is a short set of fields for the weekly report that would distinguish action, planned
action, an explicit decision against action and silence.

## 2. Questions

Primary
- Q1. In the first available report of a zoonotic outbreak, what fraction of the expected animal-side action domains
  is documented, on average across outbreaks? Show the numerator and denominator for each disease and domain.

Secondary
- Q2. How often does a report document any, or all, of the expected domains? Which domains tend to be recorded
  together, and how much does documentation vary by disease, State, district and year?
- Q3. Does an animal signal lead to animal-side action? Estimate the association between a separately recorded signal
  and documented action. How much of it is also seen for generic human-side actions or explained by fuller notes?
- Q4. How does coverage differ between diseases listed on both sides, one side and neither in study 12?

## 3. Sources and fixed rules

### Import once

- Study 36, `code/india-waterborne-outbreak-testing`, [v1.1.0](https://doi.org/10.5281/zenodo.25198583),
  tag commit `f6ab60e5e9209ea659842b50bdf73221e19d0b44`. Use the existing parse. No PDF downloads, new weeks or
  second parser. Both the old development years and the old study years are study data here.
- Read `data_local/notes_dev.parquet` (2017-2021) then `data_local/notes_study.parquet` (2022-2026).
  Take disease, State, district, cases, deaths and page from `outputs/entries_all.csv`. Before sorting, require
  row-for-row equality of (id, report_year, report_week, section) across the two streams. Attach a source row number.
  A join on those four fields alone multiplies rows. Quarantine the same-week ID with two incompatible diseases.
- `data/disease_review.csv` is the spelling inventory. Ignore its waterborne grouping. Reconcile the 2022-2025
  subset against `data_local/outbreaks_coded_dev2.csv` using study 36's own ID-year and report-year restrictions.
  The latter file covers only 8,111 IDs and supplies no study 13 outcomes.
- Pin tracked inputs by Git tag and SHA-256 of the tag bytes. Record the actual byte hashes, paths, row counts,
  schema and date of import separately, allowing for Windows line endings. The two Parquets are local derivatives
  of public reports, outside the tag. Lock their hashes as well. Verify the local DEV-2 file against the tagged
  `outputs/outbreaks_coded.csv` after line-ending normalisation. On an unexplained mismatch stop the import.
- Reconcile `data/pdf_manifest.csv` (successful weeks) to `outputs/parse_audit.csv`. There are 503 reports,
  15,920 appearances and 15,730 distinct IDs before screening. Week 4 of 2017 and week 7 of 2019 failed,
  weeks 51-52 of 2023 are absent, and 2026 ends at week 38. Include the recovered 2023 week 15. List gaps
  and reports with discrepant or unavailable totals. Only 499 weeks supplied rows. Week 36 of 2018 (13 entries
  stated) and weeks 38, 39 and 43 of 2020 (totals unavailable) supplied none. Mark all four as gaps in the
  extract. Never infer zero outbreaks or impute a missing week.

Local study 36 inputs checked on 15 Dec 2026. These SHA-256 values identify the files on disk. The release DOI
does not independently certify the local note files.

| File under `data_local/` | SHA-256 |
|---|---|
| `notes_dev.parquet` | `63eb709ea63fe7334cf23c8ecae731bc7f94c85fcfbed855f44324bd3588d9cb` |
| `notes_study.parquet` | `fac01da13d151e1e988938c41c6d26235634c76ec361cd288d05700b5802ffa1` |
| `outbreaks_coded_dev2.csv` | `010e6432c2dce7cf2156dcaf5433680af2505a0c6f200b341e0d4a3830701aa2` |

### Unit and eligibility

- One ID once. Use the first observed report year and week in the archive, including late reports. Sort by report
  year, week, section (current, late, follow-up), then source row. Flag follow-up-only starts
  and discordant ID years. This is a census of reports from 2017 onwards, including four appearances bearing 2016
  IDs before screening. Report year determines the year stratum and the guidance date.
- Keep the first disease label. Normalise spacing, punctuation, aliases and spelling against a reviewed dictionary.
  Include a suspected single named zoonosis with a flag. Exclude nonspecific syndromes, exposure alone, mixed or
  unresolved labels. Flag later changes and repeat the analysis without changed or suspected labels. Never use a
  positive action or an animal mention to bring a report into scope.
- Review every distinct label against public national or WHO descriptions of animal-to-human transmission relevant
  to the Indian setting. A vector label alone does not establish eligibility. Record the source, canonical disease,
  inclusion decision and reason for every mapping. Keep eligible diseases with no assessable action in the flow.
  Freeze the dictionary with the expected-action table. The feasibility estimate of about 700 notes is no quota.
- Use study 36's normalised State column with `data/state_codes.csv` prefix fallback. Flag conflicts. Nest the
  normalised district name within State, retaining first district and a flag for multi-district reports. Flag unknown
  geography and omit its unavailable random effect. Repeat without ambiguous geographies. No district rankings.
- Keep an empty, lost or unreadable first note in the flow as missing. A readable note silent on a domain is
  assessable. For a sensitivity analysis combine appearances of the same disease under the same ID by taking
  affirmative evidence in any readable appearance, holding the first-report expectations fixed. Report how many
  IDs gain documentation. Show follow-up-only starts separately.

### Expected-action table (author hold 1)

Build one review sheet from the disease labels and the guidance, before reading outcomes. One row per disease,
guidance period and domain. Candidate domains are notification to animal health, veterinary participation, an
animal-side enquiry, animal-side control and joint follow-up. Keep the same definition across diseases. A general
statement about One Health or an animal named in the history earns no action credit.

- Prefer final national guidance applicable to the outbreak and date, then WHO guidance where the national source
  gives no direction on that domain. Record conflicts, with national guidance taking precedence. A reporting list,
  a draft and a general recommendation to collaborate cannot create an expectation.
- Use the edition in force at first report. Save issuer, title, URL, version, effective interval, access date,
  SHA-256, page or section, short supporting passage, actor, action, trigger and decision reason. If the change
  falls within a report week or only the year of a change is known, mark the affected interval uncertain unless
  both editions agree. Never backdate a later edition. Log unsuccessful searches as well as sources used.
- Classify each cell as expected routinely, expected conditionally, not applicable or evidence insufficient.
  A conditional action counts only if its prespecified trigger is documented independently of the response.
  False triggers are inapplicable. Unknown triggers and missing or conflicting evidence remain separate unknowns.
  Silence in guidance is insufficient evidence. Record optional actions separately. Count each domain at most once.
- The author reviews the dictionary, sources, disputed interpretations, triggers and domain boundaries together in
  one batch. Lock the signed-off table and its hash with the protocol. Unresolved cells stay outside the score.
  Tabulate each exclusion reason and the number of outbreaks left with no assessable domains. Before registration
  show how many IDs have a routine expectation, only conditional expectations or neither, using table fields alone.
  If no disease has even one potential expectation, report the guidance gap and stop before coding.

## 4. Reading the notes

After the freeze, apply a deterministic rule coder and a separate AI reader to **every** eligible appearance.
Both return structured fields with the supporting span or a reason for absence. Read all domains before applying
the expectation mask. Neither reader sees the other's answers, the listing class or the expected answers. Use a
fixed manual, synthetic examples and a locked prompt. Save the rule version, model and settings, input and output
hashes and failed reads. Retry format failures once. A failed read is never a negative. Code each trigger as
present, explicitly absent or unknown, with no inference from the action. Neither pass sees the trigger-to-action
mapping. Use a separate AI session for each independent reading, with no access to the rule code or prior outputs.

- For each domain distinguish done or under way, planned only, explicitly not done, no mention and unclear.
  Require an attributed action in this outbreak. A request for participation establishes a request alone.
  Count done or under way as 1, the next three categories as 0 and unclear as missing. Preserve the categories
  for tables. Repeat with plans included and bound unclear readings as all 0 and all 1.
- Record an animal signal from the reported history or observations independently of response wording. Exclude
  disease names alone and findings obtained through the action itself. Keep the evidence spans separate. Flag
  unclear ordering. Record generic human case finding or referral as a separate binary outcome, using the same
  evidence standard. Count words once on the original note after whitespace normalisation.
- Lock both passes. Accept exact agreements provisionally. For disagreements or invalid reads use a fresh adjudication
  AI pass with the note and manual, blind to the competing labels. Retain the reason and evidence. Unresolved readings
  stay missing. Keep all three sets of answers.

### Blind check (author hold 2)

Draw 60 first-report IDs without replacement, seed 13013, from readable eligible reports. Stratify by agreement
on all fields including triggers versus any disagreement or failed read. Take 30 from each, filling a shortfall
from the other. Take all if fewer than 60. Sort IDs within stratum and draw agreements first with NumPy PCG64.
Save the frame and inclusion probabilities. Shuffle and replace IDs with random codes.
Give the author the text and blank fields for all domains, triggers, signal and human actions, with no highlights,
machine answers, agreement status, expected cells or listing class. Lock the return before unmasking.

Report raw rule-reader agreement, positive and negative agreement and kappa where estimable. Against the blind
return show each pass and the **pre-check** adjudicated values, confusion counts and error by stratum. Weight by
inverse sampling probability for full-frame estimates, resampling whole reports within strata for intervals.
Report missing checks and sparse positives. The author reading prevails on checked fields. Show the primary result
before and after these corrections. No tuning on the check sample. If weighted binary agreement with the author
is below 0.90 for a field, retain its descriptive counts and uncertainty, omit it from modelling and show Q1
without it as a sensitivity analysis. Apply the same restriction if the check lacks either author class. A failed
trigger check excludes the dependent conditional cells from models. A failed signal or human-action check rules
out the corresponding contrast. Report any loss of coverage. Agreement between automated passes cannot rule out
shared errors.

## 5. Analysis

### Q1 and Q2. Coverage

For outbreak i let E be its expected domains with readable answers and Y the binary documentation indicator.
Compute `sum(Y) / count(E)` for each outbreak with at least one such domain, then average these fractions with
equal weight per outbreak. For example, reports documenting 1 of 1 and 1 of 3 contribute a mean of 67%.
Pooling the cells gives 2 of 4 (50%), a secondary answer that gives more weight to diseases with more expectations.
Show raw counts, the distribution of denominators, and an equal-disease sensitivity estimate. Report any and all
only for completely scored outbreaks with at least one expectation. Show coverage by disease and domain with
the actual eligible denominators. Give 95% bootstrap intervals by resampling IDs within disease (2,000 draws),
describing variation across reports rather than uncertainty about the observed census count.

Repeat for national guidance alone, routine expectations alone, reports with reconciled totals only, and excluding
2026. Show the effect of unusable notes by assigning all their otherwise known expected cells first 0 and then 1.
Keep unknown applicability and not-applicable cells out of both bounds.

### Q2. Two Bayesian models

1. **Item response.** Fit a one-parameter logistic model to binary expected cells,
   `logit Pr(Y_ij = 1) = theta_i - b_j`. The outbreak's tendency to document actions has a standard normal
   distribution. A larger domain difficulty b means less frequent documentation at a given tendency. Structurally
   inapplicable cells are missing by design and contribute no likelihood. Never impute them or award credit.
   Plot the graph linking domains assessed together. Fit separate scales within connected components with at least
   two varying domains and repeated joint observations. Singletons get counts only in this analysis. Check residual domain
   associations and predicted score distributions. If a common scale fits poorly, give domain estimates alone.
   No individual performance scores or comparisons across disconnected scales.
2. **Multilevel analysis.** Fit a separate Bernoulli logit model to the same observed cells with varying intercepts
   for disease, domain, State, district within State, report year and outbreak ID. The ID term accounts for repeated
   domains. Use partially pooled estimates of documentation probabilities, standardised over observed eligible
   combinations. Show counts and 95% credible intervals. Do not use an estimated item score as an error-free outcome.
   If all reports have one domain, omit the ID term. Where disease and domain cannot be separated, give estimates
   for observed disease-domain pairs and describe the confounding. Omit a grouping term with only one level.

Use normal(0, 2) priors for the intercept and item difficulties, normal(0, 1) for slopes on binary or standardised
predictors and half-normal(0, 1) for group standard deviations. Inspect prior predictions before fitting. Use four
chains, R-hat below 1.01, bulk and tail effective sample sizes at least 400 and no divergent transitions. Check
replicated domain totals, all-zero reports and variation by disease. Repeat with doubled prior scales. Reparameterise
and increase sampling if needed. Withhold unstable contrasts and show observed counts if diagnostics still fail.

### Q3. Signal and action

Causal diagram for the question behind the reports. S and A refer to events in the field, X and Y to what is written.

```text
Disease, place, year, severity and local capacity -> S and A
S (animal signal known to team) -> A (animal-side response)
S -> X (signal recorded)             A -> Y (action recorded)
Reporting detail -> X, Y, human action recorded and note length
X, Y and human action recorded -> note length
A -> new animal information -> X
```

The same note can describe both events, an investigation can reveal the signal, and entry into the weekly report
is selective. The effect of S on A is not identified. Estimate the **documentation association** only.

- Use first reports and routine domains whose eligibility cannot depend on X. Exclude signals learned through
  response. Contrast a recorded signal with no mention, omitting unclear readings and explicit denials. Repeat
  using only signals dated before the team's arrival versus no mention. If timing is unavailable, omit that contrast.
- Add X to the multilevel model. Restrict the contrast to disease-domain groups with both signal states. Present
  the average predicted probability difference in percentage points, giving outbreaks equal weight. Use the same
  reports for a negative-control outcome, any generic human case finding or referral, one row per ID with the
  disease, State, district and year terms. Show both contrasts side by side. A similar association for human
  actions would be consistent with fuller reporting or shared response intensity. This control is imperfect.
- Fit each model first without length and again with standardised `log(1 + words)`. Length can result from
  documenting the action itself. Treat attenuation as a sensitivity finding. Repeat with case count and any death
  as severity proxies on complete records, as these counts can themselves reflect investigation. No causal
  interpretation of the adjusted coefficient. With no overlap or no outcome variation, give counts only.

### Q4. Listing comparison

Use study 12, `code/india-zoonoses-reporting-harmonisation`, [v1.0.0](https://doi.org/10.5281/zenodo.24996850),
tag commit `3aa38d7bfe400773bea229d4ec752b52be6aaf57`. For Q4 only, derive a separate key from each canonical name.
Expand CCHF to Crimean Congo haemorrhagic fever, lowercase and replace spaces with underscores.
Use the specific Lyme disease key. Leave the approved dictionary unchanged. Join these keys to
`outputs/full/p1_crosswalk.csv` by `disease_id` after Q1 is fixed. Require `in_scope = yes`. Human listing is
`on_idsp_p` or `on_idsp_l`, animal listing is `on_animal_schedule`. Reproduce `outputs/full/p2_coverage.json`
before subsetting (9 both, 17 human only, 31 animal only, 33 neither). Keep unmatched and ambiguous mappings
separate from neither. Pool the two one-side groups for Q4 and show them separately in the supplement.

Show disease counts, outbreak counts, Q1 and the equal-disease estimate in each group. The 9 Dec 2026 crosswalk
is a fixed comparison, not evidence of the rule in force in earlier years. Listing varies between diseases. Do not
estimate a listing effect from repeated outbreaks of the same few diseases.

## 6. Non-goals and approaches considered

- A missing mention cannot establish that a team omitted an action. No assessment of field compliance, legal
  enforcement, disease incidence or individual risk. No league table of States.
- Listing first (framing A) would give actions the same relevance across diseases. Disease-specific expectations
  (framing B) answer the public-health question and retain listing as a secondary comparison.
- Use the AI reader for extraction only. No machine learning for inference at this sample size. Study 36's
  water-testing labels and validation results do not validate the new fields.

## 7. Outputs

- Table 1. Reports available, eligibility, repeated IDs, readable notes and assessable outbreaks by disease and year.
- Table 2. Expected and documented domains by disease, with explicit negatives, plans, silence and unknowns.
- Table 3. Adjusted signal contrasts for animal and human actions, before and after adjustment for length.
- Figure 1. Disease by domain coverage with denominators and separate symbols for inapplicable and unknown cells.
- Figure 2. Modelled documentation probabilities with intervals and counts. Supplement the figure with item
  diagnostics, the causal diagram, the listing comparison and sensitivity analyses.
- Supplement. Guidance and spelling crosswalks, source and import manifests, week and parse audit, coding manual,
  validation results, model checks, deviations and a short proposal for IDSP reporting fields.
- Release code, protocol, hashes and aggregate results. Retain raw notes, evidence spans, individual checks and
  linkage keys locally. Explain which local study 36 inputs are required to reproduce the import.

## 8. Constraints and order of work

- Public government and WHO documents only. Ethics not applicable for this document audit with no participant
  recruitment or individual-level analysis ([ICMR 2017, Scope](https://ethics.ncdirindia.org/asset/pdf/ICMR_National_Ethical_Guidelines.pdf#page=17)).
  Remove incidental identifiers before any AI reading. Disclose AI use and the author's responsibility.
- First choice is the Indian Journal of Medical Research ([instructions for authors](https://ijmr.org.in/for-authors/)).
  Use only a journal with no mandatory article processing charge.
- Before registration, verify the import on keys and table fields only, collect guidance, complete hold 1 and
  test rules and analysis code on synthetic inputs. Disclose prior feasibility reading, the approximate count,
  the observation that some reports describe animal-side action and the earlier use of the archive in study 36.
- Freeze the protocol, approved matrix, dictionary, analysis rules, coding instructions, checks and input hashes
  on Zenodo as v0.1.0. Record and verify the published version DOI **before** either pass codes any real note,
  including the signal and negative control. A reserved DOI alone does not release the coding step.
- Then run both passes, adjudicate, complete hold 2, lock the data and analyse. Log every departure as DEV-n
  with date, reason, results already seen, affected files and effect on interpretation. Preserve the frozen version.

## 9. Prespecified implementation

- Use the inclusive reporting intervals and source precedence in the approved table. The national joint
  investigation provision applies to all eligible diseases from 2021. The September 2021 and October 2023
  launch weeks remain uncertain for newly introduced expectations. Later guidance never supplies an earlier
  duty. Treat the joint NCDC and WHO India guidance as national. All currently expected rows are national,
  so the national-only sensitivity can reproduce the main result. Use verified label mappings independently
  of any response text. Exclude unresolved forms. Insufficient evidence never supplies a negative observation.
- Use `docs/CODING_MANUAL.md`, `docs/reader_prompt.txt` and `data/reader_schema.json` in independent, isolated
  reader contexts. The same instructions apply to blind adjudication. Use the locally available independent AI
  reader with tools and history disabled and record its exact model version and generation settings before
  selecting or sending any notes. Do not choose a reader on observed accuracy. Retain the model identity
  across both AI roles and log any unavoidable change. No real-note workflow is enabled by this draft.
- In the analysis layer only, map animal_death to the conditional control rows and bite_event to the conditional
  enquiry rows. Require independently supported presence. Explicit absence makes a trigger false. A missing,
  unclear or unknown trigger cannot create an opportunity. For Q3 retain only routine cells, disease-domain
  overlap, observed human controls and eligible signal contrasts. Use the same first reports in both models.
  Standardise log word count and case count across unique retained IDs. Indicators use 0 and 1. Give IDs equal
  weight when averaging predicted probability differences. If either outcome has no variation, suppress that
  contrast. Do not attribute reporting associations to a causal response.
- Use NumPy PCG64 seed 13013 for the author draw and 13031 for the within-disease ID bootstrap. Use seed 13032
  for validation intervals resampled within agreement strata. Apply the reliability screen before any models.
  A check without both author classes is insufficient even with perfect observed agreement.
- In Python 3.14 use NumPyro 0.19.0 and JAX 0.8.1 on CPU. Use four sequential NUTS chains with 1,000 warm-up
  and 1,500 retained iterations per chain, target acceptance 0.93. If diagnostics fail, retry with 1,800 warm-up,
  3,000 retained and target 0.98. Parameterise random effects as standard-normal deviations times group scales.
  Use a fixed unit latent scale for item response even when doubling the prior widths. Seeds for the study fits
  start at 13100 in model, component, contrast and prior order, saved with each run. Use only eligible binary
  cells. Connect varying domains with at least two shared outbreaks. Fit each connected scale separately.
  Compare the observed score distribution and domain totals with predictive replications. Suppress unsupported
  estimates. The synthetic checks in `outputs/synthetic_checks.json` use different seeds and contain no study fits.
- Phase 2 must verify a published version DOI and the release archive before processing real text. Record changes
  in `docs/DEVIATIONS.md`. The first review does not replace the independent blind author check.
