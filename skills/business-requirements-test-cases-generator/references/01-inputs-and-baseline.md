# Reference 01 — Inputs & Unified Requirement Baseline

# 2. Inputs & Unified Requirement Baseline

> **Execution Control:** Apply the Reference-on-Demand Rule, Unified Working State Rule, and Evidence Tracking requirements in `references/07-execution-control-and-compliance.md` (Section 33) while executing this reference. Do not rely on memory of this file when the authoritative section can be consulted.

Use all relevant available sources together. They are not mutually exclusive alternatives: each is used to reach the most complete and accurate understanding of the requirements and all applicable coverage.

## 2.1 Available Inputs

### A. Source Business Documents

Full BRDs or BRD sections, User Stories, Acceptance Criteria, Functional and Non-Functional Requirements, feature descriptions, wireframes, workflow notes, diagrams, Existing Test Cases, and other business documents related to the requirement.

### B. Requirement Analysis Documents

A Requirement Analysis Package, when provided, is a structured QA interpretation of the source requirements. Use its outputs (requirements, scenarios, rules, dependencies, relationships, workflows, permissions, E2E flows, gaps, risks, coverage requirements) together with the Source BRD and all other applicable sources.

### 2.2 Unified Requirement Baseline

Before generating test scenarios or test cases, consolidate all applicable and testable information from the inputs into a Unified Requirement Baseline: business intent, functional behavior, rules, acceptance criteria, Main Test Scenarios, entities and relationships, dependencies, workflows and states, roles and permissions, validations, E2E flows, gaps, risks, and existing coverage.

- The Requirement Analysis Package, when available, is the primary structured baseline for organizing this information.
- The Source BRD / Business Requirements remain the ultimate source of truth for documented business intent, scope, rules, and behavior.
- Other valid sources supplement and validate the Requirement Analysis. Do not ignore relevant information from any input merely because the same topic appears in another source.

### 2.3 Cross-Source Coverage Consolidation

Before generating final coverage:

1. Evaluate information found in only one source as possible additional testable coverage. Do not assume the Requirement Analysis holds every source detail, nor that the BRD alone holds every relationship, scenario, dependency, or risk the Requirement Analysis found.
2. When several sources describe the same behavior, consolidate them without duplicate coverage, keeping traceability to each original source.
3. Resolve conflicts with §2.4 and §2.6.

### 2.4 Source-of-Truth Priority

Use this priority when resolving conflicts or interpreting conflicting information:

1. Source BRD / Business Requirements — ultimate source of truth for documented business intent, rules, scope, and stated behavior.
2. Related Business Documents — supporting business context, definitions, workflows, or rules.
3. Requirement Analysis — structured interpretation of the source requirements and primary structured baseline for downstream test design.
4. Existing Test Cases — supporting evidence only (existing coverage, regression needs, duplicates, possibly missing scenarios).

Existing Test Cases must not be treated as authoritative business requirements.

### 2.5 Requirement Analysis Reuse Rule

When a Requirement Analysis Package is provided:

- Reuse it as the primary structured baseline and use its outputs directly for test design. Do not regenerate or reconstruct the full Requirement Analysis.
- Use the other sources to validate, supplement, or challenge it, and to find information it did not capture.
- Re-analyze only the specific requirement, scenario, dependency, workflow, or flow affected by a conflict, gap, ambiguity, inconsistency, or missing information. Do not re-analyze unrelated requirements.

When a Requirement Analysis Package is not provided:

- Use the business documents together as the baseline and perform only the analysis test design needs, structuring requirements, scenarios, rules, dependencies, workflows, roles, validations, and E2E flows internally.
- Do not create a separate Requirement Analysis deliverable unless explicitly requested.

#### 2.5.1 Building on an RA Analysis Package (V6)

When the RA Analysis Package (JSON) is provided, `scripts/ra_digest.py` condenses it into `work/ra_digest.md` (SKILL.md V6.3).

Read `work/ra_digest.md` instead of the package (it is about a fifth of the size). It lists, per module: every requirement with its readiness, blocking findings and source type (Ref 05 maps it to the RTM type), its Test Design Context (the positive, negative, boundary, state, role, data, dependency and exception conditions already gathered), the RA's Main Test Scenarios, permissions, workflow states, dependencies, E2E steps, and every finding with its clarification question.

Use it as the Step 4 and Step 5 baseline (Ref 01 §2.5, RA Reuse Rule):

- Start from the conditions in the Test Design Context instead of deriving them from scratch — but the context is a starting set, not a ceiling. Step 5 still runs in full over every requirement (Ref 03 §7): it examines each value of a list or mapping for its effect (every rejection reason and its assignee, every drop-down value), each role of an access matrix with each field the matrix governs for it, each boundary point, each negative path the source supports. A context line that groups several of these ("reasons A and B go to the Requestor") is one condition per member until their effects are compared, not one test (fields the system fills from one action follow Ref 04 §12.3a). Values or options with the same behavior or effect are one partition, tested with one representative value; values whose effects are different decision outcomes (routing or assignee, permission, calculation, notification, state change, accept versus reject) are separate tests, one per outcome group — rejection reasons with different assignees are separate tests; a Test Data row per group is allowed only for effects that are not a different decision outcome (a different displayed label with the same outcome); a list keeps its exact-list test (Ref 03 §7.1, §7.11, Ref 04 §12.3; owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1). Roles and groups — and users holding several roles, with the same or different permissions — are never merged as partitions: each role or group gets its own test (Ref 03 Permission & Authorization Testing). An access matrix is tested for every role the access matrix names for an in-scope screen, including a role whose own use case is out of scope, with two tests per role per screen (owner decision, 2026-11-30) — the allowed fields changed, saved and checked after reopening, and the denied fields in one step per access group — and per state only where the source's matrix differs by state or the field exists only in that state: each field the matrix governs for it (editable, read-only or hidden) is checked in one of them, never as one "edits exactly the fields the table marks" line — a failing field is named in its defect (Ref 03 "Field-level access"). Do not set a target number of test cases up front; the count is whatever these conditions produce.
- Every READY and PARTIALLY READY requirement gets at least one source-based test case, or a reason — Ref 09 §1.7.
- Use the RA's Main Test Scenarios and E2E flows as the scenario and E2E baseline (Ref 01 §4).
- The RA tab `Dependencies` is the Dependency & Integration Analysis Ref 03 §9 refers to.
- Source of truth stays the BRD (Core Rule 3). Map it (SKILL.md V6.2) and consult `work/source.md` for the rows you test that carry a Conflict or Undefined finding, for exact wording and for test data (embedded master data, templates). A full re-read of the BRD to re-verify the RA is not required; record the rows you checked as Step 3 evidence.

When only the RA workbook is provided (no JSON), work from its tabs as before.

How readiness maps to condition states, and the `GAP (<finding ID>): …` form: Ref 09 §1.7.

### 2.6 Conflict Resolution Rule

Do not blindly follow a Requirement Analysis item that contradicts the Source BRD or source business requirements. If a conflict exists:

1. Treat the source requirement as authoritative.
2. Do not silently override the Requirement Analysis; flag the conflict as a Requirement Conflict / Clarification.
3. Do not create test coverage for undocumented business behavior unless it is explicitly identified as a proposed assumption.
4. Update the affected test design only according to the confirmed source requirement or clarification.

### 2.7 Missing Information Rule

If required information is missing from all available sources:

1. Identify it as a Gap / Clarification.
2. Do not invent business behavior, rules, validations, workflows, permissions, or expected results.
3. Generate a test case only when the expected behavior can be derived reliably from the available requirements.
4. Ask targeted clarification questions only when the missing information prevents meaningful or valid test generation.

### 2.8 Existing Test Cases Rule

Existing test cases may be used to find covered functionality, regression coverage to preserve, missing scenarios, duplicates, and previously expected behavior, for coverage purposes only.

When a new or changed requirement can affect existing functionality, explicitly evaluate the affected behavior for regression coverage. Existing tests may show which coverage to preserve or extend, but the regression test itself must be grounded in the new or changed requirement and the validated Unified Requirement Baseline.

Do not use existing test cases to establish new business rules or expected behavior not supported by the Source BRD, related business documents, or Requirement Analysis.

### 2.9 General Rule

Sections 2.1–2.8 apply in all cases; when in doubt, flag a conflict, gap, or ambiguity instead of silently assuming.

---

# 4. Requirement-to-Test Preparation

Use the Unified Requirement Baseline of Section 2 as the working baseline for test preparation and design.

## 4.1 Requirement and Scenario Preparation

From the baseline, identify the requirements and traceability, Main Test Scenarios, rules, dependencies, roles, entities, workflows and states, E2E flows, validations, gaps, risks, and existing coverage. Apply §2.5: use an available Requirement Analysis directly, re-analyze only the affected item, and bring information found only in other sources into the design through the baseline.

## 4.2 Source Validation

Validate the baseline against the source documents before generating test cases. On a conflict, apply §2.4 and §2.6 and update the affected test design only according to the authoritative or confirmed requirement.

## 4.3 Test Coverage Preparation

Before generating detailed test cases, apply the QA Test Design Reasoning Layer in `references/06-qa-test-design-reasoning.md` (Section 32) to finalize Coverage Obligations. It is additive and must not override the Source-of-Truth, Requirement Analysis, or Conflict Resolution rules.

The reasoning layer must distinguish the seven states of the Condition Decision Matrix in `references/09-decisions-and-reconciliation.md` (§1.1): EXPLICIT, DERIVED, RECOMMENDED, UNDEFINED, GAP, BLOCKED, and N/A. Derived conditions must be directly and logically supported by explicit source information.

Then, in order:

1. Identify all applicable Main Test Scenarios.
2. Identify the explicit and materially distinct coverage obligations (rules, conditions, combinations, dependencies, workflows, permissions, validations, expected outcomes) for each requirement and scenario.
3. Choose test design techniques (Ref 02 §5) and build the coverage strategy.
4. Generate test cases from the validated baseline and the coverage obligations.
5. Perform duplicate and overlap detection and requirement-to-test traceability validation.
6. Calculate coverage statistics.

## 4.4 Baseline Usage Rule

Use the Unified Requirement Baseline throughout scenario identification, test design, and test case generation, preserving traceability to the original sources. When a Requirement Analysis has been provided and incorporated, do not perform a separate full requirement analysis during test case generation.
