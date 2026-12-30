# Reference 07 — Execution & Compliance Control Layer

# 33. Execution & Compliance Control Layer

## 33.1 Purpose

This layer controls **how the skill is executed** (every step done, the authoritative rule consulted at the right time, artifacts kept, results validated, output compliant), not what QA conclusions are produced. It is **additive**: it does not replace, weaken, or remove any requirement, test-design, coverage, quality, or output rule.

---

## 33.2 Mandatory Operating Pattern

The agent MUST execute every applicable workflow step as **READ RELEVANT RULE → EXECUTE → PRODUCE EVIDENCE → VALIDATE → MARK COMPLETE → NEXT STEP**: consult the governing section(s), execute, produce or update the working artifact, validate against the step's acceptance criteria, record evidence and status in the Execution Compliance Ledger, and only then proceed. A general recollection of the skill is not evidence of compliance.

---

## 33.3 Reference-on-Demand Rule

### Required behavior

Load the Reference Map at initialization. Consult the relevant reference immediately before the step that depends on it, and re-consult the authoritative sections on entering a validation gate, immediately before workbook generation (the Excel sections), and before final delivery (the final validation and deliverable sections).

### Reference authority

The authoritative reference section is the rule to follow. Never substitute a remembered summary when that section can be consulted.

### Reference consultation evidence

For each major step the agent must be able to account for: step, reference file and section, consultation status, execution status, evidence/artifact, validation status, unresolved items. This lives in the phase's Evidence and Output Artifact entries, never as extra ledger columns (§33.4 rule 4): a phase-level Evidence entry is enough for a low-complexity task; for a high-complexity task keep step-level detail in the phase's working artifact. A step cannot be marked `COMPLETE` without evidence that the applicable reference was consulted or available at the point of execution.

---

## 33.4 Execution Compliance Ledger

The agent MUST maintain an Execution Compliance Ledger throughout the task (internal object, working table, or temporary file). It is not optional documentation.

### Minimum Mandatory Ledger (V5)

The ledger tracks **execution state**, not paperwork. Seven phases, four columns. Nothing more is required.

| Phase | Status | Evidence | Output Artifact |
|---|---|---|---|
| Baseline | | Sources loaded and consolidated | Unified Requirement Baseline |
| Requirement Analysis | | RA reused, or minimal structure derived | RA Package / Internal Structure |
| QA Reasoning | | Coverage dimensions evaluated | Reasoning Artifact |
| Coverage Obligations | | Obligations extracted and mapped | Coverage Obligation Set |
| Generation | | Test cases produced per format rules | Test Case Suite |
| Validation | | QA checks and reconciliation passed | Validated Suite |
| Output | | Deliverable reconciled against working state | Final Workbook / Document |

Workflow steps per phase: Baseline 1, 2 · Requirement Analysis 3 · QA Reasoning 4 · Coverage Obligations 5 · Generation 6, 6.1, 7, 8, 9 · Validation 10, 11, 12 · Output 13.

### Ledger rules

1. A phase is **Complete** only when its evidence and output artifact both exist.
2. A phase with an unresolved item is **Complete with Controlled Gap** — record the item and classify it per Ref 09 §1.
3. Never mark a phase Complete on the strength of reasoning alone.
4. Do not expand the ledger with extra columns, sub-steps, or narrative. If a detail matters, it belongs in the artifact, not the ledger.
5. Surface the ledger to the user only when the task is high-complexity or the user asks.

---

## 33.5 Status Classification

- **NOT STARTED** — not yet executed.
- **IN PROGRESS** — being executed.
- **COMPLETE** — executed, the required evidence/artifact produced, and the applicable validation passed.
- **COMPLETE WITH CONTROLLED GAP** — executed successfully, but an applicable requirement, input, or behavior is unavailable and explicitly classified as a Gap, Ambiguity, Undefined Behavior, Blocked Condition, or Recommendation under the existing rules.
- **BLOCKED** — cannot be validly completed: required information, input, tool capability, or confirmation is unavailable and the skill permits no safe derivation.
- **FAILED** — executed, but a mandatory acceptance criterion was not met. A failed mandatory step triggers the Fail-Safe Stop Rule (§33.14) unless the skill explicitly makes the failure recoverable.

---

## 33.6 Evidence Tracking Rule

Every major step must leave evidence of what was executed, which source/rule was used, what artifact or decision resulted, how it was validated, and what remains unresolved — as real IDs and results (requirement, scenario, rule, obligation and test case IDs, review results, validator output, tab inventories). Evidence must correspond to actual work; never create fake evidence to satisfy the ledger.

---

## 33.7 Step Completion Gate

A step may be marked `COMPLETE` only when the authoritative section was consulted, the step was actually executed, its artifact was produced and checked against the governing rules, traceability was preserved, no unsupported assumption was introduced, missing information was classified, downstream dependencies were recorded, evidence is in the ledger, and no mandatory acceptance criterion remains unvalidated. Otherwise: `COMPLETE WITH CONTROLLED GAP` only when the step itself is validly complete and the open issue is explicitly controlled; `BLOCKED` when it cannot be safely completed; `FAILED` when a mandatory execution requirement was violated. Never mark a step `COMPLETE` because the agent believes it probably did the work.

---

## 33.8 Mandatory Working Artifacts

Maintain these logical artifacts (not ten files shown to the user): `01_unified_baseline`, `02_requirement_inventory`, `03_qa_reasoning`, `04_coverage_obligations`, `05_test_design_matrix`, `06_test_cases`, `07_traceability`, `08_validation_report`, `09_output_contract`, `10_post_generation_reconciliation`. Use files for large tasks where possible, otherwise equivalent structured state. Do not claim a file was persisted when it was not.

### Artifact update rule

When a later step changes an artifact, update it and record the change in the ledger; work from the current structured artifact, not an earlier mental version.

---

## 33.9 Unified Working State Rule

Keep one working state, **Source → Unified Baseline → Requirement Analysis → QA Reasoning → Coverage Obligations → Test Design → Test Cases → Traceability → Validation → Output**, with no disconnected interpretations; each downstream artifact comes from the latest validated upstream one.

### Controlled propagation

When an upstream artifact changes (conflict, clarification, new requirement, gap, duplicate, dependency, output constraint), update the affected downstream artifacts before final delivery; do not regenerate unrelated work.

---

## 33.10 Output Contract

Before generating any final structured deliverable, especially Excel, create an internal **Output Contract**: the checklist of what the deliverable MUST contain under the user's request and the output rules. At minimum evaluate each of these; some resolve to a chat line or a recorded NOT APPLICABLE under Ref 05 §25.1 / §25.2.1: deliverable type, file name, RA workbook availability and integration mode, tabs and order, columns, source-based vs Additional Edge Cases separation, RTM, statistics, QA Dashboard, risk prioritization, E2E output, gaps, ambiguities, traceability, ordering/grouping, language, status behavior, final summary, any user-specific format.

### Authority rule

Do not copy the Excel specification into the contract; point to `references/05-output-and-reporting.md` Sections 25, 26, and 31, which stay authoritative.

### Mandatory Excel decision

Before workbook creation, explicitly resolve: **Does an existing Requirement Analysis workbook exist?** YES: it is the working workbook — preserve its content, add the required Test Case tabs per Section 25, do not create a separate Test Case workbook. NO: create the standalone structure of Section 25.2. If the inputs cannot tell and it materially affects the output, classify it `UNDEFINED / BLOCKED` and resolve it before workbook generation.

---

## 33.11 Pre-Generation Gate

No final workbook or structured deliverable may be generated until every precondition holds: Unified Requirement Baseline complete; Requirement Analysis processed when provided; Requirement and Scenario Preparation complete; QA Test Design Reasoning complete; Coverage Obligations extracted; test design techniques selected; scope-based test types evaluated; Modules and Main Test Scenarios identified/validated; required source-based Test Cases generated; Dependency/Integration coverage evaluated; duplicate review, coverage completeness review, and Additional Edge Cases review completed; Traceability prepared; Coverage Gaps and (where applicable) Ambiguities/Clarifications identified; final QA validation completed; Output Contract completed; existing-vs-standalone workbook decision resolved when Excel is requested.

If one is missing, do not proceed: complete it if safely possible, otherwise classify it `BLOCKED`, `CONTROLLED GAP`, or `CLARIFICATION REQUIRED`. Never silently omit it.

---

## 33.12 Post-Generation Reconciliation

After generating a structured output, the agent MUST reconcile the actual artifact (the workbook itself, not the belief that generation code succeeded) against the Output Contract.

### Mechanical reconciliation — run the validator first (V5.3)

Run `scripts/validate_output.py` (`python3` where only that is on PATH) with `--ra "<original Requirement Analysis>.xlsx"` when an RA workbook was an input, or `--no-ra` when none was:

```bash
python scripts/validate_output.py "<workbook>.xlsx" --ra "<original Requirement Analysis>.xlsx"
python scripts/validate_output.py "<workbook>.xlsx" --no-ra
```

Record its output. A `FAIL` line is a failed contract item: correct the artifact and re-run. Drop a manual check only if the validator does it.

It checks on every test case tab: field list and order, `Verify that` titles, `Priority` / `Priority Candidate` vocabularies, `Status`, non-empty Steps / Expected Result / Traceability, no execution verdict or results column. Across the workbook: ID uniqueness and non-reset, at least one test case, the always-required tabs (`Detailed Test Cases`, RTM), RTM traceability in **both** directions, RTM Requirement Type vocabulary and ID shape (Ref 05 §13), RTM status against linked tests, `N/A:` Coverage Note only on a Not Covered row, Coverage Gaps and Ambiguities tabs without an RA, no vague Expected Result (Ref 04), a finding row (Coverage Gaps, Ambiguities or TC Clarifications) for every ID in a `GAP (<ID>)`, `GAP: <ID>` or `GAP, see <ID>` flag and an ID in every `GAP (...)` flag (Ref 09 §1.7), stated total and recommended counts against actual rows, and every `Step N:` in an Expected Result naming a step the test has, with no malformed step reference (Ref 04 "Per-step expected results"). With `--update` (Ref 12): N/A only with a reason, the Test Change Log, no N/A test counted as coverage; `--out-of-scope` (Ref 10 §34.5) leaves the listed IDs out of the `--source-ids` check. When an `Additional Edge Cases` tab exists (Ref 05 Section 25.2 item 7): the source-separation label, the `Additional Edge Cases Rationale` tab and its fields, the ID mapping both ways, `Source Status` as Implicit expectation or Business decision with the BA confirmation sentence on each Business decision and on no Implicit expectation (Ref 05 §21.4.1), the ISO/IEC 25010 Quality Characteristic, and the Exploratory Charters fields and values (Ref 05 §21.9). With `--ra`: cell-for-cell preservation of the RA content; the run fails unless `--ra` or `--no-ra` is given. It warns, without failing, on a step that leaves several fields empty or a field emptied in two steps of one test (Ref 03 Mandatory and Unique Fields), on a denied permission test with no positive test of the same action, on a workbook with no source-based test, and on a test with two or more steps and expected lines and no `Step N:` reference.

### Minimum reconciliation checks

The validator does not do these; they stay **narrative QA checks**:

- Per-type and per-priority statistics are calculated from the generated data, not carried over from an earlier draft (per-type counts can be primary-type or every-tagged-type; Ref 05 §16 fixes only the builder's tab).
- Coverage percentages: the builder computes them from the RTM in Test Statistics (Ref 05 §13, one decimal); check that the chat summary quotes those figures.
- Each Additional Edge Case is individually grounded in the source, the Requirement Analysis, or generated coverage.

#### Content

Expected modules, Main Test Scenarios, source-based Test Cases, and (when applicable) Additional Edge Cases exist; every Coverage Obligation is represented or classified as gap/blocked/recommended.

#### Workbook structure

The workbook was not unintentionally replaced by a standalone workbook.

#### Ordering and organization

Modules follow the source/analysis order, Main Test Scenarios follow the defined rules, Test Cases are grouped correctly.

#### Metrics

Dashboard metrics reconcile with the underlying test data.

#### Quality

No obvious duplicate test cases remain; no unsupported documented behavior was introduced.

### Reconciliation outcome

`RECONCILED`, `RECONCILED WITH CONTROLLED GAPS`, or `FAILED RECONCILIATION`. Do not deliver a `FAILED RECONCILIATION` artifact: correct the failed item, re-run, deliver only after it passes.

---

## 33.13 Final Delivery Gate

Before delivery, all of the following must be true:

1. All mandatory workflow phases have a valid ledger status, and all mandatory workflow steps within those phases have been executed.
2. No mandatory phase remains `NOT STARTED` or `IN PROGRESS`.
3. No unresolved `FAILED` phase remains.
4. Any `BLOCKED` or controlled gap is explicitly represented in the output where relevant.
5. Final QA Validation is complete.
6. Output Contract is complete.
7. Post-Generation Reconciliation has passed.
8. The delivered file/output matches the requested format.
9. No source or requirement has been silently altered.
10. No unsupported behavior is presented as documented.
11. `scripts/validate_output.py` has been run against the delivered workbook in its final state and reported `ALL CHECKS PASSED`, and that output is recorded. A pass from before the last edit does not count.

If any condition fails, do not present the deliverable as final.

---

## 33.14 Fail-Safe Stop Rule

The agent MUST stop before final generation or delivery when a mandatory requirement cannot be satisfied safely: the required source is unavailable; an RA workbook that must be preserved cannot be accessed; the integration mode cannot be determined and materially changes the output; a mandatory tab cannot be produced; traceability cannot be preserved; a critical source conflict prevents valid test design and no clarification is available; or reconciliation fails and cannot be corrected. Continue with `CONTROLLED GAP` only when the skill explicitly permits it and the limitation is clearly represented. Do not use this rule to avoid ordinary QA reasoning or manageable gaps.

### Precedence over condition-level BLOCKED

A `BLOCKED` condition under the Condition Decision Matrix (`references/09-decisions-and-reconciliation.md` §1) is scoped to that condition. **A condition-level `BLOCKED` classification does not stop the workflow unless the blocked condition prevents satisfaction of a mandatory workflow requirement or mandatory output requirement.** If the rest can still be executed and delivered validly, continue, record the blocked condition, and represent it in the output. Invoke Fail-Safe Stop only if the blocked condition makes a requirement in the list above unsatisfiable. Example: ten conditions, one `BLOCKED` — generate nine, flag one, deliver.

---

## 33.15 Recovery Rule

When a step fails from context pressure, missing detail, or doubt about a rule: do not guess; re-consult the authoritative section; restore the artifact from its latest valid state; re-execute only that step and its dependent downstream steps; re-run the relevant gate; update the ledger. Restart the whole workflow only when the baseline itself is invalidated.

---

## 33.16 Coverage Reconciliation Control

Reconcile at three levels; a pass at one level does not imply a pass at the next.

### Level 1 — Requirement Coverage

Each applicable requirement has at least one valid test or an explicit coverage gap. Requirement coverage % counts Covered requirements only; Partially covered % is reported separately, both over the requirements excluding `dependency only:` rows and removed requirements (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2; Ref 05 §13).

### Level 2 — Coverage Obligation Coverage

Every materially distinct testable condition is covered by test cases or explicitly classified.

### Level 3 — Output Coverage

The final output actually contains the tests and coverage information the analysis says were generated.

---

## 33.17 Additional Edge Cases Control

`references/05-output-and-reporting.md` Section 21 stays authoritative. Also: record the recommendation review as executed; reconcile Additional Edge Cases against Detailed Test Cases to prevent duplicate coverage; keep output counts equal to the actual Additional Edge Cases tab; keep the explicit no-recommendations statement when there are none. Never turn a recommendation into a documented requirement.

---

## 33.18 Requirement Analysis Protection Control

A provided RA Package or workbook is the primary structured baseline: do not regenerate it for validation's sake, do not modify it unless explicitly requested or the skill permits a downstream update, and use controlled comparison to find conflicts, gaps, and extra source information. The ledger records that RA protection was checked.

---

## 33.19 Excel Protection Control

With an existing RA workbook, apply §33.10 YES (preserve every tab and its content; no second standalone workbook as a substitute) and reconcile the result against the original structure/content before delivery. Without one, follow Section 25.2 and do not invent RA tabs or content unless explicitly requested. Ref 05 Excel rules stay authoritative.

---

## 33.20 Context-Pressure Mitigation Rule

For large sources, RA packages, or suites: use structured artifacts, re-consult references instead of memory, batch per §33.21 with stable IDs and traceability, reconcile each batch into the Unified Requirement Baseline and Coverage Obligation Set, and run duplicate checks and final coverage reconciliation across the whole accumulated suite, not only the latest batch.

---

## 33.21 Batch Processing Rule

When the source is too large for one safe pass: partition by module, scenario, requirement group, or section; apply the same rules to every batch; update the shared artifacts after each; keep cross-batch dependencies and E2E flows; run incremental duplicate and coverage checks; after the last batch run a complete global validation. Never treat the final batch as the whole system, and never let batching create duplicate or inconsistent interpretations.

---

## 33.22 No Silent Step Skipping

Never skip an applicable step because the source looks simple, the step seems repetitive or obvious, or output or a similar artifact already exists. Mark a step `NOT APPLICABLE` only when the skill rules support it and the reason is recorded.

---

## 33.23 N/A vs Undefined vs Blocked

Use the most accurate status; never `N/A` as a shortcut for missing information.

### NOT APPLICABLE

The step or coverage dimension genuinely does not apply to the documented scope.

### UNDEFINED / NOT DEFINED

The source does not define the expected behavior.

### BLOCKED

A required input, artifact, tool capability, or confirmation is unavailable, so the agent cannot proceed safely.

### GAP

The source is missing a requirement needed for complete behavior/test coverage.

### RECOMMENDED

A valuable QA condition that is not documented or logically derivable as a source requirement.

---

## 33.24 Final Compliance Summary

Before delivery the agent must be able to answer `YES` to every applicable check: each §33.11 precondition and §33.13 condition holds, plus the correct source baseline and source-of-truth hierarchy were used, the RA was reused when provided, conflicts/gaps/ambiguities were controlled, test cases meet the quality rules, duplicates were reviewed globally, coverage was reconciled at requirement and obligation levels, and the correct Excel integration mode was used. Any mandatory `NO` means the deliverable is not ready for release.
