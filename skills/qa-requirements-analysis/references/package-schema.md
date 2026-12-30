# Analysis Package Schema

The Analysis Package is one JSON object. Each tab of the workbook is a flat
list of row objects; list-valued fields are JSON arrays of strings. The
authoritative column order and enums live in `scripts/package_io.py`; this
file explains them. `assets/example-package.json` is a complete small example
— copy its shape.

## Top level

| Key | Type | Purpose |
|---|---|---|
| `meta` | object | `project_name` (required), `document_title`, `source_language`, `output_language` ("en"), `analysis_date`, `id_convention`, `non_testable_sections` [{`section`, `reason`}], `empty_tab_reasons` {package key: reason}, `uniform_field_justifications` {"collection.field": reason}, `images_reviewed` [{`image_id`, `content`, `outcome`}], `embedded_objects_reviewed` [{`object_id`, `content`, `outcome`}], `uncovered_statements` [{`source_ref`, `text`, `reason`}], `document_control` {`version`, `date`, `author`, `approval`, `status`, `notes`}, `unreferenced_fields` [column or table.column already checked], `analysis_passes` [{`check`, `what_compared`, `findings` []}] (objects, not sentences - E22), `assumptions_reviewed` [{`decision`, `rows` [], `finding`}] (every point the analysis settled itself, each naming an existing finding - E25; `[]` only when nothing was settled), `reviewed_warnings` [{`warning` ("W6"), `item` (the row ID or column the message names), `reason`}] (a warning checked and kept on purpose; it is no longer printed, and an entry matching nothing is W11), `status_overrides` {req_id: reason}, `scenario_status_overrides` {scenario_id or `<flow_id>#<step_no>`: reason} |
| `sources` | list | `source_id`, `file_name`, `type` (BRD / User Stories / FRS / SRS / Wireframe / Screenshot / Test Cases / Other), `authority_rank` (1 = highest), `notes` |
| `modules` | list | `module`, `entities` [], `description` |
| `actors` | list | `actor`, `description` |
| `stories` | list | `story_id`, `module`, `actor`, `user_story` - one per story or use case; `user_stories` is built from it and the AC rows (Compact package) |
| `requirements` … `risks` | list | The 12 collections below (11 tabs; `user_stories` is JSON only) |
| `existing_test_cases` | list | `tc_id`, `title`, `source_file`, `mapped_req_ids` [], `mapping_status`, `finding_refs` [] — `[]` when none provided |
| `test_design_context` | list | One object per behavior (JSON only, no tab); every Testable / Partially Testable requirement is in exactly one: `tdc_id`, `req_ids` [], `business_intent`, `preconditions` [], `positive_conditions` [], `negative_conditions` [], `boundary_conditions` [], `state_conditions` [], `role_conditions` [], `data_conditions` [], `dependency_conditions` [], `exception_conditions` [], `open_findings` [] — see `method-views.md` §9 |

## Tab collections (package key → sheet)

| Package key | Sheet | ID field |
|---|---|---|
| `requirements` | Requirement Analysis | `req_id` |
| `user_stories` | — (JSON only; each AC is a Requirement Analysis row) | `ac_id` (one row per atomic AC) |
| `business_rules` | Business Rules & Validations | `rule_id` |
| `permissions` | Roles & Permissions | role+module+operation |
| `workflows` | Workflows & States | `workflow_id` (+ `state`) |
| `entity_relationships` | Entity Relationships | `rel_id` |
| `dependencies` | Dependencies | `dep_id` |
| `test_scenarios` | Main Test Scenarios | `scenario_id` |
| `e2e_flows` | E2E Flow | `flow_id` + `step_no` (one row per step) |
| `coverage_gaps` | Coverage Gaps | `gap_id` (`GAP-NNN`) |
| `ambiguities` | Ambiguities | `amb_id` (`AMB-NNN`) |
| `risks` | Risk Areas | `risk_id` (`RSK-NN`) |

## Field notes

- `finding_refs` must point at existing `GAP-`/`AMB-` IDs.
- `related_req_ids`, `linked_rules`, `linked_acs`, `overlaps_with`,
  `covered_req_ids`, `req_refs`, `mapped_req_ids` must point at existing
  `req_id`s. Business-rule and AC IDs are req_ids too, because every AC and
  rule also has a row in `requirements`.
- `affected_items` should be req_ids, story IDs, scenario IDs or TC IDs;
  other values (entity names) produce a warning, which is acceptable when
  the finding is about the data model.
- `source_ref` is the source ID (`ACD-US-03`, `ACD-BR-07`) or a precise
  location for un-IDed items. Multiple refs: comma-separated.
- `original_text` keeps the source language verbatim — the whole sentence(s)
  the row comes from (E16); the workbook sets right-to-left reading order
  automatically for Arabic. How E16 matches: `structure.json` "statements"
  lists, per source ID, its sentences (a table row headed by the ID gives every
  cell of four or more words not under a metadata-only header, plus short cells
  under a content header, else its last cell; split at `. ? ! ؛`, at `<br>` and at
  line breaks; short fragments kept only when they look like a code or value,
  e.g. `GRP-OPS-EAST`). Each sentence, with `*` and `` ` `` removed and
  whitespace collapsed, must appear as a substring of the `original_text` of
  some row whose `source_ref`, `req_id`, `story_id` or AC prefix is that ID. Copy
  the source text exactly, `[^cN]` comment markers included; joining several
  sentences in one `original_text` is fine.
- `step_no` is an integer.
- Every finding - gap or ambiguity - carries a `clarification_question` (E2).
- `version_change` (optional, requirements): `Added`, `Changed`, `Removed` or `Restored` (a removed behavior the
  source brings back; it keeps `removed_in` as history) -
  set when a new version of the source is analyzed
  (`references/new-version.md`), and when a BA answer or project decision takes a
  requirement out or brings it back (`references/ba-answers.md` step 3: `removed_in` names
  the answer or decision, and the row needs no `version_update` entry); a Changed row also carries
  `previous_statement`, the previous statement word for word; a Removed row carries
  `removed_in`, the version that removed it, and keeps both in every later version. Every row marked by this version
  is listed in `meta.version_update.changes` (`req_id`, `change`, `note`) with
  `meta.version_update.previous` / `current` naming the two versions.
- `ba_answer` (optional, every finding): the BA's answer, typed by the team
  into the `BA Answer` column of the workbook. Leave it empty in a new
  analysis; the column is rendered empty so the team can fill it. When the
  workbook comes back with answers (SKILL.md, **BA answers**), each applied
  answer is recorded in `meta.answers_applied` as
  `{finding, outcome: Closed | Open, changed: [IDs], note}`; a requirement
  added from an answer has `source_type` "BA Answer". A Closed finding never
  blocks (E27); an answered finding still Open needs that note (E28).
- PDF pages that hold a table are listed in `structure.json` as `table_pages`;
  record each `image_id` (`SRC01-P23`) in `meta.images_reviewed` after reading
  the table from the page image (E26).
- Four fields are derived, not chosen: requirement `status` (from the types
  of its `blocking_findings`: Conflict → Conflict, any GAP or Inconsistency →
  Gap, Undefined → Undefined, Ambiguity / Undocumented Behavior / Assumption
  Candidate → Ambiguous, Editorial or a Closed finding → no effect; the worst
  wins, none → Clear), scenario and E2E step `status` (all covered rows NOT
  READY → Blocked, any NOT READY or PARTIALLY READY → Partially Blocked, else
  Ready) and risk `risk_level` (method-views.md §8). **Leave them out**: the
  scripts fill them in. Write one only to keep a different value, with a reason
  in `meta.status_overrides` / `meta.scenario_status_overrides`.
- Write each AC and each rule once — see "Compact package" below.

## Compact package (how to write it)

Writing the package is most of the cost of an analysis, so nothing that the
scripts can fill in is written by hand. `load_package` expands the compact
form before validating and rendering, and `--write-merged` writes the full
form, so the delivered JSON and workbook are complete.

| Write | The scripts fill in |
|---|---|
| `stories`: [{`story_id`, `module`, `actor`, `user_story`}], one per story or use case | every `user_stories` row: one per `requirements` row with `source_type` "Acceptance Criterion" (or carrying a `story_id`), with the story text, the AC statement, `original_text`, `status`, `finding_refs` and the row's `linked_rules` |
| a `rule` object on a `requirements` row: {`rule_type`, `fields`, `expected_outcome`, `linked_acs`, `overlaps_with`, `applies_to`} | the `business_rules` row with the same ID (`applies_to` defaults to the row's `operation`) |
| only the fields that carry information | `testability_note` "", `blocking_findings` / `finding_refs` / `related_req_ids` / `existing_tc_refs` [], `existing_tc_coverage` "N/A", `confidence` High on Explicit rows, `finding_refs` [] on the view tabs, and the derived fields above |

An AC row whose story ID is not the part before `-AC` carries `story_id`.
Rows written out in `user_stories` / `business_rules` are still accepted and
kept as written (E23 then checks they match).

For anything beyond a small document, build the package with a short Python
script rather than by hand: `sys.path.insert(0, "<skill-dir>/scripts")`,
then `from package_io import derive_requirement_status, derive_scenario_status,
derive_risk_level, load_package` gives the same rules the validator uses.
- Requirement `confidence`: Explicit rows are High; Derived rows are
  assessed, and Low needs a finding. `readiness` with `blocking_findings`
  (subset of `finding_refs`) — rules in `method-classify.md` §2. A finding in
  `finding_refs` but not in `blocking_findings` is a testability concern.
- A scope-level finding may list module names in `affected_items` instead of
  row IDs.
- `source_section` (optional on any row, not shown in the workbook): the
  section ID(s) from `work/structure.json` the row came from. Required in
  practice for documents without IDs, because validator E10 checks that
  every section with content is traced or listed in
  `meta.non_testable_sections`.
- Finding IDs in multi-fragment runs: allocate a block per module
  (`GAP-001`–`099` for module 1, `101`–`199` for module 2, `901`+ for
  cross-module findings).

## Controlled vocabularies (summary)

- requirement / story / rule / permission / workflow / dependency `status`:
  Clear, Ambiguous, Conflict, Gap, Undefined (a row that cannot be tested at
  all is readiness NOT READY, not a separate status)
- `basis`: Explicit, Derived (+ Recommended for scenarios only)
- `confidence`: High, Medium, Low
- `readiness`: READY, PARTIALLY READY, NOT READY
- `testability`: Testable, Partially Testable, Not Testable
- `qa_priority`, `likelihood`, `impact`: High, Medium, Low
- `severity`, `risk_level`: Critical, High, Medium, Low
- scenario / e2e `status`: Ready, Partially Blocked, Blocked; a scenario whose every
  requirement was removed: Removed (written, not derived; `new-version.md` step 2)
- `access`: Allowed, Denied, Conditional, Undefined
- `consistency`: Consistent, Mismatch, Missing in ERD, Missing in Data Dictionary, Missing in Conceptual Model, Not Verifiable
- `existing_tc_coverage`: Covered, Partially Covered, Not Covered, N/A
- `finding_type`: Ambiguity, Conflict, Inconsistency, Undefined, Editorial,
  Undocumented Behavior, Assumption Candidate
- requirement `source_type`: User Story, Acceptance Criterion, Business Rule,
  Data Dictionary, Metadata, Conceptual Model, ERD, Diagram (a workflow
  chart, BPMN or other drawing inside a document), Narrative, FRS/SRS,
  Wireframe, Existing Test Case, BA Answer (a requirement added from the
  BA's answer to a finding), Tracker Comment (behaviour stated only in a
  comment of a work item, C16)
- `req_type`: Functional, Validation, Permission, Data, Calculation,
  Integration, State, UI, Non-Functional, Constraint
- `rule_type`: Validation, Mandatory Field, Uniqueness, Date Constraint, State Constraint, Referential Integrity, Permission, Calculation, Filtering, System Constant, Default Value, Edit Restriction, Delete Restriction
- `scenario_type`: Positive, Negative, Boundary, Permission, State,
  Integration, Data Integrity, UI, Non-Functional
- `dep_type`: Internal Entity, Internal Module, External Module, External System, Reference Data, Configuration
- gap `category`: Missing Requirement, Missing Data Definition, Missing Negative Path, Missing Error Handling, Missing Non-Functional, Missing Permission Model, Dependency Gap, Untested Requirement, Orphan Test Case,
  Obsolete Test Case, Scope Gap
- finding `owner`: BA, Dev, QA, PO, Architect; finding `status`: Open, Closed
- `mapping_status`: Mapped, Partially Mapped, Orphan, Contradicts Source,
  Obsolete Candidate
- These lists are complete; `scripts/package_io.py` holds the same values for
  the validator and does not need to be read.

## Writing the package in fragments

Large documents do not fit comfortably in one file write. Write fragments
into a work directory — each fragment is a JSON object with any subset of
the top-level keys — and point the scripts at the directory:

```
work/pkg/00-meta.json          meta, sources, modules, actors
work/pkg/10-periods.json       stories, requirements, permissions, ... for one module
work/pkg/11-calendar.json      ... next module
work/pkg/90-cross.json         entity_relationships, dependencies, e2e_flows, risks, cross-module findings
```

Fragments are merged in filename order: lists are concatenated, objects
updated. IDs must stay unique across fragments (the validator checks). Run
`validate_package.py work/pkg --write-merged "<name> - Analysis Package.json"`
to produce the single deliverable file.

## Validator codes (what each one means)

Errors mean
something real: a source ID that never made it into the package (E9), a
section of an un-numbered document that nothing traces to (E10), a flagged
item with no explanation (E7), a requirement no scenario covers (E8), a
readiness that contradicts the findings (E12), a finding and a requirement
that disagree (E13), a sentence of an AC paragraph that reached no row
(E16), an embedded image nobody looked at (E17), a status that contradicts the
findings blocking it (E18), a scenario status that contradicts the readiness
of its own requirements (E19), a missing document-control record (E20), an
embedded file nobody opened (E21), an analysis pass written as prose (E22),
an AC or rule row that disagrees with its own requirement row (E23), a risk
level off the Likelihood × Impact matrix (E24), a settled point with no
finding (E25), a PDF table page nobody viewed (E26), a Closed finding still
blocking a requirement or left in a context's open questions (E27), a BA
answer neither applied nor recorded (E28), a row still flagged after all its
findings closed (E29), a version change not recorded in both the row and
`meta.version_update` (a removal of an earlier version - its `removed_in` -
is history and not listed), a Changed row without its previous statement, or a
Removed row still tested or without `removed_in` (E30), and - with `--previous` - a previous
requirement dropped, a new one not marked Added, a statement changed
without Changed, a removal undone or its `removed_in` changed, or a new removal
whose `removed_in` is not this version (E31), a Partially / Not Testable
requirement without its `testability_note` or an Ambiguity / Conflict without
its `interpretations` (E32). `build_workbook.py` refuses a package that fails
the validator (`--force` renders it anyway, for inspection only). The merged package is written only once there are no
errors. Warnings worth acting on: a mandatory column no row mentions
(W7), a conflict written into a test-design condition instead of a finding
(W8), almost every row claiming basis Explicit (W9), and a scenario citing a
finding none of its requirements reference (W10), many AC rows that copy a source section label
("Exception:", "Screen field:") instead of stating a behavior - a document split line by line
(W13); one behavior is one row (method-decompose.md §1.1). Review warnings and fix the ones that are real —
especially W5 (a column with one value on every row). A warning you checked and
keep on purpose (a W6 concern that really does not block) goes in
`meta.reviewed_warnings` with its reason and stops being printed.
