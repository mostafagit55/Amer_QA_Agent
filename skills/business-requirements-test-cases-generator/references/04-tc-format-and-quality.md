# Reference 04 — Test Case Format, Quality Rules & Duplicate Prevention


# 10. Test Case Structure

Return test cases in the following table:

|Module| Main Test Scenario| Test Case ID | Test Case Title | Test Type | Priority | Preconditions | Test Data | Test Steps | Expected Result | Requirement Traceability | Priority Candidate | Automation Candidate | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|


### Test Case Structure Rules

**Module**

Module Name

**Main Test Scenario**

The Main Scenario field identifies the Main Test Scenario the test case belongs to: a business capability, functional area, business process, workflow, or independently testable business operation that groups related test cases. It must not represent an individual validation, boundary condition, test data variation, error message, single positive or negative outcome, field validation, or test step — those are Test Conditions within it.

Structure: Module → Main Test Scenario → Requirement / Business Rule / Test Condition → Test Case (the atomic, independently executable steps, data and expected results for one Test Condition). Example: `Manage Grading Systems` is a Main Test Scenario; `Validate Mandatory Grading System Name` is a Test Condition within it.

#### Primary Source Rule

When a Main Test Scenarios tab or section is available in the Requirement Analysis, it must be the primary source for assigning Main Scenarios: review it first, use its Scenario IDs and Titles exactly wherever possible, and keep traceability to them.

Do not independently recreate, rename, merge, or restructure Main Test Scenarios when an existing Main Test Scenarios analysis is available.

#### Format

If the Scenario ID and Scenario Title are available, concatenate them as `[Scenario ID] / [Scenario Name or Title]` — e.g. `SCN-001 / Manage Education System Metadata`.

#### Assignment Rules

Assign each test case to the most relevant existing Main Test Scenario, aligned with its primary Module or Functional Area. Do not assign multiple unrelated modules or independent functional areas to the same Main Scenario merely because they share similar actions, validations, or behavior. Do not create a new Main Scenario when an appropriate existing one already exists.

#### Cross-Module Scenarios

A test case may be assigned to a Main Scenario involving multiple modules only when the Requirement Analysis or source requirements explicitly define it as a cross-module business process, an integration scenario, a dependency flow, or an end-to-end workflow. Do not combine modules into one Main Scenario to simplify or reduce the number of test cases.

#### Missing Scenario Handling

If no suitable Main Test Scenario exists for a documented requirement: do not silently invent or restructure the hierarchy; identify the missing scenario as a Coverage Gap or Clarification where appropriate; create a new scenario only when the source requirements explicitly support it and it is necessary for complete coverage; and clearly distinguish it from scenarios defined in the Requirement Analysis.

#### Final Rule

The existing Main Test Scenarios tab is the baseline: Requirement Analysis → Main Test Scenarios → Test Case Assignment.


**Test Case ID**

* Assign a unique, stable identifier (unchanged across revisions) to each test case, prefixed by the Feature or Functional Area rather than the high-level Module, with one naming convention throughout.
* Use one sequential numbering across the whole test suite; the prefix still identifies the Feature or Functional Area.

Pattern: `TC-[Module]-[SEQUENTIAL NUMBER]` — e.g. `TC-COURSE-001`, `TC-COURSE-002`, `TC-Student-003`, `TC-Student-004`, `TC-Resources-005`.

Unique — no two test cases share an ID. Do not restart or reset the Sequential Number when the Module changes: the number continues from the last number of the previous module, so every number is unique across the suite and the last number equals the test case count. The `Additional Edge Cases` tab keeps its own sequence (`REC-001`, `REC-002`, …), continuous in the same way.

**Test Case Title**

The title must be clear, concise, specific, action-oriented, atomic, and understandable alone.

### Title Rules

* **Every Test Case Title must start with `Verify that`.** Do not omit, replace, or rephrase it (`Check`, `Validate`, `Test`, or similar).
* **Titles when the outcome is not known yet (GAP, a conflict, a value to confirm; owner decision, 2026-11-16).** The title still starts with `Verify that` and names the behavior under test in the reading the test is written on (the source's own wording, or the reading Ref 09 tells you to test); the doubt goes in the Expected Result as the GAP, never in the title. When Ref 09 asks to try both readings of a conflict, write one test per reading, each titled in its own reading. Good: `Verify that a work order rejected for a technician reason returns to the technicians assigned in the first place` (Expected Result: `GAP (AMB-003): ...`). Avoid: `Verify that the outcome of a technician-reason rejection is recorded`, `Verify that the BA-confirmed outcome applies when ...`.
* One specific condition or business behavior per title — one atomic, independently verifiable objective. A test that checks several outcomes of one action (§12.3) is titled by the action or behavior, not by each check (owner decision, 2026-11-30): `Verify that the area manager assigns one technician and a store to an ON GOING request`, with the routing, the stamped date and the mail as its verification points. Per-role field-access tests (Ref 03 "Field-level access") name their fields, one title each: `Verify that the Technician can edit A, B on an ON GOING request` and `Verify that the Technician cannot edit C, D on an ON GOING request` (hidden fields: `… and does not see E`) — `validate_output.py` reads the first as the permitted action for another role's denial.
* Include the business condition only when needed to distinguish the scenario; name the exact boundary, state, role, condition or validation tested.
* Use the source's terminology and the exact user profile / role terminology of the Unified Requirement Baseline; never a generic actor such as `User` when the source identifies a specific role or profile.
* Avoid vague, generic, implementation-focused, or overly broad wording.

### GAP Flags

A GAP is named in the Expected Result as `GAP (<finding ID>): <what is unknown>` (Ref 09 §1.7); a BA answer reaches the test by that ID (Ref 11).

**A gap that applies to every test (owner decision, 2026-11-29).** When one missing fact affects every test alike - an API spec with no server or base URL, so every test's environment is unknown - it is stated once: one finding, plus the shared placeholder it names (`[BASE_URL]`) in each test's Preconditions or Test Data, not as a GAP flag on every test. The finding's row names it with the marker `shared placeholder: [BASE_URL]` (several: `shared placeholder: [BASE_URL], [API_KEY]`), so the answer replaces it in every test (Ref 11); other bracketed values the finding only quotes are not shared placeholders. GAP flags stay for gaps that change what a particular test asserts or does.

### Actor / User Identification Rule

The actor must be explicitly identified in the title whenever it affects the ability to access, perform, complete, or obtain the outcome of the tested behavior: access, Permission / Authorization, role-specific functionality, workflow actions, approvals, assignments, restrictions, or role-dependent behavior — even when the Test Type is not Permission / Authorization. Do not rely only on Preconditions or Test Steps to identify such an actor. When the actor does not materially affect the behavior, the role is not needed.

Good: `Verify that the Viewer cannot delete a Course.` Avoid (when the role matters): `Verify that the Course cannot be deleted.`

The actor in the title must be consistent with Roles / Permissions, Preconditions, Test Steps, Expected Result and Requirement Traceability.

### Do Not Combine Independent Conditions

Do not combine multiple independently testable conditions, scenarios, boundaries, roles, starting states, or decision outcomes into a single Test Case Title (a chain of valid transitions is one test, §12.3).

**What is one condition (owner decision, 2026-11-30).** The outcomes of one action, run once with the same data, role and state, are one condition: its verification points, each a step with a step-referenced expected result (§12.3). Split into separate test cases only as §12.3 lists (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.4): a different partition or boundary point of the same input, an invalid partition, a different decision outcome, starting state, role or group, or different preconditions or a separate run; valid partitions of different inputs may share one positive test (Each Choice), and one test may chain several valid transitions. Avoid combined expressions such as `inside or equal to`, `minimum and maximum`, `before, within, or after`, `valid or invalid`, `lower and upper boundary`, `accepted or rejected depending on the condition` — unless the conditions form one indivisible business scenario.

**Exception — screen text, validation messages, and right-to-left layout (owner decision, 2026-11-30).** In a multilingual system, the language every other test already runs in has its screen text and messages checked inside those tests; each other supported language gets one test case per screen per other language, with its screen text, its validation messages and (when its direction differs) its layout direction as steps. See `references/03-coverage-and-test-cases.md`, *Screen text in every supported language* and *Right-to-left layout*.

### Boundary-Specific Title Rules

Name the exact boundary condition tested; never combine a normal valid condition with a boundary in one title. Where applicable, separate titles for the 2-value BVA points (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.2) — each boundary and its closest neighbour outside: exactly equal to the lower boundary, exactly equal to the upper boundary, immediately below the lower boundary, immediately above the upper boundary — and for a value within the valid range only when no boundary test already exercises that valid partition or the source gives it its own behavior.

### Good Examples

`Verify that a Semester is accepted when its Start Date exactly matches the parent Year's Start Date.`

### Avoid

❌ `Check Course Code.` ❌ `Verify that the dates are valid.` ❌ `Verify that a user can delete a Semester.` (when the source names a role whose permission affects the action)

### Recommended Title Patterns

* Functional: `Verify that [User Profile/Role] can [perform action] when [specific condition].` — or, when the actor is not relevant, `Verify that the system [performs the action] when [specific condition].`
* Negative: `Verify that the system prevents [User Profile/Role] from [performing action] when [specific invalid condition].`
* Boundary: `Verify that [field/value] is [accepted/rejected] when it is exactly [specific boundary condition].`
* Permission: `Verify that [User Profile/Role] can/cannot [perform action] when [permission or access condition].`
* Workflow: `Verify that [User Profile/Role] can/cannot [perform action] when the record is in [specific status/state].`

### Expected Outcome

Include the expected outcome in the title only when needed to distinguish the scenario; do not combine several outcomes in it. The full expected behavior always goes in the **Expected Result** field.

### Final Title Validation

Before finalizing, check every title against the rules above; it must be understandable without reading the Test Steps.

### Final Rule

A Test Case Title describes **one clear test scenario, one primary condition, and the applicable actor when the actor affects the behavior**, and starts with `Verify that`.

**Priority**

Assign exactly one priority to each test case, from its risk level (likelihood × impact, *Priority Assignment Rules*) and regression importance. The `Priority` field MUST contain only `P1` (Critical / Smoke), `P2` (Core Regression) or `P3` (Edge / Nice-to-Have).

### Priority Assignment Rules

**This section is the single definition of `Priority` (V5.15).** `references/05-output-and-reporting.md` Section 18 lists the risk factors to weigh, but it does not define the levels — assign them from the lists below.

**Risk level decides (owner decision, 2026-11-30, ISTQB FL v4.0.1 §5.2.3).** Priority follows the risk level of what the test covers: risk level = likelihood × impact — how likely the behavior is to fail, times the business impact if it does. The lists below describe the levels; a test reaches a level by its risk level, never by its category alone. Access-control and security tests are P1 when their risk level is high, otherwise P2 or P3 by the same measure.

* **P1 — Critical / Smoke:** critical business functionality; core system availability or usability; high-impact business rules; critical workflows validated in every smoke cycle; failure would significantly prevent essential operations; security and access control whose risk level is high.
* **P2 — Core Regression:** important core functionality; standard business workflows; main validations and business rules; regular regression coverage; failure has meaningful impact but does not block the core system.
* **P3 — Edge / Nice-to-Have:** edge cases or lower-risk conditions; secondary or rarely used functionality; additional coverage with lower business impact; UI/UX behaviour with limited business impact; useful coverage not needed for smoke or core regression.

### Mandatory Priority Output Rule

The `Priority` field MUST contain only `P1`, `P2`, or `P3`. Do NOT output `High`, `Medium`, `Low`, `Critical`, `Major`, `Minor`, `Yes`, `No`, Boolean values, combined values such as `P1 - Critical`, or any other classification. The descriptive meaning is for classification only and MUST NOT replace the stored value.

### Priority Candidate Relationship

**Resolution note (V5.3).** `Priority Candidate` is a curated QA selection (*QA-Based Candidate Selection*, *No-Candidate Rule*, *Mandatory QA Decision Rule* below), never an automatic mapping from `Priority`. The table is only the **vocabulary** rule: which label belongs to which tier *when a candidate is assigned*.

**What the label names (V5.10).** The **narrowest suite the test case earns a place in** (smoke ⊂ regression ⊂ full pass), so a `P1` test case may legitimately carry `P2 (regression)` when it is a poor smoke candidate (heavy setup, seeded data, slow). The relationship is **not** one-to-one: `scripts/validate_output.py` verifies the vocabulary only. `N/A` remains valid at every priority.

| Priority | Priority Candidate  |
| -------- | ------------------- |
| `P1`     | `P1 (smoke)`        |
| `P2`     | `P2 (regression)`   |
| `P3`     | `P3 (nice-to-have)` |

**Test Type**

Assign one or more test types that represent what the test is intended to validate, with consistent terminology; never arbitrarily or merely because a type is generally applicable to the feature. Applicable types include: Functional, Negative, Boundary, UI, Security, Integration, Regression, Permission / Authorization, Workflow, Localization / Internationalization, Cross-Browser / Browser Compatibility, Cross-Platform / Device Compatibility, Responsive / UI Compatibility, Accessibility, Performance, Load, Stress, Concurrency, End-to-End, Usability, Configuration, Compatibility, Data Integrity, Data Migration, Recovery, Resilience.


**Preconditions**

Define everything that must already hold before execution: system state and existing records (entity, transaction or workflow status), the user account, role/profile and permissions, system or business configuration, test data to exist or be prepared, and dependencies or integration state. Preconditions are specific, verifiable, and independent of the test steps.

**Preconditions vs Test Steps Rule**

Navigation and actions the tester performs while executing the test are Test Steps, not Preconditions — unless they are outside the scope of the tested behavior and needed only to establish the starting state. Preconditions never describe the actions being validated.

Example: `A University is configured in the system. The user is logged in with the University Administrator role. A valid academic period exists in the selected University.`

**Test Steps**

* Number steps sequentially; one clear, atomic, directly executable action per step (no "and" joining actions unless they are one atomic action).
* Describe the action, not the outcome.
* Keep steps UI-agnostic where possible, using the requirements' terminology.
* Include all inputs, conditions and values needed; steps must be reproducible by another tester.

**Test Steps Execution Rule**

Logging in, navigating, selecting records, entering data, submitting and workflow actions are Test Steps when part of the execution. Do not place expected outcomes, validations, or pass/fail conclusions within the Test Steps; they belong in the Expected Result.

Example: `1- Select a University with an active Academic Calendar. 2- Select the required Academic Period. 3- Enter a Start Date that exceeds the allowed deviation by one day. 4- Submit the specialization details.`

**Expected Result**

The Expected Result states, in complete sentences, the specific observable outcome of the condition tested — the values, data, state or status transition, validation, error or warning, authorization outcome, and UI behavior where the requirement makes it relevant — in enough detail that a tester can objectively decide Pass or Fail. When a test has several verification points, cover them all without adding unsupported behavior. Never a generic success statement in place of the business outcome: not "System works correctly", "Functionality works as expected", "Data is handled correctly", "The operation is successful".

For Add, Edit, Delete, Activate, Deactivate and other data-changing operations, and wherever the requirement defines or reliably supports a dependency, integration, reference, data propagation, synchronization or downstream relationship, describe the expected impact on the affected screens, modules, entities or processes, naming the affected area. Do not assume a change is reflected elsewhere unless the requirements support the relationship and its impact.

Good: `The grading system is updated successfully, and the updated grading system name is reflected in the Course Configuration screen where the grading system is referenced, as defined by the requirement.` Avoid: `The grading system is updated correctly everywhere.`

**Expected Result Granularity Rules**

One Expected Result belongs to one scenario: do not include unrelated outcomes of different scenarios.

**Per-step expected results (owner decision, 2026-11-30).** When a test has more than one verification point, each expected line starts with the step it follows, `Step N: …` (`Step 3: The request moves to the technicians' queue.`); several lines may share a step, and GAP lines and Backend check lines may carry it too (`Step 3: Backend check (FA-Latest): ...`, `Step 3: GAP (AMB-005): ...`). A one-point test may omit it. A failing line then names the step and the point that failed, so a merged test (§12.3) loses nothing a split one showed. `validate_output.py` fails a `Step N:` that names a step number the test does not have and a line that looks like a step reference but is not one (`Step 3. …`, `Steps 2-3: …`, `Step2: …`), and warns (without failing, so older workbooks stay valid) on a test with two or more steps and two or more expected points (an indented line continues the point above) and no `Step N:` reference. The builder refuses an empty step. `scripts/to_agentex.py` attaches each such line to its step (Ref 10 §34.6).

**Messages the source does not define (owner decision, 2026-11-15).** When a rejection, warning or confirmation has no message text in the source, the Expected Result asserts the outcome (not saved, blocked, status unchanged) and that a message is shown, and names the missing text as a GAP: `message text: GAP (<finding ID>) - not defined` — with an RA its finding (one grouped finding covers every undefined message; when the RA has none, one `TC Clarifications` row), without one a row in `Ambiguities`. This applies to the negative test that owns the rule; the other-language test of the screen (Ref 03 "Screen text in every supported language") still asserts the meaning only. Never reuse a message the source defines for another condition: 'Invalid Employee ID.' belongs to "employee not found" (a manufacturing SRS, E1), not to an inactive employee. Never write a message of your own as the expected text.

**Backend checks (owner decisions, 2026-11-19 and 2026-11-20).** A tester checks what an action stored or sent, not only what the screen shows: a screen can show a value the save did not keep. One line per place, `Backend check (<place>): <what to verify>`, goes in the Expected Result of:
- every test that performs an action that stores or changes data - create, edit, delete, a status change, an approval, an import - and every negative test that attempts such an action and is refused (rejected input, a blocked delete), whose line says what must not be stored or changed (`Backend check (...): no product profile is stored for [ITEM-X].`). A test where the user never reaches the action (a hidden button, a screen the role cannot open) gets none, unless it reaches the action another way (Ref 03 "Attempt without the screen");
- every test whose outcome lands where no screen the test opens shows it: another module or system, an audit log, a message sent, a value stored in the background.

A test that stores and sends nothing (page layout, texts, a lookup, a read-only view) gets none. A general logging or monitoring section (owner decision, 2026-11-20; a manufacturing SRS, 4.3 "Records validation failures, interface timeouts, and rollback transactions", 4.7 alerts to a monitoring tool) is not a place for every test: it gets its own test or two, and where it does not say which log (the audit trail the user sees, or a technical log on the server) and who can read it, one question for the BA - no backend line is repeated on every negative test. The audit trail of an action (who, when, what changed) stays on that action's tests. Every test that performs the action gets the line - each role, create and edit alike (manufacturing SRS trial 2026-11-19: the Planner's delete test checked the AuditLog, the Administrator's same delete did not). A line is a pass/fail point like any other; when the place is a screen, the Test Steps end by opening it (open [ITEM-A] in the Inventory module). When the test environment gives no way to check it (no database access, no API), the tester reports that line as not checked - neither passed nor failed.

**What to verify** comes from the source and the test: the record, and the values the test entered or the source states (`stored with Safety Stock 10`; `the Create entry carries User ID, timestamp and operation type`). Assert only what the source says lands there: "the record is visible in Inventory" gives the record, not fields of your choice.

**The place**, the first that applies - never invent a table, column, endpoint, query or log name:
1. A query or request from the project's agentex catalog, when the user gives it (`integration/**/*_db.json`, `*_api.json`), in agentex's own step form: `Backend check (db: erp-db.product-by-item(item=ITM-1001)): one row with Safety Stock 10.` Only names that are in the catalog; never SQL.
2. The place the source names - an entity or table, a field, an interface or API, an audit log, a receiving module - copied as the source writes it. Not a name joined from its words ("Sales module" where the source writes "Inventory, Sales, and Costing modules/ERP Settings" is joined; write `Sales`, one of the modules it lists), and not an RA name the source does not write (an RA relationship or dependency points to the source line; the name comes from that line). Example (a manufacturing SRS, 3.1.1, "Synchronizes product master data (item codes, UoM, safety stock) between Manufacturing and Inventory Module/ERP Settings"): `Backend check (Inventory Module/ERP Settings): [ITEM-A] shows Safety Stock 10, the value saved on the product profile.`
3. Otherwise `Backend check (storage not named in the source): the product profile for [ITEM-A] is stored with Safety Stock 10.` The tester knows where to look; no finding is raised for it.

`validate_output.py` fails an Expected Result that uses one of these phrases ("works correctly", "works as expected", "as expected", "handled correctly", "the operation is successful", "without any issues", …). Text inside quotes is skipped: a system message such as 'The operation was successful.' is the source's wording, not a vague result.


**Test Data**

* Define every value needed to execute the test case. Use the explicit values, limits, ranges, formats or thresholds the source defines; never invent business-specific values the requirements do not support.
* When the source gives no value, use a distinct, meaningful placeholder that names the missing value; when it defines a boundary, format, or rule instead, derive the data from that rule, state it relative to the rule (a value equal to the configured maximum length; a duplicate of an existing record), and document the derivation basis.
* Identify data type, format or valid range where relevant; keep data consistent with the preconditions and steps.
* Keep data independent per test case where possible: never rely on data created by a previous test case unless the dependency is explicit in the Preconditions. Data that must be created first is defined in the Preconditions, not the Test Steps.

**Test Data Design Strategy**

Select data deliberately for the condition under test (valid, invalid, boundary, duplicate, existing or non-existing, parent/child, role-, state- or configuration-specific) — never generic or vague data where a specific value, relationship, state or boundary is required, and never data that needs undocumented assumptions to execute.


**Requirement Traceability**

Reference the relevant User Story, Acceptance Criteria, Business Rule, Data Requirement or Relationship Requirement. Example: `ACD-US04-AC02, ACD-US04-BR01`

### Source Evidence and Traceability Rule

Every source-based test case must trace to at least one documented source item of the Unified Requirement Baseline (business requirement, user story, acceptance criterion, business rule, functional requirement, documented workflow, validation, dependency or business scenario). When it validates several, keep all their identifiers.

Do not create, modify, normalize, or invent requirement identifiers.

A test case without sufficient source support must not be presented as source-based: a test from QA risk or professional judgment is classified and reported under the Additional Edge Cases rules.

**Priority Candidate**

`Priority Candidate` is an optional QA classification marking test cases that are strong candidates for a Smoke, Regression, or Nice-to-Have suite: `P1 (smoke)`, `P2 (regression)`, `P3 (nice-to-have)`.

**Do NOT assign a Priority Candidate to every test case.** Evaluate each test case independently; a test case may have any Priority without being a candidate.

### QA-Based Candidate Selection

Weigh business and functional criticality, risk and user impact, execution frequency, regression value, whether failure blocks a core workflow, stability, and unique coverage compared with other selected candidates.

Do NOT select a test case as a candidate merely because it has a particular Priority: `Priority = P1` does **not automatically mean** `Priority Candidate = P1 (smoke)` (likewise P2 and P3).

### Candidate Selection Rules

#### P1 (smoke)

Only for a genuinely critical, representative capability (core functionality, essential workflows and transactions, critical access control or integrations, high-impact business rules, end-to-end critical paths) — not every P1 test case. Avoid several tests with substantially the same Smoke coverage.

#### P2 (regression)

For meaningful reusable core Regression coverage. Prefer core functionality, important rules and validations, frequently used workflows, high-risk regression areas, and important cross-module integrations. Do not automatically select all P2 test cases; prefer the smallest practical set with strong regression coverage.

#### P3 (nice-to-have)

Only for useful coverage not critical enough for Smoke or Core Regression; never for every P3 test case simply because its Priority is P3.

### No-Candidate Rule

A test case without sufficient value for any suite has no candidate — a valid and expected outcome: set `Priority Candidate = N/A`. Do NOT use `Yes`, `No`, `True`, `False`, Boolean values, or automatic mapping based only on Priority.

### Priority vs. Priority Candidate

| Field                | Purpose                                                                                    | Mandatory for Every Test Case? |
| -------------------- | ------------------------------------------------------------------------------------------ | ------------------------------ |
| `Priority`           | Defines the relative importance/risk of the individual test case                           | Yes                            |
| `Priority Candidate` | Identifies whether the test case is worth selecting for a specific reusable coverage suite | No                             |

### Mandatory QA Decision Rule

The model MUST behave as a Senior QA Engineer when assigning `Priority Candidate`: set the `Priority`, judge the actual value against test cases covering similar functionality, avoid redundant or low-value candidates, and leave `N/A` when no classification is justified.

**Priority is an input to the decision, not the decision itself.** The objective is a **curated and risk-based Smoke/Regression candidate set**.

**Automation Candidate**

* `Yes` or `No`
* Include a brief rationale.

### Automation Candidate Assessment

Strong candidates are stable, repeatable, frequently executed, regression-critical, with deterministic results and reliable data and setup; weaker ones are exploratory, subjective, often changing, rarely run, or depend on unstable UI or uncontrolled dependencies. Do not mark a test case `Yes` merely because it can technically be automated. The rationale names the deciding factors.

---

**Status**

Set `Status` to `Not Executed` for every generated test case. The one exception is an update against a previous delivery (Ref 12): a test that no longer applies is `N/A`, with an `N/A Reason`.

This skill never runs the system under test, so no generated row can carry a result. Write `Pass`, `Fail`, `Blocked`, or any other execution outcome only when the user supplies real execution evidence and explicitly asks for it to be recorded. This is the field-level expression of Core Rule 4 (`No execution results`).

The rule applies to both the `Detailed Test Cases` and the `Additional Edge Cases` tabs, matching the Additional Edge Cases field rule in `references/05-output-and-reporting.md` (Section 21.4).

An empty `Status` cell is also a defect: the column is mandatory, so a blank value fails the field-level integrity check in `references/09-decisions-and-reconciliation.md` (§2.3).

# 11. Test Case Quality Rules

Every generated test case must satisfy the following quality criteria (the field rules of §10 and the split and merge rules of §12 apply).

### 11.1 Atomicity and Objective

* Test **one clear, atomic, and independently verifiable behavior or condition**, with one primary objective.
* Conditions that differ in partition or boundary point of the same input, that carry an invalid partition, that start from a different state, run as a different role or group, need different preconditions or a separate run, or lead to different decision outcomes are separate test cases; valid partitions of different inputs may share one positive test (Each Choice) and one test may chain several valid transitions (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.4) — including normal valid vs boundary conditions, and different boundary points such as minimum and maximum. Outcomes of one action run once are verification points of one test case, even when each can fail on its own; options sharing one mechanism (Ref 03 §7.1) and omitted optional fields are data rows of one test; one violation per execution (§12.3, owner decision, 2026-11-30).

### 11.2 Preconditions

As in §10 **Preconditions**: clear, verifiable, separate from the step actions, never relying on the result of another test case.

### 11.3 Test Steps

As in §10 **Test Steps**: executable by another QA Engineer without interpretation.

### 11.4 Expected Result

As in §10 **Expected Result**: observable, specific enough to decide pass or fail, with no vague statements and no unrelated outcomes of different scenarios.

### 11.5 Traceability

Every source-based test case traces to at least one applicable User Story, Acceptance Criteria, Business Rule, Functional Requirement, Non-Functional Requirement, Data Requirement, Relationship Requirement or Dependency; preserves the original requirement IDs; traces to the specific behavior validated. Do not use traceability to justify behavior the referenced requirement does not define or support.

### 11.6 Test Type Classification

Classify each test case by its actual primary objective, using the Test Type list in §10. Do not assign a test type merely because it is generally applicable to the feature.

### 11.7 Scenario and Boundary Granularity

Create separate test cases when the scenario differs materially by a partition, boundary value or position of the same input, an invalid partition, business condition, user role or group, permission, starting workflow state or record status, entity relationship or dependency condition that needs its own preconditions, or decision outcome — not by valid partitions of different inputs, which may share one positive test (Each Choice), not by the valid transitions one test chains, and not by the several outcomes one action produces in one run, which are verification points of one test case (§12.3; owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.2, §4.2.4). Example: for an inclusive date range, each boundary and its closest neighbour outside the range are separate test cases (2-value BVA, Ref 02 principle 11) — never one.

### 11.8 Business Rule Coverage

If one Business Rule requires multiple independently testable scenarios (several conditions, decision outcomes, boundary points, roles, starting states, partitions of the same input, invalid partitions, or behaviors), create multiple test cases (valid partitions of different inputs may share one positive test and valid transitions may be chained, §12.3; owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.4), all traceable to the same Business Rule. Do not force an entire Business Rule into a single test case.

### 11.9 No Unsupported Behavior

Every source-based test case must be supported by the source documents and/or the validated Requirement Analysis. Do not introduce undocumented business rules, validations, permissions, workflows, calculations, limits or thresholds, or unsupported expected results.

A valuable scenario not explicitly defined but recommended from a QA perspective is classified as:

**Additional Edge Case — Not Explicitly Defined in Source**

and never presented as documented business behavior.

### 11.10 Duplicate Prevention

Before finalizing each test case, verify it does not duplicate another in objective, condition, role, state, test data, expected outcome and requirement behavior (§12). Two test cases are not duplicates merely because they belong to the same requirement; conversely, do not create separate test cases by changing wording when behavior and condition are identical.

### 11.11 Independence and Maintainability

Every test case is independently executable, reproducible and maintainable, with no hidden dependency on another test case's outcome; use preconditions to establish required states.

### 11.12 Final Quality Gate

Include a test case only if it meets §11.1–§11.11: **one primary objective**, independent conditions separated, clear preconditions, atomic steps, an unambiguous expected result, supported traceability, an accurate test type, no duplicate, no unsupported behavior.

---

# 12. Duplicate Test Case Prevention

Before finalizing the suite, review it for duplicates of the same behavior, broad test cases combining independently testable scenarios, and artificially separated test cases with no added QA value.

## 12.1 Duplicate Detection

Compare test cases by: objective, business behavior, test condition, input or equivalence partition, boundary condition, user role/profile, permission, workflow state, record status, entity or dependency condition, test data, expected result, and requirement or Business Rule behavior.

Two test cases are duplicates when they validate the **same atomic behavior under the same materially relevant condition**, even if their wording, steps, or titles differ. A different title or step wording, or the same requirement, Business Rule or feature, does not justify a new test case.

## 12.2 Merge Rule

Merge test cases only when they validate the **same atomic behavior**, under materially equivalent conditions, with the same expected outcome. Do not merge merely because they share a requirement, Business Rule, Main Test Scenario, field, workflow or functional area: related is not duplicate. This rule does not keep apart the verification points of one action (owner decision, 2026-11-30): outcomes of one action run once with the same data, role and state belong in one test case under §12.3, even when they differ (a record saved, a mail sent, a date stamped).

## 12.3 Split Rule (owner decision, 2026-11-30)

The outcomes of **one action, run once with the same data, role and state**, are **verification points of one test case**: each is a step-referenced expected result (`Step N: …`, §10 Expected Result), and a failing point is named in its defect. The routing of a submitted request, the date the submit stamps, the mail it sends and the confirmation it shows are four points of the submit test, not four tests.

**What splits a test (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.4).** Valid partitions of different inputs may share one positive test (Each Choice coverage, §4.2.1), and one test may chain several valid transitions (§4.2.4: "One test case may, and usually will, cover several transitions"). Split into separate test cases only for: a different partition of the same input (each boundary point too, Ref 02 principle 11); an invalid partition; a different decision outcome (accepted versus rejected, routed to A versus B); a different starting state; a different role or group (Ref 03 Permission & Authorization Testing); outcomes that need different preconditions or a separate run (another clock, a second record, a timer, another session). Each invalid input or violated rule is its own test, one invalid partition per test: an execution never carries two violations, since the first refusal hides the second (empty mandatory fields: Ref 03 Mandatory and Unique Fields).

Two variations are data rows of one test, not splits: options sharing one mechanism (Ref 03 §7.1), tested with one representative option, and omitted optional fields (Ref 03 §8 Positive Testing), a Test Data variant or step of the positive test.

Example: `Verify that a Semester date is accepted when it is within or equal to the parent Year's date range.` becomes separate test cases for a date exactly equal to the lower boundary and a date exactly equal to the upper boundary, each with its rejected neighbour outside the range as its own test (Ref 02 principle 11). Likewise never combine minimum and maximum boundaries, lower and upper violations, normal and exact boundary values, authorized and unauthorized roles, different workflow states, or different decision outcomes; a chain of valid transitions from one starting state is one test, not a combination of workflow states.

**System-filled fields** are this rule applied to the fields one action fills from one source; see §12.3a.

## 12.3a System-Filled Fields (owner decision, 2026-11-09)

**System-filled fields.** One action that fills several fields — a selection that auto-populates, default values on a new form, a copy from another record or template, values the system stamps on save — is one test case per action and source: the Expected Result lists each field with its expected value, one per line, each in `Step N:` form for the step that fills it (`Step 2: Brand: Acme, as on [ITEM-A].`). The source is where the values are read from (the selected record, the template, the user session, the system clock); when the requirement does not name a field's source, it is the action's source.
- A field with a rule of its own — read-only, validated, calculated (a value the source says is computed — a valuation, total or conversion — not merely read), a generated number with a format, sequence or uniqueness rule, or filled from a different source — follows §12.3 (aligned 2026-11-30): fields produced by the same action in the same run are verification points of that action's test, each its own `Step N:` line (the computed total, the generated number's format, the read-only state shown after the fill); a check that needs its own data or run (an edit attempted on the read-only field, a sequence across two records, a year rollover, a source change) gets its own test case.
- A field with an open finding stays in the main test, with the finding named as a GAP on its Expected Result line — whether the finding names the field or the whole requirement.
- A field that is both filled and then entered or edited by the user: its fill is checked in the main test; its user checks are user-entered checks (editable, format: one test case per field; mandatory: Ref 03 Mandatory and Unique Fields).

Where the action is a selection or a copy, also cover what the happy path does not:
- a different selection refreshes every filled field (a Detailed Test Case when the source says the selection fills them);
- the source record lacks a value (an item with no brand);
- the source record is inactive or deleted (one test case each);
- a filled field edited by the user, then the selection changed;
- after save, whether the field follows later changes in its source or keeps the saved value.
Where the source defines one of the last four, it is a Detailed Test Case. Where it does not: name the GAP in the Expected Result of a Detailed Test Case that already performs that step for this action (an inactive-record test of the same selection counts, whichever requirement it traces to); otherwise write an Additional Edge Case.

This was the first case of the Ref 04 §12.3 rule (owner decision, 2026-11-09; generalized in §12.3 on 2026-11-30): the fields are verification points of one behavior, not separate objectives, and a failing field is named in its defect. Fields the user enters are not grouped — a format or length check stays one test case per field, since each needs its own data and run; empty mandatory fields are steps of one test (Ref 03 Mandatory and Unique Fields) — the access-matrix rule (two tests per role per screen, Ref 01 §2.5.1) and the value-list rule (Ref 03 §7.11) apply as written there.

## 12.4 Boundary Preservation Rule

Boundary test cases must not be merged merely because they belong to the same boundary analysis. Keep separate test cases, where applicable, for the exact minimum and maximum, immediately below the minimum and above the maximum, the lower and upper date boundary, and before and after the allowed range; each names the **specific boundary condition** it validates.

## 12.5 Requirement and Business Rule Preservation

One requirement or Business Rule may legitimately produce several test cases (different valid or invalid conditions, boundary values, roles, workflow states, decision outcomes), sharing its ID. Do not merge multiple test cases into one simply because they trace to the same requirement — and do not keep apart verification points of one action (§12.3) because they trace to different requirements: the one test carries all their IDs (owner decision, 2026-11-30).

## 12.6 Scenario Equivalence Check

Before deciding that two test cases are duplicates, compare **Objective + Condition + Context + Expected Outcome** (Objective = the behavior validated; Condition = the specific input or business condition; Context = role, state, configuration, dependency, or relationship; Expected Outcome = the expected system behavior). If any is materially different, keep them separate. Two tests that run the same action with the same data, role and state and differ only in which outcome they check are not different here: their checks are verification points of one test case (§12.3, owner decision, 2026-11-30).

## 12.7 Do Not Over-Split

Do not split test cases merely to create more test cases. Keep conditions together when they are inseparable parts of one atomic business action or one indivisible workflow behavior, cannot meaningfully be executed independently, or cannot produce materially different defects or outcomes. The goal is **meaningful atomicity**, not maximum test case count.

## 12.8 Final Duplicate and Granularity Validation

Before finalizing, check the suite against §12.1–§12.7: no duplicate atomic behavior, no merged independent conditions, no artificial splits, and neither wording nor shared traceability alone creates or removes a test case.

### Final Rule

**Merge only equivalent atomic behaviors. Split materially different independent scenarios.** The outcomes of one action run once are one scenario's verification points (§12.3). The suite balances no duplication, atomic objectives, complete boundary and scenario coverage, clear traceability, maintainability and practical execution.
