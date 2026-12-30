#!/usr/bin/env python3
"""Render the test-case deliverable from one JSON file, then validate it.

    python build_workbook.py tests.json "<out>.xlsx" --ra "<RA workbook>.xlsx"
    python build_workbook.py tests.json "<out>.xlsx" --no-ra
    (add --source-ids work/source_ids.json whenever map_source.py was run)
    (an update - BA answers, a new source version - adds --previous "<previous>.xlsx": every previous ID kept,
     N/A Reason / Change Reason required, Test Change Log written; Ref 11, Ref 12)

Writing the workbook by hand-made openpyxl code each run is slow and makes every
run's layout a little different. This script owns the layout; the analysis owns
the content. It writes the tabs below, then runs validate_output.py on the
result and exits with its code - a FAIL line means the Final Delivery Gate is
not passed.

tests.json (any key may be absent except test_cases):
  test_cases   [ {the 14 fields of Ref 04 Section 10} ]           -> Detailed Test Cases
  recommended  [ {the same 14 fields} ]                            -> Additional Edge Cases
  rationale    [ {Recommendation ID, Reason for Recommendation,    -> Additional Edge Cases Rationale
                  Potential Risk, Risk Level, Quality Characteristic,  (Source Status: 'Implicit expectation'
                  ...} ]                                               or 'Business decision' - the default)
  charters     [ {Charter ID, Module, Charter, Requirement         -> Exploratory Charters (Ref 05 §21.9)
                  Traceability, Priority, Timebox (min), Status} ]
  rtm          [ {Requirement ID, Requirement Type,                -> RTM
                  Requirement Description, Coverage Status?, ...} ]
               Test Case IDs is filled from the test cases' Requirement Traceability when
               left out (recommendations included); Coverage Status defaults to Covered when
               a Detailed Test Case is in that list, else Not Covered - an Additional Edge Case
               never covers (Ref 05 §13). Write Partially Covered yourself where it applies.
  tabs         { "Tab name": [ {column: value, ...} ], ... }      -> one tab each, in order
               (Main Test Scenarios, E2E Scenarios, Coverage Gaps, Ambiguities, ...)
  statistics   false to skip the computed Test Statistics tab (default: written)

With --ra (SKILL.md V6.6) the only extra tabs allowed are TC Clarifications (new findings
only) and Test Statistics; every RTM row not fully Covered needs a Coverage Note; Readiness
(RA) and Blocking Findings are filled from the RA's Requirement Analysis tab.

List values are joined (IDs with ", ", Test Steps as numbered lines). With --ra
the RA workbook is copied and the new tabs are appended; the RA file itself is
never written, and its tabs are left exactly as they were.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

FIELDS = ["Module", "Main Test Scenario", "Test Case ID", "Test Case Title", "Test Type",
          "Priority", "Preconditions", "Test Data", "Test Steps", "Expected Result",
          "Requirement Traceability", "Priority Candidate", "Automation Candidate", "Status"]
WIDTH = {"Module": 20, "Main Test Scenario": 28, "Test Case ID": 14, "Test Case Title": 50, "Test Type": 14,
         "Priority": 9, "Preconditions": 36, "Test Data": 32, "Test Steps": 55, "Expected Result": 50,
         "Requirement Traceability": 24, "Priority Candidate": 16, "Automation Candidate": 14, "Status": 13}
RTM_CORE = ["Requirement ID", "Requirement Type", "Requirement Description", "Test Case IDs", "Coverage Status"]
RAT_CORE = ["Recommendation ID", "Source Status", "Reason for Recommendation", "Potential Risk", "Risk Level",
            "Quality Characteristic"]
CHARTER_CORE = ["Charter ID", "Module", "Charter", "Requirement Traceability", "Priority", "Timebox (min)", "Status"]
REC_TAB, RAT_TAB, CHARTER_TAB = "Additional Edge Cases", "Additional Edge Cases Rationale", "Exploratory Charters"
OLD_REC_TAB = "Recommended Tests"            # the name before 2026-12-07; still read from a previous workbook
REC_LABEL = "Additional Edge Case — Not Explicitly Defined in Source"
SOURCE_STATUS = ("Implicit expectation", "Business decision")   # Ref 05 §21.4.1
STEP_NO = re.compile(r"^\s*\d+[.)]\s*")

HEAD_FONT = Font(name="Arial", size=10, bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor="1F3864")
BODY_FONT = Font(name="Arial", size=10)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def cell(field, value):
    if isinstance(value, list):
        if field == "Test Steps":
            steps = [STEP_NO.sub("", str(s)) for s in value]
            return "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))
        return ", ".join(str(v) for v in value)
    return "" if value is None else value


def columns(rows, core):
    cols = list(core)
    for r in rows:
        cols += [k for k in r if k not in cols]
    return cols


def write_tab(wb, name, cols, rows, widths=None):
    if name in wb.sheetnames:
        sys.exit(f"ERROR: tab '{name}' already exists in the workbook - an RA tab is never overwritten; "
                 f"name the test-design tab differently (e.g. 'TC {name}')")
    ws = wb.create_sheet(name[:31])
    ws.append(cols)
    for r in rows:
        ws.append([cell(c, r.get(c)) for c in cols])
    for c in ws[1]:
        c.font, c.fill, c.border, c.alignment = HEAD_FONT, HEAD_FILL, BORDER, WRAP
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font, c.border, c.alignment = BODY_FONT, BORDER, WRAP
    for i, col in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(col, 22 if len(cols) > 3 else 60)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


NA = "N/A"
NA_REASON = "N/A Reason"
LOGGED = ["Module", "Main Test Scenario", "Test Case Title", "Test Type", "Priority", "Preconditions", "Test Data",
          "Test Steps", "Expected Result", "Requirement Traceability", "Priority Candidate", "Automation Candidate"]


def previous_rows(path):
    """{(tab, Test Case ID): row} of the previous delivery's Detailed and Additional Edge Cases tabs, as shown
    (a workbook from before the rename has them under Recommended Tests)."""
    try:
        wb = load_workbook(path, read_only=True, data_only=True)
    except Exception as e:
        sys.exit(f"ERROR: cannot open the previous workbook {path}: {e}")
    out = {}
    for tab, name in (("Detailed Test Cases", "Detailed Test Cases"), (REC_TAB, REC_TAB), (REC_TAB, OLD_REC_TAB)):
        if name in wb.sheetnames:
            it = wb[name].iter_rows(values_only=True)
            head = list(next(it, ()))
            for row in it:
                r = dict(zip(head, row))
                if r.get("Test Case ID"):
                    out[(tab, str(r["Test Case ID"]).strip())] = r
    return out


def previous_charters(path):
    """{Charter ID: row} of the previous delivery's Exploratory Charters tab, as shown."""
    wb = load_workbook(path, read_only=True, data_only=True)
    if CHARTER_TAB not in wb.sheetnames:
        return {}
    it = wb[CHARTER_TAB].iter_rows(values_only=True)
    head = list(next(it, ()))
    rows = (dict(zip(head, r)) for r in it)
    return {str(r["Charter ID"]).strip(): r for r in rows if r.get("Charter ID")}


def shown(v):
    return "" if v is None else str(v).strip()


LOG_COLS = ["Date", "Test Case ID", "Tab", "Change", "Field", "Before", "After", "Reason"]


def previous_log(path):
    """The previous delivery's Test Change Log rows: the log accumulates across updates (B1)."""
    wb = load_workbook(path, read_only=True, data_only=True)
    if "Test Change Log" not in wb.sheetnames:
        return []
    it = wb["Test Change Log"].iter_rows(values_only=True)
    head = list(next(it, ()))
    return [dict(zip(head, r)) for r in it if r and any(v not in (None, "") for v in r)]


def restore_from_ra(wb, tests):
    """Ref 12 (owner decision 2026-11-17): a requirement the RA marks Restored brings back the tests it made N/A.
    A test returns when it is N/A, traces a Restored requirement, and was set N/A because of a removal (its N/A
    Reason names the requirement or says 'removed') - not a recommendation moved to Detailed Test Cases."""
    restored, removed = ra_version_marks(wb)
    if not restored:
        return set()
    back = []
    for t in tests:
        if str(t.get("Status")).strip() != NA:
            continue
        ids = [x for x in re.split(r"[,;\s]+", str(cell("Requirement Traceability", t.get("Requirement Traceability")))) if x]
        hit = sorted(set(ids) & restored)
        why = str(t.get(NA_REASON) or "")
        named = any(re.search(rf"(?<![\w-]){re.escape(h)}(?![\w-])", why) for h in hit)
        if hit and not why.lower().startswith("moved") and (named or "remov" in why.lower()):
            t["Status"], t[NA_REASON] = "Not Executed", None
            still = [x for x in ids if x in removed]           # a requirement that stays Removed leaves the trace
            if still:
                t["Requirement Traceability"] = ", ".join(x for x in ids if x not in removed)
            if not str(t.get("Change Reason") or "").strip():
                t["Change Reason"] = (f"{', '.join(hit)} Restored in the RA: the source or a BA answer brought the behavior back"
                                      + (f"; {', '.join(still)} still Removed, dropped from the traceability" if still else ""))
            back.append(str(t.get("Test Case ID")))
            if not named:      # feedback 2026-11-22: right by Ref 12 (N/A only when every trace was removed), but look
                print(f"WARN  {t.get('Test Case ID')} came back because {', '.join(hit)} is Restored, but its N/A Reason "
                      f"does not name it ('{why}') - review it against the restored statement")
        elif hit and not why.lower().startswith("moved"):
            print(f"WARN  {t.get('Test Case ID')} is N/A and traces {', '.join(hit)}, which the RA marks Restored, but its "
                  f"N/A Reason does not say it was removed - restore it by hand if it should come back")
    if back:
        print(f"INFO  restored from N/A (RA marks Restored): {', '.join(back)} - review them against the new statement")
    return restored


def ra_version_marks(wb):
    """(Restored IDs, Removed IDs) from the RA tab's Version Change column (rendered only in an update)."""
    if "Requirement Analysis" not in wb.sheetnames:
        return set(), set()
    it = wb["Requirement Analysis"].iter_rows(values_only=True)
    head = [str(h or "").strip() for h in next(it, ())]
    if "Version Change" not in head:
        return set(), set()
    i, v = head.index("Req ID") if "Req ID" in head else 0, head.index("Version Change")
    marks = {}
    for r in it:
        if r and len(r) > v and r[i]:
            marks[str(r[i]).strip()] = str(r[v] or "").strip().lower()
    return {k for k, m in marks.items() if m == "restored"}, {k for k, m in marks.items() if m == "removed"}


def change_log(prev, tabs):
    """Update for a new source version (Ref 12, owner decisions 2026-11-15): no test is deleted, a test that no
    longer applies is Status N/A with an N/A Reason, a changed or added test carries a Change Reason. Returns
    the Test Change Log rows - one per added test, per changed field, per test set to N/A."""
    errs, log = [], []
    seen = set()
    for tab, rows in tabs:
        for r in rows:
            tid = str(r.get("Test Case ID")).strip()
            seen.add((tab, tid))
            old = prev.get((tab, tid))
            status = str(r.get("Status")).strip()
            if status not in ("Not Executed", NA):
                errs.append(f"{tid}: Status must be 'Not Executed' or 'N/A', got {status!r}")
            reason = str(r.get("Change Reason") or "").strip()
            was_na = old is not None and shown(old.get("Status")) == NA
            if status == NA:
                if not str(r.get(NA_REASON) or "").strip():
                    errs.append(f"{tid}: Status N/A needs an 'N/A Reason' (what in the new version removed it)")
                if not was_na:
                    log.append((tid, tab, "N/A", "Status", "" if old is None else shown(old.get("Status")),
                                NA, str(r.get(NA_REASON) or "")))
            elif str(r.get(NA_REASON) or "").strip():
                errs.append(f"{tid}: an 'N/A Reason' on a test that is not N/A - clear it")
            if status != NA and was_na:
                if not reason:
                    errs.append(f"{tid}: back from N/A - add a 'Change Reason' (the source brought it back)")
                log.append((tid, tab, "Restored", "Status", NA, status, reason))
            if old is None:
                if not reason:
                    errs.append(f"{tid}: a test added in an update needs a 'Change Reason' (the source change)")
                log.append((tid, tab, "Added", "", "", str(cell("Test Case Title", r.get("Test Case Title"))), reason))
                continue
            changed = [f for f in LOGGED if f != "Main Test Scenario" or tab == "Detailed Test Cases"
                       if shown(cell(f, r.get(f))) != shown(old.get(f))]
            if changed and not reason and status != NA:
                errs.append(f"{tid}: changed {changed} - add a 'Change Reason' (the source change)")
            log += [(tid, tab, "Updated", f, shown(old.get(f)), shown(cell(f, r.get(f))),
                     reason or str(r.get(NA_REASON) or "")) for f in changed]
    gone = sorted(tid for key, tid in ((k, k[1]) for k in prev) if key not in seen)
    if gone:
        errs.append(f"previous tests missing: {gone} - an update never deletes a test; keep it with Status N/A "
                    f"and an N/A Reason")
    if errs:
        sys.exit("ERROR: update against the previous delivery (--previous):\n  " + "\n  ".join(errs[:30]))
    return log


def charter_log(prev, charters):
    """Ref 05 §21.9: an update never deletes or renumbers a charter; a charter whose area is now defined is
    Status N/A with an N/A Reason. Returns the charters' Test Change Log rows."""
    errs, log = [], []
    now = {shown(c.get("Charter ID")): c for c in charters}
    sentence = lambda c: " ".join(shown(c.get("Charter")).split()).lower()
    before = {sentence(c): cid for cid, c in prev.items()}
    gone = sorted(set(prev) - set(now))
    if gone:
        errs.append(f"previous charters missing: {gone} - an update never deletes a charter; keep it with Status N/A "
                    f"and an N/A Reason (Ref 05 §21.9)")
    for cid, c in now.items():
        old, status = prev.get(cid), shown(c.get("Status"))
        reason, na_reason = shown(c.get("Change Reason")), shown(c.get(NA_REASON))
        if status == NA and not na_reason:
            errs.append(f"{cid}: Status N/A needs an 'N/A Reason' (what now defines or removed the area)")
        if (old is None or sentence(old) != sentence(c)) and before.get(sentence(c), cid) != cid:
            errs.append(f"{cid}: this charter was {before[sentence(c)]} in the previous delivery - a charter is never "
                        f"renumbered; to bring one back, set {before[sentence(c)]} to Not Executed (Ref 05 §21.9)")
        if old is None:
            log.append((cid, CHARTER_TAB, "Added", "", "", shown(c.get("Charter")), reason))
            continue
        for f in CHARTER_CORE[1:]:
            was, new = (shown(cell(f, x.get(f))).replace("\r\n", "\n") for x in (old, c))
            if was != new:
                kind = "Updated" if f != "Status" else "N/A" if status == NA else "Restored" if was == NA else "Updated"
                log.append((cid, CHARTER_TAB, kind, f, was, new, reason or na_reason))
    if errs:
        sys.exit("ERROR: update against the previous delivery (--previous):\n  " + "\n  ".join(errs[:30]))
    return log


def scope_checks(scope, tests, rtm, api_ops=()):
    """Ref 10 §34.5 (owner decision 2026-11-16): source IDs a run on part of the source leaves out, kept in
    tests.json only (never a workbook tab). Each names a reason and its link to the scope ('none' after
    reading it). An ID a test traces to, or an RTM row holds, is a dependency, never out of scope."""
    errs = []
    if not isinstance(scope, list) or not all(isinstance(x, dict) for x in scope):
        sys.exit("ERROR: out_of_scope must be a list of {Source ID, Reason, Link to scope} (Ref 10 §34.5)")
    in_use = {rid for t in tests for rid in re.split(r"[,;\s]+", str(cell("Requirement Traceability",
                                                                         t.get("Requirement Traceability")))) if rid}
    rtm_ids = {str(r.get("Requirement ID")) for r in rtm}
    text = " ".join(str(cell(f, v)) for t in tests for f, v in t.items())        # every field of every test
    for i, x in enumerate(scope, 1):
        sid = str(x.get("Source ID") or "").strip()
        if not sid:
            errs.append(f"out_of_scope[{i}]: no 'Source ID'")
            continue
        if not str(x.get("Reason") or "").strip():
            errs.append(f"{sid}: no 'Reason' (which scope was requested)")
        link = str(x.get("Link to scope") or "").strip()
        if not link:
            errs.append(f"{sid}: no 'Link to scope' - read its section, then write 'none'")
        elif link.lower() != "none":
            errs.append(f"{sid}: 'Link to scope' is {link!r} - a link makes it a dependency: test the link, trace the "
                        f"test to {sid} and keep it in the RTM as 'dependency only: ...'")
        if sid in api_ops:
            # Review 2026-11-29: an API operation (map_source.py "api_operations") is matched as the validator reaches
            # it - case-sensitive, never inside a longer ID (GET:/pet is not part of GET:/pet/{petId}), and only
            # against traced IDs and RTM IDs: 'Login as admin' in a step does not name the operation 'login'.
            named = None
            part = re.compile(rf"(?<![A-Za-z0-9]){re.escape(sid)}(?![A-Za-z0-9_/{{])")
        else:
            named = re.search(rf"(?<![\w-]){re.escape(sid)}(?![\w])", text, re.I)
            # the validator's reach rule: UC001 is reached by UC001-AC01 and APP-UC001-R05, F-1 by F-1.2 (not F-10)
            part = re.compile(rf"(?<![A-Za-z0-9]){re.escape(sid)}(?![0-9])", re.I)
        parent = [u for u in in_use | rtm_ids if u != sid and part.search(u)]
        if named or parent:
            errs.append(f"{sid}: {'a test names it' if named else 'its part ' + sorted(parent)[0] + ' is traced or in the RTM'}"
                        f" - it is a dependency or in scope, not out of scope")
        if sid in in_use or sid in rtm_ids:
            errs.append(f"{sid}: a test or an RTM row uses it - it is a dependency, not out of scope: keep its RTM "
                        f"row (Coverage Note 'dependency only: ...') and take it out of out_of_scope")
    if errs:
        sys.exit("ERROR: out_of_scope (Ref 10 §34.5):\n  " + "\n  ".join(errs[:30]))


def check_tc(rows, tab):
    errs = []
    for i, r in enumerate(rows, 1):
        missing = [f for f in FIELDS if f not in r]
        if missing:
            errs.append(f"{tab} row {i} ({r.get('Test Case ID')}): missing {missing}")
    if errs:
        sys.exit("ERROR: test cases do not carry the Ref 04 Section 10 fields:\n  " + "\n  ".join(errs[:20]))
    # An empty step (a blank list item, '2. ' in a numbered string) would be counted by some readers and dropped
    # by others, so a `Step N:` reference would point at different steps (review 2026-11-30).
    empty = [str(r.get("Test Case ID")) for r in rows if (
        any(not STEP_NO.sub("", str(s)).strip() for s in r["Test Steps"]) if isinstance(r["Test Steps"], list)
        else any(STEP_NO.match(ln) and not STEP_NO.sub("", ln).strip() for ln in str(r["Test Steps"] or "").splitlines()))]
    if empty:
        sys.exit(f"ERROR: {tab}: an empty test step - remove it or write the action: {empty}")


def build_rtm(rtm, tcs, recs=()):
    """Test Case IDs lists every live test tracing the requirement, recommendations included (Ref 05 §13), but
    only a Detailed Test Case covers it: an Additional Edge Case's expected result is QA's, not the source's
    (2026-11-20 - counting them showed requirements tested only by recommendations as Covered)."""
    by_req = {}
    for t in list(tcs) + list(recs):
        if str(t.get("Status")).strip() == NA:
            continue
        for rid in re.split(r"[,;\s]+", str(cell("Requirement Traceability", t.get("Requirement Traceability")))):
            if rid:
                by_req.setdefault(rid, []).append(str(t["Test Case ID"]))
    detailed = {str(t["Test Case ID"]) for t in tcs if str(t.get("Status")).strip() != NA}
    out = []
    for r in rtm:
        r = dict(r)
        if "Test Case IDs" not in r:
            r["Test Case IDs"] = ", ".join(by_req.get(str(r.get("Requirement ID")), [])) or "—"
        linked = any(i in detailed for i in re.split(r"[,;\s]+", str(cell("Test Case IDs", r["Test Case IDs"]))))
        if not r.get("Coverage Status"):
            r["Coverage Status"] = "Covered" if linked else "Not Covered"
        out.append(r)
    return out


# SKILL.md V6.6: on an RA workbook the test-design tabs do not repeat what the RA
# tabs already hold (scenarios, E2E flows, relationships, risks, gaps, findings).
TABS_WITH_RA = {"TC Clarifications", "Test Statistics"}
TABS_WITHOUT_RA = ("Coverage Gaps", "Ambiguities")
QUESTION_TABS = {"Coverage Gaps", "Ambiguities", "TC Clarifications"}   # carry the BA Answer column
BA_ANSWER = "BA Answer"
COVERED = ("Covered",)


SHARED_PLACEHOLDER = re.compile(r"shared placeholders?\s*:\s*((?:\[[^\]\s]+\](?:\s*(?:,|and)\s*)?)+)", re.I)


def answers_checks(path, tests, rtm, tabs=None):
    """V6.7: once the BA has answered a finding, no test still flags it as a GAP and no
    requirement stays untested because of it."""
    answers = json.loads(Path(path).read_text(encoding="utf-8")).get("answers") or []
    answered = sorted({a["id"] for a in answers if a.get("id") and not a.get("pending")})
    if not answered:
        return
    idre = r"(?<![\w-])(" + "|".join(re.escape(i) for i in answered) + r")(?![\w-])"
    group = re.compile(r"\bgap\b\s*\(([^)]*)\)", re.I)                    # GAP (AMB-004, AMB-005): ...
    near = re.compile(r"\bgap\b\W{0,4}" + idre + "|" + idre + r"\W{0,4}\bgap\b", re.I)
    left, maybe = [], []
    for t in tests:
        if str(t.get("Status")).strip() == NA:          # a test that no longer applies is not re-checked
            continue
        er = str(t.get("Expected Result") or "")
        hits = {h for m in group.finditer(er) for h in re.findall(idre, m.group(1))}
        hits |= {m.group(1) or m.group(2) for m in near.finditer(er)}
        if hits:
            left.append(f"{t.get('Test Case ID')} ({', '.join(sorted(hits))})")
        elif re.search(r"\bgap\b", er, re.I) and re.search(idre, er):
            maybe.append(str(t.get("Test Case ID")))
    untested = [f"{r.get('Requirement ID')} ({m.group(1)})" for r in rtm
                if re.match(r"\s*(UNDEFINED|BLOCKED)\s*:", str(r.get("Coverage Note") or ""), re.I)
                for m in [re.search(idre, str(r.get("Coverage Note") or ""))] if m]
    # Ref 04 "GAP Flags" / Ref 11 (2026-11-29): a gap shared by every test is one finding that names its placeholder
    # with the marker "shared placeholder: [BASE_URL]"; once answered, no live test may still hold it. Other
    # bracketed values the finding only quotes ([ORDER_QTY], [API_KEY]) are not checked (review, round 3).
    rows = [row for rs in (tabs or {}).values() if isinstance(rs, list) for row in rs if isinstance(row, dict)]
    named = {}
    for a in answers:
        if a.get("id") in answered:
            own = [str(v) for row in rows if a["id"] in map(str, row.values()) for v in row.values()]
            for m in SHARED_PLACEHOLDER.finditer(" ".join(own + [str(a.get("question") or "")])):
                for ph in re.findall(r"\[[^\]\s]+\]", m.group(1)):
                    named.setdefault(ph, a["id"])
    held = [f"{t.get('Test Case ID')} ({ph}, {fid})" for t in tests if str(t.get("Status")).strip() != NA
            for ph, fid in sorted(named.items())
            if any(ph in str(cell(f, t.get(f))) for f in ("Preconditions", "Test Data", "Test Steps"))]
    if held:
        sys.exit("ERROR: the BA answered these findings (V6.7), and each names a placeholder that tests still hold - "
                 "replace it with the answer in every test (Ref 11): " + ", ".join(held[:20]))
    if maybe:
        print(f"WARNING: these Expected Results mention GAP and an answered finding - check that the answered one "
              f"is no longer flagged (write a GAP as 'GAP (<ID>): <unknown>'): {maybe[:20]}")
    if left or untested:
        sys.exit(f"ERROR: the BA answered these findings (V6.7), so the test cases must use the answers: "
                 + (f"{len(left)} Expected Result(s) still flag them as GAP: {left[:20]}. " if left else "")
                 + (f"{len(untested)} RTM row(s) still UNDEFINED / BLOCKED because of them: {untested[:20]}. "
                    if untested else "")
                 + "Write the answered expected result (or a test for the requirement), or, if the answer "
                   "does not settle it, keep the GAP and say so in the chat summary.")


def with_ra_checks(wb, rtm, tabs):
    extra = [t for t in tabs if t not in TABS_WITH_RA]
    if extra:
        sys.exit(f"ERROR: with an RA workbook the only extra tabs are {sorted(TABS_WITH_RA)} (SKILL.md V6.6) - "
                 f"got {extra}. Scenarios, E2E steps, relationships, risks and gaps are already RA tabs; put "
                 f"uncovered reasons in the RTM 'Coverage Note' and summaries in the chat reply.")
    no_note = [str(r.get("Requirement ID")) for r in rtm
               if str(r.get("Coverage Status")) not in COVERED and not str(r.get("Coverage Note") or "").strip()]
    if no_note:
        sys.exit(f"ERROR: RTM rows that are not fully Covered need a 'Coverage Note' saying what is not covered "
                 f"and why (SKILL.md V6.6): {no_note[:15]}{' ...' if len(no_note) > 15 else ''}")
    fill_readiness(wb, rtm)
    # An RA requirement with no test at all must say why none is designable (Ref 09 §1.3).
    unclassified = [str(r.get("Requirement ID")) for r in rtm
                    if str(r.get("Readiness (RA)")).upper() in READINESS and str(r.get("Coverage Status")) == "Not Covered"
                    and not NO_TEST_STATE.match(str(r.get("Coverage Note")))
                    # a dependency only recommendations test - checked already (Ref 10 §34.5)
                    and not re.match(r"\s*dependency only\s*:", str(r.get("Coverage Note") or ""), re.I)]
    if unclassified:
        sys.exit(f"ERROR: an RA requirement with no test case needs a Coverage Note starting with UNDEFINED:, "
                 f"BLOCKED: or N/A: (SKILL.md V6.3/V6.6). If a meaningful test can be designed around the unknown "
                 f"it is a GAP - write the test and name the finding in its Expected Result: "
                 f"{unclassified[:15]}{' ...' if len(unclassified) > 15 else ''}")


NO_TEST_STATE = re.compile(r"\s*(UNDEFINED|BLOCKED|N/A)\s*:", re.I)
READINESS = {"READY", "PARTIALLY READY", "NOT READY"}


def fill_readiness(wb, rtm):
    # Readiness and blocking findings come from the RA itself, so they are never retyped.
    if "Requirement Analysis" in wb.sheetnames:
        rows = list(wb["Requirement Analysis"].iter_rows(values_only=True))
        head = {str(h): i for i, h in enumerate(rows[0]) if h}
        if "Req ID" in head and "Readiness" in head:
            ra = {str(r[head["Req ID"]]): r for r in rows[1:] if r and r[head["Req ID"]]}
            for r in rtm:
                src = ra.get(str(r.get("Requirement ID")))
                if src is None:
                    continue
                r.setdefault("Readiness (RA)", src[head["Readiness"]])
                if "Blocking Findings" in head:
                    r.setdefault("Blocking Findings", src[head["Blocking Findings"]] or "")


LEAD = re.compile(r"\s*(Yes|No|Partial(?:ly)?|N/A|P[123] \([^)]*\))", re.I)


def bucket(field, value):
    """Count a candidate field by its verdict, not its rationale text
    ("Yes - stable UI" and "Yes - API check" are both Yes)."""
    text = str(value)
    if field in ("Priority Candidate", "Automation Candidate"):
        m = LEAD.match(text)
        if m:
            word = m.group(1)
            if field == "Automation Candidate" and word.upper() != "N/A":
                word = word.capitalize()
            return word
    return text


def statistics(tcs, recs, rtm=(), charters=(), ra_live=frozenset(), ra_removed=frozenset()):
    rows = [{"Measure": "Total Test Cases", "Value": len(tcs)},
            {"Measure": "Additional Edge Cases", "Value": len(recs)}]
    if charters:
        rows.append({"Measure": "Exploratory Charters", "Value": len(charters)})
    # Ref 05 §13: requirement coverage from the RTM, one decimal. Coverage % counts Covered only; Partially Covered
    # is its own % (owner decision 2026-11-30, ISTQB). Out-of-scope source IDs are not RTM rows, so are not counted;
    # `dependency only:` rows are left out of the counts and both % and reported as their own count (2026-11-30);
    # so are removed requirements (Ref 12): there is nothing left to cover (2026-12-30).
    if rtm:
        dep = [r for r in rtm if re.match(r"\s*dependency only\s*:", str(r.get("Coverage Note") or ""), re.I)]
        # With an RA its Removed mark decides; the note decides for a row the RA does not hold (or without an RA).
        rid = lambda r: str(r.get("Requirement ID")).strip()
        removed = [r for r in rtm if str(r.get("Coverage Status") or "").strip() == "Not Covered" and rid(r) not in ra_live
                   and (rid(r) in ra_removed or re.match(r"\s*N/A\s*:\s*removed", str(r.get("Coverage Note") or ""), re.I))]
        removed = [r for r in removed if r not in dep]
        own = [r for r in rtm if r not in dep and r not in removed]
        status = Counter(str(r.get("Coverage Status") or "").strip() for r in own)
        rows.append({"Measure": "Requirements in the RTM", "Value": len(rtm)})
        for k in ("Covered", "Partially Covered", "Not Covered"):
            rows.append({"Measure": f"Requirements: {k}", "Value": status.get(k, 0)})
        if dep:
            rows.append({"Measure": "Dependency-only rows (count)", "Value": len(dep)})
        if removed:
            rows.append({"Measure": "Removed requirements (count)", "Value": len(removed)})
        if own:
            rows.append({"Measure": "Requirement coverage (Covered, %)",
                         "Value": round(100 * status.get("Covered", 0) / len(own), 1)})
            rows.append({"Measure": "Requirements partially covered (%)",
                         "Value": round(100 * status.get("Partially Covered", 0) / len(own), 1)})
    na = sum(str(t.get("Status")).strip() == NA for t in tcs + recs)
    if na:
        rows.append({"Measure": "Not applicable in this version (Status N/A)", "Value": na})
    for field in ("Module", "Test Type", "Priority", "Priority Candidate", "Automation Candidate"):
        for k, v in sorted(Counter(bucket(field, t.get(field)) for t in tcs
                                   if str(t.get("Status")).strip() != NA).items()):
            rows.append({"Measure": f"{field}: {k}", "Value": v})
    return rows


CHECKLIST = ("lists", "permissions", "system-filled", "readiness")


def module_checklist(folder, parts):
    """Large inputs (Ref 10 §34.3, owner choice 2026-11-15): each fragment with test cases has a ticked line
    in work/progress.md - `- [x] <fragment name> | RTM rows: <n> | checked: lists, permissions,
    system-filled, readiness` - written when the module is finished. The RTM count must equal the
    fragment's own rtm rows, so the line is written from the fragment, not from memory; the four checks
    are the per-module rules that long runs drop (Ref 03 §7.11, Ref 03 permissions, Ref 04 §12.3a,
    Ref 09 §1.7)."""
    prog = next((p for p in (folder.parent / "progress.md", folder / "progress.md") if p.is_file()), None)
    need = [(f, part) for f, part in parts if part.get("test_cases") or part.get("recommended")]
    if not need:
        return
    if prog is None:
        sys.exit(f"ERROR: fragments need work/progress.md with one checklist line per module (Ref 10 §34.3): "
                 f"'- [x] <fragment> | RTM rows: <n> | checked: {', '.join(CHECKLIST)}' - none found next to {folder}")
    try:
        lines = prog.read_text(encoding="utf-8-sig").splitlines()    # a BOM from PowerShell is harmless
    except UnicodeDecodeError:
        sys.exit(f"ERROR: {prog} is not UTF-8 text - save it as UTF-8 (PowerShell 5.1: Out-File -Encoding utf8)")
    errs = []
    for f, part in need:
        line = next((l for l in reversed(lines) if re.match(rf"\s*-\s*\[[xX]\]\s*{re.escape(f.stem)}\s*\|", l)), None)
        if line is None:
            errs.append(f"{f.stem}: no ticked line '- [x] {f.stem} | ...'")
            continue
        m = re.search(r"RTM rows:\s*(\d+)", line)
        if not m or int(m.group(1)) != len(part.get("rtm") or []):
            errs.append(f"{f.stem}: 'RTM rows: {len(part.get('rtm') or [])}' (the fragment's rtm rows) - the line says "
                        f"{m.group(1) if m else 'nothing'}")
        done = re.search(r"checked:\s*(.*)", line)
        missing = [c for c in CHECKLIST if not done or c not in done.group(1).lower()]
        if missing:
            errs.append(f"{f.stem}: checks not ticked - {', '.join(missing)} (apply them to the module, then tick)")
    if errs:
        sys.exit(f"ERROR: {prog} does not confirm every module (Ref 10 §34.3):\n  " + "\n  ".join(errs))


def load(path):
    """One JSON file, or a folder of fragments (one per module, merged in name
    order: lists concatenated, tabs merged by name) - the large-BRD batch form."""
    if not path.is_dir():
        return json.loads(path.read_text(encoding="utf-8"))
    files = sorted(path.glob("*.json"))
    if not files:
        sys.exit(f"ERROR: no .json fragments in {path}")
    parts = [(f, json.loads(f.read_text(encoding="utf-8"))) for f in files]
    module_checklist(path, parts)
    data = {}
    for f, part in parts:
        for k, v in part.items():
            if isinstance(v, list):
                data.setdefault(k, []).extend(v)
            elif isinstance(v, dict):
                for name, rows in v.items():
                    data.setdefault(k, {}).setdefault(name, []).extend(rows)
            elif v is not None:
                data[k] = v
    return data


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("tests")
    ap.add_argument("out")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ra", help="the input Requirement Analysis workbook (copied, never modified)")
    g.add_argument("--no-ra", action="store_true", help="no RA workbook was an input")
    ap.add_argument("--source-ids", help="work/source_ids.json from map_source.py: prove every source ID reaches the RTM")
    ap.add_argument("--previous", help="the previous test-case workbook (Ref 12): an update keeps every test, "
                                       "sets removed ones N/A and writes the Test Change Log")
    ap.add_argument("--answers", help="work/answers.json from read_answers.py (V6.7): answered findings are no "
                                      "longer open in any test or RTM note")
    args = ap.parse_args()
    # Feedback 2026-11-22: the docs require --source-ids whenever map_source.py ran; its file sits in work/ next to
    # tests.json (or the fragments folder), so a build that leaves it out is refused instead of skipping the check.
    tests_path = Path(args.tests)
    near = [p / "source_ids.json" for p in ((tests_path, tests_path.parent) if tests_path.is_dir() else (tests_path.parent,))]
    found = next((p for p in near if p.is_file()), None)
    if found and not args.source_ids:
        sys.exit(f"ERROR: {found} exists (map_source.py ran) - add --source-ids with the source_ids.json of the source this "
                 f"run is built on ({found}, unless it is left from an earlier version) so every source ID is checked "
                 f"against the RTM (SKILL.md V6.5, Ref 10 §34.7)")

    data = load(Path(args.tests))
    tcs, recs = data.get("test_cases") or [], data.get("recommended") or []
    check_tc(tcs, "test_cases")
    check_tc(recs, "recommended")
    for r in recs:
        r["Main Test Scenario"] = REC_LABEL        # the source-separation label (Ref 05 S21.3), always
    out = Path(args.out)
    if args.ra:
        if out.resolve() == Path(args.ra).resolve():
            sys.exit("ERROR: the output path is the RA workbook itself - write a new file")
        wb = load_workbook(args.ra)
    else:
        wb = Workbook()
        wb.remove(wb.active)

    restored_ids = restore_from_ra(wb, tcs + recs) if args.previous and args.ra else set()
    if restored_ids:   # a live test that only lost the trace when the requirement was removed (tester 2026-11-17)
        live = {str(t.get("Test Case ID")): str(cell("Requirement Traceability", t.get("Requirement Traceability")))
                for t in tcs + recs if str(t.get("Status")).strip() != NA}
        lost_by_test = {}
        for row in previous_log(args.previous):
            tid, field = str(row.get("Test Case ID") or ""), str(row.get("Field") or "")
            before, after = str(row.get("Before") or ""), str(row.get("After") or "")
            lost = [i for i in sorted(restored_ids) if re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", before)
                    and not re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", after)]
            if field == "Requirement Traceability" and tid in live and lost:
                lost_by_test.setdefault(tid, set()).update(
                    i for i in lost if not re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", live[tid]))
        for tid in sorted(lost_by_test):
            if lost_by_test[tid]:
                print(f"WARN  {tid} lost the trace to {', '.join(sorted(lost_by_test[tid]))} when it was removed; the RA "
                      f"marks it Restored - add it back to the traceability if the test covers it again (Ref 12)")
    if args.ra:   # a live test may not trace a requirement the RA marks Removed (it would show as covered)
        _, removed_ids = ra_version_marks(wb)
        live_on_removed = [f"{t.get('Test Case ID')} -> {', '.join(sorted(set(re.split(r'[,;\s]+', str(cell('Requirement Traceability', t.get('Requirement Traceability'))))) & removed_ids))}"
                           for t in tcs + recs if str(t.get("Status")).strip() != NA
                           and set(re.split(r"[,;\s]+", str(cell("Requirement Traceability", t.get("Requirement Traceability"))))) & removed_ids]
        if live_on_removed:
            sys.exit("ERROR: these live tests trace a requirement the RA marks Removed (Ref 12): set the test N/A, or drop "
                     "the removed ID from its traceability:\n  " + "\n  ".join(live_on_removed[:20]))
    log = change_log(previous_rows(args.previous), [("Detailed Test Cases", tcs), (REC_TAB, recs)]) \
        if args.previous else None
    charters = data.get("charters") or []
    if args.previous:
        log += charter_log(previous_charters(args.previous), charters)
    tc_cols = FIELDS + ([NA_REASON] if args.previous else [])
    if args.previous:   # the log accumulates: earlier updates first, then this one, dated (B1)
        from datetime import date
        today = date.today().isoformat()
        log = previous_log(args.previous) + [dict(zip(LOG_COLS, (today,) + x)) for x in log]
    write_tab(wb, "Detailed Test Cases", tc_cols, tcs, WIDTH)
    if recs:
        write_tab(wb, REC_TAB, tc_cols, recs, WIDTH)
        # Ref 05 §21.4.1: a rationale without its kind (or an earlier workbook's 'Not Explicitly Defined in Source')
        # is a Business decision - the kind that asks the BA before a defect is filed
        odd = [f"{r.get('Recommendation ID')}: {r.get('Source Status')!r}" for r in data.get("rationale") or []
               if str(r.get("Source Status") or "").strip() not in SOURCE_STATUS + ("", "Not Explicitly Defined in Source")]
        if odd:
            sys.exit(f"ERROR: Source Status must be {' or '.join(SOURCE_STATUS)} (Ref 05 §21.4.1): {odd[:10]}")
        rat = [dict(r, **{"Source Status": r.get("Source Status") if str(r.get("Source Status") or "").strip()
                          in SOURCE_STATUS else "Business decision"}) for r in data.get("rationale") or []]
        write_tab(wb, RAT_TAB, columns(rat, RAT_CORE), rat, {"Reason for Recommendation": 50, "Potential Risk": 40})
    if charters:   # exploratory testing for behavior no test can state an expected result for (Ref 05 §21.9)
        charters = [{k: v for k, v in c.items() if k != "Change Reason"} for c in charters]   # it is in the log
        write_tab(wb, CHARTER_TAB, columns(charters, CHARTER_CORE), charters, {"Charter": 70, "Requirement Traceability": 24})
    rtm = build_rtm(data.get("rtm") or [], tcs, recs)
    for r in rtm:   # a requirement the RA marks Restored loses its "N/A: removed" note (Ref 12)
        if str(r.get("Requirement ID")) in restored_ids and re.match(r"\s*N/A\s*:", str(r.get("Coverage Note") or "")):
            r.pop("Coverage Note", None)
            print(f"INFO  {r.get('Requirement ID')}: dropped its 'N/A: removed' note (the RA marks it Restored); if no "
                  f"test covers it yet, write an UNDEFINED: or BLOCKED: note instead (Ref 12)")
    ra_live, removed_now = set(), set()
    if args.ra and "Requirement Analysis" in wb.sheetnames:   # brought back, but only the Removed mark was cleared
        _, removed_now = ra_version_marks(wb)
        ra_ids = {str(x[0]).strip() for x in wb["Requirement Analysis"].iter_rows(min_row=2, max_col=1, values_only=True)
                  if x and x[0]}
        ra_live = ra_ids - removed_now
        for r in rtm:
            rid = str(r.get("Requirement ID")).strip()
            if rid in ra_live and re.match(r"\s*N/A\s*:\s*removed", str(r.get("Coverage Note") or ""), re.I):
                print(f"WARN  {rid}: the RTM says it was removed, but the RA holds it as a live requirement - its tests stay "
                      f"N/A. If the behavior came back, mark it Restored in the RA (Ref 12); otherwise correct the note")
    api_ops = set()
    if args.source_ids and Path(args.source_ids).is_file():
        src = json.loads(Path(args.source_ids).read_text(encoding="utf-8"))
        api_ops = set(src.get("api_operations") or []) if isinstance(src, dict) else set()
    scope_checks(data.get("out_of_scope") or [], tcs + recs, rtm, api_ops)
    # A dependency only recommendations test (an integration failure, Ref 03 §9) is Not Covered: an Additional
    # Edge Case never covers (Ref 05 §13). Nothing at all testing it is an UNDEFINED / BLOCKED row, not this note.
    rec_ids = {str(t["Test Case ID"]) for t in recs}
    listed = lambda r: [i for i in re.split(r"[,;\s]+", str(cell("Test Case IDs", r.get("Test Case IDs")))) if i not in ("", "—", "-")]
    dep = [str(r.get("Requirement ID")) for r in rtm if re.match(r"\s*dependency only\s*:", str(r.get("Coverage Note") or ""), re.I)
           and not (r.get("Coverage Status") == "Partially Covered"
                    or (r.get("Coverage Status") == "Not Covered" and listed(r) and set(listed(r)) <= rec_ids))]
    if dep:
        sys.exit(f"ERROR: a 'dependency only:' RTM row is Partially Covered, or Not Covered when only recommendations "
                 f"test it (Ref 10 §34.5): {dep[:15]}")
    if args.answers:
        answers_checks(args.answers, tcs + recs, rtm, data.get("tabs"))
    if args.ra:
        with_ra_checks(wb, rtm, data.get("tabs") or {})
    else:
        missing = [t for t in TABS_WITHOUT_RA if t not in (data.get("tabs") or {})]
        if missing:
            sys.exit(f"ERROR: without an RA the gaps and ambiguities are tabs of the workbook (SKILL.md V6.4): "
                     f"add {missing} under 'tabs' - an empty list means reviewed, none found.")
    core = RTM_CORE + (["Readiness (RA)", "Blocking Findings", "Coverage Note"] if args.ra else [])
    core = [c for c in core if c in RTM_CORE or any(c in r for r in rtm)]
    write_tab(wb, "RTM", columns(rtm, core), rtm, {"Requirement Description": 50, "Test Case IDs": 34, "Coverage Note": 50})
    for name, rows in (data.get("tabs") or {}).items():
        if not rows and not args.ra and name in TABS_WITHOUT_RA:
            rows = [{"Note": f"No {name.lower()} identified after review."}]   # the review stays visible
        if rows:
            cols = columns(rows, [])
            if name in QUESTION_TABS:      # empty at first; the team types the BA's answers here (SKILL.md)
                cols = [c for c in cols if c != BA_ANSWER] + [BA_ANSWER]
            write_tab(wb, name, cols, rows, {BA_ANSWER: 50})
    if log is not None:
        write_tab(wb, "Test Change Log", LOG_COLS, log, {"Before": 50, "After": 50, "Reason": 40})
    if data.get("statistics", True) and "Test Statistics" not in (data.get("tabs") or {}):
        write_tab(wb, "Test Statistics", ["Measure", "Value"], statistics(tcs, recs, rtm, charters, ra_live, removed_now), {"Measure": 40, "Value": 12})
    wb.save(out)
    print(f"Wrote {out}: {len(tcs)} test cases, {len(recs)} additional edge cases, {len(charters)} charters, {len(rtm)} RTM rows, "
          f"tabs: {', '.join(wb.sheetnames)}")

    validator = Path(__file__).with_name("validate_output.py")
    cmd = [sys.executable, str(validator), str(out)] + (["--ra", args.ra] if args.ra else ["--no-ra"])
    if args.source_ids:
        cmd += ["--source-ids", args.source_ids]
        if data.get("out_of_scope"):      # handed over in a temporary file: the list never enters the workbook
            import tempfile
            tmp = Path(tempfile.mkdtemp(), "out_of_scope.json")
            tmp.write_text(json.dumps(data["out_of_scope"]), encoding="utf-8")
            cmd += ["--out-of-scope", str(tmp)]
    if args.previous:
        cmd += ["--update"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n--- validate_output.py ---")
    print(res.stdout.strip())
    if res.stderr.strip():
        print(res.stderr.strip())
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()
