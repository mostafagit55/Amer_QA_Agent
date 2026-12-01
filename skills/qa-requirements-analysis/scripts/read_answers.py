#!/usr/bin/env python3
"""
Read the BA's answers that the team typed into the `BA Answer` column of a
returned workbook (an RA workbook, or a test-case workbook).

    python read_answers.py WORKBOOK.xlsx [--out answers.json]

Every tab with a `BA Answer` header (any case, in the first 5 rows) is read. A
row counts as answered when that cell is not empty. Each answer carries its
tab, row, the row's ID (first column), the question asked and the answer (line
breaks kept). `pending` marks a cell that is not an answer yet ("TBD", "will
check", "?", "لسه"), so the finding stays open; "N/A" is an answer.
`placeholder` marks an answer typed into a "No ... identified" row. An answer
in a row without an ID is kept with an empty `id` and a warning. Formulas
never calculated read as empty; dates read as "YYYY-MM-DD 00:00:00".

In a test-case workbook built on an RA, `Coverage Gaps` and `Ambiguities` are
the RA's tabs (the RA skill applies them) and `TC Clarifications` is the
generator's. Shared by qa-requirements-analysis and
business-requirements-test-cases-generator (identical copies).

Exit code 2: no tab has a `BA Answer` column - the workbook predates the
column; add a `BA Answer` header after the last column of the finding tabs
and type the answers there.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

BA_ANSWER = "ba answer"
QUESTION_HEADERS = ("clarification question (for ba)", "clarification required",
                    "clarification question", "question")
WHOLE = (r"tbd|tba|tbc|pending|later|not yet|n/?a\s*\?|\?+|will (check|confirm|revert|update|get back)"
         r"|to be (confirmed|checked|discussed)|under review|لسه|هنراجع|هيتراجع|قيد المراجعة")
PREFIX = r"tbd|tbc|tba|will (check|confirm|revert|get back)|to be (confirmed|checked|discussed)"
PENDING = re.compile(rf"^\s*({WHOLE})\s*[.!?]*\s*$|^\s*({PREFIX})\s*[-:–—\s]", re.I)
PLACEHOLDER = re.compile(r"^No .*\bidentified\b", re.I)
FLAG = re.compile(r"^\s*(yes|no)\b", re.I)       # a "Clarification Required: Yes - AMB-03" flag, not a question


def text(value, keep_lines=False):
    if value is None:
        return ""
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in str(value).splitlines()]
    return "\n".join(ln for ln in lines if ln) if keep_lines else " ".join(ln for ln in lines if ln)


def header(ws):
    """(row number, lower-cased headers) of the first of 5 rows that holds BA Answer."""
    for n, row in enumerate(ws.iter_rows(max_row=5, values_only=True), 1):
        head = [text(h).lower() for h in row]
        if BA_ANSWER in head:
            return n, head
    return None, None


def read(path):
    try:
        wb = load_workbook(path, read_only=True, data_only=True)
    except Exception as e:  # missing, locked or not a workbook
        sys.exit(f"ERROR: cannot open {path}: {e}")
    answers, tabs, warnings = [], [], []
    try:
        for ws in wb.worksheets:
            ws.reset_dimensions()            # some tools write a stale size that hides rows
            n, head = header(ws)
            if head is None:
                continue
            tabs.append(ws.title)
            col = head.index(BA_ANSWER)
            qcols = [head.index(h) for h in QUESTION_HEADERS if h in head] + \
                    ([head.index("description")] if "description" in head else [])
            for r, row in enumerate(ws.iter_rows(min_row=n + 1, values_only=True), n + 1):
                answer = text(row[col], keep_lines=True) if col < len(row) else ""
                if not answer:
                    continue
                first = text(row[0]) if row else ""
                question = next((text(row[q]) for q in qcols if q < len(row) and text(row[q])
                                 and not FLAG.match(text(row[q]))), "")
                item = {"tab": ws.title, "row": r, "id": first, "question": question, "answer": answer,
                        "pending": bool(PENDING.match(answer)), "placeholder": False}
                if PLACEHOLDER.match(first):
                    item.update(id="", placeholder=True)
                    warnings.append(f"answer on the 'none identified' row at {ws.title}!{r} - a new finding?")
                elif not first:
                    warnings.append(f"answer without an ID at {ws.title}!{r}")
                answers.append(item)
    finally:
        wb.close()
    return answers, tabs, warnings


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("workbook")
    ap.add_argument("--out", help="write the answers as JSON here")
    args = ap.parse_args()

    answers, tabs, warnings = read(args.workbook)
    if not tabs:
        print(f"No tab in {args.workbook} has a 'BA Answer' column. The workbook predates the column: "
              f"add a 'BA Answer' header after the last column of the finding tabs and type the answers there.")
        sys.exit(2)
    seen = {}
    for a in answers:
        if a["id"]:
            seen.setdefault((a["tab"], a["id"]), []).append(a)
    warnings += [f"the same ID answered twice - check with the team: {t}/{i}"
                 for (t, i), v in sorted(seen.items()) if len(v) > 1]

    if args.out:
        Path(args.out).write_text(json.dumps({"workbook": str(args.workbook), "answers": answers},
                                             ensure_ascii=False, indent=1), encoding="utf-8")
    done = [a for a in answers if not a["pending"]]
    print(f"{len(done)} answer(s), {len(answers) - len(done)} pending, in tabs: {', '.join(tabs)}")
    for a in answers:
        one_line = a["answer"].replace("\n", " / ")
        print(f"  {'PENDING ' if a['pending'] else ''}{a['tab']}!{a['row']} {a['id'] or '(no ID)'}: {one_line[:100]}")
    for w in warnings:
        print(f"WARNING: {w}")


if __name__ == "__main__":
    main()
