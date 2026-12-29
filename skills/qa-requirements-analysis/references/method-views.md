# Analysis Method - Step 6 - permissions, workflows, relationships, dependencies, scenarios, E2E flows, existing tests, risks, test design context, empty tabs.

Read this file for that step only. Section numbers (§) match the references in SKILL.md and the other method files.

## 5. Structural views

**Roles & Permissions** — one row per role × module × operation. Access:
Allowed / Denied / Conditional (write the condition) / Undefined (needs a
finding). Include operations the source forbids for everyone (e.g. system
constants: Add/Edit/Delete Denied for all roles).

**Workflows & States** — the lifecycle states of each entity and what they
permit: e.g. *not started / started / ended*, *open / closed*, *linked /
unlinked*, *main / non-main*. For each state: how it is reached, allowed and
blocked operations, next state. Undefined state definitions are findings.

**Entity Relationships** — every relationship from the conceptual model,
cross-checked against the ERD and the data dictionary FK columns; add
relationships that appear only in the DD. `integrity_rules` lists the
delete/edit restrictions that depend on the relationship.

**Dependencies** — internal (entity → entity), module → module, reference
data, configuration, external systems. `testing_impact` states the test data
or environment precondition it creates.

---

## 6. Main test scenarios and E2E flows

Scenarios are the bridge to the test-case generator: high-level, one line of
intent, grouped by module, never full steps.

- Per module, cover each operation (View / Add / Edit / Delete) and each rule
  cluster (mandatory fields, uniqueness, date boundaries, state restrictions,
  permissions, filtering, auto-generation).
- Every requirement that is not Not Testable must appear in at least one
  scenario's `covered_req_ids` (validator E8) — including NOT READY rows: the
  scenario is where the blocked behavior is recorded, and it becomes testable
  the moment the finding is answered.
- `basis`: Explicit (stated), Derived (logically implied by stated rules),
  Recommended (QA good practice not in the source — the workbook prefixes the
  title with "Additional Edge Case — Not Explicitly Defined in Source", the
  test-case generator's label for the same idea).
- `status` is derived from the readiness of the requirements the scenario
  covers, not judged per scenario. Apply the rows in this order; the first
  that matches wins:

  | Covered requirements | Status |
  |---|---|
  | all NOT READY | Blocked |
  | any NOT READY or PARTIALLY READY | Partially Blocked |
  | all READY | Ready |

  It tells the test designer how much of the scenario can carry an expected
  result — one unusable requirement does not make the rest unusable. E19
  enforces it; when the scenario's whole point is the blocked requirement
  (a scenario named "period date rules" whose date rules are all NOT READY),
  record the reason in `meta.scenario_status_overrides[scenario_id]`.
- `finding_refs`: the findings that matter to this scenario, each one either
  referenced by a requirement it covers or a scope-level finding that names
  its modules (W10). A scenario does not introduce findings of its own.
- ID: `TS-<MODULE-CODE>-<NN>`.

E2E flows stitch modules in business order following the dependencies
(setup → configuration → main transaction → downstream consumers). One row
per step. A step's `status` follows the same derivation from its `req_refs`
(E19, same override key as `<flow_id>#<step_no>`); a step with no `req_refs` —
a downstream consumer the source never specifies — is judged directly, and
`Blocked` is right when nothing about it can be asserted.

---

## 7. Existing test cases (when provided)

Existing tests are supporting evidence, never requirements. Use them three
ways:

1. **Traceability** — map each TC to the Req IDs it verifies; record in
   `existing_test_cases[].mapped_req_ids` and fill `existing_tc_refs` /
   `existing_tc_coverage` on each requirement.
2. **Coverage gaps** — requirements with no TC → one `Untested Requirement`
   gap per module listing them. TCs mapping to nothing → `Orphan Test Case`.
   TCs for behavior the current source removed → `Obsolete Test Case`.
3. **Understanding** — a TC that describes behavior the source does not →
   `Undocumented Behavior` finding (the TC may know something the BRD
   forgot, or it may be wrong; the BA decides). A TC whose expected result
   contradicts the source → mapping_status `Contradicts Source` + Conflict
   finding.

When no test cases are provided, set `existing_tc_coverage` to `N/A`.

---

## 8. Risk areas

One row per area that deserves extra test depth. Drivers: Complexity, Date
logic, Ambiguity, Integration, Permissions, Data integrity, Business impact.
Likelihood × Impact (High/Medium/Low each) → Risk Level:
High×High = Critical; High×Medium or Medium×High = High;
Medium×Medium, High×Low, Low×High = Medium; otherwise Low.
`test_focus` names the concrete test depth needed (boundaries, combinations,
negative paths, regression of dependent modules).

---

## 9. Test Design Context

A test designer should not have to re-read the whole package to design
tests for one behavior. Write `test_design_context` objects that gather what
a test designer needs, in one place; they live in the JSON only (no tab).
Every Testable or Partially Testable requirement belongs to exactly one.

**One context per behavior, not per row.** An AC and the business rule that
restates it, or several rules on the same behavior (the add/edit/delete
permissions of one screen, the date rules of one record), share one context:
list them all in `req_ids`. Cluster only when the requirements genuinely
share the same test-design context — not merely because they are related.
If a rule adds a condition the others lack, it either brings that condition
into the shared context (cited to it) or gets its own context.

| Field | Content |
|---|---|
| `tdc_id` | `TDC-<NNN>` |
| `req_ids` | The requirements this context serves |
| `business_intent` | Why the behavior exists, one sentence |
| `preconditions` | Data/state that must exist before the action |
| `positive_conditions` | Inputs/situations that must succeed |
| `negative_conditions` | Inputs/situations that must be rejected |
| `boundary_conditions` | Exact limits and which side is inclusive, as stated |
| `state_conditions` | Behavior that changes with record/entity state |
| `role_conditions` | Who may / may not, as stated |
| `data_conditions` | Seed data, lookups, uniqueness sets, formats |
| `dependency_conditions` | Other entities/modules/configuration it relies on |
| `exception_conditions` | Documented failure handling |
| `open_findings` | Finding IDs a tester must know about, for any member |

Rules:
- Each condition is a short statement ending with its source in brackets:
  `"End Date < Start Date is rejected [LV-BR-04]"`. Use lists; leave a list
  empty rather than writing "N/A" when nothing applies.
- Consolidate, never extend. Every condition must already exist in a
  requirement, rule, permission, workflow or dependency row. Where the
  source is silent or contradictory, the condition does not appear —
  the finding appears in `open_findings` instead. An Assumption Candidate is
  never a condition.
- Boundary conditions come from the source's own limits. If the inclusive
  side is unclear, list the finding, not a guessed boundary.
- It is not a test case: no steps, no test data values beyond the source's.

---

## 10. Empty tabs

A tab that was analyzed and found nothing looks the same as a tab that was
never analyzed. So an empty collection needs a reason in
`meta.empty_tab_reasons` (keyed by package key, e.g. `"workflows"`): what was
looked for and why nothing qualified — e.g. "No lifecycle states: the source
defines no statuses and no rule depends on record state." The workbook shows
the reason in the empty tab; the validator rejects an empty tab without one
(E15). `user_stories` has no tab: its reason (a source with no acceptance
criteria) stays in the JSON.
