# Reference 10 — Reading Sources, Large Inputs and Rendering (V6)

Read with SKILL.md V6.2, V6.4 and V6.5. The scripts are run, not read; this reference says what they produce and what they expect.

# 34. Tools

## 34.1 Reading the source documents

Map every source document first with `python scripts/map_source.py SOURCE... --out work` (SKILL.md V6.2).

Read `work/source.md`, not an extraction of your own. It keeps what ad-hoc extraction loses: tables nested inside tables, text boxes, list structure, Word review comments (`[^cN]` markers and a closing comments section), every embedded workbook as a `.md` dump with a computed profile (repeated key values, coloured rows), images in `work/images/`, and PDF pages that hold tables rendered to `work/pages/`. View the images and table pages listed in the script output; read each embedded dump.

The cell colours of the document's own Word tables are not in `source.md`: the script prints them ("Coloured cells in Word tables") and keeps them in `work/structure.json` `cell_colours`. A colour the source explains (a legend, "highlighted fields are mandatory") is a rule for those fields; one it does not explain but that seems to carry a meaning is an ambiguity, never a guessed rule; one that only decorates needs nothing.

**Do not report anything as missing from the source until you have searched `work/source.md` and the embedded dumps for it.** A run that extracted the Word file itself reported the rejection-reason table and the approval team's user list as missing — both were in a nested table — and then blocked the tests that depend on them.

`work/source_ids.json` lists every requirement ID in the source. Pass it to `build_workbook.py` as `--source-ids work/source_ids.json` so that every story or use case is proven to reach the RTM; this is the only such proof when no RA is provided. The check is a floor, not the RTM's granularity. Pasted text goes into `work/input.md` first and is mapped the same way.

## 34.2 RTM granularity when the source has no AC IDs

Requirement IDs are never invented (Ref 04 §10), so a test case traces to the story or use case ID. The RTM still shows coverage per requirement (Ref 05 §13): give it one row per acceptance criterion, business rule or table row, with the story or use-case ID as `Requirement ID`, the item's own text (or a precise locator such as "UC004 Validation, reason table") as `Requirement Description`, and the `Test Case IDs` that cover that item written explicitly — so a reader sees which AC is covered, partially covered or not covered, not one coverage line per story. Such a row's `Requirement Type` is the item's kind (Acceptance Criteria, Business Rule, Data Requirement); keep one row typed Use Case for the use case as a whole (its description the use case itself), Ref 05 §13.

## 34.3 Large inputs

**Large** (size class `large`, or many modules): process module by module (Ref 07 §33.21). Write each module's test cases, additional edge cases, RTM rows and gap rows to its own fragment `work/tests/NN-<module>.json`, with its own Test Case ID prefix, and keep `work/progress.md` listing finished modules. If the session is interrupted, read `work/progress.md` and continue with the next module — finished fragments are not redone. `build_workbook.py work/tests ...` merges the fragments in name order.

**Module checklist (owner decision, 2026-11-15).** Long runs drop per-module rules in their later modules. Before ticking a module, re-open and apply to that module: Ref 03 §7.11 (value lists), Ref 03 "Permission & Authorization Testing" (denied, positive, attempt without the screen), Ref 04 §12.3a (system-filled fields) and Ref 09 §1.7 (readiness: every READY / PARTIALLY READY requirement tested, every untested one recorded). Then add one line per fragment to `work/progress.md`:

`- [x] 20-assignment | RTM rows: 14 | checked: lists, permissions, system-filled, readiness`

The name is the fragment's file name without `.json`; `RTM rows` is the number of rows in that fragment's `rtm` (count them from the fragment, not from memory). `build_workbook.py` refuses a fragment folder when `work/progress.md` is missing, or a fragment with test cases has no ticked line, a different RTM count, or a check not ticked. A fragment with no test cases and no additional edge cases (shared tabs only) needs no line; when a module has two lines, the last one counts. A single `work/tests.json` is not checked.

## 34.4 Rendering and `tests.json`

Render with `scripts/build_workbook.py` (commands in SKILL.md V6.5); never write openpyxl code.

`tests.json` keys: `test_cases` and `recommended` (each row carries the 14 fields of Ref 04 §10, named exactly as there; Test Steps may be a list; in an update, `N/A Reason` on an N/A test and `Change Reason` on an added or changed one, Ref 12), `out_of_scope` (a run on part of the source, §34.5; never rendered), `rationale` (Recommendation ID, Reason for Recommendation, Potential Risk, Risk Level, Quality Characteristic), `charters` (Ref 05 §21.9; in an update also `N/A Reason` and `Change Reason`), `rtm` (Requirement ID, Requirement Type, Requirement Description, optional Coverage Status, optional Test Case IDs — when left out they are filled from the test cases' traceability; write them for per-AC rows that share a story ID), and `tabs` (any further tab as a list of rows: Main Test Scenarios, E2E Scenarios, Coverage Gaps, Ambiguities, … when there is no RA workbook, of which `Coverage Gaps` and `Ambiguities` are always present, Ref 05 §25.2.1; with one, only `TC Clarifications`, per Ref 05 §25.1). The builder copies the RA workbook (never writing it), appends the tabs, computes `Test Statistics`, sets the Additional Edge Cases label, adds an empty `BA Answer` column at the end of `Coverage Gaps`, `Ambiguities` and `TC Clarifications` (the team types the BA's answers there; never fill it yourself — see Ref 11), and runs `validate_output.py`; its exit code is the validator's. Fix the JSON and re-run until it reports `ALL CHECKS PASSED`.

## 34.5 Running on part of the source (owner decision, 2026-11-16)

When the user asks for test cases for some use cases or stories only (a manufacturing SRS: "UC-MFC-001 and UC-MFC-003"):

- **Size and RTM follow the scope.** The size class (Ref 05 §25.2.1, §34.3) is judged on the requested part, not on
  the whole document (`map_source.py` measures the whole file: a few use cases of a large SRS are Medium - one
  `tests.json`, unless the requested part itself spans many modules). With an RA, the RTM holds the requirements of the requested part only, plus the dependency
  rows below.
- **Out of scope is not a reason to ignore it.** Before leaving a use case or story out, read its section and the
  RA's Dependencies tab (when there is an RA) for links to the scope. The scope's tests
  perform only in-scope actions, and cover each link from there (owner decision, 2026-11-30):
  - the scope needs something from outside (a Product Profile needs an Inventory item): a Precondition and Test
    Data name it, and the test traces to the in-scope requirement and the outside ID;
  - an action in scope changes something outside (Approve removes the pending image of UC003): the effect is
    asserted inside the test that performs that action (a step-referenced expected line, Ref 04), and that test
    also traces to the outside ID;
  - an integration with the outside part: the Ref 03 §9 tests of that interface, its failure included;
  - a role whose own use case is out of scope but that the access matrix names for an in-scope screen: its
    per-role access tests on that screen (Ref 03 "Field-level access"), with that role opening the screen in the
    state the matrix covers;
  - in-scope behavior triggered by an outside action (an in-scope screen showing what another use case's approval
    set): it is tested, with that outside action set up as a Precondition, and traces to both IDs.
  So only behavior that is itself out of scope is not tested in this run (an investigator messaging the reporter in
  another use case); its RTM row stays `dependency only: …`, naming what the in-scope tests cover.
  Every outside ID with a link keeps an RTM row: Coverage Status Partially Covered, Coverage Note
  `dependency only: <what the in-scope tests cover>` (the builder refuses that note on any other status, except Not
  Covered when only Additional Edge Cases test the link - a recommendation never covers, Ref 05 §13). A link
  that no test can be designed for (the source never says how the two parts meet) keeps its RTM row as Not Covered
  with an `UNDEFINED:` or `BLOCKED:` note naming the finding (Ref 09 §1.3) - it is still not out of scope.
- **What is left out is listed in `tests.json`, never in the workbook.** Key `out_of_scope`: one row per source ID
  with no link to the scope — `{"Source ID", "Reason", "Link to scope"}`, the reason naming the requested scope
  ("outside the requested scope: UC-MFC-001, UC-MFC-003") and the link `none` after reading it. With
  `--source-ids`, the builder hands the list to the validator, so every source ID either reaches the RTM or is
  listed with a reason. The builder refuses an entry without a reason, with a link other than `none`, and an ID
  that a test traces to or names in any field, that has an RTM row, or whose parts (`UC003` for `UC003-AC01`) are
  traced - `APP-UC001-R05` and `UC001-AC01` are parts of `UC001`, `F-1.2` of `F-1` (a dependency is never out of scope).
- In the chat summary, say how many source IDs were left out and that the list is in `work/tests.json`. An update
  (Ref 11, Ref 12) recovers the tests from the workbook, which does not hold the list: run `workbook_to_tests.py`
  with `--out work/tests.json` over the previous file, which keeps its `out_of_scope`, and pass `--source-ids` again. When the
  scope changes (another part, or the whole document), remove `out_of_scope` from `work/tests.json` and write it again.

## 34.6 Handing the tests to agentex (owner decisions, 2026-11-20)

When the user runs the tests with agentex (its test-execution and, for Azure DevOps, its test-design upload),
run the converter on request after a passing build - and again after BA answers (Ref 11) or a new source
version (Ref 12), so the specs follow the workbook:

```
python scripts/to_agentex.py "<workbook>.xlsx" --out <agentex project> --suite <name> [--target URL] [--azure-story <ID>] [--automation-only]
```

It reads the workbook or `work/tests.json` and writes, into the agentex project:
- `test/<suite>/<Test Case ID>.md` - one spec per test whose Status is not N/A, Additional Edge Cases included
  (marked "not explicitly defined in the source: ask the BA before filing a bug"). The file name is the test ID,
  so agentex's report names the workbook's test. The header line gives Type, Priority and Traces; each
  Expected Result line that starts `Step N:` (Ref 04 "Per-step expected results", owner decision 2026-11-30) is
  that step's "Expect:", a `Step N:` Backend check comes right after step N, and lines without a step reference
  are the last step's "Expect:", as before. `Target:` is written only with `--target`; otherwise agentex takes
  the environment's `portalUrl`.
  Every spec ends with `## Execution rules` (owner decision 2027-01-01): perform each step as written on the
  control it names, never work around a step (FAIL or BLOCKED with the reason), assert quoted text word for word,
  and log any deviation as `// deviation step N: ...`; agentex's own session handling before step 1 (a saved
  login restored) is not a deviation, and never replaces a written step. A test that is a smoke or regression candidate
  (`Priority Candidate` `P1 (smoke)` / `P2 (regression)`) **and** has `Automation Candidate` Yes also gets
  `## Action log (for automation)`: agentex keeps `logs/actions-<Test Case ID>.log` - only `await` statements and
  comments, no import lines: the code that sets up the Preconditions (`// precondition`), the Playwright actions it
  ran and one `expect` per Expect (`// step N`) - the code its automation is built from. Other tests stay
  manual and get no log, and so does a test with no Expect at all (only open questions or
  backend checks): its log would hold no assertion and always pass, so it waits for the BA's answer (Ref 11). `--automation-only` writes only those tests (for a run that is just for the code); it is
  refused with `--azure-story`, which would upload only part of the cases.
- with `--azure-story`, `.agentex/scratch/cases.json` for agentex's `create-cases.js` (dry run, then one
  approval). The title is our own `<Test Case ID> Verify that ...`; create-cases.js sends no priority or
  traceability field, so the first step reads `Priority: P1 | Traces: <IDs>`, then Preconditions and Test Data.
  Steps follow agentex's structured form `{type, text, expected}`: a step with `Step N:` lines is a validate step
  whose expected is those lines, its `Step N:` Backend checks validate steps right after it; a step with none is
  an action step; the last step takes the lines without a reference.
  Assignee, iteration and area come from the agentex config and the story.

A GAP flag (Ref 09 §1.7) and its question are never an expectation: they go to the spec's Notes and to an
"Open question (not pass/fail)" step; a `Step N:` on it is renumbered to the step as the spec or the Azure case
numbers it. What a line asserts before its flag - the derivable part - stays a pass/fail
point, marked "(open question in Notes)". The tester records what happens; whether the test passes is decided when the finding is
closed. `Backend check (db: ...)` / `(api: ...)` lines (Ref 04 "Backend checks") become agentex `db:` / `api:`
steps unchanged; other places become a written check step. The converter writes nothing when a test has no
steps or no Expected Result, when a `Step N:` names a step the test does not have or a step reference is
malformed, or when the suite folder holds specs this run would not write (a test set N/A
since would still run): use a new `--suite`, or clear the folder.

## 34.7 Small inputs (owner decision, 2026-11-20)

A Small input (`map_source.py` size class Small: a few stories or a short requirement, one module) needs none
of the controls written for long multi-module runs. Step 1 then loads Ref 07 and Ref 08 **without** these
sections, and reads every other section of both as usual:
- Ref 07: §33.4 and §33.6-§33.9 (full ledger, evidence tracking, step gates, working artifacts, working state),
  §33.15 (recovery), §33.20-§33.21 (context pressure, batches), §33.24 (final compliance summary);
- Ref 08: §2 (lightweight ledger), §4-§6 (complexity, context pressure, batch ledger), §9 (artifact
  reconciliation - the validator does it), §12-§14 (working state, recovery, compliance summary).

So the Final Delivery Gate (§33.13), the Fail-Safe Stop (§33.14), Coverage Reconciliation (§33.16), the
Additional Edge Cases control (§33.17), the N/A words (§33.23) and the no-silent-skipping rules (§33.22, Ref 08 §11)
still apply. The Execution Compliance Ledger that SKILL.md and §33.2 require is, on this path, `work/ledger.md`:
one line per phase, as §33.3 has it - phase, status (the §33.5 words: NOT STARTED, IN PROGRESS, COMPLETE,
COMPLETE WITH CONTROLLED GAP, BLOCKED, FAILED), evidence (a file, or the command output). Its first line records
what is skipped: `N/A — Small input, one pass (Ref 10 §34.7): Ref 07 §33.4, §33.6-§33.9, §33.15, §33.20-§33.21,
§33.24; Ref 08 §2, §4-§6, §9, §12-§14`.

Nothing else changes: every coverage, design and format rule (Ref 01-06, 09) is read on demand, by section, as
in any run; dependencies on stories outside the input follow §34.5; stories pasted in chat go to
`work/input.md` and are mapped like a file, and `--source-ids work/source_ids.json` is required, so a story or
AC the run drops fails the build. When the input turns out larger than it looked (a second module,
fragments), leave this path and run Step 1 in full.

For a few stories with no RA, run the generator alone: on a service-request BRD the run without an RA reached 41 of 45
golden conditions and the run with one 42, while an RA of one story costs about as much as the generator
run itself.

