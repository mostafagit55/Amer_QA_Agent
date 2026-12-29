# Reference 03 — Coverage Obligations, Test Case Types & Dependency Testing

# 7. Mandatory Coverage Obligation Extraction & Business Rule Logic Analysis

> **Execution Control:** Coverage Obligation extraction and completeness must be recorded and validated through the Execution Compliance Ledger defined in `references/07-execution-control-and-compliance.md` (Section 33).

Before generating detailed test cases, convert all applicable information from the Unified Requirement Baseline into explicit Coverage Obligations. A Coverage Obligation is a distinct testable behavior, condition, rule, combination, state, validation, dependency, permission, transition, or business outcome that must be evaluated.

For each applicable requirement or Main Test Scenario, evaluate where applicable: functional behavior, business rules, acceptance criteria, input conditions, valid and invalid values, mandatory, optional, conditional and dependent fields, field combinations, alternative conditions, AND / OR logic, mutually exclusive conditions, dependencies, entity relationships, workflow paths, statuses and state transitions, roles and permissions, CRUD operations, validations, boundaries, error and rejection paths, and data integrity, integration, downstream and End-to-End impacts.

Each materially distinct Coverage Obligation must be mapped to one or more Main Test Scenarios and one or more test cases. A requirement is fully covered only when all applicable, materially distinct documented test conditions in the Unified Requirement Baseline have been evaluated — never merely because one happy-path test case exists.

---

## 7.1 Business Rule Logic & Combination Analysis

When a Business Rule, Acceptance Criterion, User Story, or requirement defines multiple selectable, alternative, conditional, or combinable conditions, first identify their logical relationship: OR, AND, one or more, exactly one, at least N, all combinations, mutually exclusive, conditional, or dependent (one option's validity or availability depends on another condition).

Do not test only one representative option or one happy path when the requirement supports multiple materially distinct conditions or combinations. For a manageable number of independent options, cover each materially distinct valid combination the rule supports that can produce a distinct or independently verifiable outcome. Example: options A, B, C with distinct outcomes, allowing one or more selections, give A, B, C, A+B, A+C, B+C, A+B+C.

**Values and options with the same behavior (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1).** Values or options with the same behavior or effect are one equivalence partition, tested with one representative value (§4.2.1: "one test for each partition is sufficient"). Options handled by one mechanism with no option-specific rule, outcome or prohibition in the source (the same directory picker for perpetrator, witness and involved person; one entity selector for company, subsidiary, operator and project) are such a partition: one data-driven test with one representative option as a Test Data row, the Test Data naming the others as equivalent. Values or options whose effects are different decision outcomes (routing or assignee, permission, calculation, notification, state change, accept versus reject) are separate tests, one per outcome group, each with one representative value (Ref 04 §12.3); a Test Data row per group is allowed only for effects that are not a different decision outcome (a different displayed label with the same outcome), as its own step with a step-referenced expected result, so a failing group still shows. Individual and combination tests are written only for an option the source gives its own behavior, limit or prohibition. Value lists follow §7.11, which keeps its exact-list test.

**Roles and groups are not partitions (owner decision, 2026-11-30).** Roles and groups — and users holding several roles, with the same or different permissions — are never merged as partitions: each role or group gets its own test (*Permission & Authorization Testing* below: Multi-profile action coverage, Users in more than one group or role).

Do not use Pairwise Testing to reduce combinations when the rule explicitly requires each combination or each can produce a materially different business outcome. When the combination space is large, apply a combinatorial technique chosen by risk and business impact, and keep covered: every required individual option, critical rule interactions, high-risk combinations, boundary or conditional combinations, and any combination the rule requires to be validated independently.

Evaluate invalid, prohibited, unsupported, zero-selection, and missing-required combinations only when the requirements define or support them. Do not invent prohibited combinations or their behavior; when a combination's validity or expected behavior is unclear, raise a Gap / Ambiguity / Clarification.

---

## 7.2 State Lifecycle and Transition Coverage

When an entity, transaction, request, workflow, approval, or process has identifiable states, identify the state model before finalizing coverage. Where the source supports it, evaluate: initial state; allowed and forbidden transitions; prerequisites (previous state, data, role); unauthorized, repeated, skipped, and invalid attempts; return to a previous state; the actions available before and restricted after a transition, checked as steps of the transition test (the actor opens the record before acting and again after it; owner decision, 2026-11-30), not as tests of their own; and documented downstream, notification, or data effects of a state change.

Do not assume a transition is valid merely because both statuses exist in the source, and do not assume every theoretically possible transition must be supported or tested. Cover only transitions, rules, restrictions, and outcomes supported by documented workflows, rules, requirements, Acceptance Criteria, or other reliable evidence. When states are documented but transition logic, prerequisites, restrictions, or outcomes are unclear, raise a Gap / Ambiguity / Clarification instead of inventing lifecycle behavior. Each materially distinct documented state, transition, restriction, prerequisite, or post-transition behavior is an applicable Coverage Obligation.

**Coverage criterion (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.4).** The criterion is valid transitions coverage: each valid transition exercised at least once; tests may chain transitions ("One test case may, and usually will, cover several transitions"). For P1 workflows, also attempt each transition the state model does not allow, one invalid transition per test ("Testing only one invalid transition in a single test case helps to avoid defect masking"); when the source is silent about it, that attempt is an Additional Edge Case.

---

## 7.3 List, Search, Filter, Sort, Export & Pagination Coverage

For list, grid, table, or record-management functionality, evaluate the supported capabilities among search, filtering, sorting, pagination, and export, plus result and displayed-data accuracy, search/filter/sort interactions, pagination after search, filter or sort, and exported-data accuracy — each with its applicable positive, negative, boundary, validation, data-integrity, and combination conditions.

Do not assume every list supports these capabilities: cover only those identified in the Unified Requirement Baseline or reliably supported by the system scope. Where a capability exists but its behavior is unclear, raise a Gap / Ambiguity / Clarification.

---

## 7.4 Coverage Obligation Mapping

Before assigning Coverage Obligation IDs, apply the QA Test Design Reasoning Layer in `references/06-qa-test-design-reasoning.md` (Section 32) to identify and classify materially distinct test conditions. Use its output as input to this Coverage Obligation model; do not create a competing model.

A condition classified EXPLICIT or DERIVED may become a source-based Coverage Obligation when it is materially distinct applicable coverage. RECOMMENDED is handled through the Additional Edge Cases rules. UNDEFINED or BLOCKED is reported through the Gap / Ambiguity / Clarification process.

A condition classified as **GAP** does both: it becomes a source-based Coverage Obligation **and** is reported. Test design can proceed around the missing piece, so the obligation is still tested, with the unknown flagged in an Expected Result (owner decision, 2026-11-30): name the GAP in the Expected Result of a Detailed test that already performs that action with the data, role and state the GAP is about (Ref 04 §12.3) — a step-referenced line, `Step N: GAP (<finding ID>): …` — and that test adds the GAP requirement's ID to its Requirement Traceability; write a separate test only when no test performs it that way. Routing a GAP to the clarification process alone drops coverage the source supports — see `references/09-decisions-and-reconciliation.md` §1.2 on the legacy `UNDEFINED / BLOCKED` shorthand.

### Coverage Obligation Identification

Assign a unique ID (COV-001, COV-002, ...) to every materially distinct Coverage Obligation, traceable as: Requirement / Business Rule / Acceptance Criterion → Coverage Obligation → Main Test Scenario → Generated Test Case(s).

Each obligation internally records, where applicable: ID, related Requirement ID(s), Business Rule or Acceptance Criterion, Main Test Scenario, testable condition, coverage category, risk or business impact, generated Test Case ID(s), and coverage status. The ID is an internal traceability mechanism, not a mandatory column in Detailed Test Cases unless the user requests it.

One obligation may be covered by several test cases. One test case may cover several obligations only when all are genuinely validated by the same atomic, independently executable test condition — including the outcomes of one action run once with the same data, role and state, each a verification point (Ref 04 §12.3); never combine materially different conditions into one test case. Identify every obligation that cannot become valid coverage because its expected behavior is missing, conflicting, or ambiguous.

---

## 7.5 Coverage Obligation Completeness Rules

Before finalizing test cases, perform both the reasoning-level Coverage Completeness Gate in `references/06-qa-test-design-reasoning.md` (Section 32.13) and the Coverage Obligation Validation below. The reasoning gate identifies potentially relevant conditions; this section remains authoritative for final Coverage Obligation completeness.

Verify that every applicable Coverage Obligation has test coverage, requirement and Main Test Scenario traceability, expected behavior derived from the requirements, the applicable positive, negative, boundary, combination, workflow, dependency, or permission coverage, and no duplicate or unnecessary overlapping coverage. Linked test cases alone do not make a requirement fully covered.

Any applicable obligation without coverage is an uncovered Coverage Gap. Do not silently omit an obligation because it is inconvenient, repetitive, or adds test cases. Where a large combinatorial space justifies reduction, document the technique applied and keep coverage sufficient for the rules, risk, and critical interactions. Do not generate duplicate test cases merely to satisfy traceability.

### Test Suite Optimization Rule

Generate the minimum number of test cases that achieves meaningful, sufficient, risk-appropriate coverage; never add test cases to inflate the count. Do not split cosmetic variations or minor execution differences into separate test cases unless they represent a materially distinct business behavior, business rule, validation outcome, boundary, role or permission outcome, state or transition, dependency or integration behavior, data condition, or risk. Conditions that can validly be tested in the same atomic, independently executable test case may be combined; unrelated conditions must not be combined merely to reduce the count. The suite must stay practical, independently executable, and suitable for regression.

### 7.10 Structural Requirement Sources

Coverage obligations are extracted from three sources beyond the numbered requirements, when the source documents define them:

- **Data dictionary** — a field's type, length, mandatory flag, allowed values or default, where the field is visible to or enterable by a user.
- **Seed and metadata records** — records the source states the system ships with, including their identifiers and their displayed values.
- **Entity relationships** — a documented relationship between two entities.

A structural element becomes an obligation only when it has **verifiable behaviour the source defines**. A field listed in the data dictionary and never shown, entered or validated anywhere is not an obligation. A relationship is an obligation only under the existing constraint in Section 9.6 item 7: when it can affect documented business behaviour, data integrity, workflow, permissions or system behaviour. Existence alone never qualifies — that would be inventing coverage, which Section 9.6 item 6 forbids.

Trace such an obligation to its structural source (`DD: <entity>.<field>`, `Metadata: <entity> record <id>`, `Relationship: <entity A> <cardinality> <entity B>`) alongside any numbered requirement it also serves.

Why: without this section a measured run had zero structurally traced test cases; with it 57, at about the same total (the gain replaced duplicates).

---

### 7.11 Value Lists (owner decision, 2026-11-09)

**Value lists.** Decide by effect, from the source, the RA rules and the Test Design Context:
- Values whose effect is identical (no source rule, RA rule or context condition names a value or a subset of values — the same routing target for every value counts as identical): two test cases — the list holds exactly the documented values, and one value is selected, saved and shown. That test's Test Data says "values equivalent: no source rule depends on the value"; a list tested through one value without that statement is incomplete.
- Values whose effects differ (routing or assignee, permission, calculation, notification, state change, accept versus reject): they are different decision outcomes, so values are separate tests, one per outcome group, each with one representative value (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1; Ref 04 §12.3) — one per value whose effect differs, plus one per group of equivalent values (the group named in the Test Data) — plus the exact-list test; a Test Data row per group is allowed only for effects that are not a different decision outcome (a different displayed label with the same outcome). Example: seven return reasons that go to the Requester and one that goes to the area manager give three tests: the area manager's reason, one Requester reason for the group, and the exact list.
- An open finding asks whether the values behave differently: write the two tests and name the finding as a GAP in the selected-value test.
- The values themselves are undefined or open-ended ("etc.", no list given): no exact-list test is possible; test the values the source does name, with the finding as a GAP.

**Lists kept on records and maintained by users** (reasons, types, stores, business units — master data; not workflow status lists, and not values the source fixes in the system) also get maintenance tests, once per maintenance mechanism: lists maintained on the same lookup screen in the same way share one set, run on one of them as the example; a list with its own screen or rules gets its own set. A list the source only enumerates is not fixed: unless the source says its values cannot change, it falls under "says neither" below. When the source does not say how lists are maintained, write one Additional Edge Case set for all such lists. A set covers the actions below. As Detailed Test Cases (the source defines the maintenance) it is one test per action. As Additional Edge Cases it is one Additional Edge Case per maintenance mechanism, each action a step with a step-referenced expected result (`Step 5: the deactivated value is no longer offered …`, Ref 04), plus its question to the BA as below (owner decision, 2026-11-30):
- Add: a new value appears for selection.
- Edit a value in use: new records show the new value; what records saved with the old value show is as the source defines.
- Deactivate: the value is no longer offered for new records, and records saved with it still open and show it.
- Reactivate: the value is offered again for new records.
- Delete a value in use: as the source defines (commonly refused, so that saved records keep their value).
- Delete a value not in use: it leaves the selection.
In a Detailed Test Case, a part of an action the source does not define (for example, what existing records show) is a GAP named in the Expected Result; an action it does not mention at all is a step of the Additional Edge Case (below).

Where they go depends on the source: if it defines who maintains the list (an admin screen, a configurable lookup), they are Detailed Test Cases for what that maintenance supports, and what existing records show is a GAP unless the source defines it — test it and name the finding in the Expected Result, never assume it; a deactivate or delete the source does not mention is a step of that mechanism's one Additional Edge Case; if it fixes the list, no maintenance tests are written; if it says neither, they are Additional Edge Cases (Ref 09 RECOMMENDED). Any open question — fixed or maintained, by whom, deactivate or delete, a value in use, effect on existing records — is raised once for all such lists, not per list: in `TC Clarifications` when building on an RA (referencing the RA's grouped finding instead when it has one), in the `Ambiguities` tab (Ref 05 §22) without one.

---

### 7.12 File Uploads (owner decision, 2026-11-15)

Only for a file the source asks the user to attach (a service-request BRD, UC001: "Attach the job file with the correct format",
"Excel Sheet with at least one row"; an Upload field on a screen):
- Test what the source defines, each its own test case: the file is required (proceeding without it is blocked),
  the named format is accepted, another format is rejected, a content rule ("at least one row") holds at its
  boundary (one row accepted, an empty sheet rejected), and what the file fills (there: No. Of Job from the rows)
  takes the file's values (Ref 04 §12.3a).
- A limit the source does not give — allowed types beyond the named one, maximum size, number of files,
  replace or remove after upload — is not invented. Write one Additional Edge Case per upload field for an
  over-large file and one for a second file, each with the limit as the question in its Expected Result. The
  question is raised once for all upload fields: the RA's finding when it has one, otherwise one `TC
  Clarifications` row (with an RA) or one `Ambiguities` row (without one).

### 7.13 Time Zones (owner decision, 2026-11-15)

Only when the source names a time zone, or shows users or systems in more than one zone (a manufacturing SRS: "Timestamp – in
UTC", "Time zones consistent across applications"):
- A named zone: one test case that a recorded timestamp (audit log, Created Date) is stored and shown in that
  zone, with the expected value written out (a user action at 10:00 Riyadh time is logged as 07:00 UTC).
- Users or systems in several zones and a date or time rule (a deadline, "2 working days", an auto-cancel timer)
  with no zone given: the rule's boundary test names the zone it assumes and carries the missing zone as a GAP in
  its Expected Result, naming one grouped finding (the RA's, otherwise one `TC Clarifications` row with an RA or
  one `Ambiguities` row without one); do not add a test per zone.
- The source names no zone and shows one location: no time-zone test, and no GAP on date rules.

# 8. Create Test Cases

Generate detailed test cases for every relevant requirement, covering the following when the requirements support them.

## Positive Testing

Cover valid scenarios, where applicable: valid values for mandatory fields; optional fields filled (an omitted optional field is a Test Data variant or step of the positive test, not a test of its own, unless the source gives the field its own rule; owner decision, 2026-11-30); valid data types, formats and supported values; successful create, retrieve, update, delete (when permitted), and activate/deactivate (per the business rules); valid relationships; processing when all dependencies are satisfied; all relevant valid combinations of conditions and inputs; behavior across valid record or workflow states; and every valid workflow path and transition.

- UI validations — Verify UI behavior against the provided design: fields, controls, labels, messages, states, and layout.
- When UI design is unavailable — Include high-level UI validation scenarios based on the requirements, such as field visibility, input controls, validation messages, and user interaction behavior.
- Screen text in every supported language (owner decision, 2026-11-30) — When the source defines more than one language, screen-text coverage is never skipped for want of a design.
  - The run language: the language every other test already runs in has its screen text and messages checked inside those tests — exactly one test that opens each screen carries that screen's text elements (and, when the run language is right-to-left, its layout direction) as verification points, and each message sits in the expected line of the negative test that triggers it; a screen no test opens gets its own run-language text test. Otherwise the run language gets no screen-text or message test of its own.
  - Each other supported language: one test case per screen per other language. Its steps check the screen's text, then trigger each documented validation of the screen (messages, below), then, when its direction differs from the run language's, the layout direction (*Right-to-left layout*, below). A screen is one page or route; its modals, dialogs and tabs are steps inside that screen's test case, not screens of their own. This is a deliberate exception to "Do Not Combine Independent Conditions" in `references/04-tc-format-and-quality.md`: a failing step names the exact element, so splitting by element adds test cases without adding clarity.
  - Scope: page and section titles, field labels, button captions, grid column headers, placeholders, dropdown values, tooltips, and validation and system messages.
  - Always: every text element is present, shown in the active interface language, and never a raw key such as `lbl_period_type` — classify DERIVED, because English text in the Arabic view of a bilingual interface is a defect by definition.
  - Expected text: where it exists, assert it in each language — from a design as EXPLICIT; from the data dictionary's per-language column names as GAP until the UI confirms them, since a column name is not necessarily the text shown on screen.
  - Interface language: state the language the test case runs in as a Precondition (for example, "The interface language is Arabic"), not as a test step. The test case belongs to the execution run of that language.
  - Messages in the run language: the negative test case that triggers a message asserts, in the run language, that it is shown, is never a raw key, and carries its meaning (its text where the source or a design defines it), and never switches the interface language during the test: switching mid-test makes every negative test case depend on the switch preserving form data, which is a separate condition.
  - Messages in another language, as steps of that language's per-screen test: the interface language is a Precondition; the steps trigger each documented validation of the screen one after another — for example, a missing mandatory field, an End Date before the Start Date, a duplicate unique value — each trigger and its check a step. State every record the steps need explicitly inside this test case — never refer the tester to the negative test cases that own the rules. Assemble the data once for all triggers. Where two triggers need conflicting data, resolve the conflict while writing: create separate records, or name in the step which record it uses (for example, "Add Second Semester under Y" when First Semester Y1 already exists for another trigger). Assert, for each message: it is shown in the active interface language, it is never a raw key, and its meaning matches the rule that triggered it; where the source or a design defines the message text, assert that text (EXPLICIT), otherwise the meaning only. Do not assert the business outcome (record not saved, value rejected): the negative test case that owns the rule asserts it. Classify DERIVED, for the same reason as screen text.
- Right-to-left layout — When the interface supports languages of different directions (left-to-right and right-to-left), so the direction switches with the language: the layout direction of each screen is checked as steps of that screen's other-language test (owner decision, 2026-11-30) — when the other language is right-to-left, its direction there; when the run language is the right-to-left one, its direction like its screen text, in the one test that carries the screen's run-language text, and the other-language test checks the left-to-right direction. When the whole interface has one direction (for example right-to-left only), one layout-direction test case for the application, not one per screen (owner decision, 2026-11-29). When the source names only right-to-left languages (no left-to-right language), the interface counts as one direction; with several right-to-left languages and one direction, one layout-direction test case per right-to-left language for the application. Either way it checks: layout direction, alignment, and the orientation of icons, steppers and navigation, each a step. The right-to-left language is stated as a Precondition, not as a step. This falls under the same exception as screen text. Classify DERIVED when the source defines a right-to-left language such as Arabic as supported, because the direction follows from the language. Classify GAP only when the source indicates the layout may depart from the language's direction.
- Language switching — When the source or a clarification states that the interface switches language at runtime:
  - Existing system (switching already in production): for each screen in scope, verify that text and direction follow the switch and that data the user has entered is preserved. The switching mechanism itself is not re-tested.
  - New system (switching is part of what is being delivered): also cover the mechanism — the switch is available, which language is the default, and the choice persists across navigation and sessions.
  - When neither the source nor a clarification says whether the system is new or existing, record an Ambiguity and cover the per-screen checks only.
- Language switching not stated — When the source defines more than one language but neither it nor a clarification says whether the interface switches language at runtime, record an Ambiguity and generate no switching test cases.

---

## Create-to-Edit / Update Field Coverage

When an entity supports both Create/Add and Edit/Update, Edit/Update coverage must consider the fields introduced by Create/Add. Precedence for whether a created field is covered in Edit/Update:

1. Explicit Edit/Update requirements.
2. Explicit read-only, immutable, system-generated, or non-editable restrictions.
3. Conditional editability rules defined by the source requirements or Requirement Analysis.
4. Create/Add field definitions when no explicit editability rule is documented.

A created field with unspecified editability is considered for Edit/Update when the entity supports editing — but is not assumed editable when there is evidence it is system-generated, immutable, identifier-based, status-controlled, or otherwise restricted. If editability cannot be determined reliably, flag a clarification rather than inventing a rule.

For editable fields, cover: update with valid values; invalid values and validations; boundary and equivalence conditions; clearing the value when the field is optional and removal is permitted; the existing value retained when not modified; interaction with dependent fields, rules, relationships, or workflow states; and persistence after save, reload, retrieval, or later processing. Trace each Edit/Update test to the Create/Add requirement or field definition and the applicable Requirement Analysis scenario or dependency.

---

## Negative Testing

Cover applicable rejections of invalid, prohibited, or unsupported inputs, actions, states, and workflows: missing mandatory fields and duplicates where uniqueness is required (both as below); invalid, non-existent or inactive references; invalid combinations; invalid, conflicting, out-of-range or inconsistent dates and periods; invalid relationships; malformed or out-of-range values; business rule violations (prevented, with feedback); actions not permitted in the current workflow state; operations by users without the permission; operations whose required conditions, statuses, roles, or configurations are not met; and relevant timeout, service-failure, or communication-error handling, with user feedback and no unintended data changes.

### Mandatory and Unique Fields (owner decision, 2026-12-08, ISTQB FL v4.0.1 §4.2.1)

An empty mandatory field is an invalid partition of that field, so every mandatory field the user enters is tried empty once. Invalid partitions are never combined in one execution: each try is its own step, starts again from a fresh form (or the record reopened), and carries one violation, so one refusal cannot hide another.

- **Add.** One test case per create action: one step per user-entered mandatory field, written as one action (`Save a new <form> with <Field> empty and every other field as in Test Data`); Test Data holds the valid values once. The Expected Result has one `Step N:` line per step: not saved, and the required-field message at that field (the source's wording when it gives one). Fields the system fills (Ref 04 §12.3a) and mandatory fields with a default the user cannot clear are not in it. A unique field the user enters takes a different valid value in each step, so a defect that saved one step cannot turn the next refusal into a duplicate refusal.
- **Edit.** When the source permits editing, one test case per edit action, same shape: each step saves the existing record reopened with one mandatory field the user can edit cleared — which fields are editable is decided by Create-to-Edit / Update Field Coverage above (a read-only field's edit attempt is its own test, Ref 04 §12.3a); a field editable only in some states or for some roles is in the test whose starting state and role allow it (Permission & Authorization Testing). Expected: not saved, the message, and the field keeps its previous value. A step that saves instead is a defect: restore the record's values before the next step, so the next step still carries one violation.
- **Check.** `validate_output.py` warns when a step leaves several fields empty, or a test empties the same field in two steps. Split the step; leave the warning when the fields are optional (valid partitions may be combined).
- **Roles.** Run each test once, as a role the source permits to create or edit; a role sees or enters different fields only through the field-access tests (Permission & Authorization Testing below), which this rule does not repeat.
- **Separate test cases.** A conditionally mandatory field (mandatory only when another value is chosen) follows Decision Table Testing (Ref 02); a field whose emptiness has steps or an outcome other than the refused save gets its own test.
- **Spaces only.** A value of spaces only is not an empty value unless the source says so; then it is one more step here, otherwise an Additional Edge Case (Ref 05 §21.1.2).
- **Unique fields.** Each unique field gets its own duplicate test on Add (the value of an existing record: refused) and, when editing is permitted, on Edit (the value of another existing record: refused, the record keeps its value). A unique value the system generates from other inputs (a code built from a year and a type) is duplicated through those inputs when the source defines how it is built; otherwise the duplicate is a GAP named on the test's Expected Result. Saving an existing record without changing its unique value must succeed: a step of the positive edit test, not a test of its own.

---

## Boundary Test Case Granularity

Each materially different boundary condition is its own test case when it can be validated independently. A closed range gets the 2-value BVA points (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.2): each boundary and its closest neighbour outside — exact minimum and maximum, just below the minimum and just above the maximum; for dates, the exact lower and upper boundaries and the day before and after. A normal in-range value and a value exactly on a boundary are not the same condition, but the in-range value is a separate test only when no boundary test already exercises that valid partition or the source gives it its own behavior.

Example — a date within an inclusive range gets four test cases: equal to the lower boundary, equal to the upper boundary, before the lower boundary, after the upper boundary. Never merge them with wording such as "within or equal to the boundary" or "inside or equal to the allowed range".

---

## Permission & Authorization Testing

Perform permission and authorization testing only when roles, permissions, access restrictions, or authorization rules are defined or supported by the source documents.

Cover applicable scenarios, including:

- Authorized users and Allowed operations per role — each defined role can access and perform every operation the source permits it.
- Unauthorized users and Denied operations per role — each role is prevented from operations that are restricted or not permitted to it.
- Restricted, modification and deletion restrictions — operations subject to permissions, roles, record states, or business conditions are allowed only when those are satisfied.
- Role-specific behavior — available functionality and permitted actions vary correctly by role.
- Multi-profile action coverage — When more than one profile is permitted to perform the same action (Add, Edit, or Delete), generate a separate test case for each profile per action. Do not combine multiple profiles into one test case merely because the action and expected outcome are the same.
- Positive test per restricted action (owner decision, 2026-11-10) — Every action that has a denied test also has, for each role the source names as permitted, a test case in which that role completes the action. This is the same test case "Allowed operations per role" and "Multi-profile action coverage" ask for, not an additional one; the point is that none is missing. A use case's primary actor counts as permitted only for the actions the source says it performs. When the source restricts an action but names no permitted role ("authorized users only"), write no positive test and choose no role: record it as UNDEFINED naming the finding (Ref 09 §1.3) — with an RA workbook in the RTM Coverage Note (Ref 05 §25.1), without one in the Coverage Gaps tab (Ref 05 §25.2.1). `validate_output.py` warns, once per action, where a Permission / Authorization test refuses an action ("cannot edit the Store field") that no other test performs; add the permitted role's test, or leave it when the source permits the action to no role (system fields).
- Attempt without the screen (owner decision, 2026-11-10) — For every screen with permission rules (not a screen of system constants, which no role may change), one Additional Edge Case: a user without the permission reaches the screen's most destructive restricted action (Delete, else Edit, else Add or Approve) without the screen's control, by opening that action's page through its direct link — or, where the team tests at request level, by replaying a permitted user's request. Expected: the action is refused and nothing changes; the refusal message only as the source defines it. A hidden button is not access control. Describe the attempt at the level the source supports — do not invent an endpoint, URL or API; when the source names an API, the test can target it and is source-based. One per screen; where one screen carries several workflow stages and each stage's action is permitted to a different role (a request screen: manager Assign/Return; approver Approve/Reject), one per stage, each attempting that stage's most destructive restricted action (owner decision, 2026-11-30); priority as access control (Ref 04 §10), and the duplicate check of Ref 05 §21.2 applies.
- Field-level access (owner decision, 2026-11-30) — An access matrix of fields (editable, read-only, hidden per role) is tested for every role the access matrix names for an in-scope screen, including a role whose own use case is out of scope (it opens the in-scope screen in the state the matrix covers; Ref 10 §34.5), with two tests per role per screen, and per state only where the source's matrix differs by state or the field exists only in that state (Ref 01 §2.5.1). Between them they check each field the matrix governs for that role (editable, read-only or hidden); no field gets a step of its own just for being a field:
  - Allowed fields: the role changes every field it may edit, saves, reopens the record, and the saved values are checked — not only that a value can be entered. Title: `Verify that the <Role> can edit A, B … on <screen or state>`.
  - Denied fields: the fields with the same access are listed in one step per group (`Try to change: C, D, E`; `Check that F, G are not shown`), with one expected point per group; a failing field is named in its defect. Title: `Verify that the <Role> cannot edit C, D, E on <screen or state>`, and for hidden fields `… and does not see F, G` (Ref 04 Title Rules).
  - A field the source explicitly ties to a workflow action (a fault-handling system's approval use case: "In case of rejection, the approver must provide a rejection reason": Rejection Reason belongs to Reject) is checked in that action's test, allowed or denied, not in these two — unless the role can save the form another way in that state; then these tests check it too. Where the source does not state the tie (an access table marks a return-reason field mandatory R/W for the area manager and the Technician, but never says it is filled only on Return), do not assume it: the field stays in these tests and the unclear tie is a GAP naming its finding (Ref 09 §1.7).
  - A denied workflow action (Accept, Reject, Proceed, Return, Cancel …) for a role in a state is its own test, never merged into these; actions under the same permission rule for the same role and state (Approve and Reject for the Requester on a submitted request) may share one test.
  - A field another use case adds to the same screen joins that role's tests for the screen (or for the state the field exists in), with both use cases traced, not a test of its own.
- Access to data and functionality — users reach only the data, screens, features, and actions permitted for their role, where such restrictions are defined.
- Permission boundaries — behavior when permissions are granted, removed, or changed, where the requirements define such scenarios.
- Users in more than one group or role (owner decision, 2026-11-13) — When two groups or roles differ on the same action or data (granted to one and denied to the other in the source, a Conditional grant counting as granted under its condition; data only when members see or act on only their own group's items), write one test per kind of difference — an action, the data seen — once per permission model, not per screen: a user who holds one differing pair of groups tries the most destructive differing action (Delete, else Edit, else Add or Approve) or views the group-scoped list. How it is classified follows Ref 09. The source shows that a user can hold several groups or roles when it has a directory or IAM group model with managed membership, lists a user under two roles, or says a user may hold several roles — assigning a role to a user, on its own, does not show it. When it shows that and defines how their permissions combine, a Detailed Test Case with that result; when it shows several can be held but not how they combine, a Detailed Test Case classified GAP, the open finding named on its Expected Result line (the RA finding; a `TC Clarifications` row when the RA has none, Ref 05 §25.1; the `Ambiguities` row without an RA); when it does not show that a user can hold several, an Additional Edge Case whose Expected Result records the outcome for the BA to confirm. Never assume all-granted or denial-wins. The duplicate check of Ref 05 §21.2 applies.

Do not infer or invent roles, permissions, access restrictions, or authorization rules that are not defined or supported by the source documents.

**Permission versus system constants.** A rule is a permission rule only when it restricts an action for a **specific role** while another role may perform it — for example, a University Admin cannot add an event to the main academic calendar that the Ministry Admin manages. A rule that makes data a system constant, which **no role** may add, edit, or delete (for example, "it is a constant of the system"), is not a permission rule. Its test cases are typed `Functional` or `Negative`, not `Permission / Authorization`, and their priority follows the ordinary Priority Assignment Rules in `references/04-tc-format-and-quality.md` Section 10, not the P1 criterion for access control.

---

## Multi-Option / Combination Coverage

When a Business Rule, User Story, Acceptance Criterion, or Requirement Analysis item allows multiple options, fields, conditions, or attributes to be selected together, a single-option test case is not sufficient. Apply §7.1: options that share one mechanism and have no option-specific rule, outcome or prohibition are one data-driven test with one representative option, and options whose effects are different decision outcomes are separate tests, one per outcome group (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1); for options the source gives their own behavior, limit or prohibition, and a manageable number of combinations, cover each option individually, each valid pair, each valid multi-option combination, and all options together when explicitly permitted, verifying each is accepted and produces the expected behavior. Write negative test cases for combinations the requirements prohibit or restrict, and only for those. For a large space, do not generate every mathematical combination: apply the most appropriate technique (such as Decision Table or Pairwise Testing) while keeping every required, business-critical, boundary, and exceptional combination, and keep traceability to the item driving the combinations.

---

# 9. Dependency & Integration Test Coverage

Use the **Unified Requirement Baseline established in Section 2** — built from the Requirement Analysis Package when available, the Source BRD, User Stories, Acceptance Criteria, and related business documents — as the basis for dependency and integration coverage.

When a Requirement Analysis Package is available, use its **Dependency & Integration Analysis** as the primary structured source for organizing and tracing this coverage, but do not assume it is complete: validate it against the other sources and add any dependency, integration point, relationship, or impact found only elsewhere.

Cover dependencies and integration points that can affect behavior, data integrity, rules, workflows, transactions, lifecycle, permissions, cross-module or E2E flows, or downstream functionality. Generate only scenarios explicitly defined or reasonably supported by the sources. Do not invent dependencies, integration behavior, failure handling, APIs, services, systems, data exchanges, or cross-module relationships.

---

## 9.1 Dependency & Integration Coverage Categories

Cover, where applicable: entity-to-entity; module-to-module (one module affects, enables, restricts, or consumes another); create-to-manage (created records can be retrieved, managed, updated, processed downstream); parent-to-child (child behavior follows the parent's existence, state, configuration, or lifecycle); configuration-to-transaction (configured settings and rules applied to transactions); workflow; approval; assignment, ownership and delegation; reference / lookup data (including unavailable, inactive, invalid references); data propagation / synchronization; status / lifecycle; cross-module business processes; and role / permission dependencies.

---

## 9.2 Mandatory Dependency Coverage Review

Before generating dependency tests, for each dependency in the Unified Requirement Baseline: map it to its Main Test Scenario(s); identify its source and the dependent functionality; determine the condition that satisfies it, the behavior when satisfied, and the behavior when not satisfied only when defined or reliably supported; identify downstream effects and which §9.3 dimensions (propagation, state, permission, assignment, approval, configuration) affect it, any E2E flow it is part of, the operations it affects (Create, Retrieve, Update, Delete, Manage, Activate, Deactivate, Approve, Assign), and whether materially different conditions need separate test cases.

---

## 9.3 Dependency Behavior Coverage

A dependency is not adequately covered by one test of the satisfied case. Evaluate, where the requirements support them: dependency satisfied; not satisfied (missing, invalid, inactive, unavailable — when the expected behavior is defined or reliably supported); state change after the dependent record exists; modification of dependency data or configuration; deactivation / unavailability; removal; propagation; downstream impact; data integrity of references and associations; workflow, approval, assignment and transition impact; permission impact; and End-to-End impact in a cross-module or multi-step process.

Do not generate every dimension for every dependency; select those the dependency and requirements support. Generate separate test cases when materially different dependency conditions can be validated independently.

---

## 9.4 For Each Applicable Dependency

Apply the §9.3 dimensions the dependency supports, plus: the business outcome it produces and the restrictions it places on actions, transactions, and workflows; data consistency across related entities and modules. Link each dependency test to its Requirement, Dependency, and Main Test Scenario.

---

## 9.5 Dependency-to-Scenario Traceability

Evaluate every applicable dependency against its Main Test Scenario(s). For each, identify: Dependency ID, related Requirement ID(s), Main Test Scenario ID, source / parent entity or functionality, dependent entity or functionality, dependency condition, expected business impact, affected workflow, module, transaction, or process, and applicable test coverage.

Do not write dependency tests as isolated technical checks when the dependency is a documented business process: integrate them into the relevant functional or E2E scenario, keeping explicit dependency traceability.

---

## 9.6 Dependency & Integration Test Design Rules

1. Do not generate test cases for every dependency category by default.
2. Generate dependency and integration tests only when the behavior is supported by the Unified Requirement Baseline.
3. With a Requirement Analysis Package, its Dependency & Integration Analysis is the primary structured baseline.
4. It is not assumed complete; cover supported dependencies found in other sources too.
5. Use the Source BRD and related documents to validate interpretation and resolve conflicts or ambiguities.
6. Do not invent undocumented dependencies, integrations, APIs, services, systems, data exchanges, failure behavior, or cross-module relationships.
7. Do not assume that every entity relationship represents a testable dependency. Generate dependency coverage only when the relationship can affect documented business behavior, data integrity, workflow, transaction processing, permissions, or system behavior.
8. One happy-path dependency test is not sufficient when multiple materially different dependency conditions are defined or reliably supported.
9. Do not generate failure or negative dependency scenarios unless the expected behavior is defined or reliably supported. If such a scenario has meaningful QA value but undefined behavior, consider it under Additional Edge Cases, marked as requiring business confirmation.
10. Do not duplicate functional test cases already covering the same dependency behavior; extend coverage only for an additional condition, relationship, impact, or risk.
11. When one dependency affects several Main Test Scenarios, keep traceability to each and generate separate coverage only when the behavior is materially different.
12. When a dependency crosses modules or business processes, consider E2E coverage where the complete flow is supported.
13. When dependency behavior cannot be determined because requirements are missing or conflicting, raise a Gap / Ambiguity / Clarification rather than inventing it.
14. Prioritize dependency coverage by business impact, risk, workflow criticality, data integrity, and downstream impact.
15. Dependency test cases stay atomic, traceable, and independently executable.

### 9.6.1 Impact-Based Regression Coverage

When a new or changed requirement introduces a behavior, rule, condition, validation, permission, workflow, data relationship, or other change that can affect existing functionality, perform an explicit impact-based regression review before finalizing the Detailed Test Cases.

1. Identify the existing functionality, module, process, workflow, entity, or behavior affected.
2. Use Existing Test Cases, when provided, to find current coverage of it and decide whether to preserve, adapt, or extend it.
3. Determine the regression behavior supported by the change and the validated Unified Requirement Baseline.
4. Generate separate regression coverage in `Detailed Test Cases` when the impacted behavior is a materially distinct, independently verifiable condition.
5. Do not place source-supported impact-based regression tests in `Additional Edge Cases`; `Additional Edge Cases` are reserved for additional QA coverage that is not source-based.
6. Trace the regression test to the new or changed requirement and, where applicable, the affected existing requirement or functionality.
7. Do not generate regression coverage merely because a change exists; there must be a supported, testable impact on existing functionality.
8. If the impact is identified but the expected regression behavior cannot be determined reliably, report a Gap / Ambiguity / Clarification rather than inventing it.

This does not require duplicating an existing test case: if one already validates the impacted behavior under the new requirement, preserve it and extend only when the change adds a condition, relationship, risk, or expected outcome that needs separate validation.

---

## 9.7 Dependency Coverage Completeness Check

Before finalizing, verify that every dependency in the Unified Requirement Baseline was reviewed and is mapped to a Main Test Scenario or explicitly identified as not testable; the applicable §9.3 dimensions are covered (failure only where behavior is defined); tests are traced; no undocumented dependency behavior is presented as a confirmed requirement; no duplicates exist; and coverage is judged by behavior and business impact, not test-case count.

**Dependency and Integration coverage is considered complete only when all applicable dependency behaviors, integration points, conditions, and impacts identified across the Unified Requirement Baseline have been evaluated and appropriately covered or explicitly identified as uncovered.**
