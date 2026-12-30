# Analysis Method - Step 5 - cross-artifact checks C1-C16 and how to write findings.

Read this file for that step only. Section numbers (§) match the references in SKILL.md and the other method files.

## 3. Cross-artifact consistency checks

This is where most of the value is. A requirement can look perfect on its own
and still contradict the data model two pages later. Run every check that has
material in the sources.

**C1 Data dictionary ↔ stories/rules.** Fields referenced by an AC/BR but
absent from the data dictionary (e.g. rules about a period's start/end date
when the table has no date columns). Flags or columns no rule ever uses —
what do they do? Required/optional mismatches. Data types that contradict the
described behavior. Optional references (Required = No) against rules that assume
the parent record exists — one of the highest-yield comparisons (worked
example §3).

**The same field in two places.** When a field appears in more than one table
or section (a definitions table and an access table, a story and a field list,
the text and an embedded sheet), compare every attribute each one gives it:
name, type, control (free text, drop-down, date), optionality and value list.
"Rejection Reason: drop-down" in a use case against "Rejection Reason: Text" in
the field table is a finding even though each line is fine on its own.

Run it in the other direction too: every **mandatory column no rule or AC ever
mentions**. Either it drives a requirement nobody wrote, or the silence itself
is the finding (a description field with no display rule, an order column with
no sorting rule). The validator lists these columns for you (W7); once checked,
excuse the ones that genuinely need nothing in `meta.unreferenced_fields`.

**C2 AC ↔ BR.** The same constraint stated with different condition sets
(uniqueness on {A,B} in the rule vs {A,B,C} in the AC); a permission or edit
rule that allows what another forbids; exceptions present on one side only.
Pure restatement → `overlaps_with` / `related_req_ids`, not a finding. Near-
duplicates that differ by one clause (an exception present in one only) are
Conflicts, not overlaps (worked example §4). This applies between rows with
their own source IDs; statements of one use case without IDs of their own are
written as one row (method-decompose.md §1.1).

**A difference you settle yourself is still a finding.** When an AC and a rule
state the same behavior with different wording — one says "a whole number",
the other "a positive whole number"; one names two fields in a key, the other
three — deciding which reading is right is not your call to make silently,
even when one reading is obviously intended. Write the row against the
stricter reading and raise the finding. The single most common way an analysis
loses a real conflict is an analyst resolving it in their head while writing
the row.

**C3 Parallel features.** When the document repeats a feature for different
actors or levels (ministry vs university, admin vs user), diff them rule by
rule. An asymmetry is either intentional or a copy-paste gap — ask.

**C4 Conceptual model ↔ ERD ↔ data dictionary.** Entities used as lists or
references (e.g. Degree, Stage, University) missing from the conceptual model
or ERD; cardinality or FK mismatches; relationship descriptions copied from
another row.

**C5 Seed data ↔ rules.** Rules that depend on seeded values marked TBD;
seed rows that would violate the document's own rules.

**C6 Date and state logic.** "Start date ≥ today on edit" vs editing a
record that has already started; inclusive vs exclusive boundaries;
undefined terms such as *started*, *ended*, *used*, *linked*, *closed*,
*current*, *active*; overlap rules whose scope (same type? same parent?) is
unclear; timezone and calendar system.

**C7 Permissions.** Actions guarded by "requires permission" with no
permission model; actors listed in the users section without stories.
When the source shows that one user can belong to more than one group or
hold more than one role (a directory or IAM group model with managed
membership, a user listed under two roles, text saying a user may hold
several roles; assigning a role to a user, on its own, does not show
it), and two of those groups differ on the same action or the same
data, but it does not say how their permissions combine (all granted, a
denial wins, one primary group), ask it once for the whole permission model —
as one `Undefined` finding, or as a question added to a finding that already
covers the permission model — not one per screen. Groups differ when the
source grants one what it denies another (a Conditional grant counts as
granted under its condition); a group the source does not
mention for an action counts only when the source lists that group's
permissions in full. Data counts only when the source says members see or act
on only their own group's items. Name the groups in `evidence` and list in
`affected_items` the permission rows (or modules) where they differ; those
rows keep their stated Access. Without that membership basis, a difference
between roles alone raises nothing (C11).

**C8 Cross-module dependencies.** Modules named as consumers or providers
without the data/events they would need, and vice versa.

**C9 Wireframes ↔ data dictionary / ACs.** UI field not in the data model or
the reverse; label mismatches; mandatory markers that disagree with
Required; controls offering forbidden operations (a Delete button on system
constants).

**C10 Existing test cases ↔ requirements.** See §7 in `method-views.md`.

**C11 Contextual completeness.** Some capabilities are not stated anywhere
but the document itself makes them relevant: a record list the source shows
growing (search, filter, paging), a governance model it introduces (audit,
approval history), a language or locale it operates in (date format,
calendar system), an integration it names (failure and retry behavior).
Raise such a capability — as a Gap, an `Undefined` finding when the
expected outcome is unknown, or an `Assumption Candidate` when it is only a
possible assumption to confirm — **only when the source establishes its
relevance**, and put that basis in `evidence`.

The examples are prompts, not a checklist. A capability being common in
similar systems, a standard UX pattern, or convenient for users is not a
basis. Two misreadings to avoid: that every list implies a search / filter /
sort / pagination gap, and that every Arabic or bilingual source implies a
localization gap. Never turn a contextual finding into a requirement, rule,
validation or expected behavior; if an authoritative source later confirms
it, it becomes a normal requirement.

One recurring case: **value lists kept on records** (reasons, types,
stores, business units — master data saved into each record), not workflow
status lists. When the source does not say whether such a list is fixed,
or says it is maintained without saying by whom or where, raise **one**
grouped `Undefined` finding for all of them — not one per list — with the
lists named in `evidence` and the
question: is the list fixed or maintained (by which role, where), can values
be added, edited, deactivated / reactivated and deleted, can a value in use
be deleted, and what do existing records show after a value is edited,
deactivated or deleted? The records that store the values are the
basis. When the source does define the maintenance, it is a normal
requirement, and its effect on existing records is checked like any other
rule.

**C12 Editorial.** Wrong table names, misplaced headings, typos that change
meaning. Group them into one or two Low findings unless one actually changes
behavior.

**C13 Document control.** Look for the source's version, date, author,
approval and status (for a tracker work item: its revision, changed date and
State). Record what you found in `meta.document_control`
(with a short `notes` line). When they are missing — or the file is named
"draft" while the content reads as final — that is a finding: an analysis
baselined on a document nobody approved carries a risk the reader must
know about. E20 requires the record.

**C14 Embedded files.** Spreadsheets, CSVs and scripts embedded in the source
are source material at the same authority rank as the document holding them,
and they are where field lists, lookup values and routing tables usually live.
Compare them against the prose in both directions: values the rules never
mention (a lookup with 36 types where the rules name three), and values the
rules require that the lookup does not contain (a status the rules set that is
missing from the status list) — the second kind is a defect that reaches
production. E21 requires each one to be opened and recorded. Read the `.md`
dump `map_source.py` writes next to each workbook: cells marked `{fill:RRGGBB}`
are coloured, and a colour that carries meaning ("highlighted fields are
inherited") is a requirement held only in formatting - list the coloured
fields in the row and raise it as a finding. The same holds for the document's
own Word tables: their cell colours are not in `source.md`; the script prints
them ("Coloured cells in Word tables") and keeps them all in `structure.json`
`cell_colours`. Look for a legend or a sentence that explains each colour; one
that only decorates needs nothing. Duplicate values in a column used
as a key (two rows with the same site number) are a finding against every rule
that looks records up by it.

**C15 Points you settled yourself.** Writing rows forces decisions the source
does not make, and each one silently becomes a test oracle. While you write,
keep a list; before validating, turn every item into a finding and record it in
`meta.assumptions_reviewed` (`decision`, `rows`, `finding` - E25). The usual ones:
- an actor or role you added because a story or a field implies it, but the
  source's user or stakeholder list does not name it;
- a list whose items run together in the source ("ODF issue and no response
  from vendor Duplicate request") that you split into values;
- a completion, terminal or "done" condition you wrote into a state or a
  workflow row ("the route is complete when the last hop reaches the
  destination") that no sentence states;
- a default, a unit, a boundary side or a calendar you assumed;
- one of two readings you picked so the row could be written.
If you cannot name the sentence that settles it, it is yours, and it is a
finding. An empty list is right only when you truly settled nothing.

**C16 Review comments.** Word review comments are part of the source (they
appear as `[^cN]` markers and a closing "Review comments" section). An answered
question ("Where would the request be after creation?" - "It will be assigned to
the first-line team") or an agreed change ("Clear. Add the export time/date") that the body
does not contain is an `Undocumented Behavior` finding: the behaviour may be
intended, but it is not yet a requirement. An open question with no answer is
an `Undefined` finding. Trace the comments section by `source_section`, or list
it in `meta.non_testable_sections` when no comment bears on behaviour.
The comments of a tracker work item (its `Comments` section) follow the same rule.
When behaviour stated only in one gets a requirement row, the row has `source_type`
"Tracker Comment", `source_ref` the work item and the comment's author and date, the
comment's words as `original_text`, and names the finding in `blocking_findings`, so it is
not READY until the BA confirms it. A comment that contradicts the item's own text is a
Conflict finding; the text stays the baseline.

**Record what each pass produced.** After the checks, write
`meta.analysis_passes`: one line per check actually run (`check`,
`what_compared`, `findings` — the IDs it produced, empty when it produced
none). This is an account of work done, not proof: a pass listed with no
findings is fine; a pass missing from the list was never run. One line per
check, so the next reader knows which comparisons the analysis stands on.

---

## 4. Writing findings

Findings go to a BA. A vague finding gets ignored; a precise one gets a
one-line answer. Each finding carries:

- **affected_items**: the Req IDs involved (validator checks them).
- **evidence**: the conflicting or missing pieces, each with its ID/location
  and a short original fragment. Enough that the BA does not need to search.
- **description**: what is wrong, in one or two sentences.
- **interpretations** (Ambiguities): the concrete readings, labeled A/B/C.
- **testing_impact**: which tests cannot get an expected result, or will get
  a wrong one.
- **clarification_question**: closed-form where possible ("Is X allowed when
  Y? A or B?"), one question per finding - gaps carry one too (E2), so every
  finding the BA receives can be answered in a line.
- **severity**:
  - Critical — blocks testing of a core flow or the data model is missing
    what the rules need.
  - High — two sources give different expected results; likely defect.
  - Medium — partial oracle missing; tests possible with a caveat.
  - Low — editorial, cosmetic.
- **owner**: BA by default; Dev/Architect for data-model issues.

ID prefixes: `GAP-<NNN>` in Coverage Gaps (something missing),
`AMB-<NNN>` in Ambiguities (something unclear or contradictory; use
`finding_type` to say which).

Finding types in Ambiguities: *Ambiguity* (several readings), *Conflict*
(statements contradict), *Inconsistency* (artifacts disagree, e.g. ERD vs
data dictionary), *Undefined* (deferred/TBD or outcome unknown),
*Assumption Candidate* (a plausible assumption with a documented basis,
awaiting confirmation — never used as an expected result), *Undocumented
Behavior* (behavior seen only in a wireframe or existing test), *Editorial*.

Keep findings and requirements consistent in both directions: every
requirement listed in a finding's `affected_items` references that finding
in its `finding_refs`, and a Conflict finding's affected requirements carry
status Conflict. The validator checks both (E13).
