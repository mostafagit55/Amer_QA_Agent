# QA Agent changelog

The bundled skills keep their own changelogs in their folders. Versions before 1.0.12 are
in the Git history.

## 1.0.12 (2026-12-30)

- Work items: shared steps in a linked test case are read and expanded in place, and the
  steps after them are no longer lost (Azure nests them inside the shared-steps reference).
  A changed shared-steps item shows in `--check` (#2).
- Work items: images inside the texts are saved beside the work item and viewed in the
  analysis. Only attachments of the same collection are requested; anything else is listed
  with the reason (#3).
- "Story 12" with a document in scope: the agent asks whether it is the work item or the
  document's story (#4).
- Overlapping scopes (a story inside a document already analysed, or the reverse) are
  recognised before a second run folder is created (#10).
- A project decision recorded after the RA is applied to the RA's open findings, as a new RA
  version, before the test design runs on it (#11).
