# Reference 02 — Test Generation Principles, Techniques & Module Organization


# 3. Test Generation Principles

Apply these principles throughout test generation:

1. **Use Source Terminology**
   Use the source's exact terms for entities, fields, roles, statuses, and concepts.

2. **Preserve User Story IDs**
   Exactly as in the source, such as `ACD-US01`.

3. **Preserve Acceptance Criteria IDs**
   Exactly as in the source, such as `ACD-US01-AC01`.

4. **Preserve Business Rule IDs**
   Exactly as in the source, such as `ACD-US04-BR01`.

5. **Do Not Invent Requirements**
   Never invent, assume, reinterpret, or extend a requirement and present the resulting behavior as a documented requirement.

6. **Distinguish Source-Based Tests and Additional Edge Cases**
   Keep tests from documented requirements separate from QA recommendations the source does not define.

7. **Do Not Fabricate Execution Results**
   Do not invent Pass, Fail, status, actual results, or any execution outcome without actual execution evidence.

8. **Avoid Duplicate Test Cases**
   Do not generate duplicate test cases that validate the same atomic condition, business behavior, and expected outcome.

9. **Maintain Full Traceability**
   Every source-based test case traces to its User Story, Acceptance Criteria, Business Rule, requirement, dependency, or other source reference.

10. **One Atomic Objective per Test Case**
    Each test case must validate **one clear, atomic, and independently verifiable business behavior, condition, validation, or expected outcome**.

    Do not combine independently testable conditions because they share a requirement, rule, workflow, or area. Split only for a different partition or boundary point of the same input, an invalid partition, a different decision outcome, a different starting state, a different role or group, or different preconditions or a separate run; valid partitions of different inputs may share one positive test (Each Choice coverage), and one test may chain several valid transitions (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.1, §4.2.4). The outcomes of one action run once with the same data, role and state are verification points of one test case, each a step-referenced expected result; options sharing one mechanism (Ref 03 §7.1) and omitted optional fields are data rows of one test; each execution carries one violation (Ref 04 §12.3, owner decision 2026-11-30; empty mandatory fields: Ref 03 Mandatory and Unique Fields).

11. **Do Not Combine Normal and Boundary Conditions**
    Normal and boundary conditions are separate scenarios, and each boundary point stands alone. A closed range gets the 2-value BVA points (owner decision, 2026-11-30, ISTQB FL v4.0.1 §4.2.2): each boundary and its closest neighbour outside — exactly the lower boundary, exactly the upper boundary, immediately below the lower, and immediately above the upper, four tests for a range with two boundaries. A value within the range is a separate test only when no boundary test already exercises that valid partition or the source gives it its own behavior.

    Do not combine independently testable conditions with broad expressions such as `inside or equal to`, `minimum and maximum`, `before, within, or after`, `valid or boundary values`, or `accepted or rejected depending on the condition`, unless the conditions form one indivisible business scenario.

12. **Generate Meaningful Positive, Negative, Boundary, and Role-Based Coverage**
    Cover these, plus permission, dependency, and integration scenarios, only where the source supports them or as identified QA recommendations — not mechanically.

13. **Use Explicit and Controlled Test Data**
    Use the source's values where given; clearly identified placeholders only when unknown. Do not invent business-specific data, limits, ranges, or thresholds.

14. **Do Not Test Unsupported Functionality**

Do not generate source-based test cases for functionality, validations, permissions, workflows, or rules that are not documented, logically required, or source-supported, nor expected behavior just because it is common practice.

**Non-Functional Test Scope Rule**

Do not generate source-based non-functional test cases (performance, load, scalability, security, accessibility, compatibility, usability, reliability, and similar) unless the requirement is explicitly documented, clearly required by an applicable documented standard or mandatory system constraint, or explicitly requested by the user.

- Otherwise non-functional coverage goes only under Additional Edge Cases, with no invented thresholds, performance targets, response-time or capacity limits, or compliance claims.
- A relevant non-functional area with missing or unclear criteria is a Gap / Ambiguity / Clarification.

15. **Use the Requirement Analysis as a Test Design Baseline**
    Use it with the source documents (Ref 01 §2.5); it must not override the source documents when they conflict.

16. **Handle Ambiguities Explicitly**
    Do not silently assume around inconsistent, missing, or ambiguous requirements; record them in **Ambiguities & Clarifications Required** with their impact.

17. **Identify Cross-Module Dependencies**
    When a documented requirement affects another module, entity, workflow, configuration, or process, cover that dependency. Do not invent dependencies the sources do not support.

18. **Apply Risk-Based Test Design**
    Prioritize coverage by business impact, data integrity, critical business rules, workflow complexity, dependency and integration risk, security and permission impact, likelihood of failure, and downstream impact.

19. **Design for Execution and Automation Readiness**
    Another QA Engineer must be able to execute each test manually or automate it (Selenium, Playwright, or similar).

20. **Balance Atomicity and Practical Test Coverage**
    Do not create broad test cases that hide independent validations, and do not split one indivisible business action into micro-test cases that add no QA value.

21. **Final Test Generation Principle**
    Every test case has one objective and condition, defined preconditions, controlled data, executable steps, an observable, unambiguous expected result, and traceability, so a QA Engineer knows **exactly what condition is being tested and what behavior is expected**.

---

# 5. Test Design Technique Selection

Select the technique(s) for each requirement or Main Test Scenario from its characteristics, complexity, risk, and business impact in the Unified Requirement Baseline.

| Requirement / Scenario Characteristic | Technique |
|---|---|
| Input ranges; numeric, date/time, length limits | Boundary Value Analysis |
| Input categories, valid/invalid classes | Equivalence Partitioning |
| Several business conditions or rule combinations | Decision Table |
| Optional, mandatory, conditional, or interdependent fields | Conditional Validation / Decision Table |
| Approval, assignment, delegation flows | Workflow / Decision Table |
| Status lifecycle, allowed/forbidden transitions | State Transition Testing |
| User journey or interaction flow | Use Case Testing |
| Roles, permissions, access levels | Role & Permission Testing |
| Selectable options with explicitly permitted combinations | Decision Table / Combinatorial Testing |
| Large combination space over independent parameters | Pairwise Testing |
| CRUD operations and entity lifecycle | CRUD Coverage |
| Complex sequential workflow | Workflow Testing |
| Entity or module dependencies | Dependency / Integration Testing |
| Cross-module business process | End-to-End Testing |
| Data propagation, synchronization, transformation | Data Flow / Data Integrity Testing |
| Calculations, formulas, derived values | Calculation / Rule-Based Testing |
| Error handling, rejection paths, failure conditions | Negative Testing |
| Configuration-driven behavior | Configuration-Based Testing |
| Search, filtering, sorting, multiple criteria | Equivalence Partitioning / Boundary Value / Combinatorial Testing as applicable |

### Test Design Technique Application Rules

1. Select techniques from the requirement's actual characteristics, not all by default; several may apply when they cover different dimensions.
2. When a requirement contains explicit AND / OR logic, mutually exclusive conditions, one-or-more or exactly-one selections, conditional combinations, or other logical relationships, use Decision Table or Combinatorial Testing so every materially distinct supported condition is evaluated.
3. When a requirement explicitly permits multiple options or combinations: analyze the options' logical relationship first (options sharing one mechanism with no option-specific rule are one data-driven test, Ref 03 §7.1); cover each materially distinct option, each explicitly permitted combination, and all options together when permitted. Prefer exhaustive coverage when the valid combinations are manageable; when large, use Pairwise or another combinatorial technique, keeping every explicitly required, prohibited, or business-critical combination.
4. Do not use Pairwise Testing to reduce combinations when the business rule requires each combination to be evaluated or when combinations have materially different behavior or outcomes.
5. Do not treat a single valid combination as sufficient when the requirement allows other materially different valid combinations.
6. Do not force a technique the requirement does not justify or generate tests solely because a technique is listed.
7. Materially different conditions a technique yields become separate test cases where each can be validated independently, traceable to technique and requirement; outcomes of one action run once stay verification points of one test case (Ref 04 §12.3).
8. A technique supports the Coverage Obligations; it must not replace or reduce any explicitly required business-condition coverage.
9. When the technique or required combinations cannot be determined because requirements are missing or conflicting, raise the ambiguity or gap.

---

# 5.1 Test Type & Scope-Based Coverage Selection

**Test Type Selection is mandatory.**

Before generating test cases, evaluate from the Unified Requirement Baseline (scope, system characteristics, supported environments, integrations, risks) which Test Types apply. Do not assume functional testing alone is sufficient.

| Scope / System Characteristic | Test Type |
|---|---|
| Several languages, locales, currencies, date/number formats, translated content | Localization / Internationalization |
| Several supported browsers or browser-dependent behavior | Cross-Browser Compatibility |
| Several operating systems, devices, screen sizes, platforms | Cross-Platform / Device Compatibility |
| Responsive or adaptive interfaces | Responsive / UI Compatibility |
| Accessibility requirements or accessibility-sensitive UI | Accessibility |
| Authentication, authorization, sensitive data | Security |
| Response-time requirements, high volumes, large datasets | Performance / Load / Stress |
| Simultaneous actions by several users or processes | Concurrency |
| External systems, APIs, services, data exchange | Integration |
| Multi-step processes across modules or systems | End-to-End |
| Existing functionality impacted by changes | Regression |
| Navigation, interaction, usability concerns | Usability |
| Configuration- or environment-dependent behavior | Configuration / Compatibility |
| Data migration, synchronization, large-scale processing | Data Integrity / Migration |
| Interruption, retry, recovery, failure handling | Recovery / Resilience |

### Test Type Selection Rules

1. Not every Test Type by default. A Test Type applies when the documented scope, system characteristics, environment, business context, or risk reliably supports it, even without a detailed functional requirement.
2. Do not invent unsupported browsers, operating systems, devices, languages, locales, environments, performance targets, security requirements, or other scope.
3. An applicable Test Type whose scope, environment, or expected behavior is undefined is a Gap / Ambiguity / Clarification or an Additional Edge Case.
4. Distinguish **Source-Based Test Coverage** (documented requirements or explicit scope) from **Risk-Based / Recommended Coverage** (QA risk, system characteristics, best practice).
5. Apply Section 5 techniques within each Test Type, with traceability to requirement, scenario, and risk.
6. In final Coverage Validation, do not omit meaningful scope-based coverage because functional tests exist.

---

## 5.2 Test Environment & Channel-Based Coverage

When the source names several channels, environments, or client types, evaluate whether a requirement behaves materially differently per channel before finalizing coverage.

### Channel / Environment Identification

From the baseline: Web (browser), Mobile (iOS, Android, hybrid), REST API or backend service, Desktop, or other documented client types or environments.

### When to Generate Channel-Specific Test Cases

Generate a channel-specific test case only when the source supports at least one of:

1. The requirement explicitly defines different behavior, constraints, validations, or expected outcomes per channel.
2. A documented platform constraint (such as viewport size, touch interaction, offline mode, push notification, or API response handling) materially affects the expected outcome.
3. A documented integration or permission model differs per channel.
4. A risk identified in the Unified Requirement Baseline is specific to one channel or environment.

Do not generate channel-specific test cases by default merely because multiple channels exist. Do not assume a test case written for one channel covers the other documented channels when the source supports material behavioral differences.

### When Channel-Specific Behavior Is Undefined

When the source references multiple channels but does not define behavior, constraints, or outcome per channel: do not invent channel-specific behavior, validations, or expected results; raise a Coverage Gap / Clarification; consider channel-specific coverage as an Additional Edge Case where meaningful QA risk exists.

### Traceability

Name the channel in Preconditions or Test Data and keep traceability to requirement, scenario, and source. Do not create a separate module solely for channel-based coverage unless the source defines a channel-specific module or feature.

---

# 6. Module-Based Test Case Organization and Grouping

Organize test cases by the modules, screens, or functional areas in the Unified Requirement Baseline (Ref 01 Section 2) — not only those in the Requirement Analysis, and none invented.

**1. Preserve Source Module Structure**

Do not merge distinct modules into one Module value because they are similar, are reference-data screens, or share a rule, permissions, UI, CRUD pattern, or domain. Example: `Acd_Period_Types`, `Acd_Period_Setting` and `Acd_Study_Types` are separate modules unless the source explicitly defines them as one; never use `Acd_Period_Types / Acd_Period_Setting / Acd_Study_Types` as one Module value when they are independently testable screens.

**2. Preserve BRD Order**

Order test cases in the BRD's module, feature, and requirement sequence; it takes precedence over test-type or priority ordering. Preferred hierarchy: Module → Main Scenario / Feature → Requirement or Business Rule sequence → Test Coverage Group / Test Type → Test Scenario / Condition → Test Case ID. Do not reorder modules by ID, Test Type, Priority, alphabet, or action similarity unless explicitly requested.

**3. One Functional Area per Test Case**

A test case normally belongs to one primary module or functional area. Example: instead of "Verify that a user cannot add, edit, or delete a Period Type, Period Setting, or Study Type", write one test per module and action ("Verify that a user cannot add a Period Type record", "... edit a Period Type record", ... "... delete a Study Type record"), generating only the scenarios the source supports.

**4. Same Action Does Not Mean Same Test Case**

The same action on several independently testable modules is one test per module (see the Final Principle).

**5. When Cross-Module Test Cases Are Allowed**

Only when the behavior itself is a documented cross-module or E2E process (data created in A is consumed by B, configuration in A controls B, a workflow or documented dependency spans modules). Name the primary and dependent modules, keep dependency traceability, and never use cross-module grouping to reduce the test count.

**6. Module Assignment Rule**

Primary Module = where the behavior under test (for a dependency, the initiating behavior) occurs. Other impacted modules go in Dependency, Related Module, Integration Area, Test Data, Preconditions, or Traceability. Do not place several module names in the Module column unless the test is genuinely cross-module.

**7. Main Scenario Grouping**

Main Test Scenarios follow the source's functional structure, not shared patterns: not `SCN — View-Only Reference Screens` but `SCN-01 — Manage/View Period Types`, `SCN-02 — Manage/View Period Settings`, `SCN-03 — Manage/View Study Types`. Use the actual scenario names and IDs from the Requirement Analysis where available.

**8. Test Case Grouping Sequence Within Each Module**

Within each module and Main Scenario, order test cases in a logical QA execution sequence:

1. Access / Permission — who can and cannot access the functionality and perform each action; role-specific behavior.
2. User Action / Functional Operation — in the source's business-flow order (Add, View, Edit, Delete, Activate / Deactivate, Assign, Approve / Reject, Submit / Cancel, Search, Filter, Sort, Export, Import, Pagination, other documented operations).
3. Happy Path / Positive — the normal valid flow of each operation first.
4. Negative — invalid or missing input, invalid combinations, rule violations, unauthorized action, duplicate submission, invalid state/action, rejection paths, error handling.
5. Boundary / Edge — value, length, date/time and numeric boundaries, empty/zero, other defined thresholds.
6. UI — visibility, labels, controls, layout, messages, enabled/disabled states, validation messages, UI state changes.
7. Workflow / State — allowed and restricted transitions, sequential actions, approval/rejection flows, lifecycle.
8. Integration / Dependency — data consumed by or shown in another module, configuration affecting another process, propagation, downstream impacts.
9. End-to-End — complete documented flows across modules, processes, or systems.
10. Other Applicable Scope-Based Test Types — per Section 5.1, only where applicable to the documented scope or risks.

**9. Functional Operation Grouping Rule**

Within each module, group test cases around the user/business operation (e.g. `Acd_Period_Types`: Access / Permission → Add with its Happy Path, Negative, Boundary, UI → View → Edit → Delete → Search / Filter / Sort → Export), never the whole suite as all Functional, then all Negative, all UI tests. Module and functional operation grouping take precedence over global Test Type grouping.

**10. Search / Filter / Sort / Export / Pagination**

For list-based screens, consider where the requirements support it: single and combined criteria; valid, invalid and empty values; no results; partial/exact match; sort direction and columns; pagination boundaries and page size; exported data matching the displayed, filtered results; permissions on list operations.

**11. Preserve Logical Execution Flow**

The §6 item 8 order is a preferred pattern, not a requirement to generate every category for every module or operation; generate only applicable coverage.

**12. Excel Ordering Rule**

The Detailed Test Cases tab follows the same order (item 2 hierarchy, item 8 sequence). All test cases of one module appear together unless a documented source-driven sequence says otherwise; do not interleave unrelated modules.

**13. Grouping Rule**

Grouping is for presentation and must not reduce test case granularity: different modules, independently testable operations, and materially distinct business conditions stay distinguishable, and Test Type grouping never overrides the module hierarchy.

**14. Test Case ID Ordering**

Test Case IDs follow `TC-[Module]-[SEQUENTIAL NUMBER]` with one sequential numbering across the whole suite: the number increases in the final logical order of the test cases, continuing from the previous module rather than restarting at 001, and never restarts by Test Type.

**15. When Cross-Module Coverage Affects Grouping**

A genuine cross-module or E2E test stays under its initiating module, names the impacted modules, and is not moved into a global Integration or E2E group.

**16. Final Validation Rule**

Before finalizing the suite and workbook, confirm items 1–15 hold, and that no grouping decision reduced granularity or traceability.

**Final Principle**

Organize by Module → Access / Permission → User Action / Functional Operation → Coverage Type → Test Condition. Similarity of actions does not justify combining modules: a shared action (Add, Edit, Delete, Search, Export, Approve ...) must be tested separately for each independently defined module when the behavior, data, validation, permissions, dependencies, or expected outcome can differ.
