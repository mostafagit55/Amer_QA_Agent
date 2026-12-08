# Reference 09 — Condition Decisions & Global Reconciliation

This reference is a **control layer**. It does not add pipeline stages and does not change any QA or test-design rule. It answers three questions the earlier references leave implicit:

1. When information is missing or unclear, **what does the agent actually do?** (§1)
2. Did anything **disappear between the analysis and the final output?** (§2)
3. Is the deliverable **actually ready to hand over?** (§3)

---

# 1. Condition Decision Matrix

Every test condition derived during QA Reasoning (Stage 4) and Coverage Obligation extraction (Stage 5) must be classified into exactly one of the seven states below. The classification determines whether a test case is generated and whether execution stops.

## 1.1 The matrix

| State | Meaning | Generate test? | Stop execution? | Label in output |
|---|---|---|---|---|
| **EXPLICIT** | The requirement states the behavior directly. | Yes | No | Normal test case |
| **DERIVED** | The behavior follows logically and necessarily from an explicit requirement. | Yes | No | Normal test case |
| **RECOMMENDED** | Sound QA practice, but not established as a business rule in the source. | Yes | No | `Additional Edge Case — Not Explicitly Defined in Source` |
| **UNDEFINED** | The source does not define the behavior for this condition. | Case-dependent — see §1.3 | Rarely | Coverage Gap / Clarification |
| **GAP** | A needed piece of information is missing, but test design can proceed around it. | Partial — design the test, flag the unknown | No | Coverage Gap |
| **BLOCKED** | Test design is impossible without information that does not exist in any source. | No | **Yes, for that item only** | Blocked Condition |
| **N/A** | The condition does not apply to this system, scope, or requirement. | No | No | Excluded, with reason |

## 1.2 Classification is mandatory and explicit

- Never leave a condition unclassified.
- Never silently upgrade **UNDEFINED** or **GAP** into **DERIVED** to avoid flagging it.
- Never present **RECOMMENDED** as documented behavior.
- A condition may hold only one state. If two seem to fit, choose the more conservative one (further down the table).

### Reading the legacy `UNDEFINED / BLOCKED` shorthand

Several references written before this matrix use the single label `UNDEFINED / BLOCKED`. It is **shorthand for two of the seven states above, not a sixth state**, and every occurrence resolves through the three-question test in §1.3 into `UNDEFINED`, `GAP`, or `BLOCKED`.

The distinction that the shorthand loses is `GAP`, and losing it costs coverage: a condition where a meaningful test is still designable around a documented unknown must be tested with the unknown flagged, not left as a bare clarification entry. Whenever a rule says a condition classified `UNDEFINED / BLOCKED` is reported as a Gap / Ambiguity / Clarification, that instruction applies to `UNDEFINED` and `BLOCKED`. A `GAP` is reported **and** tested: flagged in the Expected Result of a Detailed test that already performs that action with the data, role and state the GAP is about (that test then also traces to it), or in a test of its own when none does (Ref 03 §7.4, owner decision 2026-11-30).

## 1.3 Deciding between UNDEFINED, GAP, and BLOCKED

Apply this test in order:

1. **Can a meaningful test still be designed?**
   - Yes, with a documented unknown → **GAP**
   - No → continue
2. **Is the missing information a system behavior the source simply never specified?**
   - Yes → **UNDEFINED**
   - No, it is a required input/value/rule that must exist somewhere → continue
3. **Does the missing item make the entire condition undesignable?**
   - Yes → **BLOCKED**

### A classification is never inherited

Run this test **once per condition**. A gap recorded against an entity, a module, or a data dictionary is an input to the test, never its answer: it tells you a piece is missing, not that every condition touching that piece is undesignable. Two conditions resting on the same gap routinely land on different states, because question 1 asks what can still be tested, and that differs from one condition to the next.

Apply the test to the condition as written, not to the requirement's neighbours, its module, or the gap it references. A condition is `BLOCKED` only when its own answer to question 3 is yes.

**Observed failure.** In a real run, a data dictionary gap (no start or end date columns on the academic period entity) was applied across a whole module, and twelve requirements were recorded `BLOCKED` with no test case between them. In the same workbook, `ACD-US-19-AC10` — "a calendar control is displayed for selecting the dates, with the selectable range restricted" — was covered by a test case, while `ACD-US-04-AC10`, which says the same thing for a different screen, was blocked. The screen-level behaviour was designable in both; only the storage assertion was missing. Inheriting the gap cost roughly five percent of the coverage in that run.

The tell is uniformity: when every condition touching one gap carries the same state, the gap was classified once and copied. Re-run the test on each condition individually.

## 1.4 Blocked scope is narrow

**BLOCKED** stops that condition. It does not stop the task.

Continue executing every other condition, module, and stage. Report blocked items in the Coverage Gaps section of the final output. Halt the whole task only when the source material is insufficient to produce any valid test coverage at all.

### Precedence rule

A condition-level `BLOCKED` classification does not stop the workflow **unless the blocked condition prevents satisfaction of a mandatory workflow requirement or mandatory output requirement**, as defined in `references/07-execution-control-and-compliance.md` §33.14.

In that single case, the Fail-Safe Stop Rule in Ref 07 §33.14 takes precedence over this section. In every other case, this section governs and execution continues.

## 1.5 Where classification happens, and where it is validated

Classification is performed once and preserved thereafter. It is not re-decided at every stage.

| Stage | Role | Action |
|---|---|---|
| **Stage 4 — QA Reasoning** | Primary classification | Assign a state to every derived condition |
| **Stage 5 — Coverage Obligations** | Primary classification | Assign a state to every extracted obligation |
| **Stage 8 — Test Case Generation** | Preserve | Carry each condition's state into the generated test case and its label. Do not silently reclassify. |
| **Stage 11 — Coverage Completeness** | Validate | Confirm every obligation is either covered by a test case or carries a valid non-covered state (UNDEFINED, GAP, BLOCKED, N/A) |

A reclassification after Stage 5 is permitted only when new information genuinely changes the condition's state. When that happens, record the change and its reason — never overwrite a state silently, and never downgrade a GAP or UNDEFINED to DERIVED in order to clear a completeness check.

---

## 1.6 Worked examples

| Situation | State | Reason |
|---|---|---|
| "Week count must be a positive integer" | EXPLICIT | Stated directly |
| Boundary at week count = 0 for the above rule | DERIVED | Follows necessarily from the stated rule |
| Concurrency test for two admins saving the same record | RECOMMENDED | Sound QA practice; no source rule |
| Source never says what happens when a period is closed mid-semester | UNDEFINED | Behavior unspecified |
| Event level values listed as "to be determined later" | GAP | Test designable; the specific value is unknown |
| A validation rule references an external system with no documented interface | BLOCKED | Cannot design a meaningful assertion |
| Mobile-channel test when the system is web-only | N/A | Out of documented scope |

---

## 1.7 Readiness from the RA (V6)

When the RA Analysis Package is the baseline (Ref 01 §2.5.1), each requirement's readiness decides how its conditions enter the matrix of §1.1:

Take readiness from the RA. A READY requirement's conditions are EXPLICIT or DERIVED (by the row's basis). A PARTIALLY READY requirement: the derivable part is tested, and the part its blocking finding leaves open is a GAP condition (tested, with the unknown named in the Expected Result as `GAP (<finding ID>): <what is unknown>` — the form Ref 11 relies on; `validate_output.py` fails an ID that is not a row of Coverage Gaps, Ambiguities or TC Clarifications, and a `GAP (...)` with no ID). A NOT READY requirement's blocked conditions go through the Ref 09 §1.3 test one by one, like any other: where a meaningful test can still be designed around the unknown (press Cancel and assert what is known; try both readings of a conflict; check a field marked "to be confirmed" as documented) it is a GAP — tested, with the unknown and its finding ID named in the Expected Result. Only a condition with no designable test is UNDEFINED or BLOCKED, and only a requirement outside functional testing is N/A. NOT READY lowers the confidence of the expected result; it is not a reason to skip the test.

Exception (owner decision, 2026-11-29): a requirement blocked only by a gap that applies to every test (no server URL in an API spec) does not repeat the flag on each test - the one finding and its shared placeholder stand for it (Ref 04 "GAP Flags").

Every READY and PARTIALLY READY requirement in the requested scope (Ref 10 §34.5) gets at least one source-based test case (for PARTIALLY READY, the derivable part, with the blocking finding named in the Expected Result); one that gets none needs a reason: on an RA workbook, in the RTM Coverage Note (Ref 05 §25.1); without one (the JSON package alone), a row in the `Coverage Gaps` tab (Ref 05 §20, §25.2.1).

---

# 2. Global Source-to-Output Reconciliation

Executed at Stage 12, **before** any output artifact is generated.

The earlier control layers verify that each stage ran. This section verifies that **nothing was lost between stages** — the failure mode where a thorough analysis produces a thin deliverable.

## 2.1 The reconciliation chain

Walk the chain forward and confirm each hand-off is complete:

```
Source Requirement
      ↓  every requirement reached the analysis?
Requirement Analysis
      ↓  every analyzed item reached the reasoning pass?
QA Test Design Reasoning
      ↓  every derived condition became an obligation or a classified state?
Coverage Obligation
      ↓  every obligation became a scenario or a classified state?
Test Scenario
      ↓  every scenario produced test cases?
Test Case
      ↓  every test case and every required field reached the output?
Final Output
```

## 2.2 Mandatory reconciliation questions

Answer each explicitly. A "no" must be resolved or classified before proceeding.

1. Is every source requirement represented in the analysis, or explicitly classified as N/A (or, in a run on part of the source, listed in `out_of_scope`, Ref 10 §34.5)?
2. Is every analyzed requirement represented in the reasoning pass?
3. Did every derived condition become a coverage obligation or receive a §1 classification?
4. Did every coverage obligation produce a test case, a recommendation, or a documented gap?
5. Does every generated test case appear in the final output?
6. **Does the output carry every required field for every test case, with no column dropped?**
7. Are all Additional Edge Cases preserved in the deliverable?
8. Are all Gaps, Undefined, and Blocked items preserved in the deliverable?
9. Does the traceability matrix reference only test cases that actually exist in the output?
10. Does the statistics or dashboard section match the actual generated counts?

## 2.3 Field-level integrity check

Question 6 is the most frequently failed check and gets its own procedure.

Before generating output:

1. Retrieve the required field list from the authoritative format section (Ref 04 §10). Do not recall it from memory.
2. List the fields actually present in the working test case set.
3. Compare the two lists item by item.
4. Any field in the authoritative list but missing from the working set is a **defect in the working state**, not an output formatting choice. Populate it before generating.

A test case set that is missing a required field has not completed Stage 8, regardless of how many test cases it contains.

## 2.4 On failure

If reconciliation fails at any link:

1. Identify the stage where the loss occurred.
2. Return to that stage and complete it.
3. Re-run reconciliation from that point forward.
4. Do not proceed to output generation with an unreconciled chain.
5. Do not paper over a loss by describing it in the output narrative.

---

# 3. Final Compliance Checklist

Executed at Stage 13, immediately before delivery. Keep it short and answer honestly.

- [ ] All required sources processed
- [ ] Requirement Analysis reused when one was provided
- [ ] Coverage obligations extracted and classified
- [ ] Required test coverage generated
- [ ] Every condition carries a §1 classification
- [ ] Traceability preserved end to end
- [ ] Additional Edge Cases preserved and labeled
- [ ] Gaps, Undefined, and Blocked items preserved
- [ ] No unsupported business rule invented
- [ ] No pipeline stage silently skipped
- [ ] Required fields present on every test case (§2.3)
- [ ] Output reconciled against the working state (§2)
- [ ] Output contract satisfied

An unchecked box is a blocker, not a footnote. Resolve it or classify it before delivering.

---

# 4. Relationship to Other Controls

| Reference | Answers |
|---|---|
| Ref 07 | Did each stage execute, with evidence? |
| Ref 08 | Did execution survive complexity and context pressure? |
| **Ref 09** | **Were conditions classified correctly, and did anything get lost on the way to the output?** |

Ref 09 is additive. It does not delete, weaken, or replace any rule in Ref 01–08. Where Ref 09 appears to conflict with an earlier rule, preserve the earlier rule and classify the conflict for controlled resolution.

**One named exception — condition classification.** The seven-state matrix in §1.1 is authoritative over the five-status list in `references/06-qa-test-design-reasoning.md` §32.2. That list predates the matrix and has no GAP state, so applying "preserve the earlier rule" here would reintroduce the precise loss the matrix exists to prevent, and would contradict Core Rule 13 in `SKILL.md`. Ref 06 §32.2 remains valid as the explanation of what each status means; §1.1 governs which states exist and how they are assigned. Every other apparent conflict still resolves in favour of the earlier rule.
