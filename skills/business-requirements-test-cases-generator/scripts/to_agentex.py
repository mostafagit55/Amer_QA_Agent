#!/usr/bin/env python3
"""
Hand the delivered test cases to agentex (Ref 10 §34.6, owner decisions 2026-11-20): one markdown spec per
live test for agentex's test-execution, and - for an upload to Azure DevOps - the case list agentex's
test-design script (create-cases.js) reads.

    python to_agentex.py TESTS.json|WORKBOOK.xlsx --out <agentex project> --suite <name>
                         [--target URL] [--azure-story ID]

Writes <out>/test/<suite>/<Test Case ID>.md for every test whose Status is not N/A (Detailed Test Cases and
Additional Edge Cases - Recommended Tests in a workbook from before 2026-12-07; Exploratory Charters are not
scripted tests and are not converted); with --azure-story also <out>/.agentex/scratch/cases.json. It writes nothing when any
test lacks steps or an Expected Result, or when the suite folder holds specs this run would not write (a test
set N/A since: choose a new --suite, or clear the folder yourself).

  - GAP lines (Ref 09 §1.7) are open questions, never expectations: they go to the spec's Notes, and to an
    "Open question (not pass/fail)" action step on Azure. The tester records what happens; the owner sets
    the status by whether the finding is closed.
  - Backend check lines (Ref 04 "Backend checks"): `db: ...` / `api: ...` places become agentex steps as they
    are; any other place becomes a written check step.
  - `Step N:` lines (Ref 04 "Per-step expected results"): the expectation goes to step N - its "Expect:" in the
    spec, its validate step's expected on Azure - and a Backend check right after step N. Lines without one go
    to the last step, as before. A reference to a step the test does not have writes nothing.
  - Every spec ends with the execution rules (follow the steps as written, never work around one, assert quoted
    text exactly, log deviations); a smoke/regression candidate with Automation Candidate Yes also asks agentex
    for a Playwright action log, the code automation is built from. --automation-only writes just those tests.
  - Azure: title "<Test Case ID> <title>"; create-cases.js sends no priority or traceability field, so the
    first step says them. Iteration, area and assignee come from the story and the agentex config.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from build_workbook import STEP_NO                                         # noqa: E402
from validate_output import QUOTED, STEP_REF, malformed_ref                                         # noqa: E402
from workbook_to_tests import steps as numbered_steps                      # noqa: E402

GAP = re.compile(r"\bGAP\b\s*[(:,]")
TAIL = re.compile(r"[;,]\s*([^;,]{1,40})$")       # "...; message text:" / "...; fields" just before a GAP
BACKEND = "Backend check ("
NOT_NAMED = "storage not named in the source"
OBSERVE = "record what you observe."
RULES = """## Execution rules
- Perform every step exactly as written, on the control it names: a step that says click means clicking that control - not pressing Enter, not opening a URL, not calling code.
- Never work around a step. If it cannot be done as written, stop that scenario and mark it FAIL or BLOCKED with the reason.
- Check every Expect word for word: each quoted text must be asserted as that exact text (toHaveText / toHaveValue / toHaveURL), not only that an element is visible.
- If you had to do anything differently from the written step, add a line `// deviation step N: <what and why>` to the action log (when this spec asks for one) and say it in the report.
- Your own session handling before step 1 (restoring a saved login, clearing cookies) is not a deviation, but it never replaces a written step: every step is still performed as written."""
ACTION_LOG = """## Action log (for automation)
Keep logs/actions-{tid}.log in this run's session folder as a replayable Playwright test body, in order:
- First, the code that brings the page to the Preconditions (the page.goto, and a login when a precondition needs one), each line ending `// precondition`.
- After every browser action, append the Playwright code playwright-cli printed under "Ran Playwright code", with the scenario step number as a comment (// step N).
- For every Expect, once you have checked it, append the Playwright Test assertion that proves it, using the most stable locator you see (data-test, id, role and name), e.g. `await expect(page.locator('[data-test="x"]')).toHaveText('...'); // step N expect`.
- Write only `await ...;` statements and comments - no import lines (`expect` comes from @playwright/test when the log is replayed). Leave out evidence code (clearing cookies, screenshots, evaluate calls)."""


def automated(t):
    """Owner decision 2027-01-01: only a smoke or regression candidate whose Automation Candidate is Yes - and
    that has at least one Expect: a test whose only expectations are open questions would log no assertion and
    always pass, so it stays manual until the BA answers (Ref 11)."""
    pc = str(t.get("Priority Candidate") or "").strip().lower()
    return pc.startswith(("p1 (smoke)", "p2 (regression)")) and \
        bool(re.match(r"\s*yes\b", str(t.get("Automation Candidate") or ""), re.I)) and per_step(t)[3]


def load(path):
    path = Path(path)
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        from workbook_to_tests import rows_of
        wb = load_workbook(path, data_only=True)
        if "Detailed Test Cases" not in wb.sheetnames:
            sys.exit(f"ERROR: {path} has no 'Detailed Test Cases' tab - not a test-case workbook")
        tests = rows_of(wb["Detailed Test Cases"])
        tests += next((rows_of(wb[t]) for t in ("Additional Edge Cases", "Recommended Tests") if t in wb.sheetnames), [])
        rationale = next((rows_of(wb[t]) for t in ("Additional Edge Cases Rationale", "Recommended Tests Rationale")
                          if t in wb.sheetnames), [])
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        tests = list(data.get("test_cases") or []) + list(data.get("recommended") or [])
        rationale = list(data.get("rationale") or [])
    kinds = {str(r.get("Recommendation ID") or "").strip(): str(r.get("Source Status") or "").strip() for r in rationale}
    for t in tests:   # Ref 05 §21.4.1: only a Business decision asks the BA before a defect is filed
        t["_implicit"] = kinds.get(str(t.get("Test Case ID") or "").strip()) == "Implicit expectation"
    for t in tests:
        t["Test Steps"] = step_list(t.get("Test Steps"))
    return tests


def step_list(value):
    """A list, one numbered string ('1. a\n   more\n2. b') or numbered items ('1. a') -> plain steps."""
    if isinstance(value, str):
        value = numbered_steps(value)
        value = [value] if isinstance(value, str) else value
    return [STEP_NO.sub("", str(s), count=1) for s in value or [] if str(s).strip()]


def backend(line):
    """'Backend check (<place>): <what>' -> (place, what); the place may hold parentheses (a db: call)."""
    i = line.find(BACKEND)
    if i < 0:
        return None
    depth, j = 1, i + len(BACKEND)
    while j < len(line) and depth:
        depth += {"(": 1, ")": -1}.get(line[j], 0)
        j += 1
    if depth:
        return None
    return line[i + len(BACKEND):j - 1].strip(), line[j:].lstrip(" :").strip()


def split_gap(line):
    """A line -> (what is expected, the open question). Quoted text is the source's wording, never a GAP flag."""
    masked = QUOTED.sub(lambda m: "x" * len(m.group(0)), line)
    m = GAP.search(masked)
    if not m:
        return line, ""
    head, gap, label = line[:m.start()].rstrip(), line[m.start():], ""
    if head.endswith("("):                                      # "saved (GAP, see AMB-04)."
        head = head[:-1].rstrip()
        gap = re.sub(r"\)(\.?)\s*$", r"\1", gap)
    t = TAIL.search(head)
    if t and len(t.group(1).split()) <= 4:
        label, head = t.group(1).strip() + " ", head[:t.start()]
    elif head.endswith(":") and len(head.split()) <= 4:          # the whole head is a label: "message text:"
        label, head = head + " ", ""
    return head.strip(" ;,-"), label + gap


def has_gap(line):
    return bool(GAP.search(QUOTED.sub(lambda m: "x" * len(m.group(0)), line)))


def split_er(er):
    """Expected Result -> (expectations, backend checks, open questions), each item [step, ..., text]: the step is
    N for a line starting `Step N:`, None (the last step) otherwise."""
    expect, checks, notes, last = [], [], [], None
    for raw in str(er or "").splitlines():
        if not raw.strip():
            continue
        ref = STEP_REF.match(raw)
        if raw[:1].isspace() and last and not STEP_NO.match(raw) and not ref and not has_gap(raw):   # continues the line above
            target = {"note": notes, "expect": expect}.get(last)
            if target:
                target[-1][-1] += " " + raw.strip()
                continue
        n = int(ref.group(1)) if ref else None
        line = raw[ref.end():].strip() if ref else STEP_NO.sub("", raw, count=1).strip()
        b = backend(line)
        if b:                                       # the place is never split; a GAP can only be in what follows it
            place, rest = b
            what, note = split_gap(rest)
            if note:
                notes.append([n, note])
                what = (what.rstrip(" .;,") if what else OBSERVE.rstrip(".")) + " (open question in Notes)."
            checks.append([n, place, what or OBSERVE])
            last = "note" if note else "check"
            continue
        head, note = split_gap(line)
        if note:
            notes.append([n, note])
        last = "note" if note else "expect"
        if head:
            expect.append([n, head.rstrip(" .") + " (open question in Notes)." if note else head])
    return expect, checks, notes


def per_step(t):
    """Expectations and checks per step number (unreferenced ones on the last step), and the notes as text."""
    k = len(t["Test Steps"])
    expect, checks, notes = split_er(t.get("Expected Result"))
    exp = {i: [e for n, e in expect if (n or k) == i] for i in range(1, k + 1)}
    chk = {i: [(p, w) for n, p, w in checks if (n or k) == i] for i in range(1, k + 1)}
    return exp, chk, notes, bool(expect)


def note_text(n, x, where):
    """An open question keeps its step, renamed to the step number the spec or Azure case shows."""
    return f"Step {where[n]}: {x}" if n else x


def bad_refs(t):
    """Step numbers a `Step N:` line names that the test does not have."""
    k = len(t["Test Steps"])
    return [item[0] for group in split_er(t.get("Expected Result")) for item in group
            if item[0] is not None and not 1 <= item[0] <= k] + \
        [ln.strip() for ln in str(t.get("Expected Result") or "").splitlines() if malformed_ref(ln)]


def sentence(s):
    s = str(s).strip()
    ended = s.rstrip(")'\"\u2019\u201d").endswith((".", "!", "?", ":")) or s.endswith((".", "!", "?", ":"))
    return s if ended else s + "."          # "... 'Access restricted.'" and "(the field.)" end already


def check_step(place, what):
    if re.match(r"(db|api):", place):
        return f"{place} → {what}"
    if place.lower().startswith(NOT_NAMED):
        return f"Backend check ({NOT_NAMED} - check it the way this environment allows, or report it as not checked): {what}"
    return f"Backend check in {place}: {what}"


def spec_md(t, target):
    tid, steps = str(t["Test Case ID"]), t["Test Steps"]
    exp, chk, notes, any_expect = per_step(t)
    out = [f"# Spec: {tid} {t.get('Test Case Title', '')}".rstrip(), ""]
    if target:
        out.append(f"Target: {target}")
    out.append(f"Type: {t.get('Test Type', '')} | Priority: {t.get('Priority', '')} | "
               f"Traces: {t.get('Requirement Traceability', '')}")
    if tid.upper().startswith("REC"):
        out += ["", "> Additional edge case - implicit expectation: a different result is a defect." if t.get("_implicit")
                else "> Additional edge case - not explicitly defined in the source: if the result differs, ask the BA "
                     "before filing a bug."]
    for title, key in (("Preconditions", "Preconditions"), ("Test data", "Test Data")):
        if str(t.get(key) or "").strip():
            out += ["", f"## {title}", str(t[key]).strip()]
    out += ["", "## Scenarios  (stateful - run in order, in one session)"]
    lines, where = [], {}
    for i, s in enumerate(steps, 1):
        where[i] = len(lines) + 1
        if exp[i]:
            lines.append(f"{sentence(s)} Expect: {' '.join(sentence(e) for e in exp[i])}")
        elif i == len(steps) and not any_expect:
            lines.append(f"{sentence(s)} Record what you observe (the open questions are in Notes).")
        else:
            lines.append(s)
        lines += [check_step(p, w) for p, w in chk[i]]
    out += [f"{i}. {x}" for i, x in enumerate(lines, 1)]
    if notes:
        out += ["", "## Notes"] + [f"- Open question - record what you observe; not pass/fail: {note_text(n, x, where)}"
                                   for n, x in notes]
    out += ["", RULES]
    if automated(t):
        out += ["", ACTION_LOG.format(tid=tid)]
    return "\n".join(out) + "\n"


def azure_case(t):
    tid, steps = str(t["Test Case ID"]), t["Test Steps"]
    exp, chk, notes, any_expect = per_step(t)
    st = [{"type": "action", "text": f"Priority: {t.get('Priority', '')} | Traces: {t.get('Requirement Traceability', '')}"}]
    if tid.upper().startswith("REC"):
        st.append({"type": "action", "text": "Additional edge case - implicit expectation: a different result is a defect."
                   if t.get("_implicit") else "Additional edge case - not explicitly defined in the source: if the result "
                                              "differs, ask the BA before filing a bug."})
    for label, key in (("Precondition", "Preconditions"), ("Test data", "Test Data")):
        if str(t.get(key) or "").strip():
            st.append({"type": "action", "text": f"{label}: {' '.join(str(t[key]).split())}"})
    where = {}
    for i, s in enumerate(steps, 1):
        where[i] = len(st) + 1
        if exp[i] or (i == len(steps) and not any_expect):
            st.append({"type": "validate", "text": s, "expected": " ".join(sentence(e) for e in exp[i])
                       or "Record what you observe (open questions below)."})
        else:
            st.append({"type": "action", "text": s})
        st += [{"type": "validate", "text": f"Backend check: {p}", "expected": w} for p, w in chk[i]]
    st += [{"type": "action", "text": f"Open question (not pass/fail): {note_text(n, x, where)}"} for n, x in notes]
    return {"title": f"{tid} {t.get('Test Case Title', '')}".strip(), "steps": st}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tests", help="work/tests.json or the delivered workbook (.xlsx)")
    ap.add_argument("--out", required=True, help="the agentex project folder")
    ap.add_argument("--suite", required=True, help="the folder under test/ the specs go to")
    ap.add_argument("--target", help="the application URL (default: the agentex environment's portalUrl)")
    ap.add_argument("--azure-story", type=int, help="also write .agentex/scratch/cases.json for this story")
    ap.add_argument("--automation-only", action="store_true",
                    help="write only the smoke/regression candidates whose Automation Candidate is Yes and that have an Expect")
    args = ap.parse_args()

    tests = [t for t in load(args.tests) if str(t.get("Status") or "").strip() != "N/A"]
    if args.automation_only and args.azure_story:
        sys.exit("ERROR: --automation-only with --azure-story would upload only part of the cases - run them separately")
    bad = [str(t.get("Test Case ID")) for t in tests
           if not t.get("Test Steps") or not str(t.get("Expected Result") or "").strip()]
    if bad:
        sys.exit(f"ERROR: tests without steps or an Expected Result - nothing written: {bad}")
    bad = [f"{t.get('Test Case ID')}: " + (f"Step {n}" if isinstance(n, int) else n) for t in tests for n in bad_refs(t)]
    if bad:
        sys.exit(f"ERROR: a `Step N:` line names a step the test does not have, or is malformed - nothing written: {bad}")
    if args.automation_only:
        tests = [t for t in tests if automated(t)]
        if not tests:
            sys.exit("ERROR: no test is a smoke/regression candidate with Automation Candidate Yes and an Expect - nothing written")
    folder = Path(args.out) / "test" / args.suite
    names = {f"{t['Test Case ID']}.md" for t in tests}
    stale = sorted(p.name for p in folder.glob("*.md")                 # agentex skips README.md
                   if p.name not in names and p.name.lower() != "readme.md") if folder.is_dir() else []
    if stale:
        sys.exit(f"ERROR: {folder} holds specs this run would not write (set N/A or renamed since, or an "
                 f"--automation-only run into a suite written in full) - agentex would "
                 f"still run them; use a new --suite or clear the folder yourself: {stale}")
    folder.mkdir(parents=True, exist_ok=True)
    for t in tests:
        (folder / f"{t['Test Case ID']}.md").write_text(spec_md(t, args.target), encoding="utf-8")
    print(f"Wrote {len(tests)} specs to {folder}; {sum(map(automated, tests))} ask for the action log "
          f"(smoke/regression, Automation Candidate Yes, an Expect)")
    if args.azure_story:
        scratch = Path(args.out) / ".agentex" / "scratch"
        scratch.mkdir(parents=True, exist_ok=True)
        spec = {"storyId": args.azure_story, "cases": [azure_case(t) for t in tests]}
        long = [c["title"][:20] for c in spec["cases"] if len(c["title"]) > 255]
        if long:
            print(f"WARN  {len(long)} title(s) over Azure's 255 characters - shorten them in the workbook: {long}")
        (scratch / "cases.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Wrote {scratch / 'cases.json'}: {len(tests)} cases for story {args.azure_story} - run agentex "
              f"/design-test's dry run, then approve once")


if __name__ == "__main__":
    main()
