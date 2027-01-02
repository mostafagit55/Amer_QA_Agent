#!/usr/bin/env python3
"""The review table of one AgenTeX run, for the QA Agent's stop after execution (references/execution.md §2).

    python agentex_results.py "<agentex project>/executions/execu_<date>"

Reads the run's run-summary.json (AgenTeX's record, schemaVersion 2 or the legacy shape) and prints, in
Markdown: the run line, the counts, one row per test (its ID - the spec's file name - status, the step that
did not pass with AgenTeX's note, the evidence paths), the defects AgenTeX reported (also those seen on
tests that passed), and the report file. Paths are relative to the run folder. Reads only; writes nothing.
"""
import json
import sys
from pathlib import Path


def cell(s):
    return " ".join(str(s or "").split()).replace("|", "\\|")


def ev(value):
    """Evidence as a list of paths - a single string is one path, not its characters."""
    return [value] if isinstance(value, str) else [str(v) for v in value or []]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = Path(sys.argv[1])
    summary = folder / "run-summary.json"
    if not summary.is_file():
        sys.exit(f"ERROR: no run-summary.json in {folder} - not an AgenTeX run folder, or the run did not finish")
    try:
        data = json.loads(summary.read_text(encoding="utf-8-sig"))
    except (ValueError, UnicodeDecodeError) as e:
        sys.exit(f"ERROR: {summary} is not readable JSON ({e}) - open report.md instead")
    if not isinstance(data, dict) or not isinstance(data.get("testCases"), list):
        keys = sorted(data) if isinstance(data, dict) else type(data).__name__
        sys.exit(f"ERROR: {summary} has no testCases list (found: {keys}) - a shape this script does not know; "
                 f"open report.md and review from it")
    run = data.get("run") or {}
    print(f"Run: {folder.name} | {data.get('date', '?')} | mode {run.get('mode', '?')} | "
          f"environment {run.get('environment', '?')} | {run.get('targetUrl', '')}".rstrip(" |"))
    counts = data.get("summary") or {}
    print("Counts: " + " · ".join(f"{k} {v}" for k, v in counts.items() if v or k == "total"))
    print()
    print("| Test | Status | Step not passed - AgenTeX's note | Evidence |")
    print("|---|---|---|---|")
    cases = data.get("testCases") or []
    specs = [str(tc.get("spec") or "") for tc in cases]
    for tc, spec in zip(cases, specs):
        tid = cell(Path(spec).stem) or cell(tc.get("name"))
        if spec and specs.count(spec) > 1:                  # one spec run as several scenarios (sequential mode)
            tid += f" ({cell(tc.get('name'))})"
        failed = tc.get("status") != "passed"
        problems, evidence = [], []
        for i, step in enumerate(tc.get("steps") or [], 1):
            status = step.get("status") or ("status not given" if failed else "passed")
            if status != "passed":
                note = f" - {step['note']}" if step.get("note") else ""
                problems.append(f"AgenTeX step {i} {status}: {step.get('desc', '')}{note}")
                evidence += [e.get("path") for e in step.get("evidence") or [] if isinstance(e, dict)]
        symptom = (tc.get("flaky") or {}).get("attempt1Symptom") if isinstance(tc.get("flaky"), dict) else None
        if symptom:
            problems.append(f"first attempt: {symptom} (flaky - neither pass nor fail; rerun)")
        if failed and not evidence:
            evidence = [s.get("path") for s in tc.get("screenshots") or [] if isinstance(s, dict)]
        evidence = list(dict.fromkeys(e for e in evidence if e))
        print(f"| {tid} | {cell(tc.get('status'))} | {cell('; '.join(problems))} | {cell(', '.join(evidence))} |")
    defects = data.get("defects") or []
    if defects:
        print()
        print("Defects AgenTeX reported (also on tests that passed):")
        print()
        print("| # | Title | Severity | Test | Actual | Evidence |")
        print("|---|---|---|---|---|---|")
        for d in defects:
            print(f"| {cell(d.get('id'))} | {cell(d.get('title'))} | {cell(d.get('severity'))} | "
                  f"{cell(d.get('scenario'))} | {cell(d.get('actual'))} | {cell(', '.join(ev(d.get('evidence'))))} |")
    print()
    report = folder / "extent-report.html"
    print(f"Report: {report}" if report.is_file() else f"Report: no extent-report.html in {folder} (see report.md)")


if __name__ == "__main__":
    main()
