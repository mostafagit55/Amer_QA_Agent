# Bug Report Writer — changelog

## v2.2 (2026-12-30)

- Priority takes the project's domain into account (project file `Domain:`, Project Overview, or the user): one level higher when this failure can directly cause the harm the domain is judged by - a person's safety, money, law (CTAL-TA v4.0 §2.1 risk factors). Severity is unchanged. Found in a trial: a duplicate patient record was rated P2 only.

## v2.1 (2026-12-15)

Owner decisions 2026-12-15, with ISTQB CTAL-TA v4.0 added as a reference beside CTFL v4.0.1.

- Severity: Critical / Major / Minor / Trivial (CTAL-TA v4.0 §5.3.2, severity-based classification example) - the harm only; Blocker (an urgency) is gone. Arabic/RTL: rated by the same definitions - Major / Minor / Trivial, Critical only when a core task cannot be done at all.
- Priority: P0 (immediately: production down, testing stopped, release blocked) / P1 (before this release) / P2 (this release if time allows, else the next) / P3 (when possible).
- The Severity and Priority cells hold the value only; their reasons go in the notes after the table.

## v2 (2026-12-15)

Aligned with the ISTQB defect report (CTFL v4.0.1 §5.5), owner decisions 2026-12-15.

- Columns: 16, in a new order — Bug ID | Title | Module | Severity | Priority | Status | Role | Environment | Test Data | Steps to Reproduce | Expected Result | Actual Result | Attachment | References | Date | Created By. New: References (test case and requirement), Date (observed). The user's own column list wins when given.
- Environment carries the build or app version and the device, OS and browser.
- Test Data is the data the failure happened in or with.
- Steps to Reproduce are detailed and descriptive (where, what, on which element, with which data) and end with a Reproducibility note.
- Actual Result starts with its kind (error message quoted exactly, nothing happens, wrong data, crash).
- Severity: Blocker and High are separate; Priority P1-P3; Arabic, RTL and localization defects are rated by their impact on the users, not Low by default.
- Created By carries the author's role.
- Scope: failures found while running the software; requirement issues are for the requirement analysis.
- Project context from a project file the user attaches, a pasted Project Overview, or the conversation.
- Date is the date observed; unknown: a placeholder, never today's date.
- The `Localization / UI Text` classification is replaced by severity by impact and a `Requirement issue` classification.
- Created By may name the organization (ISTQB: issuing organization).
- From the trial (6 cases, v1 vs v2): a fixed login step that a precondition covers is left out; Arabic/RTL High / Medium / Low criteria; priority never states usage as fact (conditional priority); a requirement issue gets a BA question and no Bug ID unless the user wants it logged.
- `references/example.md` (a complete report) and `references/project-file.md`.

## v1

The first version: 14 columns, severity Blocker/High together, localization Low.
