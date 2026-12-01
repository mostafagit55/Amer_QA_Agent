# QA Agent

The **QA Agent** runs QA work in phases and stops after each phase until you tell it to continue:

1. **RA (Requirement Analysis)**: analyzes the BRD or user stories and produces an RA workbook, an Analysis Package and questions for the BA.
2. **TD (Test Design)**: designs test cases from the source or from the RA and produces a test-case workbook with the RTM.

It carries complete copies of both skills (`skills\`), so it needs neither claude.ai nor uploaded skills. The QA Agent itself is the skill `skills\qa-agent\`; the two QA skills sit next to it.

---

## 1. Requirements

- **Claude Code**, signed in (any account).
- **Python 3.8+** with `openpyxl`:
  ```
  python -m pip install openpyxl
  ```
- For **PDF** sources: `python -m pip install pymupdf` (or have `pdftotext` installed).
- For **API specs in YAML**: `python -m pip install pyyaml`.

---

## 2. Installation

Install it from GitHub (C), or copy the whole `qa-agent` folder (the one that contains `.claude-plugin\` and `skills\`) to one of these places (A or B):

### A. For every project on this machine
```
C:\Users\<user name>\.claude\skills\qa-agent\
```
(`.claude` is a hidden folder: type the path into the File Explorer address bar.)

### B. For one project only
```
<project folder>\.claude\skills\qa-agent\
```
- Open Claude Code / VS Code on the **project folder itself** (the one that contains `.claude`), not a subfolder.
- The first time, Claude Code asks you to **trust the folder** - accept it, or the plugin does not load.
- If the QA Agent is also installed for every project (A), **the user-level copy is the one that loads**. To use the project copy, do not keep both.
- If the project is in Git, commit the folder: anyone who opens the project and trusts it gets the QA Agent.

### C. From GitHub (marketplace)
The plugin folder is also a marketplace: `.claude-plugin\marketplace.json` lists the plugin itself (`"source": "./"`). The repository holds the **contents** of the `qa-agent` folder at its root. In Claude Code:
```
/plugin marketplace add <owner>/<repo>
/plugin install qa-agent@qa-agent-marketplace
```
or, from a terminal: `claude plugin marketplace add <owner>/<repo>` and `claude plugin install qa-agent@qa-agent-marketplace`. For a private repository, Git on that machine must already hold a stored credential for it (on GitHub: `gh auth login`, then `gh auth setup-git`). Updates: `/plugin marketplace update qa-agent-marketplace` in a session, or `claude plugin update qa-agent@qa-agent-marketplace` in a terminal; a new copy arrives only when `version` in `.claude-plugin\plugin.json` is raised, which happens with each release.

### Check that it loaded
Start a **new conversation** (plugins load when a conversation starts), or run this from a terminal in the project folder:
```
claude plugin list
```
You should see: `qa-agent@skills-dir` ... `Status: ✔ loaded` (A or B), or `qa-agent@qa-agent-marketplace` ... `Status: ✔ enabled` (C).

---

## 3. Usage

Open the project folder, start a new conversation, and write your request with the path of the source file:

| You want | Write |
|---|---|
| Analysis + test cases | `Use the QA agent: Full QA for UC001 from BRD\file.docx` |
| Analysis only | `Use the QA agent: requirement analysis of BRD\file.docx` |
| Test cases only (no RA) | `Use the QA agent: test cases for UC002 from BRD\file.docx` |
| Test cases on an existing RA | `Use the QA agent: test cases from <RA workbook>.xlsx and <Analysis Package>.json` |

Or type `/qa-agent:qa-agent` followed by your request.

### What happens
1. It checks that its bundled skill copies are intact.
2. It creates a run folder inside the project: `qa-runs\<project>-<date>\` (or the folder you name).
3. It runs the first phase, then **stops** and shows: the files, the validator result and the top questions for the BA.
4. You choose:
   - `continue` runs the next phase in the same conversation.
   - Or, in a **new conversation** (better for large sources):
     `qa-agent: continue qa-runs\<project>-<date>`
   - Or answer the BA questions first: fill the **BA Answer** column in the workbook, return it and say `continue`.

### Output
```
qa-runs\<project>-<date>\
├── in\        copy of the source
├── ra\        RA workbook + Analysis Package
├── td\        test-case workbook (+ work\tests.json)
└── qa-run.md  status of each phase and what comes next
```

---

## 4. Updating

The version number is in `.claude-plugin\plugin.json` (`version`) - compare it between machines.

- **With the sync tool** (`tools\sync_skills.py`, in this repository):
  ```
  python "<qa-agent folder>\tools\sync_skills.py" --install --bump
  ```
  It takes the latest version of both skills - from your local skill source folders if this machine has them, otherwise from the copies Claude Code synced from your claude.ai account (`~\.claude\skills\synced\`; use `--from-synced` to force that) - checks every file is identical, updates the fingerprints, raises the version and installs the QA Agent at user level (A). **It never deletes anything** - a file that is no longer needed is reported for you to remove. On another machine signed in to the same claude.ai account, this is how the QA Agent picks up skill updates you uploaded to claude.ai.
- **Installed by copying the folder (A or B)**: copy the new `qa-agent` folder over the old one and start a new conversation. If the old folder still has a `SKILL.md` and a `references\` folder directly inside it (from before the QA Agent moved to `skills\qa-agent\`), delete those two.
- **Installed from GitHub (C)**: see the update commands in section 2.C.

---

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| The QA Agent does not appear | Start a new conversation. Check the folder is in the right place and contains `.claude-plugin\plugin.json`. For a project install: open the project folder itself and accept the trust prompt. |
| `claude plugin list` does not show it, and there is no error | Company-managed settings may block this kind of plugin - ask your IT team. |
| It says the claude.ai copy differs | Your claude.ai account holds a different version of a skill: run the sync tool (section 4), or continue with the bundled copy. |
| It says a fingerprint differs and stops | The bundled copy is incomplete or was edited by hand: run the sync tool or install the QA Agent again (section 4). |
| Python / openpyxl error | `python -m pip install openpyxl` |
