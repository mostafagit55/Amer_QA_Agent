# Reference 05 — Output Structure, RTM, Statistics, Dashboard, Recommendations & Gaps


# 13. Requirement Traceability Matrix (RTM)

Create a Requirement Traceability Matrix (RTM) that maps every requirement to its corresponding test cases.

| Requirement ID | Requirement Type | Requirement Description | Test Case IDs | Coverage Status |
|---|---|---|---|---|

Requirement Type is one of these, by the kind of row (owner decision, 2026-11-16; `validate_output.py` refuses any other value):

* User Story — a story row (`US-01`, `ST-12`)
* Use Case — a use-case row (`UC001`, `UC-MFC-003`), including the partly-covered-through-its-ACs row of Ref 05 §25.1; without an RA, a per-item row under the use-case ID (Ref 10 §34.2, a source with no AC IDs) takes its item's kind instead (Acceptance Criteria, Business Rule, Data Requirement)
* Acceptance Criteria — an AC row (`UC001-AC03`, `US-01-AC02`)
* Business Rule — a rule, validation, constraint or SRS item row (`LV-BR-04`, `F-10`, `RA-021` when the RA typed it so)
* Data Requirement — a data-dictionary or field row
* Relationship Requirement — an entity-relationship row (`REL-03`)
* Dependency — an RA Dependencies row (`DEP-07`)
* Workflow State — a workflow-state row (`WF-01 Returned`)
* E2E Flow — an RA E2E flow row (`E2E-01`)
* Finding — a scope-level gap or ambiguity row (`GAP-002`, `AMB-017`, `TCQ-001`); the same type for the row a BA answer adds under its finding's ID (Ref 11 step 3). A blank type is refused.

With an RA, take the type from the RA row's `source_type` (Acceptance Criterion → Acceptance Criteria, User Story → User Story, Data Dictionary → Data Requirement, every other source type → Business Rule; the row's `req_type` — Permission, State, Validation… — does not change it) and from the tab the ID comes from (Dependencies → Dependency, Workflows & States → Workflow State, E2E Flow → E2E Flow, Coverage Gaps / Ambiguities → Finding). A UC row typed Relationship Requirement, or a DEP row typed Business Rule, is wrong even though the value is in the list.

Coverage Status must contain only one of:

* `Covered` — the linked test cases cover all applicable Coverage Obligations of the requirement.
* `Partially Covered` — at least one test case is linked, but one or more applicable obligations remain uncovered; explain the uncovered part in the RTM `Coverage Note` (with an RA, §25.1) or the `Coverage Gaps` tab (without one, §25.2.1).
* `Not Covered` — no Detailed Test Case is linked; Test Case IDs is `—`, or lists only Additional Edge Cases; explain why in the same place.

A row marked `Covered` or `Partially Covered` must name at least one Detailed Test Case. A row marked `Not Covered` must name none.

An Additional Edge Case is listed in Test Case IDs but never covers (2026-11-20): its expected result is QA's, not the source's. A requirement tested only by recommendations is `Not Covered`, with the recommendation IDs still listed and the Coverage Note saying why no source-based test exists (with an RA: `UNDEFINED:` or `BLOCKED:`, Ref 09 §1.3; a dependency row of a run on part of the source keeps its `dependency only:` note, Ref 10 §34.5). The builder sets the status this way, and `validate_output.py` fails a `Covered` or `Partially Covered` row that names recommendations only.

The builder computes the totals in the `Test Statistics` tab, never as rows of the RTM (every RTM row is a requirement with a Requirement Type): requirements in the RTM, how many are Covered, Partially Covered and Not Covered, and two percentages, one decimal (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2: coverage is the items fully exercised divided by all items):

Requirement coverage % = Covered requirements ÷ requirements in the RTM excluding `dependency only:` rows and removed requirements × 100

Partially covered % = Partially Covered requirements ÷ the same denominator × 100 (its own measure, never added to requirement coverage)

`dependency only:` rows (out-of-scope use cases linked to a scoped run, Ref 10 §34.5) are left out of both percentages and of the Covered / Partially Covered / Not Covered counts, and reported as their own measure, `Dependency-only rows (count)` (owner decision, 2026-11-30). Removed requirements (Not Covered, and marked Removed in the RA - without an RA, Coverage Note `N/A: removed …`, Ref 12) are left out the same way - there is nothing left to cover - and reported as `Removed requirements (count)` (owner decision, 2026-12-30). Any other `N/A:` row stays in the count. When no other row is left, there is no percentage.

---

# 14. Test Scenario Diagram

Create a diagram of the relationships and logical testing flow between the Main Test Scenarios (from the Requirement Analysis or derived from the requirements). Use Mermaid where the output environment supports it, otherwise a clear text tree. Only include scenarios supported by the source documents and Requirement Analysis.

```
Courses Module
├── Manage Editions
│   └── Manage Activities
└── Manage Course Officials
```

---

# 15. Entity & Business Relationship Diagram

Use the Entity & Business Relationship Analysis from the Requirement Analysis to support test design and scenario identification. Where applicable, create or include the business entity relationship diagram. It must clearly show parent-child dependencies, required and optional relationships, cardinality where defined, entity lifecycle dependencies, and business relationships between entities (same tree form as §14, e.g. `Course` → `Editions` → `Activities`).

Do not invent relationships or dependencies that are not supported by the source documents or Requirement Analysis.

---

# 16. Test Case Design Statistics

The builder computes the `Test Statistics` tab from the generated test cases: totals, the RTM coverage of §13, and counts by Module, Test Type, Priority, Priority Candidate and Automation Candidate. Do not estimate, assume, or project statistics; every value written anywhere else (chat summary, §24) must be derived from the generated test cases and match the tab. Where a scenario distribution or percentages are reported (chat summary), derive them from the tab.

Priority values are `P1` / `P2` / `P3` exactly as stored in the `Priority` field; `High`, `Medium` and `Low` are forbidden for that field (`references/04-tc-format-and-quality.md` Section 10).

---

# 17. QA Dashboard

A compact high-level overview: total test cases, main scenarios and requirements, requirement coverage %, and counts by test type (Functional, Negative, Boundary, Integration, Permission / Authorization) and by priority (P1, P2, P3). Where it is produced (§25.1, §25.2.1 say where), take the values from `Test Statistics`; use a chart if the environment supports charts.

Do not create execution metrics such as Pass Rate, Fail Rate, or Defect Density unless actual execution results are provided.

---

# 18. Risk-Based Prioritization

Assign Priority to each test case from the risk level of the behavior it covers, judged from the requirements and validated through the Requirement Analysis.

### Risk Assessment Criteria

The risk level is likelihood × impact (owner decision, 2026-11-30, ISTQB FL v4.0.1 §5.2.3). Judge each from the applicable factors below (owner decision, 2026-12-15). ISTQB CTAL-TA v4.0 §2.1 Risk Analysis names five factors for the test analyst - frequency of use and criticality of the affected features; criticality of the affected business objectives; financial, environmental and reputational damage; quality of the test basis; legal or safety needs - without sorting them; the sorting and the factors marked *(ours)* are this skill's:

- **Impact** — the frequency of use and criticality of the affected feature; the criticality of the affected business objective; financial, environmental, reputational, operational or academic damage; legal, regulatory or safety needs; harm to data integrity and to the systems or steps downstream *(ours)*; a security or permission breach *(ours)*.
- **Likelihood** — the quality of the test basis for this behavior (open findings, ambiguity, missing definitions make a failure more likely); the complexity of the rule or workflow *(ours)*; dependencies and integrations it relies on *(ours)*; new or changed behavior *(ours)*.

How often a feature is used is rarely in the source: never assume it. Use what the source, the RA or the user states; without it, judge impact from the other factors. Priority must not be assigned based solely on the number of test steps or the perceived complexity of the test case, and no factor sets a priority by itself - a security or permission factor raises priority through the risk level. A broad risk the RA rates high (for example access control) does not make every test that touches it P1: each test takes the risk level of the behavior it covers. Tests of the partitions of one rule share the rule's risk level, unless something applies to one partition only (an open finding on that value, a value the source or an existing test singles out) - then that test's likelihood differs and its priority may too.

The priority levels themselves are defined in one place only: `references/04-tc-format-and-quality.md` Section 10, *Priority Assignment Rules*. Use the risk factors above as inputs to that decision, not as a second definition. (This section once restated P1-P3 with a broader P1; across two runs of the same BRD 37 test cases changed priority and the P1 share moved from 29% to 50%.)

---

# 19. End-to-End Main Flow Testing

Use the E2E Main Flow defined or identified in the Requirement Analysis to cover the most relevant complete business lifecycle or end-to-end process in the provided documents.

### Relationship Between E2E and Detailed Functional Coverage

End-to-End testing must complement detailed functional testing and must not replace atomic functional test coverage: Detailed Test Cases validate individual requirements, rules, permissions, boundaries, states and integrations; E2E test cases validate that several modules, roles or stages together reach a complete documented business outcome. Maintain separate and explicit traceability for both. Do not consider a requirement, business rule, or other atomic testable condition fully covered solely because it is indirectly exercised within an End-to-End scenario.

**When an E2E test is written (owner decision, 2026-11-30).** Write an E2E test case only when it carries state across stages, roles or modules that no single Detailed test carries — a record created, routed, rejected and returned to the same people, where the last check depends on the first stage. It is not a chain of atomic tests: when each of its stages is already a Detailed test and nothing passes between them that those tests do not check, add the missing check to the Detailed test that performs that stage instead (a step-referenced expected line, Ref 04).

Include only flow stages (creation, submission, review, approval / rejection, status transitions, completion, downstream activities...) that are explicitly defined in the source, identified in the Requirement Analysis, or logically required by the documented requirements; do not assume that every flow must contain all of them.

For each E2E scenario, provide:

| Field | Description |
|---|---|
| E2E Scenario ID | Unique identifier for the E2E scenario |
| Objective | What the scenario validates |
| Preconditions | Required setup and system state |
| Test Data | Data required for the complete flow |
| Steps | Ordered execution steps |
| Expected Results | Expected system behavior at each key stage |
| Related Test Case IDs | Links to the detailed test cases |

Only include steps and expected results that are supported by the available source documents and Requirement Analysis.

---

# 20. Coverage Gaps

Identify applicable coverage gaps: requirements, acceptance criteria, business rules, dependencies, roles, business flows, entity relationships or E2E activities without coverage, and missing test data constraints, validations, workflow, state transition or integration coverage.

For each gap: identify the uncovered requirement, rule, or area; explain why coverage was not generated; and indicate whether clarification or additional information is required. Clearly state any requirement that does not have test coverage.

---

# 21. Additional Edge Cases

Perform a mandatory QA recommendation review after completing the source-based test case generation and coverage analysis. Do not skip this review. Its input is the whole Unified Requirement Baseline (source documents, Requirement Analysis, rules, dependencies, flows, entities, risks, gaps, ambiguities and the generated source-based test cases), not the Requirement Analysis alone.

Generate an Additional Edge Case when a meaningful coverage, risk, reliability, security, usability, concurrency, data integrity, integration, or error-handling opportunity exists beyond the documented source-based coverage. Do not generate recommendations merely to increase the number of test cases.

If the review identifies no meaningful additional recommendations, explicitly state:

`No additional edge cases identified after QA risk and coverage review.`

---

## 21.1 Mandatory Recommendation Review

Evaluate the completed coverage against each area: (1) functional risks; (2) negative and error handling; (3) boundary and edge conditions not already required or adequately covered by the source-based test cases; (4) data integrity and consistency; (5) concurrency and simultaneous user actions; (6) dependency and integration risks; (7) role and permission risks; (8) workflow and lifecycle risks; (9) configuration-driven behavior; (10) regression risks; (11) security-related risks; (12) usability and user interaction risks; (13) state and transition risks; (14) cross-module and E2E risks; (15) data propagation and synchronization; (16) failure recovery and resilience; (17) duplicate submission or repeated action risks; (18) refresh, reload, navigation, or session-related risks where relevant.

For each area, decide whether the risk is already adequately covered, partially covered, or not covered with a recommendation adding meaningful QA value. Generate recommendations for meaningful uncovered or insufficiently covered risks.

## 21.1.1 Source-Based Edge, Boundary, Negative, and Exception Coverage

An edge, boundary, negative or exception condition or data variation that is documented, defined by a Business Rule or Acceptance Criterion, directly derived from documented limits, formats, states, combinations, dependencies or permissions, or an applicable Coverage Obligation must be in the `Detailed Test Cases`. Do not move or classify it as an `Additional Edge Case` merely because it is unusual, rare, negative, or considered an edge case; the `Additional Edge Cases` section must not be used as a substitute for required source-based coverage. The distinction is source support and requirement traceability.

An edge or boundary recommendation is allowed only when the condition is not explicitly defined or reliably derivable from the Unified Requirement Baseline and adds meaningful QA value. Recommendations must be grounded in the analyzed system; do not generate generic recommendations unrelated to it.

## 21.1.2 Error Guessing: Fault Attacks (ISTQB CTFL v4.0.1 §4.4.1)

Areas (3), (5), (17) and (18) of §21.1 are worked with this list of likely defects, not from memory. For each input field, value list and action of the analyzed system, try the attacks that fit its type; one that the source does not already settle and that §21.2 does not reject becomes an Additional Edge Case (Reason for Recommendation starts `Error guessing:` and names the attack).

| Target | Attacks |
|---|---|
| Text | empty; spaces only; leading / trailing spaces; a very long value where no length is defined (a defined maximum is boundary value analysis, so its tests are Detailed Test Cases, Ref 03); special characters (`' " < > & ; %`); Arabic and English mixed, emoji; pasted text with line breaks |
| Numbers | zero; negative; decimal where whole numbers are expected; leading zeros; thousands separators; a non-number |
| Dates and times | 29 February; today and the day boundaries; a past date where a future one is expected and the reverse; start after end; time-zone and daylight-saving change where several time zones are in scope |
| Lists and choices | no selection; a value deactivated after it was used; the same value twice where uniqueness matters |
| Files | empty file; wrong type renamed to an allowed extension; the same file twice; a file name with special characters |
| Actions | double submit; back / refresh after submit; two users changing the same record; session expired mid-form; an action on a record another user just deleted or moved to another state |

Only attacks that fit the field's type and the system's scope are tried — a list with no time zones gets no time-zone attack. Attacks that land in the same invalid partition (negative, decimal and a non-number in a whole-number field the source gives no range for) are one Additional Edge Case with one representative value (Ref 03, equivalence partitioning); different partitions or different outcomes stay separate. Fields handled by the same mechanism share one case, run on one field as the example (Ref 03 §7.1), not one per field.

## 21.1.3 Defect Checklist (ISTQB CTFL v4.0.1 §4.4.3)

When the user provides a defect checklist — defects found in earlier projects or releases, one item per line — walk it after §21.1.2: an item that applies to the analyzed system, is not already covered by a Detailed Test Case or an Additional Edge Case, and passes §21.2 becomes an Additional Edge Case (Reason for Recommendation starts `Checklist:` and quotes the item). An item that does not apply is skipped silently. Without a checklist this step is skipped; never invent one.

---

## 21.2 Mandatory Additional Edge Case De-Duplication & Incremental Value Validation

Before accepting any Additional Edge Case, compare it against all generated Source-Based Test Cases in `Detailed Test Cases`. This comparison is mandatory. An Additional Edge Case must not duplicate, restate, rename, broaden, split, or slightly reword an existing Source-Based Test Case, nor be a more detailed version of one without a distinct test objective.

### Mandatory Comparison Rules

1. Compare on module, Main Test Scenario, requirement / rule, user action, test condition, test type, expected outcome, dependency impact, Coverage Obligation, and the risk or gap addressed. Detect semantic and functional overlap; do not rely only on Test Case ID or exact title matching.
2. If one existing test case, or several together, already give the same or substantially equivalent coverage, do not generate the recommendation. If coverage is partial, generate it only for a materially distinct and independently verifiable condition or risk.
3. A Gap or Ambiguity reference alone does not justify a recommendation, nor does a requirement or scenario merely mentioning a capability (Search, Filter, Sort, Export, Pagination, CRUD, Workflow, Permission, Integration, UI): check that capability's existing coverage first.

### Incremental Coverage Rule

An Additional Edge Case is valid only when:

Additional Edge Case Coverage = New, Materially Distinct, Independently Verifiable QA Coverage

If:

Additional Edge Case Coverage ⊆ Existing Detailed Test Case Coverage

then the recommendation must NOT be generated.

### Example

Existing tests verify that the Building list can be searched by keyword, filtered by University or Status, and sorted by a column. Do NOT generate "Verify searchable / filterable / sortable fields on the Building list" or "Verify search/filter/sort functionality for the Building list". A recommendation may be generated only for a materially distinct, separately testable risk not already covered, such as search with special characters or the interaction between multiple filters.

### Final Recommendation Eligibility Check

Include a recommendation only if it passes the rules above, is independently testable and of meaningful QA value, and does not introduce undocumented business behavior as confirmed behavior.

---

## 21.3 Clear Separation from Source-Based Tests

Additional edge cases must be clearly distinguished from test cases derived directly from the source documents, and must not be mixed with documented business requirements, user stories, acceptance criteria, business rules, or explicit functional and non-functional requirements.

Each additional edge case must be clearly labeled as:

`Additional Edge Case — Not Explicitly Defined in Source`

The recommendation must not imply that the proposed behavior is already approved, implemented, or documented.

---

## 21.4 Additional Edge Case Documentation

Each Additional Edge Case must use the same detailed structure and execution-oriented level of detail as the source-based `Detailed Test Cases`.

**Structure resolution (V5.9).**

- The `Additional Edge Cases` tab carries the **same fourteen fields, in the same order and under the same header names**, as `Detailed Test Cases` (Ref 04 Section 10), including the header `Test Case ID`. Differences in value only: `Main Test Scenario` holds the source-separation label below; `Test Case ID` holds the Recommendation ID with a `REC-` prefix (`REC-001`, `REC-UCAL-003`); `Test Type` may also be Security, Concurrency, Regression or UI; `Priority` is suggested from risk and business impact; `Requirement Traceability` names the related requirement, risk, gap, dependency, workflow, entity, or source context; `Status` is `Not Executed` unless actual execution evidence is provided, `N/A` with an `N/A Reason` only in an update (Ref 12).
- The five recommendation-specific fields go in a companion tab named exactly `Additional Edge Cases Rationale`, keyed by `Recommendation ID` so each row maps to exactly one additional edge case: `Source Status` (`Implicit expectation` or `Business decision`, §21.4.1), `Reason for Recommendation` (why the test adds meaningful QA value), `Potential Risk` (business, functional, technical, security, data, or operational impact if not tested), `Risk Level` (where determinable), and `Quality Characteristic` — the ISO/IEC 25010 product quality characteristic the case tests (ISTQB CTFL v4.0.1 §2.2.1): `Functional Suitability`, `Performance Efficiency`, `Compatibility`, `Usability`, `Reliability`, `Security`, `Maintainability` or `Portability` (the ISO/IEC 25010:2023 names `Interaction Capability`, `Flexibility` and `Safety` are accepted too). It classifies the case; it never adds a threshold or target the source does not give (Ref 02).

`Source Status` does not replace the source-separation label. That label — `Additional Edge Case — Not Explicitly Defined in Source` — stays in the `Main Test Scenario` field of the `Additional Edge Cases` tab, as required by `SKILL.md`, `references/04-tc-format-and-quality.md`, and the Condition Decision Matrix in `references/09-decisions-and-reconciliation.md` Section 1.1.

Do not use a separate high-level `Additional Edge Case` description field. Where a field is not applicable, use an explicit value such as `N/A` rather than silently omitting the field.

### Additional Edge Case Quality Rules

Additional Edge Cases follow the same quality standards as `Detailed Test Cases` (Ref 04) and must contain enough execution detail for a QA Engineer to execute them independently; being a recommendation does not justify a high-level test idea. Its expected result follows its `Source Status` (§21.4.1).

An Additional Edge Case must never be presented as a documented requirement, confirmed business rule, approved acceptance criterion, or confirmed system behavior.

### 21.4.1 Implicit Expectation or Business Decision (owner decision, 2026-12-08)

Testing is verification against the specified requirements and validation against the users' needs (ISTQB CTFL v4.0.1 §1.1; principle 7, absence-of-defects fallacy). Each Additional Edge Case is one of two:

- **`Implicit expectation`** — only one outcome is acceptable to any user, though the source does not state it: no duplicate record from a double submit, no data lost or silently half-saved, a dangerous file refused, a stale or concurrent change not overwriting another user's work. Behavior that follows from a documented rule through the path the source describes (a check-out lock refusing another user's save on the screen, a denied permission refused) is not an edge case at all: it is DERIVED (Ref 09) and a Detailed Test Case that covers its requirement. The same rule reached another way the source does not describe — a direct link, a replayed request (Ref 03 Attempt without the screen) — stays an Additional Edge Case, an Implicit expectation. The Expected Result states that outcome plainly, without the confirmation sentence; a different result is a defect. It never adds a number, limit, message text or format the source does not give: "refused" is an implicit expectation, "refused with the message X" is not unless X is documented.
- **`Business decision`** — more than one outcome is reasonable, or the outcome needs a value the source does not give (a size limit, whether spaces-only counts as empty, whether Back asks to discard changes). The Expected Result names the outcome to observe and ends with: `The expected behavior requires confirmation from the Business/Product Owner or relevant stakeholder.`

When in doubt, it is a Business decision. Neither kind covers an RTM row (§13).

---

## 21.5 Recommendation Principles

Base each recommendation on an identifiable factor (failure point, high-risk workflow, missing negative scenario, a boundary not derivable from the source, data consistency, concurrency, permissions, integration, error handling, regression impact) and explain the additional risk or coverage value it provides beyond the existing source-based test cases. Avoid generic or obvious recommendations, unsupported assumptions about intended business behavior, new functional requirements presented as tests, and low-value edge cases with no identifiable risk.

---

## 21.6 No Requirement Invention

Do not invent requirements, business rules, validations, expected behavior, workflows, permissions, calculations, or acceptance criteria. Where a recommendation needs undefined behavior, it is a Business decision (§21.4.1): use the confirmation sentence and wording such as:

- `Recommended validation — Expected behavior not explicitly defined in source`
- `Suggested negative scenario — Requires business confirmation`
- `Potential edge case — Behavior should be clarified`
- `Risk-based test recommendation — Not documented as a requirement`

---

## 21.7 Traceability Rules

Additional edge cases may reference a related requirement or functional area for context, but the requirement must not be presented as evidence that the recommended behavior is required; traceability must distinguish the documented source requirement from the QA recommendation; and undocumented acceptance criteria or business rules must not be assigned to the source requirement. Trace each recommendation to the specific risk, gap, dependency, workflow, entity, scenario, or coverage limitation that triggered it.

---

## 21.8 Final Recommendation Rule

Additional edge cases are QA recommendations, not documented requirements: they never modify or reinterpret documented requirements, add acceptance criteria, or assume an undefined expected result (an Implicit expectation states the one outcome every user needs, §21.4.1). The final Additional Edge Cases output must contain only incremental QA coverage that is not already adequately represented in the `Detailed Test Cases` output; a recommendation is not included merely because the RA or a source document mentions the behavior. Always report the result of the mandatory recommendation review (§21).

## 21.9 Exploratory Charters (ISTQB CTFL v4.0.1 §4.4.2)

An Additional Edge Case states the outcome to observe and asks the BA to confirm it. Some risky areas have no outcome that can be proposed at all — the source says nothing about how the area behaves, and the open question is wide (several stages, several roles, several ways to fail). Writing scripted steps there would invent behavior; such an area gets an **exploratory charter** instead: a time-boxed session in which the tester designs and runs tests while learning the area, and reports what was found.

- **One place per condition.** A condition with a proposable outcome is an Additional Edge Case, never also a charter; a charter covers what no Additional Edge Case or Detailed Test Case covers. §21.2 applies to charters too. Word its `to discover` part so it leaves out what those cases already test (a charter on a check-out lock does not repeat the simultaneous check-out case).
- **Tab** `Exploratory Charters`, only when there is at least one; tests.json key `charters`. Fields: `Charter ID` (`EXP-001`…, one sequence), `Module`, `Charter` — one sentence: `Explore <target> with <resources> to discover <information>` (target: the area or feature; resources: the data, roles, tools or attack of §21.1.2 used; information: the risk to find), `Requirement Traceability` (the requirement, finding, risk or workflow that triggered it), `Priority` (P1–P3, as Ref 04 §10), `Timebox (min)` (a whole number, usually 30–90), `Status` (`Not Executed`).
- **Not tests.** Charters are not counted as test cases, never cover an RTM row, and are not converted to agentex specs. Their findings come back as defects, new Detailed Test Cases, or BA questions.
- Keep them few: a charter per high-risk area whose behavior is undefined, not one per field.
- **Updates (Ref 11, Ref 12).** As with every other ID, a Charter ID is never deleted or renumbered. When a BA answer or a new source version defines the area, write its Detailed Test Cases or Additional Edge Cases and set the charter's `Status` to `N/A` with an `N/A Reason` (`defined by BA answer to <ID>: see TC-…`); an area the new version removes is `N/A` the same way. When only a part of the area is defined, the charter stays `Not Executed` and its text is narrowed to what is still undefined (with a `Change Reason`). New charters take the next number. With `--previous` the builder refuses a dropped or renumbered charter and writes the charter changes to the Test Change Log (a charter's `Change Reason` in tests.json is its Reason there).

---

# 22. Ambiguities & Clarifications Required

If the source documents or Requirement Analysis contain inconsistencies, contradictions, missing information, or ambiguous requirements that affect test generation, create an **Ambiguities & Clarifications Required** section.

For each item, provide:

| Field | |
|---|---|
| Ambiguity ID | |
| Requirement ID | |
| Ambiguous Area | |
| Description | |
| Impact on Testing | |
| Clarification Required | |

Do not silently make assumptions about ambiguous or incomplete requirements.

---

# Execution Control Integration

The output and validation rules in this reference remain authoritative. Before final output, apply the Execution & Compliance Control Layer in `references/07-execution-control-and-compliance.md` (Section 33), including the Output Contract, Pre-Generation Gate, Post-Generation Reconciliation, and Final Delivery Gate.

# 23. Final QA Validation

Before producing the final test output, check that:

1. Coverage: every applicable requirement has test coverage or is explicitly identified as uncovered in the Coverage Gaps section; Requirement Coverage and Coverage Obligation Coverage have been reviewed separately, and materially distinct applicable obligations are covered or explicitly identified as gaps, blocked conditions, or recommendations.
2. Traceability: every generated test case traces to requirements, back to the Requirement Analysis and the source BRD; no test case is based on an undocumented requirement, and no unsupported assumption or derived behavior (QA Test Design Reasoning Layer) is presented as a documented requirement.
3. Suite: no duplicate test cases; all Test Case IDs are unique, stable, and consistent; test design techniques suit the requirement characteristics.
4. Scope of techniques: positive and negative coverage are appropriate; boundary testing only where defined constraints or limits exist; role-based testing only where roles and permissions are defined; dependencies and integration scenarios covered where applicable; the E2E flow is supported by documented requirements.
5. Reporting: ambiguities and clarifications are explicitly identified; no execution results, pass/fail outcomes, or actual results are fabricated; statistics are calculated from the generated test cases, not estimated, and the coverage percentage is mathematically correct.
6. Recommendations: the mandatory QA recommendation review has been performed; source-based and additional edge cases are clearly and consistently distinguished; each additional edge case provides identifiable QA value beyond the source-based coverage; if none is generated, the output explicitly says the review found no meaningful additional tests.
7. Workbook: the Requirement Analysis is not modified unless explicitly requested; the test cases are added as tabs in the same Requirement Analysis workbook, where applicable.

### Final Internal Validation Checklist

Also confirm internally: reasoning was applied before detailed generation; coverage dimensions were evaluated without mechanically generating every test type; Main Test Scenario assignments align with the Requirement Analysis; Test Data, Preconditions, Expected Results, Priority and Automation Candidate meet Ref 04; source alignment validated (Ref 01 §4.2); output structure and traceability are complete.

Do not expose this internal checklist as a separate user-facing deliverable unless explicitly requested.

---

# 24. Final Summary

Provide a concise final summary that answers: how many Main Test Scenarios were identified; how many Test Cases were generated; how many requirements were identified and how many are covered; the requirement coverage percentage; the highest-risk areas; and the main gaps or ambiguities identified.

---

## 25.0 Output Contract & Post-Generation Reconciliation

Before generating any Excel deliverable, create the internal Output Contract (`references/07-execution-control-and-compliance.md` Section 33.10); the authoritative Excel structures in Sections 25.1–25.3 must be followed. After generating the workbook, perform the Post-Generation Reconciliation (Section 33.12) on the actual generated workbook: required tabs, columns, content, ordering, traceability, statistics, Additional Edge Cases, and preservation of the existing Requirement Analysis workbook where applicable. Do not deliver the workbook if reconciliation fails.

# 25. Excel Workbook Integration

**Standing choice (V5.13).** For this installation, an Excel deliverable is always requested. Every run produces a workbook — added to an existing Requirement Analysis workbook per Section 25.1, or standalone per Section 25.2 — without the user having to ask each time.

---

## 25.1 Existing Requirement Analysis Workbook

When an Excel Requirement Analysis workbook is provided or already exists:

1. Use the existing Requirement Analysis workbook; do not create a separate Test Case workbook.
2. Preserve all existing Requirement Analysis tabs and content. Do not overwrite or modify the original Requirement Analysis data unless explicitly requested.
3. Add exactly the tabs in the table below (`Detailed Test Cases` for the source-based test cases, `Additional Edge Cases` when applicable, the RTM and the other tabs listed).
4. Preserve existing IDs, terminology, formatting, and traceability wherever possible, and maintain traceability between the Requirement Analysis outputs, source-based test cases, and additional edge cases.
5. Update the workbook title to indicate that it contains both the Requirement Analysis and Test Cases: add `and Test Cases`.

### Workbook structure on an RA workbook (V6.6, owner decision)

The RA workbook already carries the scenarios, E2E flows, entity relationships, risk areas, gaps and ambiguities, so the test-design tabs do not repeat them. The workbook is the RA's tabs, unchanged, followed by exactly:

| Tab | Holds |
|---|---|
| `Detailed Test Cases` | every source-based test case, including the E2E test cases (module `End-to-End Flows`, Main Test Scenario = the RA flow, e.g. `E2E-01 / Happy path …`) |
| `Additional Edge Cases` + `Additional Edge Cases Rationale` | when there are recommendations |
| `Exploratory Charters` | when there are charters (§21.9) |
| `RTM` | one row per RA requirement (and per use case / story) — for a run on part of the source, the requested part's requirements plus `dependency only:` rows (Ref 10 §34.5) — with `Readiness (RA)`, `Blocking Findings` and `Coverage Note`. The Coverage Note says what is not covered and why for every Partially Covered or Not Covered row; an RA E2E flow that is not written as an E2E test case gets its own RTM row (flow ID, Coverage Status, the reason), and so does a gap that is not about one requirement — a dependency (`DEP-07`), a workflow state (`WF-01 Returned`) or a scope-level finding (`GAP-002`) — with that ID as `Requirement ID`. A use-case or story row that is only partly covered through its ACs says so ("partly covered through its ACs — see UC003-AC rows"). An RA requirement that is `Not Covered` has no designable test (Ref 09 §1.7), so its Coverage Note starts with that state — `UNDEFINED:`, `BLOCKED:` or `N/A:` — then the reason; a test written elsewhere that covers it is linked by its traceability instead |
| `TC Clarifications` | only when test design found a finding the RA does not have — new findings only, in the RA's finding format, with IDs `TCQ-001`, `TCQ-002`… (the one prefix the generator uses); RA findings are referenced by their IDs in the test cases and the RTM, never copied |
| `Test Statistics` | computed by the builder |

The builder refuses any other tab when `--ra` is given. Not produced as tabs, as a recorded NOT APPLICABLE under Ref 07 §33.22 (reason: "RA workbook carries it"): Main Test Scenarios, E2E scenario step lists, Entity & Business Relationship Diagram, Test Scenario Diagram, QA Dashboard, Risk-Based Prioritization, Coverage Gaps (now the RTM Coverage Note). Give the scenario map, highest-risk areas and execution order as a few lines in the chat summary (Ref 05 §26 sections C, F, G, I, J). The execution ledger and the condition register stay in `work/`, not in the workbook.

---

## 25.2 No Existing Requirement Analysis Workbook

When no Requirement Analysis workbook is provided, available, or generated:

1. Create a new standalone Excel workbook.
2. Do not require a Requirement Analysis workbook in order to generate an Excel deliverable.
3. Name it from the source BRD, project, module, or requested scope (§31 *Workbook Title*).
4. Create a tab named exactly `Detailed Test Cases`.
5. Place all source-based Detailed Test Cases in it.
6. Create a separate tab named exactly `Additional Edge Cases` when applicable.
7. Tab applicability (V5.9):
   - `Detailed Test Cases` and `RTM` are **always required** (the RTM is mandated by Section 13 for every run).
   - `Exploratory Charters` only when there is at least one charter (§21.9).
   - `Additional Edge Cases` and `Additional Edge Cases Rationale` are required **only when at least one recommendation exists**. When none do, omit both tabs and state `No additional edge cases identified after QA risk and coverage review.` in the narrative output. The review is always mandatory; the tab is not.
   - `Test Statistics` is computed by the builder; the other tabs follow the input size (§25.2.1).
8. Maintain the table structure defined in `references/04-tc-format-and-quality.md` (Section 10 — Test Case Structure).
9. Maintain full traceability to the documented source requirements and the Unified Requirement Baseline.
10. Do not create a Requirement Analysis tab unless a Requirement Analysis was explicitly requested as part of the deliverable, or the user specifically requests the internally performed analysis to be included in the workbook.

### 25.2.1 Tabs by input size (V6.4, owner decision)

`map_source.py` prints a size class. The rules and the quality bar are the same at every size; what changes is how the work is batched and how much reporting surrounds the test cases.

**Small** (size class `small`, or a few pasted stories): one pass, one `work/tests.json`. The workbook carries `Detailed Test Cases`, `Additional Edge Cases` and `Additional Edge Cases Rationale` (when there are recommendations), `Exploratory Charters` (when there are charters), `RTM`, `Coverage Gaps`, `Ambiguities`, and `E2E Scenarios` only when the stories describe a flow; `Test Statistics` is computed by the builder. The Test Scenario Diagram, Entity & Business Relationship Diagram, QA Dashboard and Risk-Based Prioritization (Ref 05 §14, §15, §17, §18) are given as a few lines in the chat summary instead of workbook tabs. The Mandatory Additional Edge Cases review (Core Rule 8) and every gap and ambiguity are never skipped.

**Medium**: as defined in the workflow, one `work/tests.json` or one fragment per module.

**Without an RA, at every size**, the gaps and ambiguities are the questions for the BA and must not live only in the chat (Ref 09 §1, "Gaps, Undefined, and Blocked items preserved"): the workbook always carries `Coverage Gaps` and `Ambiguities` (Ref 05 §22). This is an owner decision (2026-11-03) that overrides "when applicable" in §25.2 and §26 N. The builder refuses a `--no-ra` build without both under `tabs`; an empty list means reviewed, none found, and the builder writes the tab with a "No … identified after review" row; `validate_output.py --no-ra` checks both tabs are present. For Medium and Large inputs, E2E test cases stay in `Detailed Test Cases` (module `End-to-End Flows`) with no separate E2E tab, no `Main Test Scenarios` tab is produced (the `Main Test Scenario` column carries the scenarios), and the four views of §14, §15, §17, §18 are chat-summary lines, not tabs, unless the user asks for them — a recorded NOT APPLICABLE under Ref 07 §33.22 (reason: "not used by the team (owner decision)"). With an RA, §25.1 applies instead.

**Large**: as Medium for the tabs; how the work is split into fragments and resumed: Ref 10 §34.3.

---

## 25.3 Excel Separation Rules

Regardless of whether an existing Requirement Analysis workbook is available:

1. `Detailed Test Cases` contains only source-based test cases from documented requirements and the validated Unified Requirement Baseline.
2. `Additional Edge Cases` contains only recommendations generated under Section 21.
3. Do not mix Additional Edge Cases with source-based test cases.
4. Do not duplicate in `Additional Edge Cases` what the Detailed Test Cases already cover.
5. Keep traceability between requirements, Main Test Scenarios, and source-based test cases.
6. Keep the ordering and grouping rules of Section 6.
7. Both tabs use the same core structure of `# 10. Test Case Structure`.
8. Do not create or move source-based test cases to `Additional Edge Cases` merely because risk or QA best practice could also justify them.
9. Source-supported regression coverage of existing functionality impacted by a new or changed requirement belongs in `Detailed Test Cases`; it must not be downgraded to `Additional Edge Cases` merely because the behavior existed before the change.
10. An Additional Edge Case is a meaningful condition no Detailed Test Case already covers.

Do not create unnecessary tabs.

---

# 26. Final Output Structure

Return the result in this exact order:

## A. Executive Summary

## B. Requirement Analysis Reference

Summarize the relevant analysis and requirement baseline used for test generation without unnecessarily regenerating or reproducing a full Requirement Analysis.

## C. Main Test Scenarios

## D. Detailed Test Cases

## E. Requirement Traceability Matrix

## F. Test Scenario Diagram

## G. Entity & Business Relationship Diagram

## H. Test Case Statistics

## I. QA Dashboard

## J. Risk-Based Prioritization

At module level: the highest-risk areas and the reason each is high-risk, with the priority distribution per module. Do not give a reason per test case — a per-test-case reason repeats the same few sentences across the whole suite and adds no information beyond the `Priority` value.

## K. End-to-End Scenarios

## L. Coverage Gaps

## M. Additional Edge Cases

Always include the result of the mandatory QA recommendation review: the recommendations in the §21.4 structure, or `No additional edge cases identified after QA risk and coverage review.`

## N. Ambiguities & Clarifications Required

Only include when applicable. In the workbook: without an RA it is always the `Ambiguities` tab (§25.2.1); with an RA, the `TC Clarifications` tab, only when test design finds findings the RA does not have (§25.1).

---

# 28. Quality Standards

All generated test cases must be: **Atomic** (one logical objective); **Independent** (runnable without depending on another test case's outcome; use Preconditions where necessary); **Unambiguous** (no vague terms such as “works correctly” or “displays properly”); **Traceable** (every applicable requirement has appropriate coverage; one test case covers several requirements only when they are the same atomic behavior or verification points of one action run once, Ref 04 §12.3); **Negative-aware** (invalid input, missing mandatory fields, unauthorized access, error handling, and failure conditions where relevant and in scope); **Role-based** (each applicable role's allowed and denied actions when several roles exist); **Data-aware** (minimum, maximum, empty, null, special characters, duplicates, and other applicable data conditions where supported by the requirements); **Scope-aware** (Test Types and Coverage Dimensions chosen from the documented scope, system characteristics, environments, integrations, user context, and risks); **Risk-based** (prioritized by business impact, technical risk, dependencies, critical workflows, and failure impact).

---

# 29. Output Language

Analyze the BRD and all available requirement and business documents in their original language.

Unless the user explicitly requests another language: generate the Test Cases in English; preserve source terminology and all IDs; translate requirement descriptions into English when required; do not translate entity names, field names, IDs, or technical terms when doing so would change their meaning.

---

# 30. Response Tone

Professional, concise, and audit-ready, for QA Leads, Business Analysts, Automation Engineers and Senior QA Engineers. Use complete sentences in Expected Results. Prefer active voice in Test Steps. The output must be detailed enough for direct use in Excel, Azure DevOps, TestRail, or similar test management systems.

---

# 31. Deliverable Files

## Inline extract: Test Case Table

Under the standing choice recorded in Section 25, the workbook is the deliverable (`scripts/validate_output.py` reads workbooks, so nothing else can pass the Final Delivery Gate). Present test cases in the markdown table below only when the user asks to see them in the conversation — as an extract alongside the workbook, never in place of it.

|Module| Main Test Scenario| Test Case ID | Test Case Title | Test Type | Priority | Preconditions | Test Data | Test Steps | Expected Result | Requirement Traceability | Priority Candidate | Automation Candidate | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

---

## Excel Deliverable

The tab set, title and RTM rules with an RA workbook: §25.1. Without one: §25.2 and §25.2.1 (`RTM` always; `Coverage Gaps` and `Ambiguities` always; the QA Dashboard in the chat summary unless the user asks for it). Separation rules for both: §25.3.

---

## Mandatory Excel Rules

§25.3 applies, plus: before adding any Additional Edge Case, compare it against the generated `Detailed Test Cases` and reject it if the same business behavior, risk, condition, action, or test objective is already meaningfully covered (§21.2); preserve requirement, scenario, and business-rule traceability.

---

## Additional Edge Cases Excel Structure

The `Additional Edge Cases` tab uses the same core, execution-oriented columns as `Detailed Test Cases` (the table above) — never a simplified recommendation-only structure.

**Corrected (V5.11).** `Recommendation ID` does **not** replace the `Test Case ID` header in the `Additional Edge Cases` tab; what distinguishes a recommendation is the **value**, which carries a `REC-` prefix. `Recommendation ID` is the header in the `Additional Edge Cases Rationale` tab (§21.4).

---

## Workbook Title

With an existing Requirement Analysis workbook: add `and Test Cases` to its title (§25.1). A new standalone workbook: a clear name from the source BRD, project, module, or requested scope (§25.2 item 3), recommended pattern:

```text
[BRD / Project / Module Name] - Detailed Test Cases.xlsx
```

---

## Other Deliverable Formats

Word → Produce the requested Word document.

PDF → Produce the requested PDF.
