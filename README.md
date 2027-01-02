# QA Agent

**Turn a BRD or a set of user stories into a requirement analysis and ready-to-run test cases — in Claude Code, one phase at a time — and write ISTQB-style bug reports for what fails.**

| Phase | What you give it | What you get |
|---|---|---|
| **1. Requirement Analysis (RA)** | a BRD, user stories, an SRS, wireframes | an Excel analysis workbook, a JSON Analysis Package, and the questions for your BA |
| **2. Test Design (TD)** | the same source, or the RA from phase 1 | an Excel test-case workbook with traceability (RTM) |
| **3. Execution** (only when you ask) | the test cases from phase 2; run with [AgenTeX](#execution), or by hand | AgenTeX runs them and the agent stops for your review; by hand, you tell it what failed in the chat. Bug reports only for the failures you confirm |
| **Bug reports** (any time) | a short description, a screenshot or a test report | one bug report per failure, linked to its test case and requirement |

The agent **stops after every phase** so you can review, answer the BA questions, or carry on. Everything it needs is inside this plugin: no uploads, no claude.ai skills.

---

## Contents

1. [Quick start](#1-quick-start)
2. [What to ask for](#2-what-to-ask-for)
3. [A run step by step](#3-a-run-step-by-step)
4. [What you get](#4-what-you-get)
5. [Project knowledge](#5-project-knowledge)
6. [Installation options](#6-installation-options)
7. [Updating](#7-updating)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Quick start

**1. Install Python and one library** (once per machine)
```
python -m pip install openpyxl
```

**2. Install the QA Agent** (in Claude Code) — for all your projects, or for one project only: see [Option A](#option-a--from-github-recommended)
```
/plugin marketplace add mostafagit55/Amer_QA_Agent
/plugin install qa-agent@qa-agent-marketplace
```
Once installed, Claude uses the QA Agent for any analysis, test-case or bug-report request, even without the words "Use the QA agent".

**3. Open your project folder in Claude Code, start a new conversation, and ask:**
```
Use the QA agent: Full QA for UC001 from BRD\Orders.docx
```

That's it. The agent analyses the requirements, stops, and tells you what to do next.

---

## 2. What to ask for

Always give the path of the source file.

| You want | Write |
|---|---|
| Analysis **and** test cases | `Use the QA agent: Full QA for UC001 from BRD\file.docx` |
| Analysis and test cases of an Azure DevOps story | `Use the QA agent: Full QA for story 1535` (see [Azure DevOps](#azure-devops)) |
| Analysis only | `Use the QA agent: requirement analysis of BRD\file.docx` |
| Test cases only | `Use the QA agent: test cases for UC002 from BRD\file.docx` |
| Test cases from an existing RA | `Use the QA agent: test cases from <RA workbook>.xlsx and <Analysis Package>.json` |
| Carry on a run | `continue` — or, in a new conversation: `qa-agent: continue "QA Activities\US-1535"` |
| Execute the test cases with AgenTeX | `Use the QA agent: execute US-1535 with AgenTeX, suite us1535` (in the AgenTeX project folder) |
| Execute by hand | `Use the QA agent: I'll execute US-1535 manually` — then tell it each failure (`TC-002 failed, the message did not show`) and `done, the rest passed` |
| Report a bug | `Use the QA agent: bug for US-1535 - Save twice creates two orders, staging, Chrome` (add a screenshot if you have one) |

You can also type `/qa-agent:qa-agent` followed by your request.

**Sources it reads:** Word, PDF (including Arabic), Markdown, text pasted in the chat, OpenAPI / Swagger files, and Azure DevOps work items.

### Execution
Run the test cases only when you ask. **With AgenTeX** (the AgenTeX plugin, in a project set up with `/agentex:init-test`, the conversation opened in that folder): give the suite name — the agent asks if you don't — and it turns the latest test-case workbook into AgenTeX specs, runs them, and **stops with a review table**; it writes bugs only for the failures you confirm. **By hand**: tell the agent each failure in a line; it writes the bug from the test case and, when you say you're done, the results into `manual-execution-result.md`. All bugs go to the run's `bugs\` folder without duplicates; each run adds a line to `qa-run.md`. The test-case workbook is not changed.

### Azure DevOps
The agent can read a work item straight from Azure DevOps (cloud or an on-premises server) — **read only, it never changes anything there**. It takes the story's description, acceptance criteria, other text fields and **comments**, plus its parent, related items, child items, linked test cases with their steps (shared steps included), the images inside the texts, Figma links and attachment names.

Set it up once:
1. In Azure DevOps: **User settings → Personal access tokens → New token**, scope **Work Items: Read** only.
2. In PowerShell (any folder): `setx AZURE_DEVOPS_PAT "<your token>"`, then close and reopen VS Code / Claude Code. Never paste the token in the chat.
3. The first time you name a story, the agent asks for your collection or organization URL and project, and saves them in `project-knowledge\tracker.json`.

If your document has a story with the same number, say which one you mean (`story 12 in Azure`, `story 12 from orders.docx`); otherwise the agent asks.

Then: `Use the QA agent: Full QA for story 1535`. The run folder is `QA Activities\US-1535\`; the story is saved there per revision (`sources\workitem-1535 rev6.md`). If someone edits the story in Azure later, the agent notices on `continue` and offers to analyse the new revision.

> If your server uses `http` rather than `https`, the token travels unencrypted on the network — keep it read-only and short-lived.

---

## 3. A run step by step

```
 You ask ──► RA phase ──► STOP ──► "continue" ──► TD phase ──► STOP ──► done
                                                                        │
                              (when you ask) Execution ──► STOP for your review ──► bugs
                           │                                   │
                           └── answer the BA questions ────────┘   (optional, any time)
```

1. **Checks.** The agent checks its built-in skills are complete.
2. **Run folder.** It works in `QA Activities\<scope>\` inside your project (a run made before 1.0.19 stays in `qa-runs\<scope>\` with `ra\` and `td\`, and is continued there), named after the story or document (`US-1535`, `orders-brd`), or in the folder you name. **Asking again about the same story continues in the same folder** as a new version with its reason; if nothing changed since the last version, it tells you instead of repeating the work.
3. **Phase.** It runs the phase and checks its own output with the skill's validator.
4. **Stop.** It shows you the files, the validator result, the counts and the top questions for the BA.
5. **You choose:**
   - say **`continue`** to run the next phase;
   - or **answer the BA questions** first: type the answers in the **BA Answer** column of the workbook, save it, and tell the agent where it is;
   - or stop here and come back later — even in a new conversation (`qa-agent: continue <run folder>`). A new conversation is a good idea for large documents.

**When the BRD changes:** save the new version under a new name (for example `BRD v1.3.docx`) and ask the agent to analyse the new version. It compares it with the old one and updates the analysis and the tests, marking what changed.

---

## 4. What you get

### The run folder
```
QA Activities\US-1535\
├── Requirements Analysis\
│   ├── <project> - Requirement Analysis v1 2026-12-07_14-30-12.xlsx
│   ├── <project> - Analysis Package v1 2026-12-07_14-30-12.json
│   ├── <project> - Requirement Analysis v1 - BA answers.xlsx    ← the workbook the BA answered
│   ├── <project> - Requirement Analysis v2 2026-12-09_10-15-03.xlsx
│   ├── <project> - Analysis Package v2 2026-12-09_10-15-03.json
│   └── work\     working files (you don't need to open them)
├── Test Cases\
│   ├── <project> - Test Cases v1 ….xlsx
│   └── work\
├── bugs\
│   └── BUG-001 Two orders are created when Save is double-clicked.md
└── qa-run.md     the run's status: sources, phases, versions and why, bugs
```

- **Analyses and test cases are never overwritten.** Each update — BA answers, a new document version, a wider scope, a correction you ask for — adds a new version (`v2`, `v3` …) next to the old ones. The highest `v` is the latest.
- **Your documents are not copied.** `qa-run.md` records each source's path and fingerprint. If a source changes between phases, the agent notices and asks before going on.

### The RA workbook
Requirements broken into single testable statements, business rules, roles and permissions, workflows, entities, dependencies, main test scenarios, end-to-end flows, risks — and the problems found in the requirements:
- **Coverage Gaps** and **Ambiguities**, each with a question for the BA and an empty **BA Answer** column.

### The test-case workbook
| Tab | What it holds |
|---|---|
| **Detailed Test Cases** | the tests the documents support, with steps, test data and expected results |
| **Additional Edge Cases** | extra risk-based tests the documents don't define (error guessing, concurrency, double submit, session expiry …). An *implicit expectation* has one acceptable outcome — a different result is a defect; a *business decision* needs the BA to confirm the outcome first |
| **Exploratory Charters** | time-boxed exploration sessions for risky areas whose behaviour is not defined at all |
| **RTM** | every requirement and the tests that cover it |
| **Test Statistics** | counts and coverage |

Test design follows the **ISTQB Foundation Level (v4.0.1)** techniques: equivalence partitioning, boundary values, decision tables, state transitions, error guessing, checklist-based and exploratory testing.

> **Tip:** give the agent a short list of defects from earlier projects (one per line) and it checks the new system against it.

### Bug reports
One Markdown file per bug in the run's `bugs\` folder, named `BUG-NNN <title>.md` (renamed if the title changes; the number never does). Each report follows the ISTQB defect report (CTFL v4.0.1 §5.5):

Bug ID · Title · Module · Severity · Priority · Status · Role · Environment (with build and device/browser) · Test Data · Steps to Reproduce (detailed, ending with how often it happens) · Expected Result · Actual Result · Attachment · References (test case and requirement) · Date · Created By (with role)

- Modules and roles come from the Project Overview; test case and requirement IDs from the run's own workbooks.
- Anything not given is a placeholder to confirm — never a guess.
- Arabic and RTL defects are rated by their impact on the users, not as cosmetic by default.

---

## 5. Project knowledge

A `project-knowledge\` folder at the root of your project lets every run start where the last one stopped:

```
project-knowledge\
├── project-overview.md   modules and screens, roles, entities, terms, integrations
└── decisions\
    ├── general.md        decisions for the whole project
    ├── orders.md         decisions for one module (KA-001, KA-002 …)
    └── archive\          decisions that were replaced
```

- **Project Overview** — a one-page summary of the documents. The first run drafts it; you review it.
- **Decisions** — what was decided *outside* the documents: BA answers, changes, additions, items moved out of scope.
- **Answers are kept.** Every BA answer is saved as a decision with its source and date.
- **Questions are not asked twice.** When a later run meets a question that was already answered, it closes it with the saved decision (`KA-012: …`) instead of asking the BA again.
- **You can add decisions by hand** — from a meeting or an e-mail — in the same format.
- **The documents stay the source of truth.** A decision that a new document version includes moves to the archive; a decision that contradicts a document becomes a question for the BA.

Each decision looks like this:
```
## KA-012 · Order quantity limit
Question: What is the maximum quantity per order line?
Answer:   99. Above 99 the line is refused with "Maximum quantity is 99".
Type:     BA answer
Source:   BA answer to AMB-004 · US-118 · 2026-12-10
Applies:  Add Order, Edit Order
```

---

## 6. Installation options

### Requirements
- **Claude Code**, signed in.
- **Python 3.8+** with `openpyxl` — `python -m pip install openpyxl`
- PDF sources: `python -m pip install pymupdf` (or have `pdftotext` installed)
- API specs in YAML: `python -m pip install pyyaml`

### Option A — from GitHub (recommended)
In Claude Code:
```
/plugin marketplace add mostafagit55/Amer_QA_Agent
/plugin install qa-agent@qa-agent-marketplace
```
Or from a terminal, choosing where it works:
```
claude plugin marketplace add mostafagit55/Amer_QA_Agent
claude plugin install qa-agent@qa-agent-marketplace --scope user
```

| `--scope` | Works in | Who gets it |
|---|---|---|
| `user` (the default) | every project on this machine | you |
| `project` | this project only (run the commands inside the project folder) | everyone who opens the project, once `.claude\settings.json` is committed to Git |
| `local` | this project only | you |

For one project, give the same scope to both commands, so teammates also get the marketplace:
```
claude plugin marketplace add mostafagit55/Amer_QA_Agent --scope project
claude plugin install qa-agent@qa-agent-marketplace --scope project
```
- A `user` install already works in every project; to keep it to one project, uninstall the user copy first.
- To uninstall, give the same scope: `claude plugin uninstall qa-agent@qa-agent-marketplace --scope project`.

### Used without being named
The plugin carries two small hooks. At the start of every conversation where it is installed, it tells Claude to use the QA Agent for requirement analysis, test cases and bug reports; and on every message that looks like QA work, it repeats that, also for a QA command that was not found (so Claude does not do the work by hand). You do not need to write "Use the QA agent". The hook itself writes nothing to your project (the runs it leads to write their results in `QA Activities\`, as usual). It works in the scope you installed it in, and goes away when you uninstall the plugin. It does not cover test code (unit tests, automation). It needs `python` (or `python3`) on the PATH, like the rest of the agent.

The hook was tested with Option A's way of loading the plugin only. With Option B or C, if Claude does not pick up the QA Agent on its own, add this to the `CLAUDE.md` file in your project folder:
```
For requirement analysis, test cases or bug reports, use the qa-agent:qa-agent skill.
```

### Option B — copy the folder, for every project on this machine
Copy the whole `qa-agent` folder (the one with `.claude-plugin\` and `skills\` inside) to:
```
C:\Users\<user name>\.claude\skills\qa-agent\
```
`.claude` is a hidden folder: type the path in the File Explorer address bar.
If Option A is also installed, it takes precedence and this copy is not loaded (`claude plugin list` says so); keep only one.

### Option C — copy the folder, for one project only
Copy it to:
```
<project folder>\.claude\skills\qa-agent\
```
- Open Claude Code on that **project folder itself**, not a subfolder.
- The first time, accept the **trust the folder** prompt — otherwise the plugin does not load.
- If it is also installed for every project (Option B), that copy wins; keep only one.
- Commit the folder to Git and everyone who opens the project gets the QA Agent.

### Check that it loaded
Start a **new conversation** (plugins load when a conversation starts), or run in a terminal:
```
claude plugin list
```
You should see `qa-agent@qa-agent-marketplace … ✔ enabled` (Option A) or `qa-agent@skills-dir … ✔ loaded` (Options B and C).

---

## 7. Updating

Your version is in `.claude-plugin\plugin.json` (`version`).

| Installed with | Update by |
|---|---|
| **Option A (GitHub)** | `/plugin marketplace update qa-agent-marketplace` in Claude Code, or `claude plugin update qa-agent@qa-agent-marketplace` in a terminal. Then start a new conversation. |
| **Option B or C (copy)** | Copy the new `qa-agent` folder over the old one, then start a new conversation. If the old folder has a `SKILL.md` and a `references\` folder directly inside it (an older layout), delete those two. |

**For maintainers — the sync tool.** `tools\sync_skills.py` (in this repository) copies the latest versions of the skills into the plugin, checks every file, updates the fingerprints, raises the version and installs it for every project on this machine:
```
python "<qa-agent folder>\tools\sync_skills.py" --install --bump
```
It takes the skills from your local skill source folders when this machine has them, otherwise from the copies Claude Code synced from your claude.ai account (`--from-synced` forces that). It never deletes anything; files no longer needed are listed for you to remove.

---

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| The QA Agent does not appear | Start a new conversation. Check the folder location and that it contains `.claude-plugin\plugin.json`. For a project install, open the project folder itself and accept the trust prompt. |
| `claude plugin list` does not show it, and there is no error | Company-managed settings may block plugins — ask your IT team. |
| "The claude.ai copy of a skill differs" | Your claude.ai account holds another version of a skill. Update the QA Agent (section 7), or continue with the built-in copy. |
| "A fingerprint differs" and it stops | The built-in copy is incomplete or was edited by hand. Install the QA Agent again (section 7). |
| "The source changed" | A source file changed since the last phase. Choose whether to analyse the new version or stop. |
| Python / openpyxl error | `python -m pip install openpyxl` |
| A PDF cannot be read | `python -m pip install pymupdf` |
