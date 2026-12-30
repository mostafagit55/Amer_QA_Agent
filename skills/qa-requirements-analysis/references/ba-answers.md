# BA answers - updating the analysis

Read this file when the team returns a workbook with the `BA Answer` column filled (SKILL.md, **BA answers**).

The team types the BA's answers into the `BA Answer` column of Coverage Gaps
and Ambiguities and sends the workbook back. Updating the analysis from them
is an update, not a new analysis: every existing ID stays as it is.

**Inputs.** The returned workbook and the Analysis Package JSON it was built
from (the workbook alone lacks the Test Design Context and the derived
links; if the JSON is missing, ask for it). The JSON is the analysis: from
the workbook take only the `BA Answer` column; any other edit made in the
workbook is not applied — mention it in the summary. Map the BRD again only
when an answer points to a section you need to re-read. In a test-case
workbook built on an RA, read the RA tabs only; `TC Clarifications` belongs
to the test-case generator.

1. `python scripts/read_answers.py "<returned>.xlsx" --out work/answers.json`.
   It lists each answer with its finding ID and flags `pending` ones ("TBD",
   "will check", "?") and warnings (an answer without an ID, an answer on the
   "No ... identified" row, the same ID answered twice). Pending answers change
   nothing. Answers with no ID or on the "none identified" row are new
   information: read them and raise a finding or a requirement as they say.
2. Copy every answer into its finding's `ba_answer`. Add a `sources` entry
   for the answers (the next free source ID, `type` Other, `authority_rank`
   1, `notes`: "BA answers returned <date>"): the BA's answer settles the
   point it answers (Source authority).
3. Apply each answer that is not pending, one finding at a time. The
   finding's own row keeps its description and question; only `ba_answer`
   and `status` change (more only where a bullet below says so), and a Closed
   finding stays in its tab.
   - **It settles the finding's question** → `status` Closed — also for a
     Conflict, where the answer picks or replaces one side. Then update
     **every row that cites the finding**, keeping the finding in
     `finding_refs` as history:
     - requirements: correct the statement or expected outcome where the
       answer changes it (`original_text` stays the source's words); remove
       the finding from `blocking_findings`; set `status` again from the
       findings still blocking it (E18), then testability (and its note) and
       readiness (E12, E27);
     - the AC / rule copies in `user_stories` and `business_rules`: the same
       text and status as their requirement row (E23);
     - permissions, workflows, dependencies: their status (and a
       permission's access) from the answer, or from the findings they still
       cite that stay Open (E29);
     - risks: keep the finding in `finding_refs`; lower the likelihood or
       impact only where the answer removes the uncertainty that drove it;
     - Test Design Context: the open condition becomes a normal condition
       and the finding leaves `open_findings` (E27);
     - scenarios and E2E steps: status again from the readiness of what they
       cover (E19).
   - **It adds behavior no row holds** (a timer, a role, a value list) → a
     new requirement with the next free `RA-NNN`, `source_type` "BA Answer",
     `source_ref` "BA answer to <finding ID>", no `source_section`, basis
     Explicit and confidence High (the BA stated it), module and the other
     fields assessed like any other row, placed in a Test Design Context
     (E11) and a scenario (E8).
   - **It replaces an answer applied before** (the finding is Closed and its
     `ba_answer` says something else) → write the new answer, and correct every
     row the old one shaped: the rows that cite the finding, and the "BA Answer"
     requirement made from it (same `RA-NNN`, new statement, `source_ref` naming
     the new answer). Compare each
     statement with the new answer; nothing flags them, since the finding was
     closed.
   - **It takes behavior out** (out of scope, dropped) → when the whole
     requirement goes: `version_change` "Removed" with `removed_in` naming the
     answer (`BA answer to <finding ID>`, or the decision `KA-NNN`), the other
     fields and the rows that cite it as `new-version.md` step 2 says for Removed;
     it is not listed in `meta.version_update`, which is for source versions. When
     only a part goes: narrow the statement to what stays, and take the part out of
     the test conditions. Never write the exclusion itself as a requirement to test.
     In a run that validates with `--previous`, a narrowed statement is marked Changed
     with its `previous_statement`, as any other changed statement.
   - **It brings back behavior that was taken out** → never just clear the mark:
     `version_change` "Restored", keep `removed_in`, and assess the row again and put it back
     in its scenario and context (`new-version.md` step 2, Restored) - the generator brings
     its tests back by that mark. When `removed_in` names a source version, list the row in
     `meta.version_update.changes` too. Reopen the findings closed as "No longer applies"
     because of the removal, and drop that line from their `recommended_action`.
   - **It makes another open finding pointless** (the question is about behavior
     that no longer exists; an answer to its very question is the first bullet, not this one) → `status` Closed, `ba_answer` left empty, and
     `recommended_action` starts "No longer applies: " and names the answer. Only
     when nothing of the question is left; otherwise reword it to what is left.
   - **It is partial or unclear, or it contradicts BRD text outside the
     question or another answer** → the finding stays Open; a contradiction
     is a new Conflict finding with the next free ID, quoting both sides.
   Record every answer that is not pending in `meta.answers_applied`:
   `{finding, outcome: Closed | Open, changed: [IDs], note}` — `outcome`
   equals the finding's status, and the note is required when it stays Open
   (E28).
4. Never renumber, delete or reorder existing rows. New rows take the next
   free IDs.
5. Validate and render as in Step 8; the answers stay in the `BA Answer`
   column. In chat, list in a few lines: answers applied or replaced, findings closed
   (those that no longer apply apart),
   requirements whose readiness changed, new findings, answers left pending,
   and workbook edits outside the `BA Answer` column that were not applied.
   Then pass the updated workbook and package to the test-case generator.
