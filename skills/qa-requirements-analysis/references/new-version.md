# New source version - updating the analysis

Read this file when the user brings a new version of a source document that was already analyzed (for example
BRD v1.2 analyzed, now BRD v1.3) together with the previous Analysis Package (SKILL.md, **New source version**).

This is an update, not a new analysis (owner decision, 2026-11-15): every existing ID stays, nothing is
renumbered or deleted, and each requirement says whether the new version Added, Changed, Removed or Restored it. The
test-case generator reads those marks to add, update or set tests N/A (its Ref 12).

**Inputs.** The new source, the previous Analysis Package JSON (ask for it if it is missing; the previous
workbook alone lacks the Test Design Context and the derived links), and the previous source if the user has it.

1. Map the new source (Step 1). If the previous source is available, map it into another folder and compare
   `work/source.md` of both section by section; otherwise compare the new text with each requirement's
   `original_text`. Note every section that was added, changed or removed, and the document-control record of
   the new version (revision history, C13).
2. Start from a copy of the previous package (the merged JSON is fine: the scripts read both forms; let
   derived values - scenario and E2E statuses, user stories from AC rows - be computed again). If the new map
   numbers its sections differently, remap every `source_section` to the new `structure.json` (E10) and list
   a new non-testable section (a version note) in `meta.non_testable_sections`. Only the `statement` decides
   Changed: a sentence that changed in wording but not in meaning is not marked. For each difference:
   - **Changed** - the statement of an existing requirement now differs: write the new `statement` (and
     `original_text`), copy the old statement word for word into `previous_statement`, set
     `version_change: "Changed"`, and assess the row again (status, testability, readiness, findings).
   - **Added** - behavior no row holds: a new requirement with the next free ID (or the source's own ID),
     `version_change: "Added"`, classified like any other row, placed in a scenario (E8) and a Test Design
     Context (E11).
   - **Removed** - the new version no longer holds the behavior: keep the row, set
     `version_change: "Removed"`, `removed_in: "<this version>"` (the `current` name of step 3),
     `testability: "Not Testable"`, `readiness: "NOT READY"`, and say what removed
     it in `testability_note`; it needs no blocking finding (E12 allows that for Removed). Take it out of every
     row that cites it - scenarios' `covered_req_ids`, contexts' `req_ids`, E2E steps' `req_refs`, permission,
     workflow and dependency `source_refs` (a removed requirement is not tested; E30 checks all of them), and reword a risk that asks to test it. An E2E
     step whose only requirement was removed is reworded to the new behavior or dropped from its flow. A scenario
     left with no requirement keeps its row and ID (owner decision, 2026-12-30): `covered_req_ids` empty, `status`
     "Removed", and `description` starting "Removed with RA-NNN (<what `removed_in` says>). " before its old text. A
     context left with no requirement is dropped: it is not in the workbook and nothing cites its ID.
   - **Restored** (owner decision, 2026-11-17) - the new version brings back a behavior an earlier version
     removed: set `version_change: "Restored"`, keep `removed_in` as history (a package from before `removed_in`
     has none: write the version that removed it, once), assess the row again (status,
     testability, readiness, findings) and put it back in its scenario, context and E2E steps. A scenario marked Removed
     with it loses the "Removed with …" words and its status is derived again. The test-case
     generator brings its N/A tests back automatically. A row whose `removed_in` names a BA answer or a project
     decision is not restored because the source still holds its text, old or rewritten: only a later answer or
     decision brings it back (`ba-answers.md` step 3). When the new version rewrote that text, the row stays Removed
     with the new `original_text`, and an open Conflict finding quotes the text and the answer: `status` Conflict,
     the finding in its `blocking_findings`, until the BA answers.
   - **Re-assess, do not mark**, an unchanged requirement the new version contradicts (a diagram or another
     section still shows the removed behavior): it is a Conflict finding within the source (Source authority),
     not a version change.
   - **Findings.** A finding the new version settles: set `status` Closed and say in `recommended_action` which
     text of the new version settled it (leave `ba_answer` for the BA); as in `ba-answers.md` step 3, keep it in
     the `finding_refs` of the rows that cite it as history, take it out of their `blocking_findings`, and assess
     those rows again (E13 / E27). A finding that quotes the old text:
     update its wording, keep its ID and status. An open finding about behavior the new version removed
     asks about nothing: `status` Closed, `recommended_action` starting "No longer applies: " with the removal; when
     part of its question is left, reword it to that part. Go through every open finding for this, not only those that
     cite a Removed row. A finding the new version raises gets the next free ID.
3. Record every change in `meta.version_update`:
   `{"previous": "<doc v1.2>", "current": "<doc v1.3>", "changes": [{"req_id", "change", "note"}]}` - one entry
   per requirement this version Added, Changed, Removed or Restored, with the same change; a row removed in an earlier
   version (its `removed_in` is not `current`) is not listed.
4. Validate with the previous package as the baseline:
   `python scripts/validate_package.py work/pkg --previous "<previous> - Analysis Package.json" ...` (the
   Step 8 command plus `--previous`). E30: `version_change` and `meta.version_update` disagree, a Changed row
   without its previous statement, a Removed row still tested. E31: a previous requirement is missing, a new
   one is not marked Added, a statement changed without Changed. Render as in Step 8: the Requirement Analysis
   tab then shows `Version Change` and `Previous Statement` (only in an update, when a row uses them).
5. In chat, list in a few lines: requirements added, changed, removed (IDs), findings closed or raised by the
   new version, and readiness changes. Then pass the updated workbook and package to the test-case generator
   with the previous test-case workbook.

`version_change` on an Added, Changed or Restored row describes that one transition: in the next version, clear
it (and `previous_statement`) on rows the new version does not touch. A **Removed** mark is kept for good - until the source brings the behavior back (Restored, above) - (owner decision,
2026-11-16): the row stays `Removed`, Not Testable, NOT READY with its note in every later version, so the RA tab
always shows what the source dropped and when. Its `removed_in` names the version
that removed it, so the validator tells a removal of this version (listed in `meta.version_update.changes`) from an
earlier one (not listed), with or without `--previous`; with it, E31 also refuses a row that lost its Removed mark or
had its `removed_in` changed.
