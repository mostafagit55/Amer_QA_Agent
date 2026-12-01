# Analysis Method - Step 3 - turning sources into atomic requirements.

Read this file for that step only. Section numbers (§) match the references in SKILL.md and the other method files.

## 1. Decomposition

The Requirement Analysis tab is the master inventory. Every testable
statement in the sources gets exactly one row there; the other tabs are views
over it. The downstream test-case generator traces tests to these rows, so a
statement that never becomes a row is a statement that never gets tested.

### 1.1 Acceptance criteria → atomic ACs
BRDs often pack a whole AC list into one paragraph. Split it into one row per
independently verifiable condition.

- ID: `<StoryID>-AC<NN>` numbered in order of appearance (`ACD-US-03-AC01`,
  `ACD-US-03-AC02`, …). Two digits, zero-padded.
- Split test: "Could this condition pass while its neighbour fails?" If yes,
  they are separate ACs.
- Keep a condition together with its own exception or example
  ("code is auto-generated as max+1, e.g. 2026 → 2027" is one AC).
- **One behavior, one row.** A use case often states the same behavior in
  several places — a business rule, a flow step, an exception, a
  precondition, an NFR or logging line. Where those statements have no ID of
  their own (they are all parts of one use case), write the behavior once: the row's statement is
  the whole behavior (who, what, the outcome and its message), and its
  `original_text` holds every source sentence that states it. "Only Admin or
  Planner may create or delete" (a rule line of the use case), "Unauthorized user attempts
  modification → 'Access restricted.'" (exception) and "Role-based access
  control enforcement" (NFR) are one row. A part that adds something — a
  message, a condition, an order — goes into that row, not into a new one.
  Different behaviors stay apart even when they look alike: "mandatory" and
  "numeric" are two rows; two statements that disagree are a Conflict
  finding, never a merge. Statements that carry their own source IDs (a
  `BR-04` and an AC) keep their own rows — an ID is a traceability anchor —
  and a pure restatement between them is linked in `overlaps_with` /
  `related_req_ids` (C2). Do not split a document mechanically, one row per
  line or per section: when many rows start with the source's section label
  ("Exception:", "Precondition:", "Screen field:"), the validator warns (W13).
- **Screen-field tables.** A field gets its own row only when it carries a
  rule of its own (mandatory, read-only, a value list, a default, a format, a
  fill from another record). A field with none is listed in the `fields` of
  the behavior row that uses it ("create a product profile"), not as a row.
- `original_text` holds the whole source sentence (or sentences) the atom
  comes from — not the whole paragraph, and not a clipped half-sentence. When
  one sentence yields several atoms, each carries that full sentence. The
  validator (E16) checks that every sentence of every ID's defining text
  reaches at least one row this way, which is what proves no sentence of a
  long AC paragraph was dropped. "Defining text" depends on how the source
  writes IDs: an ID in a table row is defined by that row - every cell of four or
  more words, unless its header is metadata alone (Owner, Status, Due Date), plus
  a short cell whose header names content (Risk, Description, Impact, Mitigation,
  Expected...) and no metadata; never a rating (High) or a placeholder (TBD); a
  row with none of these, its last cell; an ID that heads a
  section (`### US01: TFR Creation`) is defined by the whole section body, so
  its Acceptance Criteria and Additional Information lines all have to land
  somewhere. A sentence that genuinely yields no
  requirement (a heading-like phrase, a note restated elsewhere) goes in
  `meta.uncovered_statements` with a reason.
- Write each atomic AC once, as a `requirements` row with
  `source_type = Acceptance Criterion`; write the story itself once in
  `stories` (`story_id`, `module`, `actor`, `user_story`). The scripts build
  `user_stories` (JSON only) from the two, so the AC row and its copy can
  never disagree; in the workbook the AC is its Requirement Analysis row. Put `linked_rules` on the AC row when it has any.
- When the story sentence itself carries a capability that no AC restates
  ("As a branch officer, I want to record a disbursement date"), add it as an
  `RA-<NNN>` requirement with `source_ref` = the story ID and
  `source_type = User Story`. Otherwise the core action has no row and
  nothing traces the happy path.

### 1.1a Use cases
A use-case table (`Use Case ID | UC001`, then Description, Preconditions,
Main Flow, Validation, Notes, Postconditions rows) is a story: its ID is the
story ID, the use-case name and description go in `stories`, and its
Preconditions, Main Flow, Alternative Flows, Validation, Notes and
Postconditions rows become its ACs, `UC001-AC01`, `UC001-AC02`… in order of
appearance, Preconditions first: one AC per behavior (§1.1), so a flow step,
an exception and a validation that state the same behavior are one AC with
all their sentences in its `original_text`. The description row is the capability
row of the bullet above (`RA-<NNN>`, `source_type = User Story`). E16 checks
that every one of those sentences reaches some AC's `original_text`, so a
list inside a cell (group names, drop-down values) must reach one too.

### 1.2 Business rules
Keep the source rule ID verbatim. Rules are usually atomic already. If a rule
is genuinely compound (two independent conditions), split with a letter
suffix (`ACD-BR-10-A`, `ACD-BR-10-B`) and keep the original ID in
`source_ref`. Write each rule once, as a `requirements` row carrying a
`rule` object (`rule_type`, `fields`, `expected_outcome`, `linked_acs`,
`overlaps_with`); the scripts build the Business Rules tab from it. A
data-dictionary constraint or any other row that is a rule gets a `rule`
object the same way.

### 1.3 Items without a source ID
Mint `RA-<NNN>` (package-wide sequence) and set `source_ref` to a precise
location, e.g. `Data Dictionary: Acd_Academic_Periods.Period_Code`.
`basis` is `Derived` when the statement is implied (e.g. "Required = Yes"
implies a mandatory-field validation), `Explicit` when the text states it.

Harvest these from:
- **Data dictionary**: Required=Yes → mandatory field; Unique → uniqueness;
  default values; list/reference sources; auto-generation or formatting rules
  written in descriptions. Skip pure structure (a PK column) unless it has
  observable behavior. Only create a row when a rule does not already state
  the same thing — otherwise add the column to that rule's `fields`.
- **Metadata / seed tables**: the fixed values are test data and system
  constants. One row per table stating the seeded values; a value marked
  "TBD / to be determined" is an Undefined finding.
- **Narrative sections** (purpose, responsibilities, inputs/outputs, users,
  related modules): scope, actors and dependencies. A responsibility that no
  story or rule implements is a Scope Gap.
- **FRS/SRS**: same treatment as the BRD; keep their own IDs.
- **Wireframes / screenshots**: UI facts (field present, label, control type,
  mandatory marker, buttons). `source_type = Wireframe`. They illustrate; they
  do not create business behavior (see authority rules in SKILL.md).

### 1.4 Stories without IDs
Keep a tracker key if one exists; otherwise mint `US-<NN>` in order of
appearance and atomize ACs as `US-<NN>-AC<NN>`. Record the minting rule in
`meta.id_convention` so the generator and the team read the IDs the same way.

### 1.5 Translation
Output is English. Translate meaning, not word order; keep entity, table and
column names exactly as written. Keep the original-language fragment in
`original_text`. When a phrase is ambiguous in the source language, do not
pick a meaning in translation — translate literally, and log an Ambiguity.
