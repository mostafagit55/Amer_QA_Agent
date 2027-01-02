# QA Agent changelog

The bundled skills keep their own changelogs in their folders. Versions before 1.0.12 are
in the Git history.

## 1.0.21 (2027-01-02)

- New phase: **Execution**, only when the user asks. With AgenTeX, the agent converts the latest
  test-case workbook into the suite the user names (it asks when none is given), runs AgenTeX, and
  stops with a review table (`scripts/agentex_results.py`) - no bug is written before the user says
  which failures are real. By hand, the user tells each failure in the chat; the agent writes the bug
  from the test case and the results into `manual-execution-result.md`. One `bugs/` folder for both,
  without duplicates (`Seen again`, `Retest passed`); one `qa-run.md` line per run; the test-case
  workbook is not changed. Details: `skills/qa-agent/references/execution.md`.
- The hooks name execution as QA work.

## 1.0.20 (2027-01-01)

- Test case generator: every agentex spec written by `to_agentex.py` ends with execution rules
  (steps exactly as written, no workarounds, quoted text asserted exactly, deviations logged).
  Smoke/regression candidates with Automation Candidate Yes also ask agentex for a Playwright
  action log, the code automation is built from; `--automation-only` writes just those tests.

## 1.0.19 (2027-01-01)

- New run folders: `QA Activities\<scope>\` with `Requirements Analysis\` and `Test Cases\` (were
  `qa-runs`, `ra`, `td`). Runs made before keep their names and are continued where they are; bug
  numbers count both.
- A second hook repeats the QA Agent rule on a message that looks like QA work. Both hooks now say
  to use the QA Agent when a QA skill or command named by the user is not found, instead of doing
  the work by hand (seen in a real run, 2026-12-31).

## 1.0.18 (2026-12-31)

- A start-up hook tells Claude to use the QA Agent for analysis, test cases and bug reports in every
  conversation where the plugin is installed; "Use the QA agent" is no longer needed. Nothing is written
  to the project.
  It covers QA work on business requirements only, not test code (unit tests, automation) or changes
  to the QA skills; it runs with `python`, or `python3` where only that exists.
- README: install for every project (`--scope user`) or for one project (`--scope project` / `local`).

## 1.0.17 (2026-12-30)

- Test cases: a removed requirement no longer lowers the coverage percentage; it is counted on its
  own line, `Removed requirements (count)` (#27).
- Requirement analysis v6.9.12: a scenario whose every requirement was removed keeps its row and ID
  with status Removed, and no test is designed for it (#27).

## 1.0.16 (2026-12-30)

- Azure: a story's test cases are read as existing tests whatever the link - Tested By, child or
  related. Test cases linked as children were read as background only.
- A decision or BA answer that changes after it was applied now corrects the analysis and the tests
  made from the old one.
- Questions about behavior that was removed are closed as "No longer applies" and no longer go to
  the BA.
- A new document version that still holds the old text of a decision keeps the decision; one that
  changed that text to something else becomes a question for the BA.
- An out-of-scope decision marks the requirement removed (or narrows it), so no tests are written for it.
- Requirement analysis v6.9.11.

## 1.0.15 (2026-12-30)

- Reading a work item again at the same revision: a changed linked item, an image that failed
  before, or files of an older script give a further set (`... fetch 2`); nothing is overwritten,
  and nothing is written when nothing differs (#20).
- Test-case generator: the RA digest shows each requirement's source type (#23).
- Bug reports v2.2: the project's domain counts in the priority (#17).
- Requirement analysis v6.9.10 and the generator: coloured cells in Word tables are reported;
  table rows and cells inside Word content controls are read (#25).

## 1.0.14 (2026-12-30)

- Requirement analysis v6.9.8: a source type for behaviour stated only in a work item comment
  (#8); a work item's State counts as its document status (#9).

## 1.0.13 (2026-12-30)

- Test-case generator: an update refuses a dropped or renumbered exploratory charter and logs
  charter changes (#5); a charter's Priority, Status and Module are checked (#6); a warning when
  a step leaves several fields empty or a test empties the same field twice (#7).
- Fixed: the check of the bundled skills no longer depends on line endings. A copy installed from
  GitHub could stop with "a fingerprint differs" although it was complete.

## 1.0.12 (2026-12-30)

- Work items: shared steps in a linked test case are read and expanded in place, and the
  steps after them are no longer lost (Azure nests them inside the shared-steps reference).
  A changed shared-steps item shows in `--check` (#2).
- Work items: images inside the texts are saved beside the work item and viewed in the
  analysis. Only attachments of the same collection are requested; anything else is listed
  with the reason (#3).
- "Story 12" with a document in scope: the agent asks whether it is the work item or the
  document's story (#4).
- Overlapping scopes (a story inside a document already analysed, or the reverse) are
  recognised before a second run folder is created (#10).
- A project decision recorded after the RA is applied to the RA's open findings, as a new RA
  version, before the test design runs on it (#11).
