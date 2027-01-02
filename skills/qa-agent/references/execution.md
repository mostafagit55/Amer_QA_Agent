# Execution

The Execution phase runs the run's test cases - with AgenTeX or by hand - and turns the
failures the user confirms into bug reports. Owner decisions 2027-01-01/02.

## 1. When it runs

- **Only when the user asks** ("execute", "run the tests", "نفّذ", "هنفذ manual"). The QA Agent
  never starts an AgenTeX run by itself, and never right after the TD phase: the TD stop
  message names Execution as the next step the user may ask for. A bare "continue" never
  starts it - after TD the run is complete until the user asks to execute.
- It needs a TD version in the run: the latest `Test Cases/` workbook (`qa-run.md`; `td/` in an old run,
  `references/phases.md` §6). None yet: say so and offer TD first.
- **Unfinished work first.** A run line in `qa-run.md` that reads `awaiting review` (AgenTeX) or
  `in progress` (manual) is work left open in an earlier conversation - found also on a bare
  "continue". Resuming it is not starting Execution: say so and continue it - show that run's
  review table again, or go on with the manual run - before starting another. The user may close
  it instead: its Bugs cell becomes `closed by the user <yyyy-mm-dd>`, and the bugs already written
  stay. A flaky rerun offered at the review stop belongs to the same run line.
- The user says how: **AgenTeX** (§2) or **manual** (§3). Not said: ask.
- The test-case workbook is **not updated** by execution: its `Status` column stays as the
  generator wrote it. The results live in AgenTeX's run folder or in
  `manual-execution-result.md`, and in `qa-run.md` (§5).

## 2. With AgenTeX

1. **The AgenTeX project is the current folder** - the one this conversation works in - and it holds
   `config/project.json`: AgenTeX reads `test/<suite>/` and writes `executions/` there. Not there, or
   AgenTeX is not installed: say so - the user opens the conversation in the AgenTeX project folder,
   or sets it up with `/agentex:init-test` - and stop. Never point AgenTeX at another folder: it would
   find no suite and run its own sample specs.
2. **The suite name comes from the user.** Not given: ask for it and wait - never invent one.
   AgenTeX's environment (`on uat`) and `parallel` are passed only when the user says them.
3. **Specs.** Convert the latest TD workbook into the suite with the generator's script:
   `python "${CLAUDE_SKILL_DIR}/../business-requirements-test-cases-generator/scripts/to_agentex.py" "<latest Test Cases workbook>" --out . --suite <suite>`
   (`--automation-only` when the user asks to run only the automation candidates). Quote its
   result line. A refusal (a suite folder holding specs this run would not write, a test without
   steps) is shown to the user as printed; never delete or edit a spec to get past it.
4. **Run.** Invoke the Skill `agentex:execute-test` with `<suite>/` and the user's words for
   environment and mode. AgenTeX asks its own questions in a sequential run; pass them to the
   user. Run only the suite's specs, and decline AgenTeX's offers that belong to this agent or to
   later stages - filing bugs on the tracker, writing its bug reports for you.
5. **Review table.** When the run ends, read its folder - the newest `executions/execu_<date>/`
   created by this run - with
   `python "${CLAUDE_SKILL_DIR}/scripts/agentex_results.py" "executions/execu_<date>"` (list
   `executions/` before the run: this run's folder is the new one).
6. **Stop for review.** Show the table as printed, the report path (`extent-report.html`, or
   `report.md` when there is none), and for every test that did not pass and every defect AgenTeX
   reported, your reading:
   - **bug** - the system does not do what the test's Expected Result says;
   - **question for the BA** - an Additional Edge Case whose expectation is not in the source (its
     spec says "ask the BA before filing a bug"), or a point the spec lists under Notes as an
     open question;
   - **already reported** - an open bug in this run's `bugs/` for the same test case and the same
     symptom (BUG-NNN);
   - **maybe an AgenTeX mistake** - the step could not be done as written (a control not found,
     login or environment trouble), with AgenTeX's note;
   - **flaky** - AgenTeX's verdict for a test that failed once on infrastructure and then passed: neither
     pass nor fail; offer a rerun;
   - **outside the test cases** - a defect AgenTeX noticed that no test's Expected Result covers (console
     errors, a scenario AgenTeX added on its own): a bug only if the user says so; its References name
     the tests where it was seen.
   Then ask which failures are real bugs. Nothing is written to `bugs/` before the user's answer.
   At this stop add the run's line to `qa-run.md` (§5) with `awaiting review` in its Bugs cell,
   so that a conversation closed before the answer leaves the run findable.
7. **After the answer:** write the bugs the user confirmed (§4), complete the run's line in
   `qa-run.md` (§5) in place of `awaiting review`, and reply: counts, bugs written and updated, questions for the BA, the
   report path. A test the user calls an AgenTeX mistake is noted in the line, not counted as a
   failure of the system; the user may run it by hand (§3).

## 3. Manual

1. **Start.** The user says they execute by hand. List the tests to run (ID and title from the
   latest TD workbook, Status not N/A). Tests marked Priority Candidate `P1 (smoke)` /
   `P2 (regression)` with Automation Candidate Yes: remind the user to run them with Playwright
   codegen open (`npx playwright codegen <url>`) and keep the file under the test's ID - it is the
   code automation is built from later. Only tests with at least one Expect: one whose expected
   results are all open questions stays manual.
   Write `manual-execution-result.md` (§5) now with every test `Not Executed`, and the run's line in
   `qa-run.md` with `in progress` in its Bugs cell. The file is updated at every result the user
   gives - a pass, a failure, a blocked test - so a run spread over days or conversations keeps
   what was done.
2. **A failure.** The user tells it briefly in chat ("TC-002 failed, the message did not show"),
   with a screenshot if there is one. The user writes nothing else. Find the test in the run's TD
   workbook - a continued run keeps the workbook it started on, named in
   `manual-execution-result.md` (a newer TD version since then: say so and ask): its steps, test data and Expected Result are the bug's steps and expected
   result; the user's words are the actual result. The user's report is the review: write the
   bug (§4) at once - except a question for the BA or an already-reported bug (§2 step 6):
   say which and ask first. Ask only for what the test case cannot give.
3. **The end.** The user says they finished ("the rest passed"). Complete
   `manual-execution-result.md` (§5) and the run's line in `qa-run.md` in place of `in progress`,
   then reply as in §2 step 7. A test the user did not mention is Pass only when the user said the rest passed;
   otherwise ask.

## 4. Bugs from execution

- Written with `bug-report-writer` as any bug in the run (`references/phases.md` §5: ID, file,
  context). The test case ID goes in the References. Evidence: AgenTeX's screenshot paths (from
  the run folder to the execution folder), or the user's screenshot.
- **One `bugs/` folder.** Bugs from AgenTeX and from manual runs go to the same `bugs/` of the run,
  with the same numbering. AgenTeX's own `bugs/bug-list.md` stays in its run folder as the raw
  record; it is read, never copied.
- **No duplicates.** Before writing, look in this run's `bugs/` for an open bug with the same
  test case and symptom (a defect outside the test cases: the same symptom, whichever tests saw it). Found: add `Seen again <yyyy-mm-dd>: <AgenTeX run folder | manual>` at the
  end of that file instead of a new bug.
- **Retest.** A test that passes while its bug is open: add `Retest passed <yyyy-mm-dd>: <run>`
  to the bug and set its status in the `qa-run.md` Bugs table. It fails again later: the same bug,
  reopened - add `Failed again <yyyy-mm-dd>: <run>` and set its status back to Open; no new number.
  Nothing is filed on the tracker.
- **Not a bug:** a question for the BA is listed in the reply and counted on the `Open for the BA:`
  line of `qa-run.md` (`<n> from execution`) - the workbook is not changed; a possible AgenTeX
  mistake is noted in the run's line. Neither is a bug.

## 5. Recording the results

- **AgenTeX:** the details stay in the AgenTeX run folder (`run-summary.json`, `report.md`,
  screenshots); nothing is copied.
- **Manual:** `manual-execution-result.md` in the run folder, written by the agent, started afresh
  at each new manual run (none `in progress`) (the earlier run stays in its `qa-run.md` line and in the bugs):

  ```
  # Manual execution - <scope>
  Date: <yyyy-mm-dd> | Executed by: <name> | Test cases: Test Cases/<workbook> v<N> ….xlsx

  | Test Case ID | Title | Status | Actual result | Bug |
  |---|---|---|---|---|
  | TC-001 | … | Pass | | |
  | TC-002 | … | Fail | the message did not show | BUG-004 |
  | TC-003 | … | Not Executed | | |
  ```

- **`qa-run.md`:** one line per run in its Execution table (`references/phases.md` §3) - date,
  mode, suite (AgenTeX), counts (passed, failed, blocked; every other status - flaky, warning,
  viewMismatch, not run, N/A - under Other), bugs written or updated (or `awaiting review` /
  `in progress` while the run is open), and the report (`executions/execu_<date>/` of the AgenTeX project, with the
  project's path when it is not the folder of `QA Activities/`, or `manual-execution-result.md`).
