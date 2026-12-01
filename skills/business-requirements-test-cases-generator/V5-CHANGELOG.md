# V5 Changelog

**Philosophy:** V5 modifies the *execution-control implementation* while preserving all QA and test-design logic. No QA, coverage, format, or output rule was changed, weakened, or removed. One execution-control section (Ref 07 §33.4) was deliberately replaced — see "What changed" below.

---

## What changed

### 1. `SKILL.md` — Execution Pipeline mental model (new section)

Inserted before the Workflow. Gives the agent a single mental model instead of a flat list of instructions.

- Pipeline diagram: Inputs → Baseline → Preparation → Reasoning → Obligations → Design → Generation → Validation → Reconciliation → Output → Delivery Gate
- Explicit three-layer separation: **pipeline stages** (the work) / **stage instructions** Ref 01–06 (how) / **control layers** Ref 07–09 (verification)
- "Where each control attaches" table — every control now has a named stage, so controls stop looking like extra work
- Statement that control layers are consulted, never executed as a fourteenth stage

### 2. `references/07` §33.4 — Minimum Mandatory Ledger (replaced)

The 13-row × 8-column ledger became **7 phases × 4 columns**, with a mapping table back to the workflow steps.

| Before | After |
|---|---|
| 13 rows, 8 columns | 7 phases, 4 columns |
| One row per workflow step | Phases collapse related steps |
| No guidance on scope | Explicit rule: no extra columns, no narrative |

Added five ledger rules, including: never mark a phase Complete on reasoning alone, and surface the ledger to the user only for high-complexity tasks.

### 3. `references/09` — new reference (Decisions & Reconciliation)

The substantive addition. Three sections:

**§1 Condition Decision Matrix** — seven states (EXPLICIT / DERIVED / RECOMMENDED / UNDEFINED / GAP / BLOCKED / N/A), each with a generate-vs-stop decision and an output label. Includes a three-question procedure for the hard boundary between UNDEFINED, GAP, and BLOCKED, plus worked examples.

Critically: **BLOCKED scope is narrow.** It stops one condition, not the task. This closes the fail-safe-stop overreach.

**§2 Global Source-to-Output Reconciliation** — the reconciliation chain, ten mandatory questions, and a dedicated **field-level integrity check** (§2.3) requiring the field list to be retrieved fresh from Ref 04 §10 rather than recalled. This directly targets the observed failure mode: a large analysis producing an output that silently drops a required field.

**§3 Final Compliance Checklist** — thirteen boxes. An unchecked box is a blocker.

### 4. `SKILL.md` — wiring

- Ref 09 registered in the Reference Map
- Step 4 now requires classification via the Decision Matrix
- Step 12 renamed to include Global Reconciliation and made to call §2 and §2.3
- Step 13 calls the Final Compliance Checklist
- Core Rules 13 and 14 added: mandatory classification, and nothing-lost-in-transit
- Execution Control section clarifies that controls monitor rather than replace stages

---

## What deliberately did NOT change

| Proposal | Decision | Reason |
|---|---|---|
| Promote Ref 07/08 to "control layers above the pipeline" | **Rejected** | They are already on-demand references. Promoting them risks turning them into always-in-memory instructions, increasing the context pressure they exist to reduce. Instead, V5 states *where each control attaches* while leaving the files as references. |
| Formal V5 Audit Matrix before editing | **Rejected** | The audit was performed conversationally. A formal matrix would consume effort without changing which three edits are correct. |
| Dynamic Complexity as a new rule | **Not re-added** | Already present at Ref 08 §4. V5 fixes its *visibility* by naming its attachment point (Stage 2) in the pipeline table, rather than duplicating the rule. |
| Any QA, coverage, format, or output rule | **Untouched** | V5 is an execution-layer refactor only. |

---

## Files

| File | Status |
|---|---|
| `SKILL.md` | Modified — pipeline section, Ref 09 wiring, 2 new core rules |
| `references/01`–`06` | Unchanged |
| `references/07` | Modified — §33.4 ledger replaced |
| `references/08` | Unchanged |
| `references/09` | **New** |

---

## Suggested verification

Run the skill against the Academic Calendar BRD again and confirm:

1. The ledger surfaces as 7 phases, not 13 steps.
2. Every gap carries an explicit state from the §1 matrix.
3. §2.3 catches the required-field list before output generation — including `Priority Candidate`.

---

# V5.1 — Stabilization Update

Consistency fixes only. No rule added, no content deleted.

## Defects fixed

### D1 — Ledger ↔ workflow contradiction (Ref 07 §33.3)

**Severity: high.** V5 replaced the ledger at §33.4 with a 7-phase × 4-column structure, but §33.3 still instructed the agent to record eight fields *per workflow step*. An agent reading §33.3 would have rebuilt the old per-step ledger, disabling V5's main change.

**Fix:** §33.3 now states the ledger is phase-level and reframes the eight fields as information a phase must be able to *account for*, captured inside its Evidence and Output Artifact entries. The original field list is preserved verbatim. Granularity guidance added for low- vs high-complexity tasks.

### D2 — Delivery gate referenced per-step statuses (Ref 07 §33.13)

**Severity: medium.** Items 1–3 required a ledger status per workflow step, which no longer exists.

**Fix:** reworded to phases, with an explicit requirement that the steps within each phase were executed.

### D3 — BLOCKED vs Fail-Safe Stop conflict (Ref 07 §33.14, Ref 09 §1.4)

**Severity: medium-high.** Ref 09 said a blocked condition stops only that condition; Ref 07 said to stop before delivery when a mandatory requirement cannot be satisfied. An agent could halt an entire task over one blocked condition.

**Fix:** precedence rule added to both files, stated identically:

> A condition-level BLOCKED classification does not stop the workflow unless the blocked condition prevents satisfaction of a mandatory workflow or output requirement.

Ref 07 gains a two-question test and a worked example. Ref 09 §1.4 points to Ref 07 §33.14 as taking precedence in that single case.

### D4 — Decision Matrix attachment ambiguity (SKILL.md, Ref 09)

**Severity: low.** The attachment table listed Stages 4, 5, 8, 11 without distinguishing classification from validation.

**Fix:** split into two rows — classification at Stages 4–5, preserve & validate at Stages 8–11. New Ref 09 §1.5 defines each stage's role and forbids silent reclassification. Worked examples renumbered to §1.6.

### D5 — "Controls watch every stage" over-reading (SKILL.md)

**Severity: low.** "Every stage" in the attachment table could be read as run-all-controls-at-every-stage.

**Fix:** trigger-based statement added to the pipeline section. Ledger and Reference-on-Demand rows given precise triggers. Column renamed to "Attaches at / Trigger".

### D6 — Inaccurate philosophy statement (V5-CHANGELOG.md)

**Severity: low, but architectural.** The changelog claimed "original content remains" while also recording §33.4 as replaced.

**Fix:** restated as modifying the execution-control implementation while preserving all QA/test-design logic, with the one deliberate replacement named.

## Files touched in V5.1

| File | Change |
|---|---|
| `SKILL.md` | Trigger-based control statement; attachment table split and retriggered |
| `references/07` | §33.3 reconciled; §33.13 items 1–3 reworded; §33.14 precedence rule added |
| `references/09` | §1.4 precedence pointer; new §1.5; examples renumbered to §1.6 |
| `V5-CHANGELOG.md` | Philosophy corrected; this section added |
| `references/01`–`06`, `08` | Untouched |

## Not done, deliberately

No tenth reference was created. Every V5.1 item was wiring or consistency, not a new rule — which is the standard applied before adding anything further: *is this genuinely a new rule, or an existing one needing clarification?*

---

# V5.2 — Defect Fixes

Correctness fixes only. No rule added, no rule weakened, no content deleted.

## Defects fixed

### D7 — `Status` field had no governing rule (Ref 04 §10)

**Severity: high.** `Status` is a mandatory column in the authoritative test case table, but its value was defined in exactly one place: `references/05-output-and-reporting.md:559`, inside §21.4 — the field table for *Recommended Tests*. Source-based Detailed Test Cases therefore carried a mandatory column with no rule attached to it. Core Rule 4 forbids fabricating execution results, but nothing at field level said what to write instead, which leaves the value open to improvisation under context pressure.

**Fix:** `Status` field rule added to Ref 04 §10 alongside the other field rules — `Not Executed` for every generated test case, both tabs, with the reason stated and blank cells named as a defect. The existing Ref 05 §21.4 rule is untouched and now has a matching statement at the point where the field list actually lives.

### D8 — Two competing classification schemes (Ref 06 §32.2 vs Ref 09 §1.1)

**Severity: high.** Ref 06 §32.2 defined five statuses with no GAP state and UNDEFINED/BLOCKED merged; Ref 09 §1.1 defined seven. SKILL.md Step 4 instructs the agent to consult both in the same step. Worse, Ref 09 §4 said to preserve the earlier rule on conflict — steering the agent toward the weaker scheme and contradicting Core Rule 13. The practical loss: conditions that should be GAP (test designable, one value unknown) get recorded as BLOCKED, dropping coverage.

**Fix:** Ref 06 §32.2 now names Ref 09 §1.1 as the authoritative state set and maps its five statuses onto the seven, with the UNDEFINED/BLOCKED row routed through the §1.3 three-question test. Ref 09 §4 gains one named exception to its preserve-the-earlier-rule clause, scoped to condition classification only. All original text in both sections is preserved.

### D9 — Dangling cross-reference to a non-existent section (Ref 05 §25.2, §26)

**Severity: medium.** Two lines (`05-output-and-reporting.md:847` and `:1055`) pointed at `# 8. Test Case Format`. No such section exists. `# 8` does exist — as "Create Test Cases" in Ref 03 — so an agent following the pointer lands on the wrong content and has to improvise a column set at exactly the moment it is building the workbook.

**Fix:** both now point to `references/04-tc-format-and-quality.md` (Section 10), matching the correct pointer already present at §25.3 item 7.

### D10 — Malformed authoritative field table (Ref 04 §10)

**Severity: medium.** The table header carried 14 columns; the separator row carried 15. Two field headers (`**Module`, `**Main Test Scenario`) had unclosed bold markers. Ref 09 §2.3 requires the field list to be retrieved *fresh* from this exact table, so the integrity check's source of truth was itself malformed.

**Fix:** separator row corrected to 14, both bold markers closed. No field added or removed.

## Deliberately not done

| Item | Reason |
|---|---|
| Collapse the 3 ledgers / 6 reconciliation blocks / 3 delivery gates | Execution-layer change. Deciding *which* controls are redundant from reading the text is how the duplication accumulated. Measure against a real run first. |
| Fix the Step 1 load-everything vs reference-on-demand contradiction | Same reason — it changes execution behaviour, so it belongs after a baseline run, not before one. |
| Add a `scripts/` output validator | The right check list comes from failures observed in a real output, not from guessing which ones will occur. |

---

# V5.3 — Baseline Run, Conflict Resolutions, Output Validator

Driven by a full vertical-slice run of the "Years, Semesters and Academic Calendar" BRD (module: Academic Periods, 42 requirements, 14 main test scenarios, RA workbook + Analysis Package supplied). 43 source-based test cases and 7 recommended tests were produced into the existing RA workbook. The defects below were found by running the skill, not by reading it.

## Defects fixed

### D11 — `Priority Candidate` had two mutually exclusive rules (Ref 04 §10)

**Severity: high.** *Priority Candidate Relationship* (~line 462) stated the field MUST be derived from `Priority` by a fixed mapping. The `Priority Candidate` field rules (~line 738 onward) state the opposite: do not assign one to every test case, do not use automatic mapping based only on Priority, `N/A` is a valid outcome, "Priority is an input to the decision, not the decision itself."

This was not a theoretical conflict. When the baseline run's validator checked the field, four rows failed — rows that were correct under one rule and wrong under the other. **The field was unverifiable while both rules stood.**

**Fix:** the curated QA rule governs. It is the more specific instruction, and an automatic mapping makes the field a duplicate of `Priority` by construction, carrying no information. The mapping table is retained and re-scoped as the vocabulary rule — which label belongs to which priority *when a candidate is assigned*. All original text preserved.

### D12 — statistics template contradicted the field rule (Ref 05 §16)

**Severity: medium.** The Priority Distribution table asked for High / Medium / Low. Ref 04 §10 names those three as forbidden values for the `Priority` field and mandates `P1` / `P2` / `P3`. An agent following the template breaks the field rule while believing it is compliant, and the distribution cannot be reconciled against the generated test cases.

**Fix:** template changed to `P1` / `P2` / `P3` with the reconciliation reason stated.

## Added

### `scripts/validate_output.py` — mechanical output check

Every check in it exists because the baseline run broke it or could have. It verifies the 14-field list and order, `Verify that` titles, `Priority` and `Priority Candidate` vocabularies, `Status = Not Executed`, non-empty Steps / Expected Result / Traceability, test case ID uniqueness and non-resetting sequence, the recommended-test separation label, RTM two-way traceability, and preservation of every original Requirement Analysis tab.

It deliberately does **not** check `Priority Candidate` against `Priority`. That check is what exposed D11, and it stays out until the resolution above has been exercised on a real run.

**Evidence for why this exists.** During the baseline run the agent read the `Verify that` title rule — bold, with an explicit warning against synonyms — minutes before writing, then broke it on two of fifty titles (`Verify the behaviour when`, `Verify whether`). Every narrative gate in Ref 07, 08 and 09 would have closed on both, because each asks whether a check was performed rather than reading the artifact. The failure mode is not dishonesty; it is an agent that believes it complied.

A second finding concerns the checker itself: the first version collapsed each column into one `all()` and reported one violation while hiding another in the same column. Checks must report every offending row.

## Wired in

- **Ref 07 §33.12** — validator runs first; the 13 reconciliation items it covers are marked `[machine-checked]` and no longer need narrative attestation. Judgment-based items are unmarked and stay narrative.
- **Ref 07 §33.13** — new Final Delivery Gate condition 11: the validator must report `ALL CHECKS PASSED` against the workbook in its final delivered state, and the output must be recorded.
- **SKILL.md Step 13** — the run is named in the delivery step.

## Open

`[machine-checked]` markers remove the *work*, not the text. Physically deleting those bullets, and the ledger and reconciliation duplication across Ref 07 / 08 / 09, remains a separate decision — it conflicts with the standing rule that original content is not deleted, so it is not taken unilaterally here.

---

# V5.4 — Narrative Checks Removed, Verified on a Second Module

## Removed from Ref 07 §33.12

The thirteen reconciliation bullets the validator verifies directly were deleted, not annotated:

traceability is preserved · required tabs exist · no required existing Requirement Analysis tabs were lost · required tab names are exact · required columns exist · source-based and Recommended Tests are separated correctly · existing workbook content was preserved when an RA workbook was provided · IDs are unique and stable · Test Case statistics are calculated from the generated data · coverage percentages are mathematically correct · Recommended Test counts reconcile with the Recommended Tests tab · no execution results were fabricated · required traceability fields are populated where applicable

They were removed rather than kept beside the script because a narrative attestation and a mechanical check can disagree, and no rule said which one wins. The list is preserved here so nothing is lost. Judgment-based items — whether a coverage obligation is genuinely represented, whether two test cases are meaningfully duplicate — were not touched and remain narrative.

## Validator extended before the removal

`no execution results were fabricated` was only partly covered: the script checked the `Status` column and nothing else. Two checks were added first — no execution-result column may be added to the field list, and no execution verdict may appear in any field other than `Status`. The bullet was deleted only after its meaning was fully machine-covered.

## Second-module verification run

`University Calendar Settings` (57 requirements, 11 main test scenarios): 46 source-based test cases and 3 recommended tests, 57 of 57 requirements covered. Combined workbook: 89 source-based test cases, 10 recommended, across two of the ten modules.

The run was chosen for its cross-field conditional logic (event level determines which university types are selectable), date-relative arithmetic (ACD-BR-70 / ACD-BR-71), and the decrease-below-used rule (ACD-BR-78). Nothing regressed from the removal in §33.12.

### What the validator caught on this run

1. **Fabricated traceability.** Edit-side test cases were generated by string-substituting `16`→`17` in the add-side references, producing `ACD-US-17-AC15` and `ACD-US-17-AC17` — requirement IDs that do not exist. The RTM two-way check caught both. A narrative reconciliation would have recorded "traceability is preserved" and been wrong.
2. **A third `Verify that` violation** (`Verify the direction of the allowance…`), after the rule had been consulted, applied, and violated twice already in V5.3.
3. **Duplicate test case IDs**, when the second module was appended per tab rather than from one global counter.
4. **A wrong ID prefix** — module 2 rows carried the module 1 feature prefix, against the Ref 04 rule that the prefix names the feature.

### What the run found in the validator itself

The sequence check demanded IDs be monotonic across the concatenation of both tabs. The actual rule is uniqueness plus no reset when the module changes. A correct workbook written in two passes failed it. The check now verifies no reset or repeat *within* each tab. A validator is a test asset and carries the same false-positive risk as any other.

## Status

Findings 1 to 4 were all agent errors, not skill defects, and all four were invisible to every narrative gate in Ref 07, 08 and 09 by construction — those gates ask whether a check was performed, not what the artifact contains.

---

# V5.5 — Ref 08 Inventory; §2 and §6 Re-scoped

## What the inventory changed

All fifteen sections of Ref 08 were read against their counterparts in Ref 07 and Ref 09. The working assumption going in — that most of Ref 08 duplicates the other two and could be retired — did not survive the reading:

- **§4 (Dynamic Complexity Detection)** and **§5 (Observable Context Pressure Detection)** are unique. §4 is the only definition anywhere in the skill of when a task is high-complexity and therefore when to batch. §5 is the only operational test for context pressure: you are under it when you cannot reproduce a required detail without re-consulting the reference.
- **§8** is not a duplicate of Ref 09 §2. Ref 09 §2 runs at Stage 12 *before* generation and walks the chain forward asking what was **lost** between stages. Ref 08 §8 runs before delivery *after* generation and checks the **soundness** of each stage's content. Different direction, different question.
- **§13** is not a duplicate of Ref 07 §33.15. It has seven steps to §33.15's six, and neither contains the other: §13 alone re-establishes the current batch, §33.15 alone re-runs the validation gate and updates the ledger.
- **§14** and Ref 09 §3 overlap but each carries items the other lacks.
- **§9** stopped being a duplicate when V5.4 deleted the corresponding bullets from §33.12. It is now the last narrative copy of those checks, not a redundant one.

Three claims in the first pass of this inventory were made from section headings rather than from the text, and all three were wrong. The recommendation built on them — shrink Ref 08 to roughly sixty lines — was withdrawn. Ref 08 is otherwise untouched.

## Fixed

Only the two conflicts verified against the text on both sides:

### §2 — "Lightweight" ledger was heavier than the full ledger

Six fields against the four-column ledger in Ref 07 §33.4, which is exactly what rule 4 there forbids. The section predates the V5 ledger, when the ledger was a per-step table. Re-scoped: the list describes what a phase's Evidence entry must account for, not columns to add. §33.3 already settles granularity, so no second ledger format is needed.

### §6 — Batch tracking added sub-entries to the ledger

Rule 4 forbids sub-steps in the ledger; §33.3 places step-level detail inside the phase's working artifact. Batch tracking stays in full — all eleven items — but lives in the Generation phase's working artifact rather than in the ledger table. The parent-completion rule was tied back to §33.4 rule 1.

No field list was shortened and no section was removed.

## Still open

`§8.3` classifies reasoning artifacts with the five-status list (Explicit, Derived, Recommended, N/A, Undefined/Blocked). V5.3 made the seven-state matrix in Ref 09 §1.1 authoritative, and §8.3 has not been reconciled with it. Same defect class as D8, one section further out.

---

# V5.6 — The `UNDEFINED / BLOCKED` Shorthand

## Scope, corrected before acting

V5.5 closed by naming `§8.3` of Ref 08 as a leftover five-status list. A search showed the merged label `UNDEFINED / BLOCKED` in **thirteen places across six files**: Ref 06 (×7), Ref 08 (×3), Ref 03 §7.4, Ref 07 §33.10, Ref 01. Fixing §8.3 alone would have closed one of thirteen. That estimate came from one sample, which is the third time in this sequence that a scope claim was made from a sample rather than a search.

The thirteen are not one kind of thing:

| Site | Kind | Coverage at risk |
|---|---|---|
| Ref 03 §7.4 | routes a classified condition to a process | **Yes** |
| Ref 01 | defines the reasoning layer's state set | **Yes** |
| Ref 06 (×7) | already reconciled in V5.3 via the mapping table | No |
| Ref 07 §33.10 | one scoped workbook decision | No |
| Ref 08 (×3) | verification and recording lists, not assignment rules | No |

## Fixed

**Central reading rule — Ref 09 §1.2.** `UNDEFINED / BLOCKED` is defined as shorthand for two of the seven states, never a sixth state, resolved through the §1.3 three-question test. The rule states plainly what the shorthand loses: a `GAP` is reported **and** generates its test case, while `UNDEFINED` and `BLOCKED` are reported only.

**Ref 03 §7.4.** The mapping now routes UNDEFINED and BLOCKED to the clarification process and gives GAP its own path: it becomes a source-based Coverage Obligation *and* is reported, producing a test case with the unknown flagged. This was the site where the shorthand actually cost coverage — a GAP entering the clarification process alone never reaches test design.

**Ref 01.** The reasoning layer's state list is now the seven states, with a note that the older five-label form merged two and lacked GAP.

## Deliberately not changed

The eleven remaining occurrences. Ref 06's are covered by the V5.3 mapping table; Ref 07 §33.10 is one scoped decision where the distinction has no effect on coverage; Ref 08's three are verification and recording lists that check a classification exists rather than assign one. The central rule in Ref 09 §1.2 now governs how all eleven are read, which is the point of putting it in one place instead of editing thirteen.

---

# V5.7 — Classifications Are Not Inherited

## Where this came from

An independent run of **V5.1** on the full academic-calendar BRD (216 test cases, 10 modules, 266 requirements) passed all 26 validator checks, but recorded twelve requirements as `Not Covered - Blocked (GAP-001)` with no test case among them — all of them date rules resting on one data dictionary gap: the academic period entity has no start or end date columns.

The same workbook contains the evidence that this was wrong. `ACD-US-19-AC10` ("a calendar control is displayed for selecting the dates, with the selectable range restricted") was **covered by a test case**. `ACD-US-04-AC10`, which says the same thing about a different screen, was **blocked**. The agent demonstrably could design the test; it simply did not ask the question again once the module carried a gap.

## What this changes about V5.6

V5.6 treated the loss as a vocabulary problem — the legacy `UNDEFINED / BLOCKED` shorthand hiding the GAP state. That diagnosis was too narrow. The classification test was not applied per condition at all; one gap was classified once and the state copied to every requirement that touched it. Defining GAP correctly does not help if the test is never run on the individual condition.

## Added — Ref 09 §1.3

A rule that the three-question test runs **once per condition**, and that a gap recorded against an entity, module or data dictionary is an input to the test rather than its answer. It names the observed failure, both requirement IDs, and the tell: when every condition touching one gap carries the same state, the gap was classified once and copied.

## Still unverified

V5.1 is what is installed. Every fix from V5.2 onward — including this one — has been exercised only in runs performed in the same session that wrote them. The check that matters: install the packaged skill, run Academic Periods alone, and see whether `ACD-BR-10`, `ACD-BR-11`, `ACD-US-04-AC07`, `AC08`, `AC09` and `AC10` now produce test cases.

---

# V5.8 — Closing the Gap Between Claimed and Actual Validation

An external review of the packaged skill compared `scripts/validate_output.py` against what the skill says it does. It was right, and the defect was introduced here in V5.4.

## The defect

V5.4 deleted thirteen reconciliation bullets from Ref 07 §33.12 and wrote that the validator verified all thirteen. Checking the script against that sentence:

- **Three were never checked at all**: statistics calculated from generated data, coverage percentages, recommended-test counts.
- **Four were checked only conditionally.** `if "RTM" in wb.sheetnames` meant a workbook with no RTM passed. `--ra` was optional, so Requirement Analysis preservation — the strongest protection rule in the skill — was disabled by forgetting a command-line flag.
- **One was one-directional**: test case → RTM was checked, RTM → test case was not.

Deleting a narrative control on the strength of an automated one that does not exist removes the control entirely. That is worse than the duplication V5.4 set out to fix.

The final review two steps earlier did not catch this because it checked the *output* against the rules and never checked the *skill's claims* against the script.

## Fixed in the validator

- **Required tabs**, RTM included, are now checked unconditionally. A missing required tab fails.
- **RTM both directions**: every requirement a test case traces to exists in the RTM, *and* every test case the RTM cites exists in a test case tab.
- **RA preservation** compares sheet names, dimensions and every cell value, not row counts. A same-size tab with changed content now fails.
- **`--ra` or `--no-ra` is required.** Neither flag present fails the run, so preservation can no longer be skipped by omission. `--no-ra` is the explicit assertion that no RA workbook was an input — which keeps the check applicable-when-applicable rather than mandatory always.
- **Stated total counts** for source-based and recommended test cases are reconciled against the actual rows.

## Deliberately narrow

Per-type and per-priority statistics are **not** reconciled, and the script says why in a comment. Ref 05 Section 16 does not pin the statistics layout: a real workbook counts a test case under its primary type in the statistics tab and under every tagged type in the dashboard, and per-module sub-tables repeat the same labels. The first version of this check failed three correct workbooks on exactly that ambiguity. Pin the layout in Ref 05 first, then widen the check. Coverage percentages are not checked either — Ref 05 states no rounding rule, and any tolerance would be invented.

Those three obligations were **restored to Ref 07 §33.12 as narrative checks**, where they belong until automation exists.

## Verification

The corrected validator was run against three real workbooks: two independent runs (Academic Periods, and the full ten-module BRD) **pass**. The two-module workbook built in this session **fails** — its statistics were written for the first module and never updated when the second was appended, so it states 43 source-based and 7 recommended against an actual 89 and 10. A genuine stale-total defect that survived every earlier check.

## Open

`Priority = P1` with `Priority Candidate = P2 (regression)` appears ten times in an independent run. The V5.3 resolution says the mapping fixes which label belongs to which priority level *when a candidate is assigned*, which forbids it. Either the resolution's wording is too narrow or the output is wrong. The validator checks vocabulary only and does not enforce the relationship, which remains correct until this is decided.

---

# V5.9 — Schema Contract Cleanup

An external deep audit compared the references against `validate_output.py`. Four of its findings were confirmed against the files and fixed. Two were wrong, and one needs a decision that is not the skill's to make.

## A1 — Recommended Tests structure (confirmed; resolved by observation)

Ref 05 Section 21.4 defined eighteen fields for Recommended Tests. Ref 05 Section 25.3 item 8 said to maintain the fourteen-field structure of Ref 04 Section 10. Same file, mutually exclusive — the shape of D11 again. V5.2 unknowingly hardened one side of it: repairing a dangling pointer in Section 25.3 aimed it at Ref 04 Section 10, which also governs the recommended tab.

The resolution was not chosen — it was observed. **Two independent runs, on different scopes, produced the same structure without coordination:** a fourteen-field `Recommended Tests` tab plus a companion rationale tab carrying exactly the four recommendation-specific fields, keyed by the recommendation ID. Ref 05 Section 21.4 now states this, with every field retained and its location named.

The audit's conclusion from A1 — that a compliant recommended tab would fail the validator — did not hold. Both real runs produced fourteen columns with the source-separation label in `Main Test Scenario`. That label appears in five places including `SKILL.md` and the Condition Decision Matrix; `Source Status` appeared once. The eighteen-field form was the dead branch, not the live one. **A6 falls with it**: the label check reads the correct column.

## A2 — Tab applicability (confirmed, and wider than reported)

Ref 05 Section 25.3 listed `Recommended Tests` "when applicable" and `RTM` among tabs added "only when applicable or requested", while Section 13 mandates an RTM for every run. V5.8 made all three unconditional in the validator on the strength of Section 13 alone.

Now stated explicitly: `Detailed Test Cases` and `RTM` always required; `Recommended Tests` and its rationale tab required only when at least one recommendation exists, with the no-recommendations statement mandatory in the narrative either way; statistics and dashboard when applicable. The review is always mandatory; the tab is not.

## A4 — Priority terminology (confirmed, half as wide as reported)

`High Priority / Medium Priority / Low Priority` survived in Section 17 after D12 fixed Section 16. Now `P1 / P2 / P3`. The audit reported Section 18 as well; Section 18 is clean.

## A5 — Row counting (confirmed)

`max_row - 1` counts formatted-but-empty rows. All counting now goes through `data_rows()`, which counts rows carrying a test case ID.

## Added to the validator

Rationale tab presence when recommendations exist, its four fields, and both directions of the ID mapping between it and the recommended tests. Tab matching is normalised for separators and case: real runs produced `Recommended Tests Rationale` and `Recommended Tests - Rationale`, and failing the second over a hyphen would be a false positive of the kind this validator has already produced four times.

## Not done — A3 / A7, `Priority` ↔ `Priority Candidate`

The audit proposes `P1 → P1 (smoke) or N/A` only, enforced mechanically. That would fail ten rows of an independent run carrying `P1` with `P2 (regression)`.

This is a QA decision, not a contract defect. A critical test can legitimately sit in the regression suite rather than the smoke suite — heavy setup, data dependency, slow execution are all normal reasons. The proposed rule is cleaner to automate and poorer as QA. It is left open, and the validator continues to check vocabulary only, which stays correct under either answer.

## Verification

Both independent runs pass all checks. The two-module workbook built in this session fails three: stale totals, and no rationale tab.

---

# V5.10 — Priority Candidate: Closed

A3 is resolved, and the resolution came from a QA observation rather than from either proposal on the table: **the suites are nested.** Anything in the smoke suite runs in a regression pass; anything in regression runs in a full pass. A `Priority Candidate` label therefore names the *narrowest suite the test case earns a place in*, not a restatement of `Priority`.

That makes `Priority = P1` with `Priority Candidate = P2 (regression)` correct rather than anomalous. A test can be critical and still be a poor smoke candidate — heavy setup, seeded-data dependence, slow execution, an environment the smoke run lacks. The audit's proposal (`P1 → P1 (smoke) or N/A` only, enforced mechanically) leaves such a case two bad options: put an unsuitable test in the narrowest suite, or drop it from every suite.

Ref 04 Section 10 now states what the label names, why the relationship is not one-to-one, and that it is deliberately not machine-checked. The mapping table is retained as the vocabulary rule for suite tiers. The validator continues to verify vocabulary only — unchanged, and now documented as a decision rather than a deferral.

The ten `P1` / `P2 (regression)` rows in the independent run are correct output.

**All findings from the external audit are now closed**: A1, A2, A4, A5 fixed in V5.9; A6 and the A1 failure prediction shown not to hold; A3 and A7 resolved here. A11 (required tabs vs required output sections) was addressed by the applicability rules in V5.9. A12 (reconciliation overlap) and A13 (Step 1 load weight) remain open by agreement — both are context-efficiency questions that should be measured on real runs, not argued from the text.

---

# V5.11 — Leftovers From the V5.9 Resolution

A third independent run (University Academic Calendar, 61 source-based test cases, 6 recommended, 36/37 requirements covered) passed every validator check, including cell-for-cell preservation of the Requirement Analysis workbook. It reported four inconsistencies in the skill. Three were confirmed; the fourth was real but in a different section than reported.

## Confirmed and fixed

**Ref 05 Section 31 still carried the eighteen-column form.** V5.9 resolved the Recommended Tests structure in Section 21.4 and left the duplicate table in Section 31 untouched — the same partial-fix pattern as D12, which corrected Section 16 and left Section 17. Section 31 now shows the fourteen-column form and points at the resolution.

**`Recommendation ID` was stated to replace the `Test Case ID` header.** It does not. The header stays `Test Case ID`; what marks a recommendation is the **value**, prefixed `REC-`. Evidence: three independent runs produced exactly that — `REC-ACADPERIOD-001`, `REC-001`, `REC-UCAL-001` — under the header `Test Case ID`, without coordination. A separate header would make the two test case tabs structurally incomparable for no gain. `Recommendation ID` remains correct as the key of the rationale tab.

**High / Medium / Low survived in the priority assignment rules.** The run placed this in Section 18; it is in Section 19, lines 195-199 — and that makes it worse than reported. Sections 16 and 17 were dashboard tables; Section 19 defines how `Priority` is *assigned*. An agent reading it was being told to assign values that Ref 04 Section 10 forbids. Now `P1` / `P2` / `P3`, definitions unchanged.

**The `Priority Candidate` comment in the validator was stale.** It still said the field could not be checked because Ref 04 held two mutually exclusive rules. V5.10 closed that. The comment now records the actual reason the check is absent: the suites are nested, so the label names the narrowest suite a test earns, and a one-to-one mapping would fail correct output. Absence by decision, not by omission.

## Worth noting from the run itself

The no-inheritance rule (V5.7) produced its clearest result yet. The Requirement Analysis marked three scenarios `Blocked`; applying the three-question test per condition yielded twenty designable test cases, while the points whose outcome genuinely varies by reading (`MS ± N` exactly, and deviation in the opposite direction) were recorded `UNDEFINED` with no test. That is the distinction the rule exists to force.

The run also reported that its own last recommended test title broke the `Verify that` rule and was caught mechanically — the fourth occurrence of that specific failure across four separate runs, by three different agents. It is the single most reliable evidence that narrative gates cannot catch what the validator catches.
---

## V5.12 Addendum — Impact-Based Regression Coverage

Added an explicit, source-grounded rule for regression coverage when a new or changed requirement impacts existing functionality.

- `references/01-inputs-and-baseline.md` §2.8 now requires an explicit regression-impact evaluation when existing functionality can be affected.
- `references/03-coverage-and-test-cases.md` §9.6.1 defines the impact-based regression workflow, including use of Existing Test Cases as supporting coverage evidence, separate generation for materially distinct conditions, traceability, and Gap/Ambiguity handling.
- `references/05-output-and-reporting.md` §25.3 explicitly requires source-supported impact-based regression tests to remain in `Detailed Test Cases`, not `Recommended Tests`.
- No new reference file, new execution-control layer, or new output tab was introduced.
- Existing test cases are not duplicated automatically; existing coverage is preserved or extended only when the changed requirement introduces a distinct testable condition or impact.


---

# V5.13 — Excel Deliverable Is the Standing Choice

**This is a configuration decision by the skill's owner, not a defect fix.** Nothing was wrong with the previous wording.

Section 25 is scoped by the line "This requirement applies when the user requests an Excel deliverable," and Section 31 opened by calling the markdown table the default. Those two are consistent: a table by default, a workbook on request. A run on `Acd_Calendar_Events` read both correctly and produced Excel on the judgment that 53 test cases across 14 columns would not render in a chat window — the right call under the rules as written.

An earlier revision of this entry claimed the two sections contradicted each other. They do not. That claim came from reading Section 25.2 without the scoping line fifty lines above it, and it was reverted in full before this entry was written.

What changed is the standing answer to the conditional, not the conditional itself. For this installation an Excel deliverable is always requested, so every run produces a workbook without the user asking each time. Section 25 records the choice; Section 31 rescopes the markdown table to an inline extract shown alongside the workbook when the user asks to see test cases in conversation.

Two practical consequences worth stating: `scripts/validate_output.py` reads workbooks, so a non-workbook deliverable leaves the Final Delivery Gate nothing to check; and four consecutive runs produced Excel regardless, so this records what already happens.

---

# V5.14 — Structural Requirement Sources

## What was missing

Step 5 listed the sources a coverage obligation can come from: business rules, boundary points, valid and invalid combinations, state transitions, roles, dependencies, E2E flows. Three sources that real BRDs define were not on that list — the data dictionary, seed and metadata records, and entity relationships. Ref 03 mentioned entity relationships, but only as input to dependency analysis, never as an obligation source in their own right.

This was not a wording gap. Nothing obliged a run to look at them.

## How it surfaced

A ten-module run gave `Acd_Period_Types` four test cases. The same module run on its own gave twelve, and the extra eight came entirely from those three sources — the two seed records with their Arabic and English values, the displayed column set, and a 1:M relationship. The module run had found them by improvisation. The full run had no reason to.

## Added — Ref 03 Section 7.10, and Step 5

The three sources are now obligation sources, under one constraint: an element qualifies only when the source defines verifiable behaviour for it. A field listed and never shown, entered or validated is not an obligation; existence alone never qualifies. Relationships stay bound by the existing item 7 — only when the relationship can affect documented behaviour, data integrity, workflow, permissions or system behaviour. Obligations carry a structural trace: `DD: <entity>.<field>`, `Metadata: <entity> record <id>`, `Relationship: <entity A> <cardinality> <entity B>`.

## Measured, not assumed

The rule was written into a separate trial package and run by the user in clean sessions, first on one module and then on the full BRD, against runs of the same version without it.

| | without | with |
|---|---|---|
| `Acd_Period_Types` | 4 | 10 |
| `Acd_Period_Setting` | 4 | 10 |
| `Acd_Study_Types` | 4 | 7 |
| `Acd_Calendar_Events` | 17 | 23 |
| test cases with a structural trace | **0** | **57** |
| total | 315 | 316 |

Three things follow. The rule is read: the trace format appears verbatim, and it appeared zero times before. It does not inflate: the total moved by one. It closes the gap it was written for: `Acd_Period_Types` produced 10 inside the full run, the same 10 it produces on its own.

Four larger modules shed 20 test cases between them. Those were examined individually: the module that lost most had written the same event-level permission matrix three times in slightly different wording, and what disappeared was that duplication. The largest module was unchanged at 33.

## A correction recorded here deliberately

The first pass at this comparison reported the largest module dropping 78 to 72. That number came from grouping `Acd_Academic_Calendar` with `Acd_Academic_Calendar_Uni_Specific` because one module name is a substring of the other. The correct figure is 33 to 33 — no change. Substring matching on module names produced a finding that did not exist, and the error was caught only by printing the exact module strings from both files.

---

# V5.15 — One Definition of Priority

`Priority` was defined twice: in Ref 04 Section 10 and again in Ref 05 Section 18. They disagreed on the case that matters most. Ref 04 placed "main validations and business rules" in P2; Ref 05 placed "data integrity" in P1, and excluded anything touching data integrity from P3. Almost every validation protects data integrity, so the same test case was P2 under one and P1 under the other — and both readings were correct applications of the text.

**Measured.** Two full runs of the same BRD were compared row by row. 37 test cases with near-identical titles changed priority between them: 18 from P3 to P2, 17 from P2 to P1, 2 from P1 to P2. The P1 share moved from 90 of 315 (29%) to 158 of 316 (50%). The variance first noticed in the regression suite — 70 against 115 candidates — traced back to this: the regression selection rate per priority level held steady at about 60% of P1 and 10% of P2, and it was the P1 count underneath that doubled. One module whose test case count did not change at all, 33 in both runs, still moved six test cases from P3 to P1.

**The one stable category.** Permission tests were P1 in both runs, 21 and 21. Only Ref 05 named them, and named them concretely, so there was nothing to disagree about.

**Changed.** Ref 04 Section 10 is now the single definition. Ref 05 Section 18 keeps its risk-factor list as inputs to the decision and refers to Ref 04 for the levels. Two concrete criteria that existed only in Ref 05 were moved into Ref 04 so that removing the second definition did not lose them: security and access control in P1, and UI/UX behaviour with limited business impact in P3. Nothing else was added.

**Not measured.** This resolves a documented contradiction; its effect on a run has not been observed. The expected direction is fewer validations at P1 than the last run produced. A proposed further criterion — a validation reaching P1 only when the field exists in the data dictionary and dependent entities rely on it — was not adopted, because it changes behaviour in ways that would need runs to judge.

---

# V5.16 — Label Coverage Without a Design

A full run on a bilingual BRD produced 673 test cases and none of them checked a label. The run recorded why: field labels were "taken from the data dictionary (Column Name E / Column Name A); verify against the UI design/BA before execution." It saw the source, saw that labels existed in both languages, and generated nothing — because the only rule naming labels, the UI validations line in Ref 03, measured them "against the provided design", and there was no design.

Two gaps let that happen. The line covering a missing design listed field visibility, controls and messages, but not labels. And nothing said what a label check can assert when no expected text is known.

**Added — Ref 03, after the missing-design line.** When the source defines more than one language, label coverage is not skipped for want of a design. Two levels: always, every visible label is present, in the active interface language, and never a raw key — DERIVED, since English text in the Arabic view of a bilingual interface is a defect by definition; and where expected text exists, the text itself in each language — EXPLICIT from a design, GAP from the data dictionary's per-language column names until the UI confirms them, because a column name is not necessarily the screen label.

The rule is conditional on the source being multilingual, consistent with the Localization rule in Ref 02 Section 5.1, so a single-language BRD is unaffected.

Applied directly at the owner's request, without a trial run. Baseline for whoever measures it: zero label test cases in a 673-case run of the academic-calendar BRD.

---

# V5.17 — Screen Text, Right-to-Left Layout, Language Switching

V5.16 added a single label rule, applied without a trial. A review of it found four gaps, all confirmed against the files, and the owner decided each.

**Scope.** "Every visible label" was ambiguous, and narrower than intended: Ref 02's UI coverage list names Labels, Messages and Buttons as separate items, so "label" in this skill's own vocabulary excludes messages and buttons. The rule now enumerates the elements: page and section titles, field labels, button captions, grid column headers, placeholders, dropdown values, tooltips, and validation and system messages. It is renamed *Screen text in every supported language*.

**Granularity.** Nothing in the skill fixed it, and Ref 04's *Do Not Combine Independent Conditions* read literally gives one test case per label per language — 20 for a ten-field bilingual screen. Owner's decision: one test case per screen per language, each element a step inside it. This is an explicit exception, recorded under the rule it departs from in Ref 04 so the two cannot be read as a conflict. The reason: a failing step already names the exact element.

**Right-to-left layout.** The skill did not mention text direction anywhere. A run had tested it on its own initiative — 10 right-to-left and 10 left-to-right assertions — but nothing required it. Now one test case per screen per right-to-left language, covering direction, alignment and icon, stepper and navigation orientation as steps, under the same exception. GAP when the source does not state the direction.

**Language switching.** First set aside as a project fact for the run prompt. The owner distinguished two cases. In an existing production system, switching already works: test that the screens in scope follow it and keep entered data, and do not re-test the mechanism. In a new system, the mechanism is part of what is delivered and must be tested — availability, default language, persistence. The rule is general and lives here; whether a system is new or existing comes from the source or a clarification, using Ref 01's existing *Clarifications* input rather than a new source type. When neither says, an Ambiguity is recorded and only the per-screen checks are generated.

The V5.16 line was replaced, not kept alongside, so there is one rule.

---

# V5.18 — Messages, Screen, Direction, Unstated Switching

A review of V5.17 found four open points. The owner decided the first two; the other two follow from rules already in the skill.

**Messages.** V5.17 put validation and system messages in the screen-text test case. A message that appears only after an error has to be triggered, so the screen-text case would trigger every error on the screen, and it would assert the same content that the negative test cases already assert. Owner's decision: split by depth. The screen-text case checks only messages it can reach without triggering an error, for language and raw keys. Each error message belongs to the negative test case that triggers it, which asserts its text in each supported language.

**Screen.** The granularity of one test case per screen per language left "screen" undefined. Owner's decision: one page or route. Its modals, dialogs and tabs are steps inside that screen's test case.

**Direction.** V5.17 classified right-to-left layout as GAP whenever the source did not state the direction. That was inconsistent with the screen-text rule beside it, which classifies English text in the Arabic view as DERIVED because it is a defect by definition. Right-to-left layout is now DERIVED when the source defines a right-to-left language as supported. GAP is kept for a source that indicates the layout may depart from the language's direction.

**Unstated switching.** The language-switching rule fired only when switching was stated. A multilingual source that never says whether the interface switches language recorded nothing. It now records an Ambiguity and generates no switching test cases, the same fallback the rule already uses for new versus existing systems.

Applied without a trial run.

---

# V5.19 — Validator Defects, ID Numbering, Contract Leftovers

A full review of the skill read every file and then ran `scripts/validate_output.py` against eight synthetic workbooks, each built to hit one rule. Six of the findings below were confirmed by running the validator, not by reading it. The owner decided the ID numbering question and approved the fix list; nothing outside that list was changed.

## Validator — `scripts/validate_output.py`

**V1 — Crash when no recommendations exist.** The RTM block built `all_tc` from every tab in `TC_TABS` without checking that the tab exists. Ref 05 Section 25.2 item 7 says the `Recommended Tests` tab is *omitted* when there are no recommendations, so a fully compliant workbook raised `KeyError: 'Worksheet Recommended Tests does not exist.'` instead of a result. No run without recommendations could pass the Final Delivery Gate (Ref 07 §33.13 condition 11). Fixed: the comprehension skips absent tabs.

**V2 — Traceability regex truncated Business Rule IDs.** `([A-Z]{2,}-[A-Z]*-?\d+(?:-AC\d+)?)` read `ACD-US04-BR01` — the skill's own example in Ref 02 and Ref 04 — as `ACD-US04`, which produced a false FAIL, or a false PASS when the RTM happened to carry the story row. Now `\b[A-Z]{2,}(?:-[A-Z]*\d*)*-[A-Z]*\d+\b`, checked against `ACD-US04-BR01`, `ACD-US01-AC01`, `ACD-US-19-AC10`, `FR-012` and `BR-01`. Structural traces (`DD:`, `Metadata:`, `Relationship:`) are still not matched, which is deliberate: they are not RTM row IDs.

**V3 — Ghost test cases in the RTM went undetected.** `TC-[A-Za-z0-9]+-\d+` matched no multi-segment or underscore ID, so an RTM citing the non-existent `TC-ACD-PT-999` **passed**. Now `\b(?:TC|REC)-[A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)*-\d+\b`, which also covers `REC-` IDs.

**V4 — RTM status check rejected valid rows.** The check required `Covered` exactly whenever a test case was listed, and treated only `—`, empty and `None` as "no test case". `Partially Covered`, and `N/A` or `-` in an uncovered row, all failed. The rule is now: `Not Covered` names no test case, and every other status names at least one. The vocabulary itself is now defined in Ref 05 Section 13 (see C3).

**V5 — Verdict scan flagged legitimate test data.** Any cell equal to a verdict word failed, so `Blocked` used as a real account or record status in `Test Data` failed the workbook. `Preconditions` and `Test Data` are now excluded from the scan. `Status` keeps its own check, and the remaining fields are still scanned.

**V6 — `python3` does not exist on the owner's Windows machine.** The usage line in the validator and the two commands in Ref 07 §33.12 now say `python`, with a note to use `python3` where only that is on PATH. The shebang is unchanged.

## ID numbering — owner's decision

Ref 04 Section 10 contradicted itself: "Use sequential numbering within each Feature or Functional Area" against "Do not restart or reset the Sequential Number when the Module changes", with examples (`TC-Student-003`, `TC-Resources-005`) that followed the second. Ref 02 Section 6.14 followed the first. The validator enforced the second, so it failed Ref 02's own example.

**Owner's decision: each module / feature prefix has its own sequence starting at 001.** Reason: existing IDs stay stable when a new module is inserted into the source; under one continuous sequence, every ID after the insertion point shifts.

- Ref 04 Section 10 now states the per-prefix rule; its examples are `TC-Student-001`, `TC-Student-002`, `TC-Resources-001`.
- The validator checks for resets per prefix, not per tab. Uniqueness across all tabs is unchanged.

## Contract leftovers

**C1 — Ref 04 Section 10.** The three `Therefore: Priority = Pn → Priority Candidate = …` lines were removed. They survived V5.3 and V5.10 under the mapping table and still read as a mandatory one-to-one mapping, which V5.10 rejected. The table remains as the vocabulary rule.

**C2 — Ref 05 Section 31.** "Add additional tabs such as `RTM` … only when applicable or requested" now says the RTM is always required. This is the A2 contradiction from V5.9, fixed in Section 25.2 but missed here.

**C3 — Ref 05 Section 13.** `Coverage Status` had no defined values, although the validator compared it against a literal. Now `Covered` / `Partially Covered` / `Not Covered`, with `—` in Test Case IDs for an uncovered row.

**C4 — Ref 05 Sections 16 and 17.** The statistics and dashboard named `Positive` and `Permission`, neither of which is a Test Type in Ref 04, so those rows could not be counted from the data. Now `Functional` and `Permission / Authorization`.

**C5 — Ref 06 and Ref 08 — the `UNDEFINED / BLOCKED` shorthand.** The remaining occurrences in Ref 06 (§32.1, §32.2 heading, §32.3, §32.5, §32.7, §32.12) and Ref 08 (§8.3, §8.4) now name the three states and point to Ref 09 §1.3. This closes the open item recorded in V5.5 for Ref 08 §8.3. Kept deliberately: the mapping row in Ref 06 §32.2, which exists to translate the shorthand, and `Undefined / Blocked — [reason]` in Ref 08 §11, which records the status of a V4 *control*, not the classification of a test condition, so GAP has no meaning there.

**C6 — Ref 03.** Section 7.10 *Structural Requirement Sources* (V5.14) sat inside Section 9.6, between items 6 and 7. It now follows Section 7.5. Its two relative pointers, "item 7 below" and "which item 6 forbids", were rewritten as "Section 9.6 item 7" and "Section 9.6 item 6" so that they survive the move. No other wording changed.

**C7 — Ref 05.** Section 27 *Final Summary* duplicated Section 24 word for word and was removed. Section 24 was kept because `SKILL.md` Step 13 delivers "Sections 13–25". The `3-` typo in Section 21.1 is now `3.`.

**C8 — Ref 02 Section 3 item 14.** The *Non-Functional Test Scope Rule* had lost its formatting: plain-text heading and an unbulleted list. Formatting only; the wording is unchanged.

## Verification

The validator was run before and after against eight synthetic workbooks.

| Workbook | Before | After |
|---|---|---|
| Compliant, no recommendations | crash (`KeyError`) | PASS |
| Trace to `ACD-US04-BR01` | crash | PASS |
| Per-module numbering (Ref 02 example) | FAIL, then crash | PASS |
| RTM cites non-existent `TC-ACD-PT-999` | crash; PASS once the crash was patched | **FAIL — correct** |
| `Partially Covered`, `N/A` in RTM | crash | PASS |
| `Blocked` as Test Data | FAIL, then crash | PASS |
| ID repeated within one prefix | — | **FAIL — correct** |
| `Not Covered` row that lists a test case | — | **FAIL — correct** |

A diff against a pre-edit backup confirmed that only the files and lines listed above changed. `SKILL.md`, Ref 01 and Ref 09 are byte-identical to V5.18.

## Observed — triggering

Twenty headless sessions, in English and Egyptian Arabic, were run against the same installed skill set (`agentex:*`, `qa-requirements-analysis`). All twenty routed correctly. Requirements text pasted into the prompt went to this skill; a bare ADO story ID went to `agentex:design-test`; BRD analysis went to `qa-requirements-analysis`; and unrelated QA tasks went to their own skills. The description was therefore left unchanged.

## Still open

- Ref 05 Section 18 asks for "a short reason" for every priority assignment, but no field in the fourteen-column structure carries it. Either remove the sentence or place the reasons in the Risk-Based Prioritization output — owner's decision pending.
- Context weight, carried over from A12 and A13: four overlapping final checklists (Ref 07 §33.24, Ref 08 §14, Ref 09 §3, `SKILL.md` V4.5), and version-history text embedded in rule sections. Not changed, by agreement.
- There is no fixed evaluation set. Every measurement in this changelog comes from ad hoc runs.

---

# V5.20 — Language-Bound Tests, Priority Reasons, System Constants

A senior-QA review of a real V5.19 run found three problems: `Years Semesters and Academic Calendar`, 24 stories, 116 business rules, 662 source-based test cases. The workbook passed all 32 validator checks; all three problems are in its content. Each traces to a rule in the skill rather than to the run, so the fix is here. The owner decided all three.

## L1 — Negative test cases switched language mid-test

**Observed.** 208 of 275 negative test cases ran the pattern *Save → switch the interface language → Save again*, asserting the error message once in Arabic and once in English. Every one of them therefore depended on the language switch preserving the unsaved form — the very point the run itself recorded as unconfirmed (AMB-006). If the switch reloads the page, 208 test cases fail for a reason unrelated to the rule each one tests, and each carries two conditions at once.

**Cause.** V5.18 split messages by depth and gave error messages to the negative test case, which "asserts its text in each supported language". The only way to do that inside one test case is to switch language inside it.

**Owner's decision: logic is tested once, text in every language.**

- **Ref 03, *Messages*.** The negative test case asserts the message's meaning in the active interface language only and never switches the interface language during the test.
- **Ref 03, new rule *Validation messages in every supported language*.** One test case per screen per language. The language is a Precondition; the steps trigger each documented validation one after another and check that each message is in that language, is not a raw key, and matches its rule. It asserts text only — the business outcome stays with the negative test case. On the reviewed BRD this replaces 208 mid-test switches with about 20 test cases (10 screens × 2 languages).
- **Ref 03, screen text and right-to-left.** The interface language is stated as a Precondition, not as a step ("Set the interface language to Arabic" was a step in the reviewed run). Each language-bound test case belongs to the execution run of its language.
- **Ref 04 Section 10.** The *Do Not Combine* exception now names validation messages alongside screen text and right-to-left layout. Without it, the general rule would require one test case per message.

Unchanged: the *Language switching* rule. Those test cases exist to test the switch, so switching is their subject, not a side effect.

## L2 — Per-test-case priority reasons removed

**Observed.** Ref 05 Section 18 asked for "a short reason" for every priority assignment, and no column carries one (open item from V5.19). The run answered it with a 662-row *Risk Prioritization* tab built from a few template sentences. `TC-PTYPE-001`, "the Ministry Admin cannot add a Period Type", was given "failure lets invalid academic dates, codes or combinations through" — which has nothing to do with the test.

**Owner's decision.** The sentence is removed from Ref 05 Section 18. Section 26 item J, *Risk-Based Prioritization*, now states its content: the highest-risk areas and the reason for each, with the priority distribution, at module level and never per test case. The run's Summary already carried exactly this under *Highest-risk areas*, so nothing of value is lost. Ref 07 §33.10 "Required risk prioritization" is unchanged — the output still exists; only its definition changed. This closes the V5.19 open item.

## L3 — System constants are not permission rules

**Observed.** Nine test cases on the three read-only reference screens (`ACD-BR-01`, `ACD-BR-02`, `ACD-BR-40`: "it is a constant of the system") were typed `Permission / Authorization` — for example "Verify that the Ministry Admin cannot add a Period Type". No role may change that data, so no permission is involved. The label also left them at P2 against the P1 criterion for access control, an inconsistency that came from the mislabel itself.

**Owner's decision.** Ref 03, *Permission & Authorization Testing*, now separates the two. A permission rule restricts a **specific role** while another role may act. A system-constant rule restricts **every role**; its test cases are typed `Functional` or `Negative`, and their priority follows the ordinary Priority Assignment Rules.

## Not changed

The validator, `SKILL.md`, Ref 01, 02, 06, 07, 08 and 09.

Applied without a trial run. Baseline for whoever measures it: in the reviewed V5.19 run, 208 mid-test language switches, 662 per-test-case priority reasons, and 9 system-constant test cases typed as permission.

## Still open

- Context weight (A12, A13) and the absence of a fixed evaluation set, both carried over from V5.19. The reviewed BRD and its V5.19 workbook are a candidate first entry for that set.
- Suite volume. The reviewed run produced 662 test cases, 40% of them boundary; `ACD-BR-70` alone took six test cases where the accept/reject pair needs two. A lean mode was proposed and not adopted in this version.

---

# V5.21 — Self-Contained Validation-Message Test Cases, Suite-Wide ID Numbering

The V5.20 run on the same BRD (`v4`, 676 test cases, 32/32 validator checks) confirmed all three V5.20 changes: 208 mid-test language switches went to 0, 14 validation-message test cases were added (7 screens × 2 languages), the per-test-case reasons became an 11-row module table, and the 9 system-constant test cases became `Negative`. Its review found two further points. The owner decided both.

## M1 — Validation-message test cases referred the tester elsewhere

**Observed.** The new test cases stated their data as "the records each trigger needs exist, as described in the negative test case that owns the rule". `TC-APER-090` has 13 triggers, so a tester had to open about 13 negative test cases and merge their Preconditions by hand. Merging them also exposed a defect that nobody had assembled the data to see. Step 13, "Set Start Date = T+29 and End Date = T+150", named no semester. Run as First Semester, it raises "the code already exists" — First Semester Y1 is required by another trigger — instead of "the semester must fall within the year".

**Changed — Ref 03, *Validation messages in every supported language*.** A new *Preconditions* point. Every record the steps need is stated inside the test case, assembled once for all triggers, and never referred to another test case. Conflicting data is resolved while writing, with separate records or by naming the record in the step. For `TC-APER-090`, one data set covers all 13 triggers: year Y; First Semester Y1 under Y, used in a calendar; and no Second Semester under Y. Step 13 names Second Semester.

## M2 — ID numbering: suite-wide sequence (reverses the V5.19 decision)

V5.19 chose one sequence per module prefix (`TC-PTYPE-011` → `TC-PSET-001`). **The owner now chooses one sequence across the suite** (`TC-PTYPE-011` → `TC-PSET-012`). **Reason: the test case count is known from the IDs** — the last number in the tab equals the number of test cases, and every number is unique on its own.

The trade-off was weighed and accepted. Under a suite-wide sequence, inserting a module, or a test case in the middle of the suite, shifts every later ID. Defects and execution records that cite those IDs then point at different test cases. Under per-prefix numbering only the affected module shifted. The source here is still a draft (`draft -2`), so this risk is live; regenerate IDs only with that in mind.

**Changed.**
- Ref 04 Section 10: "Use one sequential numbering across the whole test suite", and the rule "Do not restart or reset the Sequential Number when the Module changes", with the reason. The examples are back to `TC-Student-003`, `TC-Student-004`, `TC-Resources-005`. The `Recommended Tests` tab keeps its own sequence (`REC-001`, …), continuous in the same way.
- Ref 02 Section 6.14: "one sequential numbering across the whole suite … continuing from the previous module rather than restarting at 001". Section 6.16 now says "suite-wide sequential numbering". "Must not restart based on Test Type" is unchanged.
- `scripts/validate_output.py`: the reset check is per tab again, not per prefix. A number that falls or repeats anywhere in a tab fails, and the failure names both IDs. Uniqueness across all tabs is unchanged.

**Verification.** The V5.20 workbook (`v4`, per-prefix numbering) now fails the reset check, which is correct under the new rule. A suite-wide workbook passes.

## Not changed

`SKILL.md` and Ref 07 §33.12 still describe the check as "ID uniqueness and non-reset", which is true under both rules. Ref 05's `REC-` examples fit the new rule. Ref 01, 05, 06, 07, 08 and 09 are unchanged.

Applied without a trial run.
