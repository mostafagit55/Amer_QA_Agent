# Changelog

## v6.8

- C7: when the source shows that a user can belong to more than one group or
  hold more than one role, two of those groups differ on the same action or
  data, and the source does not say how their permissions combine - one
  question for the whole permission model (a new `Undefined` finding, or
  added to a finding that already covers the permission model). Without that
  membership basis, a difference between roles alone raises nothing (C11): a
  first draft triggered on any role difference and fired on all four test
  packages (BRD A - fiber service requests, SRS B - manufacturing, BRD C, BRD D).
- With the membership basis it fires on BRD A, BRD C and BRD D (each
  names IAM user / group management: RA-055, RA-025, RA-042) and not on SRS B.
  Assigning a role to a user alone is not a membership basis; a Conditional
  grant counts as granted.

## v6.7

- One behavior, one row (method-decompose.md §1.1, SKILL.md Step 3): a
  behavior a use case states as a rule, a flow step, an exception and an NFR
  (statements without IDs of their own) is one row with every source
  sentence in its `original_text`; statements with their own source IDs keep
  their rows and are linked (C2); a screen field gets a row only with its own
  rule. §1.1a no longer says every sentence of a use case is an AC - that
  wording drove the SRS B rerun's line-by-line split (375 -> 1,253
  requirements, one role rule written three times, 308 screen-field rows,
  same findings as before).
- Validator W13: when 10 or more AC rows and at least 10% of them start with
  a source section label, the document looks split line by line. On real
  packages only the SRS B rerun warns (52%); the earlier SRS B, BRD A, BRD C and
  BRD D packages do not. A per-pair similarity warning was tried
  and dropped: most of its pairs were different behaviors with similar words.
- E16 now reads every ID in a comma- or semicolon-separated `source_ref`.

## v6.6

- Details moved out of SKILL.md into references (owner rule, 2026-11-10):
  SKILL.md keeps each rule in a line or two and points to the detail.
  Step 1 reading details -> `references/reading-sources.md`; what each
  validator code means -> `references/package-schema.md` "Validator codes";
  the BA answers update -> `references/ba-answers.md`. Moved verbatim; a
  sentence-level check found nothing lost. SKILL.md 28K -> 21K characters.

## v6.5

- C11: the grouped question about value lists also asks about deactivate /
  reactivate and deleting a value in use, matching the test-case generator's
  list maintenance tests.

## v6.4

- The workbook has 11 tabs: the User Stories & AC tab is no longer rendered.
  Every AC was already a Requirement Analysis row with the same ID, text,
  original text, status and findings (on BRD A 92 of 92), and its one extra
  column, Linked Business Rules, was empty. The package keeps `user_stories`
  and the validator checks it as before; the test-case generator never read
  the tab.

## v6.3

**BA answers**
- Coverage Gaps and Ambiguities end with an empty `BA Answer` column; the team
  types the BA's answers there and returns the workbook.
- `scripts/read_answers.py` reads the column (pending answers such as "TBD"
  or "?" are flagged; answers without an ID are kept and warned about). The
  same script ships with the test-case generator.
- SKILL.md **BA answers**: an update, not a new analysis - IDs never change;
  an answer closes its finding and unblocks its requirements, adds a
  requirement (`source_type` "BA Answer"), or leaves the finding open with a
  reason; every answer is recorded in `meta.answers_applied`.
- Validator: E27 (a Closed finding still blocking a requirement or left in a
  context's open_findings), E28 (an answer not recorded in answers_applied,
  an Open one without a note, an entry whose outcome differs from the
  finding), E29 (a permission / workflow / dependency row still flagged
  after all its findings closed), W12 (closed on a "TBD"); E23 now also
  compares the AC / rule copy's text with its requirement; a Closed Conflict
  no longer forces its requirements to status Conflict (E13).
- Source authority: the BA's answer (rank 1) settles the point it answers.
  Description shortened to stay under the 1024-character limit.

## v6.2

- C11 (`references/method-checks.md`): value lists kept on records (reasons,
  types, stores; not status lists) whose maintenance the source leaves open
  get one grouped `Undefined` finding: fixed or maintained, by whom, and what
  existing records show after a value is renamed or removed. Feeds the test-case
  generator's list-maintenance tests.

## v6.1

Driven by the first v6 run on BRD A (fiber service requests; 21 of the 22 original golden findings,
26 of 30 in all) and the running agent's own feedback.

**Writing cost**
- Compact package: each AC and rule is written once, as a `requirements` row
  (rules carry a `rule` object), and each story once in `stories`; the User
  Stories and Business Rules tabs are built from them. Empty defaults and the
  derived fields (requirement / scenario / E2E status, risk level) are filled
  in by the scripts. On the v6 BRD A package this is 26% less to write, 30% on
  BRD C, with no difference after expansion. Fully written packages still load.
- `--write-merged` still writes the full package, so the generator's input
  is unchanged.

**Reading cost**
- package-schema.md now states how E16 matches sentences and the rule behind
  each derived field, and names the `package_io` helpers to import when a
  script builds the package, so the agent no longer reads the scripts.

**Analysis**
- Short list items that look like codes or values (`GRP-OPS-EAST`, 12
  characters) were dropped from the E16 statements; they are traced now. On
  the five fixture BRDs this adds 4 statements (all real) and removes none.
- Embedded workbook dumps start with a profile: key-like columns with their
  repeated values, and the rows each fill colour marks (C14).
- Use cases have a written convention (method-decompose.md §1.1a).
- `source_type` "Diagram" for workflow charts and other drawings.

**Workflow**
- `map_source.py` reuses an existing `work/` mapping of the same sources
  (`--force` maps again), so an interrupted medium run resumes from its
  fragments.
- `meta.reviewed_warnings` records warnings checked and kept on purpose; they
  stop being printed, and a stale entry is W11.
- SKILL.md warns against `python -I`, which hides user-installed openpyxl.

## v6

Driven by a scored evaluation of v5 on five real BRDs: 18 of 22 golden
findings on BRD A and 18 of 19 on BRD C. Three of the five misses were points
that v5 settled silently instead of raising.

**Analysis behaviour**
- C15 "Points you settled yourself": an added actor, a split list, an assumed
  completion condition or default each becomes a finding, recorded in
  `meta.assumptions_reviewed` (validator E25).
- C1 now compares the same field across every table that describes it (type,
  control, optionality, values).
- C16 "Review comments": answered questions and agreed changes that exist only
  in Word comments become findings.
- Embedded workbooks are read from a `.md` dump that shows cell colours, since
  some documents mark meaning by colour alone.
- PDF tables are read from rendered page images (E26), because the text layer
  misaligns their columns.
- Coverage gaps carry a `clarification_question`, like ambiguities.

**Reading cost**
- The method is split into one file per step (`method-decompose`, `-classify`,
  `-checks`, `-views`); section numbers are unchanged.
- The scripts are run, not read: SKILL.md says so, and every enum value is now
  listed in `package-schema.md`.
- `example-package.json` holds one row per line (same content, ~18% smaller)
  so a single collection can be read on its own.

**Scripts**
- `.docx` is read without pandoc / extract-text (Windows), keeping headings,
  tables, list items and review comments.
- Embedded workbook extraction no longer fails on Windows (file lock).
- Legacy `.xls` embeddings are read with xlrd; OLE packages have their payload
  extracted.
- Use-case tables written as key/value rows now define their ID, so E16 checks
  their sentences.
- Access matrices (`Text (R/W)-M` per role) feed the mandatory-field check W7,
  and W7 matches whole field names only.
- Document control is found in a revision history below the first 40 lines.
- Fragments merge `meta` deeply, so per-module `analysis_passes`,
  `images_reviewed` and `empty_tab_reasons` are no longer lost.
- `--write-merged` writes nothing while errors remain.
- Closed findings no longer block a requirement's status; risk level is
  checked against the Likelihood × Impact matrix (E24).

## v6.9 - New source version (owner decision 2026-11-15)

- references/new-version.md and a short SKILL.md section: a new version of an
  analyzed source is an update; IDs stay; requirements carry `version_change`
  Added / Changed / Removed (`previous_statement` on Changed) and
  `meta.version_update` lists every change. A removed requirement is kept, Not
  Testable, NOT READY without a blocking finding, and leaves every scenario and
  context.
- Requirement Analysis tab: `Version Change` and `Previous Statement` columns.
- validate_package.py: E30 (row vs meta, Changed needs the previous text,
  Removed not tested) and `--previous` with E31 (no requirement dropped or
  renumbered, new ones Added, changed statements marked).
- After the BRD A v1.3 trial (all 3 planted changes found, 0 errors, ~7 min):
  new-version.md says how to start from the merged package, remap
  source_section when sections shift, that only the statement decides
  Changed, that a Removed row needs no blocking finding and leaves
  permission/workflow/dependency source_refs too, that an unchanged row the new
  version contradicts is a Conflict, and how to treat findings that quote the
  old text; a garbled sentence fixed.
- After review: E30 also refuses a Removed requirement left in an E2E step's
  req_refs or a permission / workflow / dependency source_refs; the Version
  Change / Previous Statement columns are rendered only when a row uses them.

## v6.9.1 - a Removed mark is kept for good (owner choice A, 2026-11-16)

- Full evaluation found that new-version.md told the agent to clear
  `version_change` in the next version while E12 exempted a NOT READY row
  without a blocking finding only while the mark said Removed: the third
  version of any source failed E12 (then E30). Now a Removed mark stays in
  every later version; E30 / E31 skip a row that was already Removed in the
  previous package; Added / Changed marks still clear. Regression test:
  test_third_version_keeps_the_removed_mark.
- After review: v6.9.1 still failed a later-version package validated without
  --previous (a BA-answers round), because only the previous package told a
  carried removal from a new one. A Removed row now carries `removed_in`;
  E30 lists it in meta only when removed_in is meta.version_update.current,
  with or without --previous; E31 refuses a row that lost its Removed mark or
  changed its removed_in. A Removed row without removed_in is E30.
- Round 2 review: version names compare without case or extra spaces, so a
  removed_in typo no longer hides a removal of this version; with --previous,
  E31 requires a newly Removed row to name this version; a previous package
  from v6.9 (no removed_in) passes its next version, which writes removed_in
  once; a Removed row without removed_in is E30 unless listed in this
  version's changes (packages made before removed_in).

## v6.9.2 - Restored (owner decision 2026-11-17)

- version_change Restored: a behavior an earlier version removed comes back.
  The row keeps removed_in as history and is assessed again. E30 requires
  removed_in on a Restored row; E31 accepts Removed -> Restored and refuses
  Restored on a row that was not Removed. The mark clears in the next version
  like Added / Changed.

## v6.9.3 - fields a BA reads, and a builder that renders only valid packages (evaluation 2026-11-16)

- E32: a Partially / Not Testable requirement needs testability_note, and an
  Ambiguity / Conflict finding needs interpretations. Calibrated on 5 real
  packages (473 not-Testable rows, 79 ambiguity/conflict findings): 0 empty.
- build_workbook.py runs validate_package.py first and refuses a package with
  errors (--force renders it for inspection). Both scripts print a message,
  not a traceback, for a missing or non-JSON package.
- After review: the builder's refusal shows the validator's stderr when it
  crashed; a JSON file that is not an object gets a message, not a traceback;
  new-version.md's intro names Restored.

## v6.9.4 - table rows keep every sentence cell (owner request 2026-11-20)

- map_source.py: a table row headed by an ID gave only its last cell as the
  ID's defining text, so E16 never checked the other cells. SRS B (manufacturing): the ten
  risk rows R-01..R-10 kept only the mitigation; the risk and its impact (20
  sentences) were in no row of the SRS B Analysis Package and E16 passed. Now
  every cell of four or more words is kept (a row with none keeps its last
  cell, as before); labels such as a priority or an owner stay out. Against
  the new map the same package fails E16 on exactly those 20 sentences.
  The generator's copy of map_source.py is the same file.

## v6.9.5 - table rows read their header (feedback 2026-11-22)

- map_source.py: an ID's table row is read by its table's header (the row above
  the |---| rule): a content column (Risk, Description, Impact, Mitigation,
  Expected, Rule, Condition...) is kept at any length - "Data loss" is the risk
  itself - and a cell of 4+ words stays unless its header is metadata alone
  (Owner, Status, Due Date): the header only adds what the v6.9.4 rule missed.
  A rating (High) or a placeholder (TBD, Not applicable) is never text; an
  empty spacer row is not a |---| rule. Review: a first draft let any metadata
  word in a header ("Approval Level Rule") drop a long rule cell - fixed. On the 11 real mapped sources
  (BRD A, SRS B, an academic-calendar BRD, BRD D, BRD C...) no ID's text changes. The
  generator's copy is the same file.

## v6.9.6 - API specs, URLs, right-to-left PDFs (owner decision 2026-11-29)

From the API (Petstore OpenAPI) and mobile (Arabic PDF user guide) trials.
- map_source.py reads an OpenAPI 3 / Swagger 2 spec (.json; .yaml/.yml when
  PyYAML is installed): markdown with one section per operation, headed by its
  ID (operationId, else "METHOD:/path" - no space, review 2026-11-29), with parameters, request body,
  responses, headers, security, then the schemas and security schemes. The
  operation IDs are the source IDs, so --source-ids proves each reaches the
  RTM. Before: 2 lines, 1 section, no operation. Petstore: 19 IDs, 28
  sections. A spec of more than five operations is at least Medium.
- IDs are never taken from inside a URL: LICENSE-2 came from the license URL
  and failed the build.
- Right-to-left PDFs: numbered headings are found (number in bidi marks, before
  the text, line indented), and a number pdftotext wrote with its levels
  reversed (2.1.1.6 for 6.1.1.2) is corrected when the heading order proves
  it; "number_as_extracted" keeps the original. The Arabic guide went from one
  section to 38 (its 37 contents entries). On 15 real sources the IDs,
  section titles and statements are unchanged. The generator's copy is the
  same file.
- Review 2026-11-29: the fallback ID is METHOD:/path (with a space the RTM builder split
  it and the row stayed Not Covered); a BOM no longer turns a spec into text, and a spec
  that cannot be parsed warns; duplicate operationIds, $refs outside the spec and
  OpenAPI 3.1 webhooks (METHOD:webhook/<name>) are handled with warnings; source_ids.json
  lists "api_operations". A URL ends at , and ; and a trailing full stop, and an ID
  that is the whole last path segment (a Jira link) is kept. Right-to-left headings
  count only where right-to-left numbered lines are the majority, a single level needs
  its dot, lines repeated on 3+ pages and 0 levels are skipped, and a numbered list
  before the first chapter no longer takes the chapter numbers. Same 15 sources still
  unchanged; the Arabic user guide still 38 sections.
- Review round 3: the numbered-list rule drops only a list that opens the numbered
  lines with no text between its items (steps, a contents list); an appendix, a
  second document or steps inside a chapter restart as before.
- Publishing (2026-12-01): client identifiers replaced with generic examples for
  publishing, no rule change.

## v6.9.7 - one label with the test-case generator (owner decision 2026-12-29)
- A Recommended scenario's title now starts "Additional Edge Case — Not Explicitly
  Defined in Source", the generator's label for the same idea, so a workbook built
  on an RA no longer names it two ways. The `basis` value stays `Recommended`; a
  title that already carries a label is left as written; a title that only
  starts with the word "Recommended" now gets the label (it was skipped before).

## v6.9.8 - work items read from a tracker (2026-12-30)
- Requirement `source_type` "Tracker Comment": behaviour stated only in a comment of a
  work item. The finding of C16 is still raised; the row cites it.
- `map_source.py`: a work item's State counts as its document status in the
  document-control markers (C13). Only in the header of a saved work item: a "State"
  field in a specification is not a status. The generator's copy is the same file.

## v6.9.9 - colours in Word tables (2026-12-30)
- `map_source.py` reports the coloured cells of the document's own Word tables, per
  table and colour, in the printed map and in `structure.json` `cell_colours` (C14):
  a field marked mandatory or inherited only by its colour was lost. First rows,
  colours that fill a column and alternating bands are taken as layout and only named. `source.md`, IDs,
  sections and statements are unchanged. The generator's copy is the same file.

## v6.9.10 - content controls in Word tables (2026-12-30)
- `map_source.py` reads table rows and cells that Word wraps in a content control
  (a repeating row, a drop-down cell of a template) or in custom XML; they were left
  out of `source.md` with no warning. Only the built-in Word reader was affected. A
  source without them gives the same map. The generator's copy is the same file.

## v6.9.11 - answers that change or take behavior out (2026-12-30)
- `ba-answers.md`: an answer that replaces one applied before corrects every row the
  old answer shaped; an answer that takes a requirement out of scope marks it Removed
  (`removed_in` names the answer) or narrows it, and is never a row to test.
- `ba-answers.md`, `new-version.md`: an open finding about behavior that no longer
  exists is closed as "No longer applies: ...", so the BA is not asked about it.
- Validator: a requirement taken out or brought back by a BA answer or a `KA-` decision
  needs no `version_update` entry, also in the same run as a new source version.
- Found in trials of decisions and new versions on earlier runs.

## v6.9.12 - scenarios left with no requirement (2026-12-30)
- `new-version.md`, validator: a scenario whose every requirement was removed keeps its
  row and ID with status Removed, and its description names what was removed. The
  validator refused it as empty (E2), and the rules did not say what to do.
