# V6

Driven by a three-run baseline of V5 (`eval fixture/tcg`): 4 pasted stories
(9 min), BRD A (fiber service requests) alone (19 min) and BRD A with its RA (28 min).
Test quality was good in all three; the defects were in reading and in cost.
V6 adds tools and a size rule. No V5 rule is removed or changed.

**Reading**
- `scripts/map_source.py` (the RA skill's reader, unchanged copy) maps every
  source document: nested tables, text boxes, review comments, embedded
  workbooks with a profile, images, PDF table pages. The BRD-only run had
  reported the rejection-reason table and the approval team's user list as missing -
  both sit in a nested table - and blocked the tests built on them.
- A rule not to report anything as missing before searching the mapped source.
- `validate_output.py --source-ids` (optional): every requirement ID found in
  the source must reach the RTM - the proof that no story or use case was
  dropped when no RA is provided.

**Building on the RA**
- `scripts/ra_digest.py` condenses the RA JSON package to about a fifth of its
  size, per module, with readiness, blocking findings and the Test Design
  Context of every requirement. The RA run read the whole package and the whole
  BRD again and was slower than the run without an RA.
- The Test Design Context and readiness are the Step 4-5 baseline; the BRD is
  consulted for the rows that carry a Conflict or Undefined finding, wording
  and test data. The RA's `Dependencies` tab is named as the Dependency &
  Integration Analysis.

**Sizing**
- Small inputs keep every rule and the full test-case set but put the
  diagrams, QA dashboard and risk prioritization in the chat summary instead
  of workbook tabs (a recorded NOT APPLICABLE under Ref 07 §33.22).
- Large inputs are written as one fragment per module with a progress file,
  so an interrupted run continues from the next module.

**Rendering**
- `scripts/build_workbook.py` renders the workbook from `work/tests.json` (or
  the fragments), copies the RA workbook without writing it, refuses to
  overwrite an RA tab, fills RTM test-case links from traceability, computes
  Test Statistics, and runs `validate_output.py`. Rebuilding the V5 run outputs
  through it reproduced their test-case, recommended and RTM tabs cell for cell.
- Environment notes: short working folder on Windows; no `python -I`.

**After the first V6 run (fix)**
- The three V6 runs took about half the V5 time (5 / 10 / 14 min against
  9 / 19 / 28) with the false "missing from the BRD" gaps gone, but the run with
  an RA wrote 147 test cases against 192: one rejection reason tested for
  seven, fewer negative and permission tests. The cause was the V6.3 sentence
  "take the conditions from the Test Design Context; do not derive them
  again", read as a ceiling. V6.3 now says the context is a starting set and
  Step 5 runs in full (every list value, every role × field, every boundary),
  and that every READY / PARTIALLY READY requirement gets a test or a reason.
- Without AC IDs the RTM had dropped to one row per story. IDs are still never
  invented (Ref 04 §10); the RTM now keeps one row per AC / rule under the
  story ID, with the item's text and its own test case list.

**Workbook on an RA (V6.6)**
- The run with an RA produced 27 tabs: the RA's 12 plus 15, of which seven
  repeated RA tabs or each other (all 35 RA findings re-listed, the scenarios
  three times, E2E steps already in the E2E test cases, relationships, risks,
  dashboard vs statistics) and two were working files (execution ledger,
  condition register). With an RA workbook the deliverable is now the RA tabs
  plus Detailed Test Cases, Recommended Tests + Rationale, RTM, Test
  Statistics, and TC Clarifications only for findings the RA does not have.
- The RTM carries Readiness (RA) and Blocking Findings (filled by the builder
  from the RA) and a Coverage Note for every row not fully covered; E2E flows
  not written as a test, dependencies, workflow states and scope-level gaps get
  RTM rows of their own. The builder refuses any other tab and any uncovered
  row without a note.
- Checked on the V6.1 BRD A with-RA run data: 27 -> 17 tabs, the test-case,
  recommended and rationale tabs identical, all 75 gap reasons carried into the
  RTM, readiness matching the RA package, validator passing. Builds without an
  RA are unchanged.

**NOT READY requirements still get their tests (V6.6 fix)**
- The rerun with the V6.6 workbook tested 4 of 12 NOT READY requirements
  (V6.1: 9 of 12) and gave the rest a Coverage Note: Cancel on the create form,
  per-job remarks, a conflicting date definition, a "to be confirmed" field -
  all designable around the unknown, so GAP conditions under Ref 09 §1.3.
- V6.3 now says a NOT READY requirement's conditions go through Ref 09 §1.3 one
  by one, and NOT READY lowers the confidence of the expected result, not the
  coverage. An RA requirement left `Not Covered` needs a Coverage Note starting
  `UNDEFINED:`, `BLOCKED:` or `N/A:`; the builder refuses any other.
- Checked on that run's data: the builder names exactly the 9 untested RA
  requirements and none of the scope rows; with states written it passes.
  Builds without an RA are unchanged.

**One test per list value and per role x field group**
- The next rerun covered every requirement but wrote 170 test cases against
  199: the agent planned "about 170" up front, merged the 20 role x field-group
  permission tests into 8 ("edits exactly the fields Table 3 marks") and tested
  the seven area-manager return reasons, which all go to the Requester, as one list test.
- V6.3 now says each list value is its own test case even when the outcome is
  the same, an access matrix is tested per role x field group, and no target
  count is set up front.

**Maintenance tests for value lists**
- Step 5: value lists kept on records (reasons, types, stores; not status
  lists) get add / rename / remove tests, including what existing records show.
  Detailed when the source defines who maintains the list, not written when it
  fixes the list, Recommended plus a clarification when it says neither. The
  effect on existing records is a GAP unless the source defines it.

**Gaps and ambiguities always in the workbook without an RA**
- A Medium BRD-only run produced no Coverage Gaps or Ambiguities tab: Ref 05
  §25.2 does not list them and only the Small rule (V6.4) did, so the
  questions for the BA lived only in the chat, against Ref 09's "Gaps,
  Undefined, and Blocked items preserved".
- V6.4: without an RA, every size carries `Coverage Gaps` and `Ambiguities`;
  `build_workbook.py --no-ra` refuses a build without both under `tabs` (an
  empty list = reviewed, none found). Medium and Large keep E2E test cases in
  Detailed Test Cases and give the diagrams, QA Dashboard and risk
  prioritization in the chat (owner: not used by the team).
- After review: an empty list is written as a tab with a "No ... identified
  after review" row, so the review stays visible; `validate_output.py --no-ra`
  checks both tabs; a fragment with `"tabs": null` no longer drops the tabs
  merged before it.

**BA answers (V6.7)**
- `Coverage Gaps`, `Ambiguities` and `TC Clarifications` end with an empty
  `BA Answer` column; the team types the BA's answers there and returns the
  workbook.
- `scripts/read_answers.py` (same script as the RA skill's) reads them;
  `scripts/workbook_to_tests.py` turns the delivered workbook back into
  `tests.json` (a round trip reproduces the workbook), so an update edits the
  existing test cases and keeps every ID.
- V6.7: with an RA, the RA is updated first and only `TC Clarifications`
  answers are applied here; answered GAPs get their expected result, tests
  are written for requirements the answer unblocks, recommendations the
  answer documents move to Detailed Test Cases.
- `build_workbook.py --answers`: refuses a test that still flags an answered
  finding as GAP, and an RTM row still UNDEFINED / BLOCKED because of one.
  `ra_digest.py` shows each closed finding's BA answer.
- After review: the GAP flag has one form, `GAP (<ID>): <unknown>` (V6.3), matched
  in any case and also with the ID before GAP; other mentions warn.
  workbook_to_tests keeps multi-line and unnumbered steps, a non-default
  Source Status, and RTM readiness typed on rows that are not RA
  requirements; it recognises an RA workbook without --ra. RTM UNDEFINED /
  BLOCKED notes citing an answered finding are refused whatever the coverage
  status. ra_digest leaves out pending answers.

**List rule by behavior (owner rules, 2026-11-09)**
- A test per value only when the values behave differently (routing,
  permission, calculation, notification, state change). Values that are only
  stored and shown get two tests - the exact list and one value saved - with
  "values equivalent: no source rule depends on the value" in the Test Data.
  The SRS B (manufacturing) run had written seven tests for two lists (Production Type, Item
  Type) that no rule depends on.
- Maintenance tests for user-maintained lists: add, edit a value in use (new
  and old records), deactivate / reactivate, delete (a value in use, a value
  not in use); once per maintenance mechanism, not per list.
- After review: "identical effect" is defined (no rule names a value or a
  subset; the same routing target counts as identical); a list whose values
  split into groups gets one test per differing value plus one per group of
  equivalent values; an open finding on whether values differ, and undefined
  or open-ended values, are covered; a maintenance set is one test per action
  (six), one Recommended set for all lists when the source does not say how
  lists are maintained; deleting a value in use is as the source defines.

**System-filled fields (owner decision, 2026-11-09)**
- The SRS B run wrote six test cases for one selection that auto-populates six
  fields (one per field, from "one condition per member" and Ref 04 §12.3).
  Step 5 now treats fields one action fills from one source as one test case
  with each field as a verification point; a field with its own rule
  (read-only, calculated, validated, other source, open finding) gets its own;
  and the variations where defects live are covered: a changed selection, a
  source record lacking a value, inactive or deleted, a user edit then a new
  selection,
  live vs saved value after save. User-entered field checks, the access
  matrix and the value-list rule are unchanged.
- After review: a field with an open finding stays in the main test with the
  GAP on its line; "source" and "calculated" are defined; generated numbers
  with a format / sequence / uniqueness rule get their own test; the
  variations apply to selections and copies only; a field both filled and
  user-entered keeps its user checks per field; GAP vs Recommended for the
  variations is spelled out. (A back-pointer under Ref 04 §12.3 was not added:
  the references stay byte-identical.)

**Details moved into the references (owner rule, 2026-11-10)**
- Rule: SKILL.md holds each rule in a line or two and points to the
  reference that holds its detail. The V6 detail moved verbatim (pointers
  updated): RA package use -> Ref 01 §2.5.1; readiness -> Ref 09 §1.7; value
  lists -> Ref 03 §7.11; system-filled fields -> Ref 04 §12.3a (with an
  exception note in §12.3); workbook tabs with an RA -> Ref 05 §25.1 and by
  size without one -> Ref 05 §25.2.1 (replacing the old tab trees that
  contradicted V6.4 / V6.6; §26 N notes the tab); reading sources, Large
  fragments, tests.json -> new Ref 10; BA answers -> new Ref 11.
- SKILL.md 46K -> 29.5K characters. A sentence-level check confirmed every
  sentence of the old SKILL.md is in the new SKILL.md or a reference. The
  scripts are unchanged; their messages still name the SKILL.md V6.x
  headings, which now point to the references.
- After review: the old SKILL.md said an untested READY / PARTIALLY READY
  requirement needs "a reason row in TC Coverage Gaps" (from before V6.6,
  which refuses that tab with an RA); the rule now lives once, in Ref 09 §1.7,
  as a reason in the RTM Coverage Note. Ref 05 §31 lists point to §25; a
  duplicated paragraph removed; Step 4 points to Ref 09 §1.7.

**Permission tests: positive counterpart and attempt without the screen (owner decision, 2026-11-10)**
- Ref 03 "Permission & Authorization Testing": for every restricted action,
  a positive test per permitted role next to the denied test; for every
  screen with permission rules, one Recommended Test that reaches the
  restricted action without the screen's control (direct link, repeated
  request), without inventing an endpoint. Per-action denied tests stay as
  they are (the SRS B review found them distinct, not duplicates). Step 5 points
  to the section.
- After review: the positive test is the one the existing per-role bullets
  ask for, not a second one; when the source names no permitted role, an
  UNDEFINED record instead of a guessed role; the attempt targets the most destructive action,
  via a direct link (request replay only where the team tests at that
  level), no screen of system constants, no invented refusal message,
  access-control priority.

**Users in more than one group or role (owner decision, 2026-11-13)**
- Ref 03 "Permission & Authorization Testing": when two groups or roles
  differ on the same action or data, one test per kind of difference, once
  per permission model, on the most destructive differing action or the
  group-scoped list. Classified by Ref 09 (owner choice): the source shows a
  user can hold several and how they combine -> Detailed; shows several but
  not how -> Detailed, GAP with the open finding; does not show several ->
  Recommended. Never an assumed rule. Removing a user from a group stays
  under "Permission boundaries".
- After review: the membership basis is defined the same way as the RA's C7
  (directory / IAM group model, a user under two roles, text saying so;
  assigning a role alone is not); a Conditional grant counts as granted; an
  RA without the finding -> a TC Clarifications row; the Recommended case
  records the outcome for the BA to confirm. On the test packages the RA
  question fires on BRD A, BRD C and BRD D (each names IAM user / group
  management) and not on SRS B.

**BA answers update - fixes from the Phase 0 trial (owner approved, 2026-11-15)**
- Ref 11 §35: a new test case or recommendation takes the next number after
  the highest in its tab and goes at the end of the tab (one sequence per tab,
  Ref 04); "next free number of their prefix" contradicted the validator.
- Ref 11 step 1: a test-case workbook from before V6.7 has no BA Answer column
  (read_answers.py exit 2); the RA's answers alone are the list.
- Ref 11 step 3: only a contradiction with source text outside the question,
  or with another answer, keeps the GAP - the same wording as the RA's
  ba-answers.md. An answer that replaces the statement it was asked about
  settles it (BRD A AMB-006: equal-to-stock allowed).
- After review: SKILL.md says the same as Ref 11 ("the next number after the
  highest in their tab, at the end of the tab"); in an update module grouping
  yields to end placement; ignore read_answers.py's add-the-column hint when
  only the RA holds answers; new tests in fragments go in the fragment that
  sorts last (the builder merges by file name).

**Phase 2 - validator checks (plan approved 2026-11-15)**
- validate_output.py fails a vague Expected Result (Ref 04 phrases: works
  correctly / as expected / handled correctly / the operation is successful /
  without any issues); quoted text is skipped. Calibrated on 9 generated
  workbooks (2,309 tests): 0 hits. The single words "successfully" /
  "properly" are not checked: their 21 hits were all quoted messages or reason
  values.
- validate_output.py warns (never fails), once per action, on a Permission /
  Authorization test that refuses an action no other test performs: answered
  by the same verb stem + either of the first two object words, or by any verb
  with every specific object word ("field", "request" ... left out). A first
  verb-only match gave 6 warnings on a fresh BRD A UC002/UC004 run, all false
  (positives used another verb: "assigning ... a store"); with the object
  match: that run 2 (both positives in out-of-scope use cases), p0 BRD A 0,
  SRS B 2026-11-10 0, academic calendar 0, older BRD A runs 0-2 (no-role date fields, area-manager
  assignment titles without "1-4"). It is a prompt to look, not a proof.
- Not added: "single list value without 'values equivalent'". A test text does
  not show whether the other values of a list have a different effect; only
  the newest SRS B run writes the single-value case in a recognisable way, so
  the calibration was not clean (plan: add only if clean).

**Phase 3 - Large inputs: per-module checklist (owner choice 2026-11-15)**
- Ref 10 §34.3: before ticking a module, re-apply Ref 03 §7.11, Ref 03
  permissions, Ref 04 §12.3a, Ref 09 §1.7 to it; one line per fragment in
  work/progress.md: `- [x] <fragment> | RTM rows: <n> | checked: lists,
  permissions, system-filled, readiness`.
- build_workbook.py (module_checklist) refuses a fragment folder without
  work/progress.md, a fragment with test cases and no ticked line, an RTM count
  different from the fragment's rtm rows, or a missing check. Shared-tab
  fragments and a single tests.json are not checked. The owner chose this over
  forced batching.

**Phase 4 - new source version (owner decisions 2026-11-15)**
- SKILL.md V6.8 + Ref 12 §36: tests Added / Updated (same ID) / N/A, never
  deleted; Status N/A with an `N/A Reason` column; a Test Change Log tab with
  Before / After per changed field; with an RA, work from the RA's
  version_change marks.
- build_workbook.py `--previous <previous workbook>`: refuses a missing
  previous ID, N/A without a reason, an added or changed test without a
  `Change Reason`; writes N/A Reason and the Test Change Log; N/A tests do not
  count as RTM coverage; Test Statistics counts them.
- validate_output.py `--update` (passed by the builder): N/A only with a reason
  and only in an update; the Test Change Log is required; an RTM row citing an
  N/A test fails. workbook_to_tests.py keeps N/A Reason and leaves N/A tests out
  of the computed coverage.

**Phase 5 - small rules, each from a source case (plan approved 2026-11-15)**
- Ref 04 "Messages the source does not define": assert the outcome and that a
  message is shown, name the missing text as a GAP; never reuse another
  condition's message (the SRS B 2026-11-15 run used 'Invalid Employee ID.' -
  E1, not found - for an inactive employee).
- Ref 03 §7.12 File Uploads: only for files the source asks for (BRD A job
  file; SRS B Upload field); test what it defines; undefined limits are one
  Recommended test each, with the limit as the question.
- Ref 03 §7.13 Time Zones: only when the source names a zone (SRS B UTC
  timestamps) or a date/time rule decides the outcome; a missing zone is a GAP
  on the boundary test, not a test per zone.
- SKILL.md Step 5 "Also consult" points to the three.
- After review (2 blockers) and the BRD A v1.3 trial (3 changes found, 247
  tests, 5 added, 18 updated, 1 N/A, ~7 min): the Test Change Log accumulates
  (dated rows, carried from --previous; workbook_to_tests skips it); a BA
  round (Ref 11) also renders with --previous, so N/A tests survive it and IDs
  are enforced there too; a moved recommendation stays as N/A "moved to TC-..."
  (Ref 11 and Ref 12 agree with the builder); a test back from N/A is logged
  "Restored" and needs a Change Reason; edits of a test set N/A are logged;
  0 is a value, not empty; answers_checks and statistics breakdowns skip N/A
  tests; the validator's stderr is shown; ra_digest prints the version marks;
  Ref 12 says to update tests that perform a changed action wherever they
  trace, to re-check tests of requirements whose findings changed, to rename
  renamed scenarios, the removed requirement's RTM row, and closed findings;
  Ref 04 / Ref 05 Status rules and Ref 10 keys point to the N/A exception.
- Round 2 review (no blockers): SKILL.md command block names --previous for
  every update; a restored test must clear its N/A Reason (builder and
  validator refuse a stale one); Ref 03 §7.13 fires only on a named zone or
  users/systems in several zones, with one grouped finding; §7.12 raises the
  upload-limit question once; Ref 04 undefined-message rule names the TC
  Clarifications fallback and leaves the per-language message test as is.
  Not changed: E30 does not check entity_relationships (not test
  obligations); two updates on one day share a Date.

**Scoped runs and GAP titles (owner decisions 2026-11-16)**
- Ref 10 §34.5 + SKILL.md V6.5 sentence: a run on part of the source judges
  size and RTM on the scope; reads the left-out sections and the RA
  Dependencies first; covers each link (precondition / effect / interface) and
  keeps the outside ID in the RTM as `dependency only`; lists the rest in
  tests.json `out_of_scope` (Source ID, Reason, Link to scope) - JSON only,
  never a workbook tab (owner choice). build_workbook.py refuses an entry
  without reason or link, or one a test or RTM row uses; validate_output.py
  `--out-of-scope` (passed by the builder) leaves the listed IDs out of the
  --source-ids check. Found by the SRS B scoped run, which had to add 80 RTM rows.
- Ref 04: a title whose outcome is not known yet still starts with `Verify
  that` and names the behavior in the reading tested; the doubt goes in the
  Expected Result (owner chose this over allowing `Verify whether`).
- After review (3 blockers): every linked outside ID (precondition kind too)
  traces and keeps a `dependency only:` RTM row, which must be Partially
  Covered; out_of_scope accepts link `none` only and refuses an ID a test names
  in any field or whose parts are traced; workbook_to_tests keeps an existing
  out_of_scope; Ref 05 §25.1, Ref 09 §1.7 / §2.2, Ref 11, Ref 12 name the scope
  exception; one test per reading for a conflict, each titled in its reading.
- SRS B scoped trial (UC-MFC-001 + 003, ~17 min): 55 of 82 source IDs left out
  in out_of_scope (all link none, none in the workbook), 20 'dependency only' rows
  plus 3 RA dependency rows,
  links to BOM, Routing, Work Order, Work Center, Inventory and HR tested;
  rebuilt with the stricter checks: ALL CHECKS PASSED. Ref 10 §34.5 now says a
  few use cases of a large SRS are Medium, and a link with no designable test
  is Not Covered with UNDEFINED:/BLOCKED:, still not out of scope.
- Round 2 review: a part of an out-of-scope ID is found the validator's way
  (APP-UC001-R05 and UC001-AC01 for UC001, F-1.2 for F-1, not F-10), names are
  matched in every test field and in any case, a list of strings is refused
  cleanly; Ref 10 says to drop out_of_scope when the scope changes.

**RTM Requirement Type vocabulary (owner decision 2026-11-16)**
- Ref 05 §13: ten values, one per kind of row - User Story, Use Case,
  Acceptance Criteria, Business Rule, Data Requirement, Relationship
  Requirement, Dependency, Workflow State, E2E Flow, Finding - with the RA tab
  each comes from. validate_output.py refuses a value outside the list, and a
  row whose ID says its type (DEP-, E2E-, GAP-/AMB-/TCQ-, UC… without -AC)
  typed otherwise. Found on real runs: UC rows typed User Story / Relationship
  Requirement / Acceptance Criteria, E2E and GAP rows typed Business Rule,
  free-text types (Functional, Stakeholder Input). An old workbook rebuilt in
  a Ref 11 / Ref 12 update is retyped first (not a logged change).
- After review: a blank Requirement Type is refused (the row filter had
  hidden it); the RA mapping is keyed on source_type (an AC row with req_type
  Permission is Acceptance Criteria, not Business Rule); the UC shape no
  longer catches UCR-001; TCQ is the one TC Clarifications prefix; §34.2
  per-AC rows take the item's kind, not Use Case; the FAIL line lists the
  vocabulary.

**RTM traceability checked against the RTM itself (full evaluation, 2026-11-16)**
- validate_output.py: the forward check took IDs by a shape regex
  (XX-...-digits), so a test tracing to `BR01` or `F-1` with no RTM row passed;
  the reverse check needed two hyphen segments, so an RTM row citing a missing
  `TC-001` or `REC-009` passed; a workbook with no test cases passed. Now every
  comma-split Requirement Traceability token (a token with a space, such as
  `Metadata: Acd_Period_Types`, is a locator and is skipped) must be an RTM
  Requirement ID, every `TC-` / `REC-` token in the RTM must exist in a test
  tab, and zero test cases fails. Calibrated on 7 real workbooks (BRD A fresh,
  p0, p4, SRS B scoped and 2026-11-10, academic calendar v6.1, run1-small): no new failure.
  Test: test_rtm_traceability_is_checked_in_both_directions.
- After review: a spaced traceability cell ("UC001-AC01 / UC001-AC99", "and
  BR99") was skipped whole, and "see TC-CRT-999" in an RTM cell escaped. Now
  the ID-like words of a spaced cell are checked, and TC-/REC- IDs are found
  anywhere in an RTM cell ("TC-CRT-001 (steps 1-3 only)" stays valid).
  ra_digest prints the removal version; Ref 12 skips a removal of an earlier
  version (its tests were set N/A then).
- Round 2 review: a version word ("v1.3" in "BRD v1.3 §7") is not read as a
  traced ID; the RA digest names the current version (meta.version_update) so a
  VERSION REMOVED line can be classed as this version's or an earlier one.

**Restored requirements and recommendation-only workbooks (owner decisions 2026-11-17)**
- A requirement the RA marks Restored brings its N/A tests back: with --ra and
  --previous, build_workbook.py (restore_from_ra) sets them Not Executed,
  clears the N/A Reason, adds a Change Reason and logs them "Restored". Only
  tests set N/A because of the removal return; a moved recommendation stays
  N/A. ra_digest prints the restored mark; Ref 12 says what the agent still
  reviews.
- A workbook whose Detailed Test Cases tab is empty while recommendations
  exist passes with a warning (option 3): the requirements need clarifying.

**Stale text from the full evaluation (2026-11-17)**
- Ref 05 §13 asked for coverage totals "at the end of the RTM", which the
  builder never wrote and the Requirement Type check would now refuse. The
  builder now writes them to Test Statistics (requirements in the RTM, Covered
  / Partially Covered / Not Covered, coverage % one decimal) and §13 says so;
  uncovered reasons go to the Coverage Note (with an RA) or Coverage Gaps.
- Ref 07 §33.12 lists the validator's checks (completed after review: shape match, status vs tests, N/A note, no-RA tabs); Ref 11 and the
  validator no longer cite a "Ref 02 §6.14" that does not exist.
- After review (2 blockers): a restored requirement's "N/A: removed" RTM note
  is removed by the builder, and the validator fails an "N/A:" note on any row
  that is not Not Covered; a restored test drops a requirement that stays
  Removed from its traceability; with --ra the builder refuses a live test
  tracing a requirement the RA marks Removed; an N/A test tracing a Restored
  requirement whose reason does not say "removed" gets a WARN; the Change
  Reason is filled when blank; requirement IDs in N/A Reasons match whole IDs.
  The test no longer removes the note by hand.
- BRD A v1.4 restore trial (tester): TC-DMA-074 came back on its own, nothing
  else changed. Its finding of a live test that only lost the trace in the
  removal (TC-DMA-075) is now a WARN read from the previous Test Change Log;
  Ref 11/12 say retyping RTM types is done by hand; the digest explains
  VERSION RESTORED.
- No-RA BRD A run (2026-11-17): the Requirement Type shape check forced Use
  Case on every UC-shaped ID, while Ref 10 §34.2 puts per-AC rows under the
  use-case ID typed by their kind - the run invented locator IDs to pass. A
  use-case-shaped ID now takes Use Case, Acceptance Criteria, Business Rule or
  Data Requirement; User Story / Relationship Requirement / Dependency on it
  still fail. Golden score of that run: 41/45 (with RA: 42/45).
- Round 2 review of the Restored fixes and items 4-6: pass, no blocker. Nits
  applied: the use-case per-item type allowance is for runs without an RA only;
  dropping a restored requirement's N/A note prints an INFO and Ref 12 names
  the note to write if no test covers it; the moved-recommendation WARN and the
  lost-trace WARN (once per test, stable order) are corrected; Ref 07 / SKILL.md
  name the remaining checks and Ref 07 no longer says there is no rounding
  rule; Ref 05's coverage template has Partially Covered; Ref 10 §34.2 keeps a
  Use Case row beside the per-item rows.

**GAP finding IDs and backend checks (owner request 2026-11-19)**
- `validate_output.py` fails a `GAP (<ID>)` flag, in any field of either test
  tab, whose ID is not a row of Coverage Gaps, Ambiguities or TC
  Clarifications, and a flag with no finding ID. A BA answer reaches a test by
  that ID (Ref 11); a typo left the test out of the update silently. Five real
  workbooks (BRD A, SRS B x2, BRD A no-RA, one story) pass; a planted `AMB-02`
  fails. Two older test fixtures named AMB-004/AMB-005 without the finding row
  and now carry it.
- Ref 04 "Checks the screen does not show": when the source names where an
  outcome lands (entity, table, field, interface, audit log, receiving module)
  and the test's screen does not show it, the Expected Result adds a
  `Backend check (<name as the source writes it>):` line. Nothing is invented;
  without a named place the outcome stays as the source states it.
- Review and SRS B trial (UC-MFC-001 with RA, 65 + 10 tests, ALL CHECKS PASSED,
  22 backend lines, no invented name): the GAP check also reads `GAP: <ID>`
  and `GAP, see <ID>` (the builder's answer check reads them), skips quoted
  text, and treats lower-case "gap (" without an ID as English; Ref 07 lists
  the check. The rule now copies the source's name (the trial joined "Sales
  module"), asserts only the values the source places there, gives the line
  to every test of the action (the Administrator's delete lacked the AuditLog
  line the Planner's had), and ends the steps by opening the place.

**Coverage, tables, backend checks, agentex, small inputs (owner request 2026-11-20)**
- A Recommended Test no longer covers: the RTM still lists it, but Covered /
  Partially Covered and the coverage % count Detailed Test Cases only (Ref 05
  §13); the builder sets the status so, the validator fails a Covered row
  naming recommendations only, workbook_to_tests reads it back the same way.
  The recommendation-only test fixture typed Partially Covered on such a row
  and now types Not Covered. Five real workbooks pass unchanged.
- map_source.py (the RA's file): a table row headed by an ID keeps every cell
  of four or more words, not only the last (RA v6.9.4 changelog).
- Ref 04 "Backend checks" replaces "Checks the screen does not show": every
  test of an action that stores, changes or sends data, and its negative
  tests, gets `Backend check (<place>): <what>`; the place is an agentex
  catalog query/request (db: / api: form), else the source's own name, else
  "storage not named in the source". Nothing is invented.
- scripts/to_agentex.py (Ref 10 §34.6): one agentex spec per live test, and
  with --azure-story the create-cases.js case list. GAP lines go to notes,
  never to an expectation. SRS B UC-MFC-001 (75 tests): agentex reads all 75
  specs, 38 carry GAP notes, none in an Expect.
- Ref 10 §34.7 small inputs: Step 1 loads only the named parts of Ref 07 /
  Ref 08 and records the rest once as N/A; --source-ids is required.
- Two review rounds and three trials (2026-11-20). SRS B UC-MFC-001 with RA:
  ALL CHECKS PASSED, 59 of 59 data-changing tests carry a backend line (16 of
  75 under the 2026-11-19 rule), no invented or joined name. Fixed after
  review: the converter reads steps stored as one numbered string or as
  numbered items, never puts a GAP flag in an expectation (backend lines,
  "(GAP, see X)", quoted text, indented lines), never doubles a full stop;
  a 'dependency only:' row tested only by recommendations is Not Covered,
  with or without an RA; N/A tests never count as covering; §34.7 became an
  exclusion list with a per-phase work/ledger.md; the backend rule covers
  refused negatives only and says a line the environment cannot check is
  reported as not checked. Converter on BRD A, SRS B and SRS B UC-MFC-001 (265
  specs): no GAP in any expectation, no empty or garbled step. The one-story
  small-path run took 124.5K tokens / 5.1 min (4 + 4 tests); the full-path
  baseline was stopped by a hook before building, so the saving is not
  measured yet.
- Owner decision 2026-11-20: a general logging or monitoring section (SRS B
  4.3 validation-failure logs, 4.7 alerts) gets its own test or two and, when
  it does not say which log or who can read it, one BA question - not a
  backend line on every negative test. An action's audit trail stays on its
  tests (Ref 04 "Backend checks").

**Feedback 2026-11-22 (owner: batch one)**
- build_workbook.py refuses a build without --source-ids when map_source.py's
  source_ids.json sits next to tests.json (or the fragments folder): the rule
  was in the docs only.
- A test restored because its requirement is Restored, while its N/A Reason
  named another requirement, comes back as before (Ref 12: it was N/A only
  because every traced requirement was removed) with a WARN to review it.
- map_source.py: table rows read their header (RA v6.9.5).
- Scope check on existing runs: Product Profile scoped alone (g5, UC-MFC-001)
  against the two-module SRS B run (g1) - 114 vs 74 tests on the same 30
  requirements; two had fewer (a required Brand made a recommendation, an
  edit-clears-a-mandatory-field variant missing): design variance between
  runs, not a scope effect. No full SRS B run exists to compare against.

**Reference diet 2026-11-29 (owner: shorter instructions, no rule lost)**
- Ref 01-08 cut from 342K to about 233K characters (SKILL.md and Ref 09-12
  unchanged): restatements, lists repeating the section above, narrative
  history and extra examples removed. Every heading number, owner-decision
  paragraph and test-asserted phrase kept; a rule-by-rule review against the
  frozen copy found no lost rule and no broken pointer, and its narrowed
  wordings were restored.
- Golden exam, BRD A UC002+UC004 without an RA, one run each: before 42/45,
  245K tokens, 599 s; after 41/45, 193K tokens, 498 s. The one miss (an area manager in
  two region groups) is under a rule kept word for word in Ref 03; run-to-run
  variance, as the 2026-11-17 run scored 41.
- Pointer fix: the optional Recommended Tests tab is Ref 05 §25.2 item 7, not
  §25.3 item 7 (validate_output.py, Ref 07).

**API and mobile trials (owner decision 2026-11-29)**
- map_source.py (RA v6.9.6, same file): an OpenAPI / Swagger spec maps to one
  section per operation, and the operation IDs are the source IDs; IDs inside
  URLs are ignored (LICENSE-2 from the license URL had failed the build);
  numbered headings of right-to-left PDFs are found, with reversed numbers
  corrected when the heading order proves it.
- Ref 03 "Right-to-left layout": per screen only when the interface switches
  between left-to-right and right-to-left languages; an interface with one
  direction gets one layout-direction test for the application. The
  Arabic-only app had seven near-identical per-screen tests.
- Ref 04: a gap that applies to every test (no server URL in an API spec) is
  one finding plus the shared placeholder, not a GAP flag on each test. The
  API run flagged the same GAP on all 74 tests. validate_output.py never
  required the per-test flag; unchanged.
- Review 2026-11-29: an operation without operationId is METHOD:/path (no space, so the
  RTM builder and the traceability check keep it whole). The --source-ids check (and
  the out-of-scope part rule) no longer lets an ID run on into a longer one
  (createUser is not reached by createUsersWithListInput; UC001-AC03 and F-1.2 still
  reach their parents), and an API operation is reached only by an RTM Requirement ID.
  Ref 04 has a "GAP Flags" heading holding the shared-gap rule; Ref 09 §1.7 points to
  it; Ref 11 step 3 replaces an answered shared placeholder in every test, and the
  builder refuses a build where a live test still holds a [PLACEHOLDER] an answered
  finding names. Ref 03: a source naming only right-to-left languages is one
  direction; several such languages, one layout test each for the application.
- Review round 3: the strict end applies to API operations only (others reach as
  before: "BR-01/BR-02", REQ-12a, FR_01_a); an out-of-scope API operation is matched
  case-sensitively against traced and RTM IDs only; the answered-placeholder check
  reads only the marker "shared placeholder: [BASE_URL]" in the finding (Ref 04, Ref 11).

**Fewer, merged tests and per-step expected results (owner decision 2026-11-30)**
Two independent reviews of delivered workbooks found about 37% (BRD A UC002+UC004,
21 of 57 Detailed tests) and 38% (BRD F, incident reporting, UCID-001, 24 of 63) of the
Detailed tests mergeable or duplicate with no coverage loss. A merged test keeps
every checked condition as its own step and step-referenced expected line.
- R1 Ref 04 §12.3 / §10 "Do Not Combine": the outcomes of one action, run once
  with the same data, role and state, are verification points of one test (the
  §12.3a principle, generalized). Split only by data, role, workflow state,
  boundary point, equivalence partition, different preconditions or a separate
  run, or decision outcome; never-combine list kept. §11.1, §11.7, §12.2, §12.5,
  §12.6, Title rules and Ref 02 principle 10 aligned.
- R2 Ref 03 §8 / Ref 04 exception: the run language's screen text and messages
  are checked inside the tests that run in it; one test per screen per other
  language covers its text, messages and, if its direction differs, layout.
- R3 Ref 03 §7.1 / Multi-Option: options sharing one mechanism with no
  option-specific rule are one data-driven test.
- R4 Ref 01 §2.5.1 / Ref 03 "Field-level access": one test per role per screen
  (per state only where the matrix differs), each restricted field a step.
- R5 Ref 03 §7.4 (Ref 09 §1.2, Ref 06 §32.12): a GAP is flagged on a Detailed
  test that already performs the action; its own test only when none does.
- R6 omitted optional fields are a variant or step of the positive test.
- R7 Ref 03 §7.2: actions before and after a transition are steps of the
  transition test.
- R8 Ref 10 §34.5: a scope's tests perform only in-scope actions; an outside
  effect of one is asserted in that test; an out-of-scope use case's own action
  is not tested (its RTM row stays "dependency only").
- R9 Ref 03 §7.11: a Recommended maintenance set is one test per maintenance
  mechanism, each action a step.
- R10 Ref 05 §19: an E2E test only when it carries state no Detailed test does.
- R11 Ref 04 "Per-step expected results": `Step N: ...` on each expected line
  of a test with several points. validate_output.py fails a `Step N:` naming a
  step the test lacks and warns on a multi-step, multi-line Expected Result with
  no reference; to_agentex.py attaches each line to its step (spec "Expect:",
  Azure validate step, Backend check right after it) and refuses a bad
  reference; workbook_to_tests.py round-trips the text. Ref 07, Ref 10 §34.6.
- Review fixes (2026-11-30): an access test steps through every field the
  matrix governs for the role (editable, read-only, hidden) and is titled
  "can edit A, B and cannot edit C, D"; validate_output.py reads that "can"
  part (strictly) as the permitted action for another role's denial. A GAP
  joins a test with the data, role and state it is about, which adds its ID to
  the traceability. One violation per negative test; shared-mechanism options
  and omitted optional fields are data rows (named in §12.3, §11.1, Ref 02).
  Exactly one test per screen carries its run-language text (a screen no test
  opens gets its own). Scoped runs test in-scope behavior an outside action
  triggers, with that action as a Precondition. §12.3a: fields one run produces
  are `Step N:` points; checks needing their own data or run stay separate.
  Ref 11/12: `Step N:` kept on rewritten GAP lines, a merged Recommended
  maintenance test moves per defined action, added conditions follow §12.3,
  steps renumbered after edits. SKILL.md pointers. Scripts: a malformed step
  reference fails (validator) and is refused (to_agentex); the builder refuses
  an empty step; wrapped lines are one point for the warning; to_agentex
  renumbers a note's `Step N:` to the spec / Azure step number. Verification
  round: the malformed-reference detector flags only a step number followed by
  reference punctuation ("Step 2 of 4 is highlighted", '"Step 2" label' and
  "Steps 1-3 are marked complete" pass); a test that gains a step adds the new
  requirement or finding ID to its traceability (Ref 11, Ref 12); hidden fields
  in access titles read "and does not see D".
- golden exam: 42/45 with 28 Detailed tests vs 41/45 with 57; the one loss -
  roles outside the scope on in-scope screens - fixed (Ref 03 "Field-level
  access", Ref 01 §2.5.1, Ref 10 §34.5: every role the matrix names for an
  in-scope screen gets its per-role access test there).
- Field access: two tests per role per screen (owner decision after the exam
  workbook: one test had 36 steps, one per field): allowed fields changed, saved
  and checked after reopening; denied fields one step per access group; a field
  the source ties to a workflow action goes with that action's test; a denied
  workflow action stays its own test. validate_output.py: "field" alone no
  longer answers another role's denial.

**ISTQB alignment (owner decision 2026-11-30)**
Owner: ISTQB CTFL v4.0.1 takes precedence over the owner's own test-design
rules. No new column, no new rule beyond these; P1/P2/P3 vocabulary, one test
per boundary point, the 18-area Recommended checklist and the
attempt-without-the-screen tests are unchanged.
- Split rule (§4.2.1 Each Choice, §4.2.4): valid partitions of different inputs
  may share one positive test; one test may chain several valid transitions.
  Split only for a different partition of the same input, an invalid partition
  (one per test - a negative test never carries two violations), a different
  decision outcome, starting state, role or group, or different preconditions
  or a separate run (Ref 04 §12.3, Do Not Combine, §11.1, §11.7, §11.8; Ref 02
  principle 10).
- Roles and groups (unchanged by the owner): never merged as partitions, also
  for users holding several roles; each role or group gets its own test - now
  stated in Ref 03 §7.1 and Ref 01 §2.5.1.
- Boundaries (§4.2.2, 2-value BVA): each boundary and its closest neighbour
  outside, four tests for a closed range; a value inside the range only when no
  boundary test already exercises that valid partition or the source gives it
  its own behavior (Ref 02 principle 11, Ref 03 Boundary Test Case Granularity,
  Ref 04 Boundary-Specific Title Rules and §12.3 example, Ref 06 DERIVED
  example).
- Same behavior, one partition (§4.2.1 "one test for each partition is
  sufficient"): values or options with the same effect are tested with one
  representative value; values whose effects are different decision outcomes
  (routing or assignee, permission, calculation, notification, state change,
  accept versus reject) stay separate tests, one per outcome group (rejection
  reasons with different assignees are separate tests); a Test Data row per
  group only for effects that are not a different decision outcome; §7.11
  keeps its exact-list test (Ref 03 §7.1, Multi-Option, §7.11; Ref 01 §2.5.1;
  Ref 04 §12.3).
- Coverage %: Requirement coverage % = Covered / requirements in the RTM x 100;
  Partially Covered is its own % (Ref 05 §13; build_workbook.py Test
  Statistics: "Requirement coverage (Covered, %)" and "Requirements partially
  covered (%)"); Ref 06 §32.14 and Ref 07 Level 1 use the same definitions.
- Priority (§5.2.3): risk level = likelihood x impact decides; access-control
  and security tests are P1 when their risk level is high, no longer
  automatically (Ref 04 Priority Assignment Rules, Ref 05 §18).
- State transitions (§4.2.4): valid transitions coverage, transitions may be
  chained; for P1 workflows each transition the state model does not allow is
  attempted, one invalid transition per test, as a Recommended Test when the
  source is silent (Ref 03 §7.2).
- Tests: nine new regression tests (test_istqb_*); the two coverage-%
  assertions now read the Covered-only measure; the priority test checks that a
  `High` priority still fails validation.
- Attempt without the screen (owner decision 2026-11-30): one per screen; where
  one screen carries several workflow stages whose actions are permitted to
  different roles, one per stage, each attempting that stage's most destructive
  restricted action (Ref 03).
- Coverage % without `dependency only:` rows (owner decision 2026-11-30): those
  rows leave the denominator and the status counts of both percentages and are
  reported as `Dependency-only rows (count)` (Ref 05 §13, Ref 06 §32.14, Ref 07
  Level 1, build_workbook.py).

**Publishing (2026-12-01)**
- Client identifiers replaced with generic examples for publishing, no rule change.

**Additional Edge Cases and experience-based techniques (owner decision 2026-12-07)**
- Renamed: the `Recommended Tests` tab is `Additional Edge Cases` (and its
  `Additional Edge Cases Rationale`); the label is `Additional Edge Case — Not
  Explicitly Defined in Source`. IDs keep the `REC-` prefix and tests.json keeps
  the `recommended` / `rationale` keys, so earlier workbooks and IDs carry on.
  `workbook_to_tests.py`, `build_workbook.py --previous` and `to_agentex.py` read
  a workbook with the old tab names.
- Error guessing (ISTQB CTFL v4.0.1 §4.4.1): fault attacks worked field by field
  (Ref 05 §21.1.2).
- Checklist-based testing (§4.4.3): the user's defect checklist, when given, is
  walked after the attacks (Ref 05 §21.1.3).
- ISO/IEC 25010 (§2.2.1): `Quality Characteristic` column in the rationale tab;
  the validator fails an unknown value and warns on an empty one (Ref 05 §21.4).
- Exploratory testing (§4.4.2): `Exploratory Charters` tab (`charters` key) for
  risky areas with no proposable outcome - `Explore <target> with <resources> to
  discover <information>`, timebox, trigger; never a test, never covers an RTM row,
  not converted to agentex (Ref 05 §21.9, validator checks).

**Mandatory and unique fields (owner decision 2026-12-08)**
- Empty mandatory fields of one action are one test case: one step per
  user-entered mandatory field, each step a fresh form (or the record reopened)
  with one violation and its own `Step N:` expected result. Add and, when
  editing is permitted, Edit (the field keeps its previous value); read-only
  fields after save are out; which fields are editable follows Create-to-Edit
  (Ref 03); fields with a default the user cannot clear are out.
  The one-violation rule now reads "per execution" (Ref 02, Ref 04 §11.1, §12.3,
  §12.3a; home: Ref 03 Mandatory and Unique Fields).
- Unique fields: a duplicate test on Add and on Edit; saving a record without
  changing its unique value is a step of the positive edit test.
  A system-generated unique value is duplicated through the inputs that build it
  (GAP when the source does not define how).
- Spaces only stays an Additional Edge Case unless the source defines it.

**Implicit expectation or Business decision (owner decision 2026-12-08)**
- Each Additional Edge Case is an `Implicit expectation` (one outcome every user
  needs: stated plainly, a different result is a defect) or a `Business
  decision` (several reasonable outcomes or an undocumented value: ends with the
  BA confirmation sentence). In `Source Status`; when in doubt, Business decision
  (also the default, and the reading of earlier workbooks). ISTQB CTFL v4.0.1
  §1.1 validation, principle 7 (Ref 05 §21.4.1). A consequence of a documented
  rule is DERIVED and stays a Detailed Test Case.
- Validator: the kind is one of the two; the confirmation sentence is on every
  Business decision and on no Implicit expectation. to_agentex.py: only a
  Business decision tells the tester to ask the BA before filing a bug.

**Risk factors for test priority (owner decision 2026-12-15)**
- Ref 05 §18 lists the factors by what they judge, CTAL-TA v4.0 §2.1 Risk Analysis's
  five factors marked apart from ours: impact (frequency of use and criticality of the feature,
  business objective, damage, legal/safety, data and downstream harm, security)
  and likelihood (quality of the test basis, complexity, dependencies, change).
  Usage frequency is never assumed. A broad high RA risk does not make every test
  touching it P1. The P1-P3 levels stay in Ref 04 §10; Ref 02 principle 18 points
  to §18 instead of its own list. From the US-1535 run: 10 of 12 tests were P1.

**Charter checks and the empty-mandatory-fields shape (2026-12-30)**
- `build_workbook.py --previous`: a dropped or renumbered exploratory charter is
  refused, as a test case is; a charter set to N/A needs its N/A Reason. Charter
  changes are in the Test Change Log (Ref 05 §21.9).
- Validator: a charter's Priority is P1-P3, its Status Not Executed (or N/A with an
  N/A Reason in an update), and it names its Module.
- Validator warning, never a failure: a step that leaves several fields empty, or a
  test that empties the same field in two steps (Ref 03 Mandatory and Unique Fields).

**Work item State in the source map (2026-12-30)**
- `map_source.py` (the RA's copy, v6.9.8): a tracker work item's State counts as its
  document status in the document-control markers. IDs, sections and statements are
  unchanged.

**Source type in the digest, colours in Word tables (2026-12-30)**
- `ra_digest.py`: each requirement line shows its `source_type`, which Ref 05 needs for
  the RTM type; before, it was only in the package the digest replaces.
- `map_source.py` (the RA's copy, v6.9.9): coloured cells of the document's own Word tables
  are reported beside the map (Ref 10 §34.1). IDs, sections and statements are unchanged.
- `map_source.py` (the RA's copy, v6.9.10): table rows and cells inside Word content controls
  are read; they were left out with no warning.

**Answers that change or take behavior out, pointless questions (2026-12-30)**
- Ref 11: an answer that replaces one applied before (its tests carry no GAP flag), an
  answer that takes behavior out of scope, and "look beyond" for a changed rule.
- Ref 12: an open question about removed behavior is marked `No longer applies (...)`
  and not counted as open; a requirement removed by an answer or a decision counts as removed now.
- Ref 05 §21.9: a charter whose area is only partly defined stays and is narrowed.
- Builder: a WARN when the RTM says a requirement was removed but the RA holds it as live.
- Found in trials on earlier runs.

**Removed requirements leave the coverage percentage (2026-12-30)**
- Builder, Ref 05 §13: an RTM row noted `N/A: removed ...` is not in the coverage counts or
  percentages; it has its own line, `Removed requirements (count)`. Removing a requirement
  lowered the percentage as if a test were missing.
- `ra_digest.py`: a scenario the RA marks Removed says that no test is designed for it.

**Execution rules and the automation action log in the agentex specs (2027-01-01)**
- `to_agentex.py`, Ref 10 §34.6: every spec ends with `## Execution rules` (steps as written, no
  workarounds, quoted text asserted exactly, deviations logged). In a saucedemo pilot agentex pressed
  Enter instead of clicking Login and checked only that a button was visible; with the rules it did neither.
- A smoke/regression candidate with Automation Candidate Yes also gets `## Action log (for automation)`:
  agentex records the Playwright actions and one `expect` per Expect, the code automation is built from.
  The log holds only `await` statements: the Preconditions' setup first (`// precondition`), no import lines
  (a pilot log opened with one and could not be replayed as written). agentex's own saved-login restore is
  not a deviation. `--automation-only` writes only those tests; it is refused with `--azure-story`.
- A test with no Expect (only open questions or backend checks) gets no action log: replayed, it would assert nothing
  and always pass.
