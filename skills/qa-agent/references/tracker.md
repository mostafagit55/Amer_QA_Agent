# Tracker: reading work items from Azure DevOps

The QA Agent reads a work item (a user story, an epic, a feature) straight from Azure
DevOps - Services or an on-premises Server - with its own script, read only. Jira is not
supported yet. Nothing is ever written to the tracker.

## 1. Set-up (once per project)

- `project-knowledge/tracker.json`:
  ```
  {"type": "azure", "url": "<collection URL (Server) or organization URL (Services)>", "project": "<project name>"}
  ```
  Missing when the user names a work item: ask for the URL and the project once, write the
  file, and say so.
- The token is the user's own Personal Access Token with **Work Items: Read**, in the
  `AZURE_DEVOPS_PAT` environment variable. Never ask for it in the chat and never print it.
  Missing: tell the user to run `setx AZURE_DEVOPS_PAT "<token>"` in PowerShell and reopen the
  editor, then stop.

## 2. A work item as the source

When the request names a work item by number ("story 1535", "US 1535", "#1535") and
`tracker.json` exists.

**A document may number its own stories.** When a document is in scope too - named in the
request or earlier in the conversation, a source of the run being continued, or a source of
a run in `QA Activities/` (or, before 1.0.19, `qa-runs/`) that holds a story with that number - a bare "story 12" (or "US-12")
can mean either one. Ask one question before reading anything: work item 12 in
Azure DevOps, or story 12 in <document>? Do not ask when the request already says which
("work item 12", "#12", "story 12 in Azure", "story 12 from orders.docx") or when no document
is in scope (then it is the work item). For the document's story, this section does not apply; a run folder of its own is named
`<document>-US-12`, so it never meets the work item's `US-12`.

For the work item:

1. `python "${CLAUDE_SKILL_DIR}/scripts/fetch_workitem.py" --url <url> --project "<project>" --id <N> --check`
   gives its type, title and revision.
2. **Run folder:** `QA Activities/<prefix>-<N>/` - `US` for a User Story, `PBI` for a Product
   Backlog Item, `FEAT` for a Feature, `EPIC` for an Epic, otherwise the type's initials
   (SKILL.md §1 step 3: an existing folder is continued).
3. Fetch it into the run folder:
   `python "${CLAUDE_SKILL_DIR}/scripts/fetch_workitem.py" --url <url> --project "<project>" --id <N> --out "<run folder>/sources"`
   It writes, one set per revision and never overwritten (an earlier revision's text stays
   for the new-version comparison). At a revision already fetched it writes nothing, unless
   something else differs (a linked item, an image, a comment): then it writes a further set,
   `workitem-<N> rev<R> fetch 2...`, and prints which parts differ (§3):
   - `workitem-<N> rev<R>.md` - the work item itself, with its comments;
   - `workitem-<N> rev<R> - tests.md` - its linked test cases with their steps, whatever the
     link (Tested By, child, related), shared steps expanded in place;
   - `workitem-<N> rev<R> - context.md` - parent, children, related and other linked items
     that are not test cases;
   - `workitem-<N> rev<R> - image <K>.<ext>` - the images inside the texts, numbered as in
     the text (`[image 1: …]`);
   - `workitem-<N> rev<R>.json` - revision, linked items and shared steps with their
     revisions, Figma links.
   Record in `qa-run.md` (paths relative to the folder the run started from, as for any source):
   `Sources: Azure <N> rev <R> · <run folder>/sources/workitem-<N> rev<R>.md (sha1 …) · tests: … - tests.md (sha1 …) · linked revs <from the .json>`.
4. **How the skill uses the files:**
   - `workitem-<N> rev<R>.md` is the source (a user story, its rank in the skill's source
     table). Its comments are read: what is only in a comment follows the skill's own rule
     for it (the RA's check for answers and changes found only in comments, C16; `source_type` "Tracker Comment");
   - `- tests.md` is the existing test cases, a source of its own at the rank of existing
     tests: it is mapped with the work item, the RA maps its test cases against the
     requirements (existing tests), and its sections go in `meta.non_testable_sections` with
     the reason "existing test cases, mapped as existing tests"; the test design treats them
     as evidence and does not copy them;
   - `- context.md` is read for context only, not mapped or analysed: a requirement there that
     the work item depends on is a dependency. The user may ask to include a linked item -
     then fetch it as a source of its own.
   - **images:** the file's "Images inside the text" section names them. View every one, as
     the RA does for images embedded in a document, and record it in `meta.images_reviewed`
     with its file name as the `image_id`; an image marked "in a linked item" is context.
     One marked "not downloaded" is named in the stop message, for the user to attach.
5. **Figma links and attachments** are listed in the file; the skills do not open them.
   Name them in the stop message so the user can attach what matters (a screenshot of a
   Figma frame is read like any wireframe).

## 3. On "continue"

Run `--check` again. A higher revision than the one in `qa-run.md` means the work item
changed since it was read (`rev 6 -> 8`): mark the phase `stopped source changed`, say so,
and ask whether to fetch it (a new set of files, the old one kept) and run the new-version
flow. A linked item with a higher revision (a test case or the parent edited) does not
change the work item itself: name it, and fetch again only if the user wants it. The new set
is then the one the run uses: write its names, sha1 and linked revisions in `qa-run.md` in
place of the old ones. The parts the script says differ decide the rest:
- "work item" is among them, or "images" is the only part: its own text or images differ -
  treat it as a higher revision;
- otherwise only linked items changed: the phase status stays. Name them (the revisions that
  `--check` gives, against the recorded ones), and the user decides whether finished phases
  are updated;
- "facts" is the .json record (revisions, links, counts); alone, no text changed.

## 4. Bug reports

In the Bug phase the work item number and the IDs of its linked test cases (from the
source file) are valid References.
