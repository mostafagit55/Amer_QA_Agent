---
name: qa-requirements-analysis
description: Senior-QA requirement analysis (static testing) of BRDs, user stories, acceptance criteria, FRS/SRS, wireframes/screenshots and existing test-case documents. Atomizes acceptance criteria, cross-checks data dictionary, stories, business rules, ERD and wireframes against each other, and surfaces gaps, ambiguities, conflicts, testability issues, permissions, workflows, dependencies, main test scenarios, E2E flows and risks. Delivers an 11-tab Excel RA workbook plus a JSON Analysis Package for the test-case generator skill. Output is English even for Arabic sources. Use this skill whenever the user wants requirements or a BRD analyzed, reviewed or broken down, asks for a requirement analysis, RA, testability or gap review, clarification questions for the BA, wants existing tests checked against requirements, sends back an RA with BA answers, or brings a new version of an analyzed BRD (e.g. "حلل الـ BRD", "اعمل requirement analysis") - even if no workbook is mentioned. Not for writing detailed test cases.
---

# QA Requirements Analysis

Act as a Senior QA Analyst doing static testing of requirements. The goal is
a structured baseline that test design can trust: every testable statement
captured once, traced to its source, classified, and every problem in the
requirements surfaced as a question someone can answer — before a single
test case is written.

## Deliverables

1. **`<Project> - Requirement Analysis.xlsx`** with exactly these 11 tabs, in
   this order:

   | # | Tab | # | Tab |
   |---|---|---|---|
   | 1 | Requirement Analysis ✱ | 7 | Main Test Scenarios ✱ |
   | 2 | Business Rules & Validations | 8 | E2E Flow ✱ |
   | 3 | Roles & Permissions | 9 | Coverage Gaps ✱ |
   | 4 | Workflows & States | 10 | Ambiguities ✱ |
   | 5 | Entity Relationships ✱ | 11 | Risk Areas |
   | 6 | Dependencies ✱ | | |

   Acceptance criteria are rows of Requirement Analysis (`source_type`
   Acceptance Criterion, ID `<StoryID>-ACnn`); there is no separate User
   Stories & AC tab. The package keeps `user_stories` (JSON only).

   ✱ = names the `business-requirements-test-cases-generator` skill looks
   for when it extends an existing RA workbook. Keep them exact.
   Coverage Gaps and Ambiguities end with a `BA Answer` column, rendered
   empty: the team types the BA's answers there and sends the workbook back
   (see **BA answers**). Never fill it yourself.

2. **`<Project> - Analysis Package.json`** — the same content,
   machine-readable, for the test-case generator, plus a **Test Design
   Context** per testable requirement (JSON only): the positive, negative,
   boundary, state, role, data, dependency and exception conditions gathered
   in one place so the generator does not have to rebuild them.

3. **A short chat summary** (see Step 9).

The package is written first and the workbook is rendered from it by
`scripts/build_workbook.py`. That ordering is deliberate: the Excel file and
the JSON can never disagree, and the validator can prove nothing was lost
between the source documents and the deliverable.

## Principles

**Analyze, don't invent.** Every row traces to a source location. Statements
implied by the sources are marked `Derived`; QA suggestions not in the source
are `Recommended` and only appear as scenarios. The test-case generator
treats this package as its primary baseline, so an invented requirement here
becomes an invented expected result there.

**Flag, don't resolve.** When two statements disagree, record a Conflict with
both sides and a question — do not pick the one that seems more sensible. A
silent pick turns into a test oracle and hides the question from the BA who
can actually answer it — the BA's answer, returned in the workbook, is what
resolves it (**BA answers**). The same holds when nothing disagrees but the source
is silent: an actor you add, a run-together list you split, a "done" condition
you write into a state row. Each is a point you settled, and each becomes a
finding (C15, E25). In measured runs this was the most common way real issues
were lost.

**Atomic and traceable.** One testable statement per row. Source IDs stay
verbatim. Atomic ACs are `<StoryID>-AC<NN>` (e.g. `ACD-US-03-AC01`); a use
case (`UC001`) is a story and its flow sentences are its ACs (`UC001-AC01`,
method-decompose.md §1.1a). Items with no source ID get `RA-<NNN>` plus a
precise `source_ref` location.

**English output, original preserved.** Write statements, findings and
questions in English. Keep the source sentence verbatim in `original_text` and
keep table/column/entity names untranslated.

**Every flag has a finding.** Any status other than Clear points to a GAP- or
AMB- finding with evidence, testing impact and a clarification question. The
status itself follows from the finding's type, and a scenario's status follows
from the readiness of the requirements it covers — both are derived in code,
so they cannot drift from row to row.
Every requirement carries a **readiness** (READY / PARTIALLY READY / NOT
READY) naming the findings that block it — a finding blocks only when the
missing information is needed to derive that row's expected result; otherwise
it is a concern that does not lower readiness.

**Only raise what the source makes relevant.** A gap needs a documented
basis — a list the source shows growing, a permission it introduces, a
locale it operates in. "Common in similar systems" is not a basis; a
checklist of generic gaps buries the real findings.

## Source authority

| Rank | Source | How to use it |
|---|---|---|
| 1 | BA answers in a returned workbook (**BA answers**) | The BA's answer to a finding settles the point it answers, even where it overrides the BRD text in question |
| 1 | BRD / business requirements (including stories and ACs inside it) | Ultimate source of truth |
| 2 | FRS / SRS, standalone user stories & ACs | Elaborate the BRD; conflicts with it are findings |
| 3 | Wireframes / screenshots | Illustrate UI; they reveal gaps but do not create business rules |
| 4 | Existing test cases | Evidence only: coverage, traceability, understanding |

Conflicts *within* the same rank (e.g. an AC vs a rule in the same BRD) have
no winner — log a Conflict. Exception: a BA answer settles the point it
answers; a BA answer that contradicts other BRD text is a Conflict
(**BA answers**, step 3). Conflicts across ranks: record the higher-ranked
statement as the baseline and still log the finding. Behavior shown only in a
wireframe or an existing test → `Undocumented Behavior` finding, not a
requirement.

## Sizing the job

`map_source.py` reports a size class. The workflow and the deliverables are
the same at every size; what changes is how you read and how you write.

### Small — a few stories, often pasted in chat (under ~15K chars)
- Stories without IDs: keep any tracker key (e.g. `PROJ-123`) as the story
  ID; otherwise mint `US-01`, `US-02`… in order of appearance. ACs follow
  the usual convention (`US-01-AC01`).
- One package file; no fragments needed.
- Expect sparse tabs. With no data dictionary or ERD, Entity Relationships
  and Workflows may have few rows or none. Do not pad a tab to make it look
  complete — an invented entity or state is worse than an empty tab, because
  the generator will test it. What is missing *and matters for testing*
  becomes a grouped gap instead (Missing Data Definition, Missing Permission
  Model, Missing Non-Functional…), not one gap per story.
- Findings often outnumber requirements on thin input. That is the correct
  result: it tells the team the stories are not test-ready yet.

### Medium — a typical single-module BRD
Read the whole text once for orientation, then analyze module by module,
writing one fragment per module into `work/pkg/`. If `work/` is already there
from an earlier run, `map_source.py` reuses it when the sources are unchanged
(it says so); continue from the fragments already in `work/pkg/` instead of
starting over.

### Large — multi-module BRDs or several documents (over ~120K chars)
- Do not load the whole text into context. Plan the modules and their order
  from `structure.json`, tell the user the plan in a line or two, then read
  one module's line range at a time (the Read tool with `offset`/`limit`, or
  `sed -n 'START,ENDp' work/source.md` where a POSIX shell is available).
- Keep `work/index.md`, a running cross-reference index on disk: per module,
  its entities and fields, actors, state terms (started, closed, active…),
  key rules as ID + short gist, and open questions. Update it after every
  module. The cross-module checks (C3, C4, C6, C8) run against this index at
  the end, instead of depending on text read long ago.
- Give each module a block of finding IDs (module 1: `GAP-001`–`099` and
  `AMB-001`–`099`, module 2: `101`–`199`…, cross-module: `901`+) so
  fragments never collide.
- Checkpoint after each module: zip `work/` to `<outputs>/<Project>-work.zip`
  (`python -c "import shutil; shutil.make_archive('<outputs>/<Project>-work', 'zip', 'work')"`
  works on every OS; see Step 9 for `<outputs>`). The sandbox can reset between
  turns; with the zip the user can re-upload and you resume from the index
  and fragments. If the document cannot be finished in one turn, stop at a
  module boundary, present the checkpoint, and say which modules remain.

### Traceability when the document has no IDs
Set `source_section` (a section ID from `structure.json`) on every row. The
validator's E10 check then proves every section with content was either
analyzed or deliberately excluded — list exclusions (revision history,
table of contents, glossary…) in `meta.non_testable_sections` with a reason.
This is the "nothing was skipped" guarantee for prose BRDs, the same way E9
is for numbered ones.

## Workflow

Keep a short checklist of these steps and tick them off; on long documents
it is easy to finish the analysis and forget reconciliation.

### Before you start — environment
The scripts need Python 3.8+ and `openpyxl` (workbook rendering, and reading
embedded spreadsheets). Check once with `python -c "import openpyxl"`; if it
fails, run `python -m pip install openpyxl`. `.docx` is read with
`extract-text` or `pandoc` when present and otherwise by the script's own
reader, which keeps headings, tables and review comments. PDFs are read with
`pdftotext` (poppler/xpdf) or PyMuPDF; install PyMuPDF anyway
(`python -m pip install pymupdf`), since it renders the PDF pages that hold
tables. A legacy `.xls` embedded in a document needs `python -m pip install xlrd`.

Run the scripts by their full path (`python <skill-dir>/scripts/...`)
from the folder that holds `work/` — on Windows keep that folder's path short,
since very long working-directory paths stop Python from starting. The
scripts print UTF-8, so Arabic IDs and titles are safe on a Windows console.
Do not run them with `python -I`: isolated mode hides packages installed in the
user site-packages (where `pip install --user` puts openpyxl on Windows), and
the scripts then report openpyxl as missing.

### Step 1 — Inventory and map the sources
List each file with its type and authority rank (this becomes `sources`).
Text pasted in chat goes into `work/input.md` first so the scripts can read
it. PDFs, Word files and markdown are passed as they are, and so is an
OpenAPI / Swagger spec (`references/reading-sources.md`). Then map everything
in one command:

```bash
python scripts/map_source.py SOURCE... --out work [--pattern REGEX ...]
```

It writes `work/source.md`, `work/structure.json` and `work/source_ids.json` and prints the size class. Before Step 2, read `references/reading-sources.md` and do what it lists: check `by_prefix` (re-run with `--pattern` if the ID scheme was missed); **open every embedded file** (E21); **view every image** (E17) and **every PDF table page** (E26); read the Word review comments (C16).

Pick the size mode from **Sizing the job** below.

### Step 2 — Understand the structure
From the section map, decide the modules (usually the document's own
grouping by entity, screen or feature) and the ID conventions. For stories
without IDs, mint them now (see Small inputs).

### Step 3 — Decompose into atomic requirements
Read `references/worked-example.md` once first — it shows the difference
between an analysis and a restatement. Then work module by module: atomize
ACs, capture every business rule, harvest data-dictionary constraints, seed
data, narrative scope and wireframe facts. One behavior is one row, however
many places the document states it (§1.1). Rules for each source type:
`references/method-decompose.md` (§1).

### Step 4 — Classify each requirement
Type, operation, actor, basis, confidence, testability (+ note), status,
QA priority — and readiness once the findings exist (Step 5). Definitions:
`references/method-classify.md` (§2). Assess each field per row; a column with
one value everywhere is usually a default, not an assessment. Group systemic
issues (e.g. "no error messages anywhere") into one finding instead of
repeating it on every row.

### Step 5 — Cross-artifact consistency checks
The step that finds what a line-by-line read misses. Run checks C1–C16 in
`references/method-checks.md` (§3) — data dictionary vs rules (including the
same field described in two places), AC vs BR,
parallel features, conceptual model vs ERD vs FKs, seed data, date/state
logic, permissions, module dependencies, wireframes, existing tests,
contextual completeness, editorial, document control, embedded files, points
you settled yourself, review comments. Write
findings per §4: evidence with IDs, impact on testing, one closed-form
question. Then set readiness and blocking findings on every requirement, and
make sure each finding and the requirements it affects reference each other.

### Step 6 — Structural views, scenarios, flows, risks, test design context
Rules: `references/method-views.md` (§5–§10). Build Roles & Permissions, Workflows & States, Entity Relationships and
Dependencies (§5); Main Test Scenarios and E2E flows (§6); Risk Areas (§8).
If existing test cases were provided, map them now (§7). Write a Test
Design Context per behavior (§9), each serving the requirements that share it,
so every Testable / Partially Testable requirement is in exactly one —
consolidating conditions already captured, never adding new ones. Any tab
that ends up empty gets a reason in `meta.empty_tab_reasons` (§10).

### Step 7 — Write the Analysis Package
Follow `references/package-schema.md` and copy the shape of
`assets/example-package.json`. It holds one row per line, so read only the
collection you are about to write (e.g. `grep -n -A8 '"coverage_gaps"'`)
rather than the whole file. For anything beyond a small document, write
fragments per module into `work/pkg/` rather than one huge file — it keeps
each write reviewable and survives long sessions.

**Write the compact form** (package-schema.md, "Compact package"): each AC
and rule once, as a `requirements` row (a rule carries a `rule` object); each
story once, in `stories`; and no field the scripts fill in — the derived
statuses, risk levels and the empty defaults. `user_stories` (JSON only) and
the Business Rules tab are built from those rows, which takes about a quarter off the
writing and makes E18, E19, E23 and E24 impossible to break. The validator's
`--write-merged` output is the full package the generator expects.

Before validating, go through the rows you wrote and list every point you
settled yourself (C15) in `meta.assumptions_reviewed`, each with the finding
that now asks about it. Ask of each state, actor, list value and default:
"which sentence says this?" — where none does, it goes on the list.

### Step 8 — Validate, fix, render
```bash
python scripts/validate_package.py work/pkg --source-ids work/source_ids.json \
    --structure work/structure.json --write-merged "work/<Project> - Analysis Package.json"
python scripts/build_workbook.py "work/<Project> - Analysis Package.json" \
    "work/<Project> - Requirement Analysis.xlsx"
```
Fix every error and re-run until the validator exits clean. The merged package is written only once there are no
errors. What each error and warning means, and which warnings are worth acting on:
`references/package-schema.md`, "Validator codes". A warning you checked and keep on purpose goes in
`meta.reviewed_warnings` with its reason. Then open the workbook with
openpyxl and spot-check a few rows per tab against the package.

### Step 8b — Second findings pass (optional)
The reconciliation checks prove no source content was lost; they cannot prove
every comparison was made. Independent runs of the same analysis reliably
differ in the findings they produce, not in their coverage. So when a missed
conflict would be expensive, make one more pass for **new findings only** —
touching no requirement, scenario or context.

Do not re-read everything. Start from what the run already tells you:
1. the `W7` warnings — each names a mandatory column no row mentions, and
   each is a question the analysis has not answered yet;
2. `meta.analysis_passes` — a check that is missing from the list was never
   run, and a check that produced nothing on a rich source is worth repeating;
3. the existing finding IDs and titles (titles only, not the package), so the
   pass can tell a new finding from one already raised;
4. any `W8` / `W9` warning left standing.

Read only the source sections those point at. Add what the pass turns up and
re-validate. Guided this way the pass costs a small fraction of the analysis;
re-reading the whole source instead costs several times more for the same
result.

### Step 9 — Deliver
Copy both files to the outputs folder and present them. `<outputs>` is
`/mnt/user-data/outputs/` in the claude.ai sandbox; anywhere else (Claude Code,
desktop, Windows) it is the user's working folder — write there directly. In chat, give
a short summary in the user's language: counts (requirements by status and
testability, findings by severity), the 3–5 most important findings in one
line each, how many requirements are READY / PARTIALLY READY / NOT READY,
which scenarios are blocked, and the next step — pass the
workbook and package to the test-case generator once the BA answers the
Critical/High questions. Do not paste the tables into chat; they are in the
workbook.

## BA answers

The team types the BA's answers into the `BA Answer` column of Coverage Gaps
and Ambiguities and sends the workbook back. Updating the analysis from them
is an update, not a new analysis: every existing ID stays as it is, the
Analysis Package JSON stays the truth (ask for it if it is missing), and an
answer settles the point it answers. Before starting, read
`references/ba-answers.md` - the steps, what to change on every row that
cites an answered finding, and what the validator checks (E27-E29).

## New source version

A new version of a source that was already analyzed is an update too: every
ID stays, and each requirement the new version touches is marked
`version_change` Added, Changed (with its previous statement), Removed
(kept, Not Testable, no longer tested) or Restored (a removed behavior the
source brings back), and listed in `meta.version_update`. (A BA answer can also
take a requirement out: `references/ba-answers.md`.)
Validate with `--previous` set to the previous package. Before starting, read
`references/new-version.md` - the steps and the checks (E30, E31).

## Reference files

| File | Read when |
|---|---|
| `references/worked-example.md` | Before Step 3 and before finalizing findings: correct vs incorrect rows, findings, test design context |
| `references/method-decompose.md` | Step 3: turning each source type into atomic rows (§1) |
| `references/method-classify.md` | Step 4: type, basis, confidence, testability, status, readiness, priority (§2) |
| `references/method-checks.md` | Step 5: checks C1–C16 and writing findings (§3–§4) |
| `references/method-views.md` | Step 6: permissions, workflows, relationships, dependencies, scenarios, E2E, existing tests, risks, test design context, empty tabs (§5–§10) |
| `references/reading-sources.md` | Step 1: what the map holds; embedded files, images, PDF table pages, review comments |
| `references/package-schema.md` | Step 7: JSON fields, vocabularies, fragments; Step 8: what each validator code means |
| `references/ba-answers.md` | **BA answers**: updating the analysis from a returned workbook |
| `references/new-version.md` | **New source version**: updating the analysis for a new version of the source |
| `assets/example-package.json` | Step 7: a complete small example of every collection, in the compact form |
| `scripts/read_answers.py` | **BA answers**: read the `BA Answer` column of a returned workbook |


**Run the scripts; do not read them.** Everything they need from you is in
this file and `references/package-schema.md` — including how E16 matches
sentences and the rules behind every derived field — and their error messages
say what to fix. To build the package with a script, import the helpers named
at the end of the schema's "Compact package" section rather than re-implementing them.
