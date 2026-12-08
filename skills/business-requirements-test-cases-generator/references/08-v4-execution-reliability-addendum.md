# V4 Execution Reliability Addendum

## 1. Purpose

An additive control layer on Ref 07. **No section in this reference deletes, rewrites, weakens, or replaces an existing rule.** Apply it in addition to all other references.

---

## 2. Lightweight Execution Compliance Ledger

There is one ledger: the seven-phase, four-column table of Ref 07 §33.4 (rule 4: no extra columns, sub-steps, or narrative; granularity per §33.3). For a low-complexity task, a phase's Evidence entry may be condensed, but must still let step/phase, required action, status, evidence, validation result, and unresolved items be recovered. These are not ledger columns. The lightweight form is never a reason to omit compliance evidence.

A task is not low-complexity merely because it has one module; judge by overall scope, source, requirements, rules, dependencies, scenarios, and output obligations.

---

## 3. Mandatory Final Re-Consultation

Immediately before final output generation, the agent MUST re-consult the authoritative sections for the Output Contract, the Pre-Generation Gate, the workbook/output structure, tab names and order, and columns and traceability, even if read before. The agent MUST NOT rely on memory alone for workbook integration or output-structure decisions.

---

## 4. Dynamic Complexity Detection

Treat a task as high-complexity when anything materially raises the risk of omission, duplication, context loss, or inconsistent traceability or output: multiple modules, dense source, a large RA package, many requirements, rules, scenarios, dependencies, E2E flows, role/permission combinations, obligations, or test cases, multiple output artifacts, existing tests needing gap analysis, cross-module or lifecycle-heavy behavior, or any scope where a single pass is likely unreliable. Then use batch processing (Ref 07 §33.21). Numeric thresholds MAY be used as heuristics but MUST NOT be the sole definition of complexity.

---

## 5. Observable Context Pressure Detection

Context pressure is present when the agent cannot reliably state a required detail from the current working state (tab names, columns, workbook integration decision, source-of-truth priority, current step, validation criterion, coverage obligation, output rule, established artifact structure) without re-consulting the reference.

Then: stop the affected operation, identify and re-consult the authoritative reference, update the working state or ledger evidence, and resume only after the detail is verified. Do not infer the missing detail from memory, and do not turn uncertainty into an assumption to keep moving.

---

## 6. Batch-Level Ledger Tracking

Batch tracking lives in the **Generation phase's working artifact**, not as ledger rows or columns (Ref 07 §33.3, §33.4 rule 4). When a step runs in batches (e.g. Step 8: Module A, Module B, Module C, Cross-Module / E2E), each batch entry captures where applicable: scope, requirements, Main Test Scenarios, Coverage Obligations, Test Cases, Additional Edge Cases, traceability status, validation status, evidence, unresolved items, batch status.

A parent step MUST NOT be marked complete merely because one or more batches completed; it, and the `Generation` phase (§33.4 rule 1), is complete only after every required batch is reconciled and the step-level completion criteria are met.

---

## 7. Evidence Integrity Gate

A statement that an artifact was produced is not evidence that it exists or meets its requirements. Distinguish claimed completion, artifact evidence, validation evidence, and final-output evidence. A ledger item MUST NOT be marked Complete merely because the agent believes the work was done; evidence (inventories, mappings, datasets, tab inventories, row counts, validation and reconciliation results) must be specific and reconcilable against the actual artifact or output. Do not fabricate evidence; do not report an artifact as verified unless it was actually inspected or validated.

---

## 8. Global Final Reconciliation

Before final delivery, reconcile once end to end: `SOURCE` → `REQUIREMENT ANALYSIS` → `QA TEST DESIGN REASONING` → `COVERAGE OBLIGATIONS` → `TEST DESIGN` → `TEST CASES` → `TRACEABILITY` → `FINAL OUTPUT`.

### 8.1 Source

Relevant requirements identified; source terms and IDs preserved; no source-supported requirement silently dropped.

### 8.2 Requirement Analysis

When an RA package exists: its outputs, Main Test Scenarios, dependencies, gaps, ambiguities, and risks were considered; the source BRD remains the ultimate source of truth.

### 8.3 QA Test Design Reasoning

Each applicable reasoning item is completed or classified Explicit, Derived, Recommended, N/A, or Undefined, Gap, or Blocked (Ref 09 §1.3); derived conditions rest on documented source constraints and add no unsupported business behavior.

### 8.4 Coverage Obligations

Each obligation is mapped to a test or a justified recommendation, classified N/A where genuinely not applicable, or Undefined, Gap, or Blocked (Ref 09 §1.3) where information is missing. Never silently discard an obligation.

### 8.5 Test Cases

Valid traceability, atomic objectives, applicable conditions covered, no unsupported behavior, no true duplicates, existing quality rules met.

### 8.6 Traceability

Consistent across source requirements, RA, scenarios, obligations, test cases, recommendations, and the final output.

### 8.7 Final Output

The actual artifact contains what the process claims; do not rely on generation code, intended structure, or a prior plan.

---

## 9. Output Artifact Reconciliation

Compare the Output Contract with the actual artifact. `scripts/validate_output.py` covers the mechanical workbook checks (Ref 07 §33.12); additionally confirm the integration behavior (no unexpected replacement of an existing workbook), workbook name, that every tab and artifact the contract requires exists under its exact name with its required columns (the validator checks test-case tab columns and the always-required and conditional tabs; check the rest, e.g. RTM Coverage Note / Readiness (RA)), tab order where specified, Additional Edge Cases where applicable, required statistics/summaries, coverage and prioritization outputs where required, and the workbook quality requirements. A workbook that does not reconcile with the contract is not delivered as complete.

---

## 10. Controlled Gap vs Fail-Safe Stop

The Fail-Safe Stop Rule (Ref 07 §33.14) stays active, but not every gap needs a stop; its purpose is to prevent invalid output, not to end valid work.

### Controlled Gap

Continue when the missing information does not prevent valid test design and the issue can be isolated from unrelated coverage, for example when the behavior can be classified Undefined / Not Defined / N/A or recorded as a Recommendation without presenting it as documented.

### Fail-Safe Stop

Stop the affected operation when a critical conflict prevents valid interpretation, a required output decision cannot be determined from authoritative sources, continuing would require inventing business behavior, the output cannot be reconciled with the mandatory contract, required evidence cannot be established, or a critical source, analysis artifact, or obligation cannot be reliably reconciled.

---

## 11. No Silent V4 Step Skipping

Do not skip an applicable V4 control because the task looks easy, the structure is remembered, a previous task used the same format, the output code exists, or the artifact looks plausible. Record a non-applicable control as `N/A — [reason]` and missing information as `Undefined / Blocked — [reason]`. Never silently omit a control.

---

## 12. Working-State Protection

Keep in the working state and ledger: current step, current batch, reference consulted, key artifact, evidence location, validation status, outstanding issues — enough to reconstruct progress without conversational memory.

---

## 13. Recovery After Context Pressure

Stop the affected operation; identify the unreliable information; re-consult the reference; re-establish the current step and batch; verify the last trusted artifact/evidence; continue from that verified state; reconcile downstream artifacts it may have affected. Do not restart the whole task unless required, and never continue from an unverified remembered state.

---

## 14. Final Compliance Summary

Before delivery, be able to state (and summarize where the output permits): steps completed, artifacts produced, batches completed, obligations, test cases and traceability reconciled, Output Contract validated, final artifact inspected, outstanding gaps/ambiguities/blocks. The final status must reflect actual evidence, not intended execution.

---

## 15. V4 Compatibility Rule

This reference changes no definition, terminology, technique, coverage model, Additional Edge Cases, RA, dependency, duplicate, quality, Excel, or final QA rule of the other references. Where it wraps an existing rule, the existing rule remains authoritative: it controls **how reliably** the skill is executed, not **what** it must produce.
