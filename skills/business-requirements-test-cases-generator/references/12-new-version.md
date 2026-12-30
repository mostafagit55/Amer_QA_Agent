# Reference 12 — New Source Version (V6.8)

Read when a new version of a source document arrives for a project that already has test cases (SKILL.md V6.8).

# 36. Updating the test cases for a new source version

This is an update, not a new run (owner decisions, 2026-11-15): every existing Test Case ID, Recommendation ID
and RTM row stays. A test is **Added**, **Updated** (same ID) or set **N/A** — never deleted, never renumbered.

**With an RA.** Run the RA skill's **New source version** update first: each requirement then carries
`version_change` Added / Changed / Removed / Restored, with `previous_statement` on a changed one (Requirement Analysis tab:
`Version Change`, `Previous Statement`). Work from the updated RA workbook and package and the previous test-case
workbook. **Without an RA**, compare the two source versions section by section yourself (map both with
`map_source.py` into separate folders) and list the added, changed and removed items before touching a test.

1. Recover the previous tests: `python scripts/workbook_to_tests.py "<previous>.xlsx" --out work/tests.json` (over the previous `work/tests.json`: a run on part of the source keeps its `out_of_scope` list, Ref 10 §34.5)
   (it keeps an existing `N/A Reason` and leaves the old Test Change Log to the builder; RTM types from before the
   Ref 05 §13 vocabulary are retyped by hand in `work/tests.json` first — `workbook_to_tests.py` copies them as
   they are; retyping is not a logged change). Read the updated
   `work/ra_digest.md` (SKILL.md V6.3): a marked requirement has a `VERSION ADDED / CHANGED / REMOVED / RESTORED` line, with
   the previous statement on a changed one.
2. For every changed item (with an RA: every requirement whose `version_change` is set, except a Removed row
   whose `removed_in` is an earlier version - its tests were set N/A then; one whose `removed_in` names a BA answer or
   a decision `KA-NNN` counts as removed now while a live test still traces to it). Look beyond the
   tests that trace to it: a new or changed rule also changes every existing test that performs the same action
   (a BRD v1.3: "the area manager must enter Remarks when returning" changed every area-manager return test, wherever it traced), and a
   requirement whose readiness or findings the update changed (a new Conflict) gets its tests re-checked even
   without a mark. A scenario the RA renamed is renamed in its tests too (Change Reason "RA renamed the
   scenario").
   - **Changed** — find every test tracing to it. Rewrite what the change affects (steps, data, expected
     result, title) and keep the Test Case ID. Add `"Change Reason"` to the test's JSON row: what changed in the
     source ("BRD v1.3 UC004 Validation: technician reasons now go to the area manager"). A test the change makes
     meaningless is set N/A instead. A condition the change adds is a new step and expected point of the test
     that performs that action with the same data, role and state, or a new test when Ref 04 §12.3 says split
     (owner decision, 2026-11-30); a test that gains a step adds the new requirement or finding ID to its Requirement Traceability
     and carries a Change Reason, so the RTM row is not left Not Covered. A requirement the change removes has its steps and expected lines removed from a merged test
     that still traces to a live requirement (Removed, below). After inserting or removing steps, renumber the `Step N:` references
     and say so in the Change Reason ("...; Step N references renumbered"); the builder logs the changed Test Steps and
     Expected Result in the Test Change Log.
   - **Added** — design its tests in full (Step 5, the same rules as a new run, Ref 01 §2.5.1); each new test
     carries a `Change Reason` and takes the next number after the highest in its tab, at the end of the tab
     (the numbering rule of Ref 11 §35).
   - **Removed** — every test whose traceability holds only removed requirements is set `"Status": "N/A"` with
     `"N/A Reason"` ("BRD v1.3 removed UC003-AC14"). A test that still traces to a live requirement stays and is
     updated instead. Its RTM row stays: Coverage Status Not Covered, Test Case IDs "—", Coverage Note
     `N/A: removed in <version>` (Ref 05 §25.1); it leaves the coverage percentages by that note (Ref 05 §13). A new requirement's RTM row goes at the end of the RTM.
   - **Restored** (owner decision, 2026-11-17) — the RA marks a requirement Restored when the source brings back
     a behavior an earlier version removed. With `--ra` and `--previous`, the builder sets its N/A tests (those set
     N/A because of the removal, not a moved recommendation) back to Not Executed, clears the N/A Reason, and logs
     them "Restored" (a WARN names one whose N/A Reason did not name the restored requirement - usually right -
     a test set N/A by a removal traced only removed requirements - but a test a change made meaningless can
     say "removed" too, so look); a requirement that stays Removed is dropped from a restored test's traceability, and the
     restored requirement's `N/A: removed …` RTM note is removed. Review each test against the restored statement
     and update it like a Changed one; add tests for what is new. An N/A test whose N/A Reason does not say it was
     removed is not restored (a WARN names it), and a live test that only lost the trace in the removal is named
     by a WARN (from the previous Test Change Log) - add the ID back if it covers the behavior again. The builder
     drops the restored requirement's `N/A: removed` note (an INFO says so); if no test covers it yet, write an
     `UNDEFINED:` or `BLOCKED:` note for it (Ref 05 §25.1). To keep a test N/A after a restore, give it an N/A
     Reason that names neither the requirement nor the removal (for example "superseded by TC-…"). With an RA, a live test may not trace a requirement the RA marks
     Removed (the builder refuses it), and an `N/A:` Coverage Note belongs only on a Not Covered row (the
     validator refuses it elsewhere).
   - **A question about removed behavior** - go through every open row of `Coverage Gaps` and `Ambiguities` (without an
     RA) and `TC Clarifications`: when the behavior it asks about no longer exists, keep the row and its ID, start its
     question (`Clarification Required`; the `Description` in a tab without a question) with `No longer applies (<what
     removed it>): `, leave `BA Answer` empty, and do not count it as open for the BA. A `Status` column, when the tab has one,
     is set to Closed. A live test's GAP flag that names it is removed. When part of the question is left, reword it to that part. With an RA, its own findings are closed there.
   - A recommendation the new version turns into documented behavior moves to Detailed Test Cases with a new ID;
     the recommendation stays with Status N/A and `N/A Reason` "moved to TC-…", its rationale row kept.
   - A finding the updated RA closed (the new version settled it): remove its GAP flags from the tests and write
     the expected result the new text gives, as for a BA answer (Ref 11 step 3).
3. Render with `--previous "<previous>.xlsx"` added to the SKILL.md V6.5 command. The builder:
   - refuses when a previous Test Case ID or Recommendation ID is missing, when a test is N/A without an
     `N/A Reason`, and when an added or changed test has no `Change Reason`; charters: Ref 05 §21.9;
   - writes `N/A Reason` after `Status` in both test tabs, leaves N/A tests out of the RTM coverage, and counts
     them in Test Statistics;
   - writes the **Test Change Log** tab: the previous delivery's log first, then one dated row per added
     test, per changed field of an updated test (Before / After, Expected Result included), per test set N/A and
     per test back from N/A ("Restored", which needs a Change Reason), each with its reason;
   - runs `validate_output.py --update`, which accepts Status N/A only with a reason and only in an update,
     requires the Test Change Log, and fails an RTM row that counts an N/A test as coverage.
4. In chat, list in a few lines: tests added, updated and set N/A (IDs), recommendations moved, requirements
   whose coverage changed, and new findings for the BA.

`Change Reason` is not a workbook column: the builder copies it into the Test Change Log. An N/A test stays N/A in
later versions unless the source brings its behavior back; then it returns to Not Executed with a Change Reason, and its `N/A Reason` is cleared (the builder refuses an
N/A Reason on a test that is not N/A).
