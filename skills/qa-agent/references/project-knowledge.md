# Project knowledge

A folder the project keeps across runs, so a run starts knowing the project and
never asks the BA a question that was already answered. It sits at the project
root, next to `QA Activities/`:

```
project-knowledge/
├── project-overview.md      what the documents say, summarized: read by every run
└── decisions/               what was decided outside the documents
    ├── general.md           decisions that apply to the whole project
    ├── <module>.md          one file per module: its name in lower case, words joined by hyphens, other characters dropped
    └── archive/             superseded decisions, same file names
```

The official documents stay the source of truth. The overview summarizes them;
a decision holds what the documents do not say yet. Neither ever wins over a
document silently: a difference is a question for the BA.

## 1. `project-overview.md`

One or two pages, every line with its source (document and section, or tracker
area path):

```
# Project Overview - <project>
Domain: <medical, financial, retail ...> (source)
Last update: <yyyy-mm-dd> · Sources: <documents and versions>

## Modules and screens
| Module | Screens | Decisions |
| Orders | Order List, Add Order, Edit Order | decisions/orders.md (12) |

## Roles
| Role | Can | Source |

## Main entities
Order (has Order Lines) → Customer · Product

## Terms
| Term | Means | Source |

## Integrations
## Team conventions
```

- **No overview yet:** after the first phase is validated, write a draft - from
  the RA package (modules, roles from Roles & Permissions, entities from Entity
  Relationships, terms, integrations from Dependencies; the domain only when a
  source or the user states it, otherwise ask with the draft) or, in a TD-only run,
  from the test-case workbook's modules and roles - tell the user it is a
  draft, and ask them to review it. It is the user's file from then on.
- **After a phase** that met a module, screen, role or term the overview lacks,
  propose the lines in the stop message; write them only when the user agrees.
- The `Decisions` column names each module's decisions file and its count of
  active decisions (`-` until the first one); keep it current when decisions are
  added or archived. `decisions/` and its files are created with their first
  decision.

## 2. Decision files

One block per decision. `KA-NNN` is one sequence for the whole project (the
next number after the highest in `decisions/`, archive included):

```
## KA-012 · Order quantity limit
Question: What is the maximum quantity per order line?
Answer:   99. Above 99 the line is refused with "Maximum quantity is 99".
Type:     BA answer | Change | Addition | Out of scope
Source:   BA answer to AMB-004 · US-118 · 2026-12-10 · <who, when known>
Changes:  <document version and section>   (Change, Addition, Out of scope only)
Applies:  Add Order, Edit Order
```

A decision that applies to every module goes to `general.md`, never copied into
module files. The user may add decisions by hand (a meeting, an e-mail) in the
same format.

**Superseded.** When a decision changes, move its block to `archive/<same
file>` with a last line `Superseded by: KA-031 · <date> · <reason>` and add the
new decision with the next number. When a new document version states a
decision, move it to the archive with `Superseded by: <document vX> · <date>`.
Nothing is deleted. An RA or tests already made from the old decision still hold it: §3
step 3 applies the new one to them.

## 3. In a run

1. **Before a phase**, read `project-overview.md`, `decisions/general.md` and
   the decision files of the modules in scope (the overview's table tells which;
   a module it does not list: the file named after it, if one exists).
   Read nothing else from `project-knowledge/`. List them in `qa-run.md`
   (`Knowledge:` line, each with its fingerprint, `(none)` for one that does not
   exist). On "continue", recompute them as with the sources: a changed or new
   decision file means known answers may differ - say so and ask whether to
   re-check the latest version (a new version, reason `project decisions
   changed`). When the phase about to run is a TD on an RA, a decision that is only
   new needs no question: step 2 applies it. A knowledge file the run itself writes or changes (the overview draft,
   decisions added from BA answers) updates the `Knowledge:` line at once, so it is
   not taken for an outside change later.
2. **TD on an existing RA: bring the RA up to date first.** A decision recorded
   after the RA was made (an answer given in the chat, a block added by hand) is
   not in it yet, and the generator takes answers to RA findings only from the RA.
   Compare the open findings of the latest RA version, and those a decision closed, with
   the decisions read, by the matching rule of step 3; a Change, Addition or Out of scope decision newer than
   the RA version belongs to the same update, as a finding of step 4. Nothing to
   apply: go on. Otherwise apply the
   decisions to a copy of the RA workbook the same way (`Requirements Analysis/work/`, the RA's
   BA-answers flow), validate, and copy the result up as a new RA version, reason
   `project decisions changed`, with `Known answers: KA-…`. Then run the TD on that
   version. This prepares the TD the user asked for, so it does not stop on its own;
   the TD's stop message names the new RA version and the findings it closed. If the
   RA validator fails, stop there. An RA given without its package cannot be updated:
   say which findings the decisions answer and ask for the package; without it, the TD
   runs on the RA as it is and its stop message names them.
   Then **run the phase** as usual. The skill writes its findings as it always does.
3. **Known answers.** Before copying the phase's deliverables up, compare the
   open findings (RA: Coverage Gaps and Ambiguities; TD: TC Clarifications, or
   Coverage Gaps and Ambiguities without an RA) with the decisions read. A
   decision answers a finding only when it answers that finding's question and
   its `Applies` names the finding's screen or module (`general.md`: a
   project-wide rule the question is about). When the match is partial or not
   certain, leave the finding open and name the decision beside it in the stop
   message (`possibly answered by KA-…`) for the user to confirm.
   **A finding already closed by a decision** (its answer starts `KA-NNN:`) is compared
   too (look its number up in `archive/` for this): when that decision is now in `archive/`, or its text was edited since, the decision that
   replaced it is the match, and the skill's flow corrects every row the old one shaped ("an answer
   that replaces one applied before"). Archived because a document states it: nothing to apply,
   the new-version flow reads the document. **A finding a decision makes pointless** (it asks
   about behavior the decision took away) is closed as "No longer applies", as the same flow says.
   For each match, fill the `BA Answer` cell of a copy of the phase's workbook in
   `work/` (`known-decisions.xlsx`), the answer starting `KA-NNN:` and quoting
   the decision, then apply the skill's own BA-answers flow to it (RA
   `references/ba-answers.md`, with the sources entry noting "known decisions
   from project-knowledge"; generator `references/11-ba-answers.md`) before the
   copy up. On a first version the phase's package and workbook in `work/` are
   the ones the flow updates; a requirement the flow adds has `source_type` "BA
   Answer", `source_ref` "KA-NNN (project decision)" and the decision's text
   without the `KA-NNN:` prefix. The finding stays in the workbook with the decision as its answer
   (RA: Closed) - the BA sees it was answered before, and it is not counted as
   open. This is part of the same version, not a reason for a new one: record
   `Known answers: KA-…` in that version's reason; the decision files listed on
   the `Knowledge:` line are its input.
4. **A decision that differs from the phase's documents.** A Change, Addition
   or Out of scope decision whose `Changes` names this document version (or an
   earlier one) is what the decision is for: record it as a Conflict finding
   quoting the document text and the decision (an Addition the document is silent
   about: a Gap finding), and close it with the decision, written straight into the
   finding (it has no row in the workbook yet). An Out of scope decision, or a
   Change that says the behavior no longer exists, marks the requirement Removed or narrows it, as the RA's BA-answers flow says.
   **A new document version that still differs from an older decision:** compare the text the
   decision changed in the old and the new version. Not changed - the document was
   simply not updated yet: the decision stays applied, no new finding, and the
   stop message lists it as `not in the document yet: KA-…`. Changed, and it says
   something other than the decision - never applied: an open Conflict finding
   quoting both, for the BA. The old version is not available to compare: ask the user.
   Any other difference - a BA answer that contradicts the document outside its
   question - is never applied either: an open Conflict finding quoting both, named
   in the stop message.
5. **After BA answers are applied** (any phase), add each answer that settled
   its finding as a decision - except an answer that starts with `KA-` and still says
   what that decision says. When the BA changed its text, it is a new decision that supersedes the old
   one (§2). The next `KA-NNN`, `Type` BA
   answer, `Source` the finding ID, story or document, date and who answered
   when known; into the module's file (`general.md` when it applies to all).
   A question the user answers in the conversation is added the same way when
   it is about the project's behavior, not about the run.
6. **After a new document version** (RA new-version flow), archive the
   decisions the new version now states; name in the stop message any decision
   the new version contradicts (step 4).
7. **The stop message** adds one line: decisions used, added, archived, and
   proposed overview lines.
