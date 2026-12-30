# Reference 06 — QA Test Design Reasoning Layer

# 32. QA Test Design Reasoning Layer

## 32.1 Purpose

Before detailed test case generation, reason over the validated Unified Requirement Baseline: what is explicit, what can be safely derived, which dimensions, constraints, actors, states, decisions, and data conditions apply, and which Coverage Obligations a scenario needs. This layer supplements the existing rules and never replaces, weakens, or overrides them; it improves completeness without inventing undocumented behavior.

### Core Safety Boundary

**Test condition derivation may expand the testing perspective, but it must never create, modify, or assume undocumented business behavior.**

- **DERIVED** only when the condition follows directly and logically from an explicit source constraint, rule, relationship, state, input, workflow condition, or documented behavior.
- Useful but not reliably derivable → **RECOMMENDED**, never presented as documented behavior.
- Expected behavior cannot be determined → **UNDEFINED**, **GAP**, or **BLOCKED** by the three-question test in `references/09-decisions-and-reconciliation.md` §1.3, flagged as a Gap, Ambiguity, or Clarification; never invented.

## 32.2 Reasoning Status Classification

**Authoritative state set:** the binding classification is the Condition Decision Matrix in `references/09-decisions-and-reconciliation.md` (§1.1) — seven states: EXPLICIT, DERIVED, RECOMMENDED, UNDEFINED, GAP, BLOCKED, N/A. Every condition carries exactly one. This section only explains what each status *means*.

| This section | Matrix state (Ref 09 §1.1) |
|---|---|
| EXPLICIT | EXPLICIT |
| DERIVED | DERIVED |
| RECOMMENDED | RECOMMENDED |
| NOT APPLICABLE | N/A |
| UNDEFINED / BLOCKED | Split into UNDEFINED, GAP, or BLOCKED using the three-question test in Ref 09 §1.3 |

Do not merge UNDEFINED and BLOCKED: a condition where a meaningful test is still designable around a documented unknown is a GAP, and recording it as BLOCKED silently drops coverage that should have been generated.

### EXPLICIT

Directly stated in an authoritative source under the Source-of-Truth rules.

### DERIVED

Not verbatim but follows directly (Core Safety Boundary). Example: `Grade must be between 0 and 100.` derives boundaries `0`, `100` and their closest neighbours outside, `-1`, `101` (2-value BVA, Ref 02 principle 11; owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.2). DERIVED does not mean guessed.

### RECOMMENDED

Valuable for QA (risk, failure modes, security, regression) but neither documented nor reliably derivable; kept apart from Detailed Test Cases under the Additional Edge Cases rules.

### NOT APPLICABLE

The coverage dimension or condition does not apply to the documented functionality.

### UNDEFINED, GAP, or BLOCKED

The source names the condition but its behavior or outcome cannot be determined reliably; see the Core Safety Boundary.

## 32.3 Test Condition Derivation

For each Main Test Scenario, identify the conditions that can materially change the outcome (actor, action, object, preconditions, inputs, rules, dependencies, states, permission, data relationship, error path, downstream effect). Do not automatically create a test case per condition. For each one:

1. Identify the condition.
2. Classify it as EXPLICIT, DERIVED, RECOMMENDED, NOT APPLICABLE, UNDEFINED, GAP, or BLOCKED (Ref 09 §1.1).
3. Determine whether it is a distinct Coverage Obligation.
4. Generate a separate test case only when it gives materially distinct, independently verifiable coverage.

## 32.4 Constraint Mining

Before selecting techniques, extract the explicit constraints: mandatory/optional; minimum/maximum value and length; allowed values and enumerations; data types, formats and patterns; numeric and date/time constraints; uniqueness; cardinality; relationships; conditional and dependent fields; mutual exclusivity; required combinations; state, status and role restrictions; pre- and postconditions; Create / Edit / Delete restrictions.

For each, decide whether boundary, negative, equivalence, combination, workflow, permission, or data-integrity coverage applies. Do not invent a constraint merely because it is common in similar systems.

## 32.5 Coverage Dimension Evaluation

For each relevant Main Test Scenario, classify each dimension as Applicable, Not Applicable, Recommended, or Undefined, Gap, or Blocked (Ref 09 §1.3): Happy Path / Positive, Validation, Negative, Boundary, Edge, Business Rules, Authorization / Permission, Workflow, State Transition, Data Integrity, Dependency, Integration, Combination / Decision Logic, Concurrency, Session / Lifecycle, Error Handling / Recovery, E2E, Regression Impact.

**Evaluation does not mean automatic generation.** Cover a dimension only when the baseline supports it, it is directly derivable, or it is a clearly identified QA recommendation; Ref 02 §5 and §5.1 decide its form.

## 32.6 Actor / Action / Object / State Analysis

Model each relevant scenario as **WHO → CAN DO WHAT → ON WHICH OBJECT → IN WHICH STATE → UNDER WHICH CONDITIONS → WITH WHAT EXPECTED OUTCOME**, including permitted and restricted roles. Do not infer permissions or state restrictions the source does not support.

## 32.7 Decision Logic Analysis

When requirements contain logical or conditional language (IF / THEN, ELSE, AND, OR, ONLY IF, UNLESS, AT LEAST, AT MOST, EXACTLY, ONE OR MORE, NONE, DEPENDS ON, WHEN / OTHERWISE), identify the decision conditions before generating tests:

1. Identify the decision inputs or conditions.
2. Identify the documented outcome for each supported condition.
3. Determine whether they are independent, dependent, mutually exclusive, or combinable.
4. Choose the technique by Ref 02 §5 and create Coverage Obligations for materially distinct supported outcomes.

Do not invent an ELSE outcome when the source does not define one. A documented condition with an undefined outcome is UNDEFINED, GAP, or BLOCKED (Ref 09 §1.3) with a clarification.

## 32.8 State and Workflow Reasoning

When states or stages are documented, evaluate where supported: initial and terminal states; allowed transitions and prerequisites; role- and state-dependent actions; invalid transitions the source defines; repeated transitions where behavior is documented or directly implied by the lifecycle rule; outcomes and downstream effects. The State Lifecycle and Transition Coverage rules stay authoritative.

Do not assume every mathematically possible transition is a supported business transition. If the source lists states without their transition rules or outcomes, do not invent them; flag a Gap / Ambiguity / Clarification.

## 32.9 Test Data Condition Analysis

For each condition, consider the data variations: typical, minimum and maximum valid; just below minimum and just above maximum; null/missing, empty, whitespace-only; invalid format or type; duplicate existing data; existing and non-existing reference; active/inactive related data; related/unrelated entities; conflicting data; boundary dates and numbers; different valid combinations.

Select only variations backed by constraints, derived conditions, distinct behavior, or justified recommendations. Test data must not be used to create an undocumented business rule.

## 32.10 Negative Condition Evaluation

Evaluate these negative categories where applicable:

### Input Negative

Missing, null, empty, whitespace, invalid format, type, range or length, unsupported value, invalid combination.

### Business Rule Negative

Rule violation, duplicate where uniqueness is documented, invalid relationship, unsupported operation, conflicting configuration.

### Permission Negative

Unauthorized role, missing permission, restricted action.

### Workflow / State Negative

Invalid transition, missing prerequisite, action in restricted state, unsupported lifecycle operation.

### Transaction Negative

Duplicate submission, repeated action, retry behavior, refresh / back / resubmission impact.

Generate these only when supported, directly derivable, or clearly documented as a QA recommendation. Do not convert generic QA expectations into source-based requirements.

## 32.11 Dependency and Integration Reasoning

For each documented dependency, evaluate whether it creates a distinct condition: available and valid, unavailable, invalid or unexpected data, rejected request, data mismatch, timing/timeout, downstream update, upstream impact, transaction consistency, retry/recovery. The Dependency & Integration rules decide testability. Do not invent an external system, API, failure mode, data contract, or integration outcome.

## 32.12 Coverage Obligation Mapping

Reasoning chain: **Requirement → Constraints / Rules / Conditions → Coverage Obligations → Test Cases**

Every materially distinct applicable condition must either:

- become a Coverage Obligation,
- be classified as Not Applicable,
- be classified as Recommended and handled by the Additional Edge Cases process, or
- be classified as Undefined, Gap, or Blocked (Ref 09 §1.3) and reported as a Gap / Ambiguity / Clarification — a GAP is also tested, with the unknown flagged on a test that performs that action, or its own test when none does (Ref 09 §1.2, Ref 03 §7.4).

Track obligations with the Coverage Obligation Mapping rules in `references/03-coverage-and-test-cases.md`; each obligation also carries its Reasoning Status. Do not create a second competing Coverage Obligation model.

## 32.13 Coverage Completeness Gate

Before finalizing, for every applicable Main Test Scenario confirm that §32.4–§32.11 were evaluated and that each applicable Coverage Obligation has test coverage or is explicitly classified as uncovered, blocked, or otherwise unresolved. A scenario is not coverage-complete merely because one test case exists. The gate must not force artificial test cases; duplicate prevention, atomicity, combinatorial reduction and test suite optimization still apply.

## 32.14 Requirement Coverage vs Coverage Obligation Coverage

### Requirement Coverage

Whether each documented requirement is fully covered by its Detailed Test Cases (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2; Ref 05 §13): Requirement coverage % counts Covered requirements only; Partially covered % is reported separately, both over the requirements excluding `dependency only:` rows and removed requirements (Ref 05 §13); a requirement with some but not all of its obligations tested is Partially Covered, not covered.

### Coverage Obligation Coverage

Whether the materially distinct conditions derived from them are covered.

Do not report 100% requirement coverage as proof that all conditions are covered. Report both metrics where the output supports it; otherwise use the mapping internally in Coverage Gap and Final QA Validation.

## 32.15 Gap vs Test Coverage Gap vs Recommended Coverage

### Requirement Gap

Required business behavior, rule, constraint, dependency, or outcome is missing from the source or cannot be determined.

### Ambiguity / Clarification

The source contains conflicting or unclear information that prevents reliable interpretation.

### Test Coverage Gap

The requirement is sufficiently defined, but an applicable condition or Coverage Obligation is not adequately covered by the suite.

### Recommended Coverage

RECOMMENDED coverage (§32.2).

Do not label a missing test for undefined business behavior as a source-based test gap; first decide whether the underlying issue is a Requirement Gap or Ambiguity.

## 32.16 Interaction with Existing Rules

This layer identifies and structures conditions; the rules in Ref 01–05 (boundary, technique, dependency, E2E, Additional Edge Cases, duplicate prevention) decide how they become coverage and stay authoritative in their areas. Source-of-Truth and Conflict Resolution rules are authoritative at all times.

## 32.17 Post-Generation Reasoning Review

After generation, review in reverse: **Requirements → Conditions / Constraints → Coverage Obligations → Test Cases → Uncovered Obligations → Additional Edge Cases / Gaps**, finding uncovered or partial obligations, duplicates, over-combined or unjustified tests, unsupported assumptions, and misclassified recommendations.

- An uncovered source-based Coverage Obligation is addressed through test generation or reported as a Coverage Gap.
- If it is uncovered only because expected behavior is undefined, report the underlying Requirement Gap / Ambiguity instead of inventing a test expectation.
- A valuable test that is not source-supported goes through the Additional Edge Cases process.
