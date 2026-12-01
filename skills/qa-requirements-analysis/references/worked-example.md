# Worked Example — What Good Output Looks Like

Rules say what is wrong; they do not show what good looks like. Two runs
that both pass the validator can differ enormously: one produces an
analysis, the other a neatly formatted restatement of the document. Read this
once before Step 3, and again before finalizing findings.

The domain is deliberately small and unrelated to any real project. The
point is the shape of the judgement.

## Source fragment

**User story**
> `US-07` — As a branch officer, I want to record a loan disbursement date.
> Acceptance criteria: the disbursement date must fall inside the loan
> agreement period; the date may be selected from a calendar.

**Business rules**
> `BR-21` — The disbursement date must not precede the agreement start date.
> `BR-22` — Disbursement is prevented unless the user holds the disbursement permission.
> `BR-24` — The disbursement amount must not exceed the approved amount.
> `BR-31` — Editing a disbursement is prevented once it is settled, except for the reference note.
> `BR-38` — Editing a disbursement is prevented once it is settled.

**Data dictionary**
> `Loan_Disbursement`: `Disbursement_ID` (PK), `Loan_ID` (Reference, Required = Yes), `Amount`, `Disbursement_Date`, `Approval_ID` (Reference, Required = **No**), `Reference_Note`
> `Loan_Agreement`: `Loan_ID` (PK), `Customer_ID` (Reference), `Agreement_Code`, `Product_ID`

---

## 1. Requirement rows — atomic and discriminating

### Incorrect
| Req ID | Statement | Basis | Conf. | Testability | Status | Readiness |
|---|---|---|---|---|---|---|
| US-07-AC01 | Record a disbursement date within the agreement period, from a calendar, subject to permission | Explicit | High | Testable | Clear | READY |

Three failures the column structure does not catch by itself:
1. Four independently testable behaviors in one row (an action, a range
   validation, a UI control, a permission).
2. "Agreement period" refers to data the dictionary does not define, so the
   row cannot be Clear or READY.
3. Every column holds the "default" value. Across a module, that pattern is
   what the W5 warning exists to catch.

### Correct
| Req ID | Statement | Basis | Conf. | Testability | Status | Readiness | Blocking |
|---|---|---|---|---|---|---|---|
| RA-001 | The branch officer can record a disbursement date for a loan. (source_ref US-07) | Explicit | High | Testable | Clear | READY | |
| US-07-AC01 | The disbursement date must fall inside the loan agreement period. | Explicit | High | Partially Testable | Gap | NOT READY | AMB-003 |
| US-07-AC02 | The disbursement date can be selected from a calendar control. | Explicit | High | Partially Testable | Ambiguous | PARTIALLY READY | AMB-004 |
| BR-21 | The disbursement date must not precede the agreement start date. | Explicit | High | Partially Testable | Gap | NOT READY | AMB-003 |
| BR-22 | Recording a disbursement requires the disbursement permission. | Explicit | High | Partially Testable | Gap | PARTIALLY READY | GAP-002 |

Now the columns discriminate: three readiness values, three statuses. Note
what the correct version does **not** contain: no "Disbursement date is
mandatory" row. The dictionary gives no Required value for
`Disbursement_Date`, and the story does not say it — creating that row would
be inventing a validation. (If the gap matters for testing, it is a finding,
not a row.)

---

## 2. The finding that only exists in the comparison

`US-07-AC01` and `BR-21` both depend on the agreement having start/end dates.
`Loan_Agreement` defines no date columns. Neither sentence is wrong on its own.

### Correct
> **AMB-003** — Inconsistency — Critical — owner BA/Architect
> **Affected**: US-07-AC01, BR-21
> **Evidence**: US-07 AC "inside the loan agreement period"; BR-21 "agreement start date"; `Loan_Agreement` columns: Loan_ID, Customer_ID, Agreement_Code, Product_ID — no dates.
> **Interpretations**: A) the dictionary is incomplete and the agreement carries its own dates. B) the period comes from elsewhere (product terms, schedule) and both rules need a new definition.
> **Impact on testing**: two requirements have no executable expected result; no boundary tests on the period edges are possible.
> **Question**: Does `Loan_Agreement` have start and end date columns? If not, what exactly defines the "agreement period"?

### Incorrect
> **AMB-003** — Ambiguity — Medium — "Agreement period dates need clarification."

It names no evidence, no interpretations, no impact, and asks nothing a BA
can answer in one line. It will be ignored.

---

## 3. An optional link that a rule assumes is present

`Approval_ID` is Required = No, so a disbursement can exist without an
approval — but `BR-24` compares the amount against an *approved amount* that
only exists on an approval.

> **AMB-005** — Inconsistency — Critical
> **Interpretations**: A) the reference is effectively mandatory and the dictionary is wrong. B) unapproved disbursements are a legitimate path, and then they have no amount ceiling at all.
> **Question**: Can a disbursement be recorded without an approval? If yes, what limits its amount?

Run this comparison over every optional reference in the data dictionary:
it is one of the highest-yield checks available and invisible unless the
Required column is read against the rules.

---

## 4. Near-duplicate rules that differ by one clause

`BR-31` and `BR-38` look like duplicates. They are not: `BR-31` keeps the
reference note editable after settlement, `BR-38` locks everything.

- **Incorrect**: record them as `overlaps_with` each other and move on. The
  "duplicate" note hides a real contradiction.
- **Correct**: a **Conflict** finding (AMB-006, High) with both readings;
  both rows get status Conflict and readiness NOT READY; the scenario that
  edits the note on a settled record is Partially Blocked.

Use `overlaps_with` only when two statements are genuinely the same rule.

---

## 5. Contextual gap versus generic checklist item

### Incorrect
> **GAP-009** — Missing Non-Functional — "No search, sort, pagination, audit log or localization requirements are defined for disbursements."

Nothing in the fragment makes any of these relevant. This is a checklist,
not an analysis, and it buries the real findings.

### Correct
> **GAP-002** — Missing Permission Model — High
> **Evidence (basis)**: BR-22 introduces a "disbursement permission" and US-07 names a branch officer, but no source says which roles hold the permission or what the user sees when it is missing.
> **Impact on testing**: permission tests have no expected result for any role other than "has permission".
> **Question**: Which roles hold the disbursement permission, and what happens on an attempt without it (hidden action or error)?

The source itself introduced the permission; that is the basis.

---

## 6. Test Design Context — consolidate, never extend

### Correct (for BR-22 — it shares no conditions with another row, so it has its own context)
```json
{
  "tdc_id": "TDC-004",
  "req_ids": ["BR-22"],
  "business_intent": "Only authorized users can disburse a loan.",
  "preconditions": ["A loan exists [Loan_Disbursement.Loan_ID, Required = Yes]"],
  "positive_conditions": ["A user holding the disbursement permission can record a disbursement [BR-22]"],
  "negative_conditions": ["A user without the disbursement permission is prevented from recording [BR-22]"],
  "boundary_conditions": [],
  "state_conditions": [],
  "role_conditions": ["Branch officer is the documented actor [US-07]"],
  "data_conditions": [],
  "dependency_conditions": [],
  "exception_conditions": [],
  "open_findings": ["GAP-002"]
}
```

### Incorrect
Adding `"negative_conditions": ["User without permission sees 'Access denied'"]`
or `"role_conditions": ["Admins can always disburse"]`. Neither is in the
source. What the user sees is exactly what GAP-002 asks — so it belongs in
`open_findings`, not in a condition.

---

## 7. Blocker or concern

No error message is defined for any rule in the fragment. That is one
scope-level finding (GAP-003, affected item: the module), not a reason to
downgrade every rule:

| Row | Missing information | Can the expected result still be derived? | Effect |
|---|---|---|---|
| RA-001 "the officer can record a disbursement date" | the success message | Yes — the record exists afterwards | Concern: stays Testable / READY; no reference needed |
| BR-24 "amount must not exceed the approved amount" | the error message | Yes — the save is blocked | Concern: stays Testable; AMB-005 still blocks it for another reason |
| BR-31 / BR-38 "settled" disbursements | what "settled" means and when it happens | No — the boundary cannot be set up | Blocker: Partially Testable, PARTIALLY or NOT READY |

A finding blocks a row only when the missing piece is needed to derive that
row's expected result.

Contexts cluster the same way the behavior does: `US-07-AC01` and `BR-21`
both constrain the disbursement date against the agreement dates, so they
share one context (`req_ids: ["US-07-AC01", "BR-21"]`, with AC01's upper
bound cited to AC01 alone). `BR-22` (permission) shares nothing with them and
gets its own.

---

## 8. A tab with nothing to report

If the source defines no statuses and no rule depends on record state:

- **Incorrect**: an empty Workflows & States tab, or a placeholder row
  inventing "Draft → Submitted → Approved".
- **Correct**: `meta.empty_tab_reasons["workflows"] = "No lifecycle states:
  the source defines no status field and no rule depends on record state."`

(In this fragment "settled" *is* a state that BR-31/BR-38 depend on — so a
correct analysis of it has at least one workflow row, and notes that how a
disbursement becomes settled is undefined.)

---

## 9. A point you settled is a finding

Suppose `BR-31` and `BR-38` were agreed and a state row was needed for
"settled". Writing it, the analyst has to say how a disbursement *becomes*
settled - and no sentence says so.

- **Incorrect**: a workflow row "Settled - entered when the final instalment is
  paid", with no finding. The row reads well, and the test designer will now
  write tests against a rule nobody stated.
- **Correct**: the row says "how a disbursement becomes settled is not stated",
  a finding asks the question, and `meta.assumptions_reviewed` records the
  decision you were tempted to make:
  `{"decision": "settled = final instalment paid", "rows": ["WF-02"], "finding": "AMB-007"}`.

The same goes for an actor you add because a field implies one, and for a
list whose items run together in the source and that you split into values.

---

## 10. Calibration summary

A good analysis of a fragment like this has, beyond the restated rules:
- rows whose readiness, status and confidence actually differ — and a
  readiness picture driven by blockers, not by scope-level concerns;
- at least one finding that no single sentence states — found by comparing
  rules with the data dictionary, optional references with the rules that
  assume them, and near-duplicate rules with each other;
- findings a BA can close with a one-line answer;
- no row, condition or gap without a documented basis, and no point settled
  without a finding that asks about it.
