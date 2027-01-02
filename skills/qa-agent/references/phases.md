# Phases

## 1. Which phases run

| Request | Phases |
|---|---|
| Requirement analysis, RA, gaps, BA questions | RA |
| Test cases, no RA given | TD (standalone - never require an RA first) |
| Test cases with an RA package or workbook given | TD with that RA |
| Full QA, "analyze and write the tests" | RA, stop, then TD on that RA |
| "continue <run folder>" | the next phase listed in its `qa-run.md` (never Execution, which runs only when asked; but an open Execution line (`awaiting review`, `in progress`): resume it, `references/execution.md` §1) |
| BA answers returned | the answered phase's BA-answer flow (RA first if both exist), stopping after each |
| A new version of a source | RA new-version flow if an RA exists, stop, then TD new-version flow if tests exist |
| A failure to report (any time, in a run's folder) | Bug, for that failure only (§5) |
| Execute the tests, with AgenTeX or by hand (only when asked) | Execution, on the latest TD version (`references/execution.md`) |

## 2. Phase table

| Phase | Skill (Skill tool name) | Works in | Needs | Produces |
|---|---|---|---|---|
| RA | `qa-agent:qa-requirements-analysis` (bundled) | `Requirements Analysis/` | sources, scope | Analysis Package (JSON), RA workbook |
| TD | `qa-agent:business-requirements-test-cases-generator` (bundled) | `Test Cases/` | sources, scope; with an RA: its package **and** workbook (the latest version in `Requirements Analysis/`) | test-case workbook, `work/tests.json` |
| Bug | `qa-agent:bug-report-writer` (bundled) | `bugs/` | the user's description, screenshot or test report; the project context (§5) | one bug report file per bug |
| Execution | `agentex:execute-test` (AgenTeX plugin), or the user by hand | the AgenTeX project's `test/<suite>/` and `executions/`; the run folder | the latest TD workbook; the suite name from the user | AgenTeX's run folder or `manual-execution-result.md`; bugs in `bugs/` after the user's review |

**RA to TD in one run folder.** Before TD starts, copy `Requirements Analysis/work/source.md`,
`structure.json`, `source_ids.json`, `map_report.txt`, `map_fingerprint.txt`,
`images/` and `embedded/` (those present) to `Test Cases/work/`, when the sources are the
same files with the same fingerprints and both bundled skills' `scripts/map_source.py` are byte-identical
(compare them). `map_source.py` then reuses the map when the generator runs it with the
same options. The RA records the `map_source.py` options it used on the `Map options:`
line of `qa-run.md` (`--pattern "…"`, or `none`); the TD passes exactly those, in the
same order, with the sources under the same file names. Without
them the map does not match: `map_source.py` maps again, and the new map may differ from
the RA's (other IDs). A reused map prints the report written when it was made, so its
paths name `Requirements Analysis/work`; the files are in `Test Cases/work`.

**Future phases (not enabled).** A new phase is one row here plus its handoff.
Planned: filing the bug reports on the tracker.

## 3. `qa-run.md`

```
# QA run: <project> - <scope>
Request: <the user's words>
Sources: BRD\<file>.docx (sha1 <first 12>)   (pasted text: pasted <timestamp>.md; tracker: Azure <N> rev <R> · sources/workitem-<N> rev<R>.md)
Knowledge: project-knowledge/project-overview.md (sha1 …), decisions/general.md (sha1 …), decisions/<module>.md (sha1 …)
Map options: --pattern "…"   (the RA's map_source.py options, or none)
Skills: qa-requirements-analysis <fingerprint> · generator <fingerprint> · bug-report-writer <fingerprint>
| Phase | Status | Artifacts | Validator |
| RA | done 2026-12-01 | v1 | {"errors": 0 ...} |
| TD | next | - | - |
(Status: running / done <date> / done <date> for <part> / stopped <reason> / next)
| Phase | Version | Time | Reason | Input | Files |
| RA | v1 | 2026-12-01_14-30-12 | first analysis | BRD\<file>.docx (sha1 …) | Requirements Analysis/<package> v1 ….json, Requirements Analysis/<workbook> v1 ….xlsx |
| RA | v2 | 2026-12-03_10-15-03 | BA answers | Requirements Analysis/<workbook> v1 - BA answers.xlsx | Requirements Analysis/… v2 … |
| TD | v1 | 2026-12-03_11-00-40 | first design, on RA v2 | Requirements Analysis/… v2 … | Test Cases/<workbook> v1 ….xlsx |
Open for the BA: <n> (RA findings) / <n> (new TD clarifications, TCQ-)
| Run | Date | Mode | Suite | Passed | Failed | Blocked | Other | Bugs | Report |
| 1 | 2026-12-05 | AgenTeX | us77 | 8 | 2 | 0 | 0 | BUG-002 new, BUG-001 seen again | executions/execu_2026-12-05_10-00-00/ |
| 2 | 2026-12-08 | manual | - | 10 | 0 | 0 | 0 | BUG-001 retest passed | manual-execution-result.md |
| 3 | 2026-12-09 | AgenTeX | us77 | 9 | 1 | 0 | 0 | awaiting review | executions/execu_2026-12-09_09-30-00/ |
| Bug | Title | Severity | Observed | Written | Status |
| BUG-001 | <title> | Major | ? | 2026-12-03 | Open / Retest passed <date> |
(after TD - Next: "run complete; BA answers: return the workbook and say continue; execute the tests when you ask")
Next: TD with the RA - say "continue" (here or "qa-agent: continue <this folder>")
```

After every version, bring the `Skills:`, `Knowledge:` and `Open for the BA:` lines up to date;
a finding closed as "No longer applies" is not counted as open.

## 4. Versions

Every delivery of the RA and TD phases - the first one and every update - is a new
version in `Requirements Analysis/` or `Test Cases/`; nothing there is ever overwritten. Bug reports are
kept current in place instead (§5).

- **Name.** `<deliverable name> v<N> <timestamp>.<ext>`, e.g.
  `Shop - Requirement Analysis v2 2026-12-09_10-15-03.xlsx`. `N` counts per phase
  (RA and TD separately). The timestamp is local time
  (`python -c "import datetime;print(datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S'))"`),
  the same for all files of one version. The skills keep writing their own names
  inside `work/`; only the copy up to the phase folder carries the version.
- **Reasons.** A new version comes from: BA answers, a new version of a source, an
  extended scope (a module or story added), a correction the user asks for,
  changed project decisions (`references/project-knowledge.md` §3), or a
  re-analysis from scratch. Two
  reasons that arrive together are two versions, each with its own row: a new source
  version first, then BA answers. Known decisions applied in the same run are part of that run's
  version, not a reason of their own (`references/project-knowledge.md` §3).
- **Overlapping scopes.** Two runs overlap when they share a source and one's scope is
  inside the other's or they have stories in common; a tracker story also overlaps a
  document's run that holds the same story (the same title or text; the same number alone
  does not prove it - ask). Continuing in the existing
  run is the recommended answer:
  - the request is inside the run's scope: use what the run already has. A phase it has not
    done runs there for the requested part only: its status is `done <date> for <part>`,
    the version's reason names the part, and the rest of the scope is still to do ("continue"
    offers it, as an extended scope). A phase already done for that part is not repeated
    (SKILL.md §1 step 3, nothing new);
  - the request names a work item that is not among the run's sources: it is a new source -
    fetch it into that run and make a new version, even when the document holds the story;
  - the request is wider: a new version there, reason `extended scope`. The folder keeps
    its name.
  When the user prefers a separate run, write `Overlaps: <other run folder> - <shared stories>`
  under `Request:` in both `qa-run.md` files, and name the other run in every stop message.
- **Input.** Record what brought the version: a source by path and fingerprint (not
  copied); a workbook returned with BA answers is saved beside the version it
  answers as `<its name without the version suffix> v<N> - BA answers.xlsx` (that
  file is the input; the returned original stays where the user put it); a user
  correction by the user's words.
- **What is copied up.** The workbook (and for RA the package); TD's `work/tests.json`
  stays in `work/` (the generator recovers it from the workbook).
- **BA answers.** The user says where the returned workbook is; if not, ask. A
  `- BA answers` file is an input, never a version.
- **Update flows.** The latest version (the highest `v<N>` that carries a timestamp) is the previous delivery: pass
  it to the skill's update flow (`--previous` and the like). TD with an RA uses the
  latest RA version; record which one in the TD row.
- **New source version.** Update `Sources:` in `qa-run.md` to the new file and
  fingerprint. Before mapping it, move the phase's previous map (`work/source.md`,
  `structure.json`, `source_ids.json`) to `work/previous/`: when the old file was
  overwritten in place, that is the only copy of the old text, and the new-version
  flows compare against it.
- `work/` is the skill's working folder: it holds the latest version's work and is
  overwritten by the next one.

## 5. Bug reports

The Bug phase is not part of the RA -> TD order: it runs whenever the user reports a
failure, in the folder of the run it belongs to (the story or document under test).

- **Context for the skill:** the project's domain, modules, roles and platforms from
  `project-knowledge/project-overview.md` when it exists; the test case IDs from the
  run's latest `Test Cases/` workbook and the requirement IDs from its latest `Requirements Analysis/` package,
  for the References column (only IDs that exist there; none yet: the skill's
  placeholder); the decisions read for the run -
  a decision that makes the reported behaviour intended is named in the notes
  before the bug is written. Author and role, environment and build from the user
  (asked once per conversation).
- **Bug ID:** the next `BUG-NNN` after the highest in every run's `bugs/` in
  `QA Activities/` (and `qa-runs/`, §6) (one sequence per project, so two runs never share a number); it is
  given to the skill as the Bug ID (manual mode). A tracker ID the user gives later
  is added as a first line of the file, `Tracker ID: <id>`; the `BUG-NNN` never
  changes.
- **File:** `bugs/BUG-NNN <title>.md` - the report table and its notes. In the file
  name the title drops the characters Windows does not allow (`\ / : * ? " < > |`)
  and is cut to about 60 characters; the report keeps the full title.
- **Changes:** a correction is made in the file, with a line at its end
  `Changed <yyyy-mm-dd>: <what and why>`. When the title changes, the file is
  renamed to the new title (the `BUG-NNN` stays) and the bug list is updated.
- `qa-run.md` keeps a `Bugs` table: `| BUG-NNN | title | severity | observed | written | status |` -
  `observed` is the report's Date (the date the failure was seen; `?` while the report says `(specify date observed)`
  ), `written` the date the report was written, `status` Open or `Retest passed <date>`
  (`references/execution.md` §4).
- After a bug: show the report and its notes, the file path, and what needs
  confirming; there is no next phase to announce.

## 6. Runs made before 1.0.19

Runs made before 1.0.19 sit in `qa-runs/<scope>/`, with the phase folders `ra/` and `td/`.
They keep those names. In such a run, read every `Requirements Analysis/` and `Test Cases/` in
these instructions as its `ra/` and `td/` (the RA-to-TD copy of `work/`, the bug context, the
project-knowledge update of the RA):

- **Finding a run:** look for existing runs in both `QA Activities/` and `qa-runs/`
  (SKILL.md §1 step 3, the overlapping-scope and story-number checks, and a work item's
  folder `qa-runs/<prefix>-<N>/`, `references/tracker.md` §2).
- **Continuing one:** continue it where it is, with its old folder names - a new RA version
  goes to its `ra/`, a TD version to its `td/`, and its `qa-run.md` keeps its paths. It is
  never moved or renamed unless the user asks.
- **Bug IDs:** the next `BUG-NNN` counts every run's `bugs/` in both folders.
- **New runs** always use `QA Activities/<scope>/`, `Requirements Analysis/` and `Test Cases/`.
