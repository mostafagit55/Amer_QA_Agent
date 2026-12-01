# Analysis Method - Step 4 - type, basis, confidence, testability, status, readiness, priority.

Read this file for that step only. Section numbers (§) match the references in SKILL.md and the other method files.

## 2. Classifying each requirement

**req_type** — what kind of behavior: Functional, Validation, Permission,
Data, Calculation, Integration, State, UI, Non-Functional, Constraint.

**operation** — View / Add / Edit / Delete / Calculate / Filter / … (free text,
use `Add/Edit` when a rule covers both).

**testability**
- *Testable*: defined trigger, observable expected outcome, defined data or
  boundaries.
- *Partially Testable*: the behavior is clear but the expected result cannot
  be fully derived (unclear inclusive/exclusive boundary, undefined term
  like "used" or "started", unknown actor).
- *Not Testable*: subjective or unbounded ("user-friendly", "fast").
Write the reason in `testability_note` whenever it is not Testable.

**Blocking versus concern.** A finding makes a row Partially Testable, and
blocks its readiness, only when the missing information is necessary to
understand, verify or confidently test *that* row. When the row's expected
result is still derivable, the finding is a *testability concern*: the row
stays Testable (and can be READY), and the finding is referenced in
`finding_refs` but not in `blocking_findings`. A Critical finding always
blocks, and so does a Conflict: two sources give the row different expected
results, so a row that references a Conflict takes status Conflict and is NOT
READY (E13) - if the conflict does not change *this* row's expected result,
do not reference it from the row. A High finding can be a concern, but the validator flags every READY
row that carries one (W6) so the call is reviewed, not assumed.

Example: "a period without a name is not saved" with no error-message text
defined. The test can still assert that the save is blocked, so the missing
message is a concern, not a blocker. By contrast "a started event cannot be
deleted" with "started" undefined cannot be tested on its boundary day — that
finding blocks.

**Scope-level findings.** When one issue applies uniformly to a whole class
of rows (no error messages anywhere, no audit requirement anywhere), record
it once and put the affected *modules* in `affected_items`, describing the
class of rows in the description — do not attach it to every row. Attach a
finding to a row only when it tells a tester something specific about that
row. Flooding rows with the same reference hides the findings that matter.

**status**
| Status | Use when |
|---|---|
| Clear | Unambiguous and consistent with every other source |
| Ambiguous | More than one reasonable reading |
| Conflict | Contradicts another statement (in any source) |
| Gap | Something needed to test it is missing (field, value, rule) |
| Undefined | Explicitly deferred (TBD) or references an undefined concept |
Every non-Clear status needs `finding_refs` — the validator enforces this.

**Status is derived, not chosen.** A row's status is the worst status implied
by the findings that *block* it: Conflict → Conflict, Inconsistency → Gap, any
GAP- finding → Gap, Undefined → Undefined, Ambiguity / Undocumented Behavior /
Assumption Candidate → Ambiguous, Editorial → no effect. Findings kept only as
concerns (in `finding_refs`, not in `blocking_findings`) do not change it. So
a row blocked by an `Undefined` finding is `Undefined`, not `Ambiguous` —
picking the "close enough" label is the most common source of drift here. E18
enforces it; a deliberate exception needs a reason in
`meta.status_overrides[req_id]`.

**confidence** — how much interpretation the row needed.
- `Explicit` rows are always *High*: the source says it.
- `Derived` rows are assessed: *High* when directly implied by an explicit
  source relationship (Required = Yes → mandatory field); *Medium* when it
  took some interpretation; *Low* when weakly supported — and a Low row
  must carry a clarification finding.
- If any part of a row (its scope, subject or condition) was inferred, the
  row is `Derived`, even when its core behavior is stated. A finding that
  says "the scope of this rule was inferred" and a row that says
  `Explicit / High` contradict each other.

**readiness** — can a tester derive reliable expected results today?
| Readiness | Use when | Validator rule |
|---|---|---|
| READY | Enough information for reliable scenarios | status Clear, testability Testable, no blocking findings, no open Critical finding (a High concern raises W6) |
| PARTIALLY READY | Core behavior known, but something needed to derive the expected result is missing (boundary, role, term) | names its `blocking_findings` |
| NOT READY | Critical information missing or contradictory | names its `blocking_findings`; mandatory when status is Conflict, testability is Not Testable, or an open Critical finding applies |

`status` says *what kind* of problem a row has; `readiness` says *whether it
can be tested*. It tells a downstream test designer where an expected result
may be asserted (READY), asserted with a named open point (PARTIALLY READY),
or not asserted at all (NOT READY). `blocking_findings` must also appear in
`finding_refs`; concerns appear only in `finding_refs`.

**qa_priority** — QA's assessment, not the source's:
High = core business flow, data integrity, permissions, money/grades/dates
that cascade to other modules. Medium = secondary validations and edits.
Low = view-only screens, cosmetic behavior.

**Field discrimination.** Type, basis, confidence, testability, priority,
status and readiness exist to tell rows apart. If one of them ends up with a
single value on every row of a sizeable module, that is almost always a
default applied without assessment, not a finding about the source — the
validator warns (W5). Re-assess row by row. Uniformity is legitimate only
when a rule forces it (e.g. confidence is High everywhere because every row
is Explicit); then record the reason in `meta.uniform_field_justifications`.
