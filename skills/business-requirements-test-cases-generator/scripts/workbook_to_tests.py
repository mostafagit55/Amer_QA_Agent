#!/usr/bin/env python3
"""
Turn a delivered test-case workbook back into the tests.json that
build_workbook.py renders, so an update (V6.7, BA answers) edits the existing
test cases instead of writing them again. Rendering the result unchanged
reproduces the workbook.

    python workbook_to_tests.py WORKBOOK.xlsx [--ra RA.xlsx] --out work/tests.json

A workbook built on an RA (it has a `Requirement Analysis` tab) keeps only
its test-design tabs (TC Clarifications); --ra also skips the tabs of the
given RA workbook. Values the builder computes are left out so they are
computed again from the edited tests: Test Statistics, the default Source
Status, RTM Test Case IDs and Coverage Status where they equal what the
traceability gives, and RTM Readiness (RA) / Blocking Findings of rows that
are RA requirements (filled again from the updated RA; values typed on other
rows are kept). The Additional Edge Cases label is read back and set again by the
builder. A workbook from before 2026-12-07 has that tab as Recommended Tests (and its
Rationale); both names are read. A "No ... identified after review" row reads back as an empty tab.
BA Answer cells are kept.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).parent))
from build_workbook import (CHARTER_TAB, OLD_REC_TAB, RAT_TAB, REC_LABEL, REC_TAB, STEP_NO,  # noqa: E402
                            TABS_WITH_RA, cell)

BUILT = {"Detailed Test Cases", REC_TAB, RAT_TAB, OLD_REC_TAB, OLD_REC_TAB + " Rationale", CHARTER_TAB, "RTM",
         "Test Statistics", "Test Change Log"}       # the builder carries the log forward from --previous (Ref 12)
FROM_RA = ("Readiness (RA)", "Blocking Findings")
PLACEHOLDER = re.compile(r"^No .*\bidentified after review\.?$", re.I)


def rows_of(ws):
    it = ws.iter_rows(values_only=True)
    head = list(next(it, ()))
    out = []
    for row in it:
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        out.append({h: v for h, v in zip(head, row) if h is not None})
    return out


def steps(value):
    """'1. a\n   more of a\n2. b' -> ['a\n   more of a', 'b']; text never numbered stays as it is."""
    if value is None or isinstance(value, list):
        return value
    lines = str(value).split("\n")
    if not any(STEP_NO.match(ln) for ln in lines):
        return value
    out = []
    for ln in lines:
        if STEP_NO.match(ln):
            out.append(STEP_NO.sub("", ln, count=1))
        elif out:
            out[-1] += "\n" + ln
        elif ln.strip():
            out.append(ln)
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("workbook")
    ap.add_argument("--ra", help="the RA workbook the test cases were built on (its tabs are skipped)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    try:
        wb = load_workbook(args.workbook, data_only=True)
        ra_tabs = set(load_workbook(args.ra, read_only=True).sheetnames) if args.ra else set()
    except Exception as e:
        sys.exit(f"ERROR: cannot open the workbook: {e}")
    if "Detailed Test Cases" not in wb.sheetnames:
        sys.exit(f"ERROR: {args.workbook} has no 'Detailed Test Cases' tab - not a test-case workbook")

    data = {"test_cases": rows_of(wb["Detailed Test Cases"])}
    rec = next((t for t in (REC_TAB, OLD_REC_TAB) if t in wb.sheetnames), None)
    rat = next((t for t in (RAT_TAB, OLD_REC_TAB + " Rationale") if t in wb.sheetnames), None)
    if rec:
        data["recommended"] = rows_of(wb[rec])
    if rat:
        data["rationale"] = [{k: v for k, v in r.items()
                              if not (k == "Source Status" and v == "Not Explicitly Defined in Source")}   # before 2026-12-08
                             for r in rows_of(wb[rat])]
    if CHARTER_TAB in wb.sheetnames:
        data["charters"] = rows_of(wb[CHARTER_TAB])
    for t in data["test_cases"] + data.get("recommended", []):
        t["Test Steps"] = steps(t.get("Test Steps"))

    detailed = {str(t["Test Case ID"]) for t in data["test_cases"] if str(t.get("Status")).strip() != "N/A"}
    by_req = {}
    for t in data["test_cases"] + data.get("recommended", []):
        if str(t.get("Status")).strip() == "N/A":       # an N/A test covers nothing (Ref 12)
            continue
        for rid in re.split(r"[,;\s]+", str(cell("Requirement Traceability", t.get("Requirement Traceability")))):
            if rid:
                by_req.setdefault(rid, []).append(str(t["Test Case ID"]))
    on_ra = bool(args.ra) or "Requirement Analysis" in wb.sheetnames
    ra_ids = set()
    if "Requirement Analysis" in wb.sheetnames:
        ra_rows = rows_of(wb["Requirement Analysis"])
        ra_ids = {str(r.get("Req ID")) for r in ra_rows if r.get("Req ID")}
    rtm = []
    for r in rows_of(wb["RTM"]) if "RTM" in wb.sheetnames else []:
        if str(r.get("Requirement ID")) in ra_ids:     # refilled from the (updated) RA
            for k in FROM_RA:
                r.pop(k, None)
        computed = ", ".join(by_req.get(str(r.get("Requirement ID")), [])) or "—"
        if str(r.get("Test Case IDs") or "") == computed:
            r.pop("Test Case IDs")
            linked = any(i in detailed for i in by_req.get(str(r.get("Requirement ID")), []))   # Ref 05 §13
            if r.get("Coverage Status") == ("Covered" if linked else "Not Covered"):
                r.pop("Coverage Status")
        rtm.append(r)
    data["rtm"] = rtm

    tabs = {}
    for name in wb.sheetnames:
        if name in BUILT or name in ra_tabs or (on_ra and name not in TABS_WITH_RA):
            continue
        rows = rows_of(wb[name])
        if len(rows) == 1 and PLACEHOLDER.match(str(next(iter(rows[0].values()), "") or "")) \
                and not str(rows[0].get("BA Answer") or "").strip():
            rows = []
        tabs[name] = rows
    data["tabs"] = tabs
    if "Test Statistics" not in wb.sheetnames:
        data["statistics"] = False

    # A run on part of the source keeps its out_of_scope list in tests.json only (Ref 10 §34.5): when the
    # target file already holds one, it survives the recovery instead of being overwritten.
    try:
        old = json.loads(Path(args.out).read_text(encoding="utf-8")) if Path(args.out).is_file() else {}
    except (ValueError, OSError):
        old = {}
    if isinstance(old, dict) and old.get("out_of_scope"):
        data["out_of_scope"] = old["out_of_scope"]
        print(f"Kept out_of_scope ({len(old['out_of_scope'])} source IDs) from {args.out}")
    Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(f"Wrote {args.out}: {len(data['test_cases'])} test cases, {len(data.get('recommended', []))} recommended, "
          f"{len(rtm)} RTM rows, tabs: {', '.join(tabs) or '-'}")


if __name__ == "__main__":
    main()
