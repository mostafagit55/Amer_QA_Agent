#!/usr/bin/env python3
"""
Validate a QA Requirements Analysis Package before rendering the workbook.

Usage:
  python validate_package.py PACKAGE(.json|dir) [--source-ids ids.json] [--write-merged out.json]

Exit code 0 = no errors (warnings may exist), 1 = errors found.

Errors (must fix before delivery):
  E1  missing top-level collections or meta.project_name
  E2  required field empty
  E3  value outside controlled vocabulary
  E4  duplicate IDs
  E5  reference to a requirement / finding that does not exist
  E6  AC or Business Rule missing from the Requirement Analysis inventory
  E7  flagged status (Ambiguous/Conflict/Gap/Undefined/Blocked) with no finding
  E8  requirement that is not Not Testable and is covered by no scenario
  E9  source ID harvested from the documents but absent from the package
  E10 section with content but no source IDs that no row traces to (source_section)
      and that is not listed in meta.non_testable_sections
  E11 Testable / Partially Testable requirement in no Test Design Context, a
      requirement in two contexts, or a context for an unknown requirement
  E12 readiness inconsistent with status, testability or findings
  E13 finding and requirement disagree: a finding lists a requirement as affected
      but the requirement does not reference it, or a Conflict finding affects a
      requirement whose status is not Conflict
  E14 confidence rule broken: Explicit must be High; Derived + Low needs a finding
  E15 empty tab collection without a reason in meta.empty_tab_reasons
  E16 a sentence of an ID's defining text (structure.json "statements") that is in
      no row's original_text and not excused in meta.uncovered_statements
  E17 an embedded image (structure.json "images") not recorded, with its content,
      in meta.images_reviewed
  E18 requirement status that does not match the types of its blocking findings
      (override by recording a reason in meta.status_overrides[req_id])
  E19 scenario / E2E step status that does not match the readiness of the
      requirements it covers (override in meta.scenario_status_overrides[id])
  E20 meta.document_control missing (version / date / author / approval / status of
      the source document, and the finding raised when they are absent)
  E21 a file embedded in the source (structure.json "embedded") not opened and
      recorded in meta.embedded_objects_reviewed
  E22 meta.analysis_passes entries that are not {check, what_compared, findings}
  E23 an AC row (user_stories) or rule row (business_rules) whose status,
      finding_refs or basis differ from its own row in requirements - the two
      copies would show the same item two ways in the workbook
  E24 risk_level that does not follow Likelihood x Impact (method-views.md §8)
  E25 meta.assumptions_reviewed missing, or an entry that names no existing
      finding - every point the analysis settled itself must surface as a finding
  E26 a PDF page with a table (structure.json "table_pages") not viewed and
      recorded in meta.images_reviewed - the text layer scrambles table columns
  E27 a Closed finding still listed in a requirement's blocking_findings or a
      Test Design Context's open_findings
  E28 a finding with a BA answer (ba_answer, not pending) and no
      meta.answers_applied entry, still Open without a note saying why, or an
      answers_applied entry that names no finding, repeats one, or whose
      outcome (Closed / Open) differs from the finding's status
  E29 a permission, workflow or dependency row still flagged (Undefined, Gap,
      ..., or a permission with access Undefined) although every finding it
      cites is Closed
  E30 new source version: a requirement's version_change and
      meta.version_update.changes disagree (a Removed row whose removed_in is
      an earlier version, a BA answer or a KA- decision is not listed), a Changed row has no
      previous_statement (or the same text), a Removed row has no removed_in
      (unless listed as Removed in this version's changes),
      is not Not Testable, or is still in a scenario, context, E2E step or
      permission / workflow / dependency row
  E31 with --previous <previous package>: a previous requirement is missing, a
      new one is not Added, an old one is marked Added, a statement changed
      without Changed / Removed, previous_statement is not the previous text,
      a row Removed before lost its mark (other than Restored) or changed its
      removed_in, a row newly Removed has a removed_in other than this version,
      or a row is Restored that was not Removed before
  E32 a Partially Testable / Not Testable requirement with no testability_note,
      or an Ambiguity / Conflict finding with no interpretations
Warnings (review, fix if real):
  W1  finding not referenced by any item
  W3  affected item that is not a known ID
  W4  scenario with Basis=Recommended covering an explicit requirement only
  W5  discriminating field holds a single value across many rows (re-assess, or
      justify in meta.uniform_field_justifications)
  W6  READY requirement carrying an open High finding as a concern (review)
  W7  mandatory data-dictionary column that no row anywhere in the package names
      (run the unused-field pass, or excuse it in meta.unreferenced_fields)
  W8  Test Design Context condition that carries a conflict or open question
      instead of naming it in open_findings
  W9  almost every requirement claims basis Explicit - rows that add scope or a
      condition the sentence does not state are Derived
  W10 scenario citing a finding that none of its requirements reference and that
      is not scope-level
  W11 an entry of meta.reviewed_warnings that matches no current warning
  W12 a Closed finding whose BA answer is not an answer yet ("TBD", "?")
  W13 a large share of AC rows start with a source section label (Precondition:,
      Exception:, NFR:, Logging:, Screen field:, ...) - the document was split
      line by line instead of one behavior per row (method-decompose.md §1.1)
A warning reviewed and kept on purpose is recorded in meta.reviewed_warnings
[{warning: "W6", item: "<row ID or column named in the message>", reason}] and
is no longer printed.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from package_io import (DISCRIMINATING_FIELDS, ENUMS, FLAGGED_STATUSES,  # noqa: E402
                        ID_FIELDS, LIST_FIELDS, REQUIRED_FIELDS, TAB_KEYS, TDC_FIELDS,
                        as_list, derive_requirement_status, derive_risk_level,
                        derive_scenario_status, load_package)
from read_answers import PENDING  # noqa: E402  (same rule as the reader: "TBD" is not an answer)


def split_refs(value):
    """A source_ref may name several IDs: "UC001, BR-04; BR-05"."""
    return [t.strip() for t in re.split(r"[,;]", str(value or "")) if t.strip()]


def main():
    # Windows consoles default to a legacy code page that cannot print Arabic IDs/titles.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--source-ids", default=None, help="work/source_ids.json from map_source.py")
    ap.add_argument("--structure", default=None, help="work/structure.json from map_source.py")
    ap.add_argument("--previous", default=None,
                    help="the previous version's Analysis Package (new source version, references/new-version.md)")
    ap.add_argument("--write-merged", default=None,
                    help="Write the (merged) package to this JSON file")
    args = ap.parse_args()

    try:
        pkg = load_package(args.package)
    except (OSError, ValueError) as e:          # missing file, unreadable, not JSON: a message, not a traceback
        sys.exit(f"ERROR: cannot read the package {args.package}: {e}")
    errors, warnings = [], []

    def err(code, msg):
        errors.append(f"{code}  {msg}")

    def warn(code, msg):
        warnings.append(f"{code}  {msg}")

    # E1 ------------------------------------------------------------------
    if not isinstance(pkg.get("meta"), dict) or not pkg["meta"].get("project_name"):
        err("E1", "meta.project_name is missing")
    for key in TAB_KEYS:
        if key not in pkg:
            err("E1", f"collection '{key}' is missing (use [] if genuinely empty)")
            pkg[key] = []
        elif not isinstance(pkg[key], list):
            err("E1", f"collection '{key}' must be a list")
            pkg[key] = []
        elif not pkg[key]:
            reasons = (pkg.get("meta") or {}).get("empty_tab_reasons") or {}
            if not str(reasons.get(key, "")).strip():
                err("E15", f"collection '{key}' is empty - add meta.empty_tab_reasons['{key}'] "
                           f"saying what was looked for and why nothing qualified")
    pkg.setdefault("test_design_context", [])

    # A scenario whose every requirement was removed keeps its row and ID: status Removed, no covered requirement,
    # and a description that names a requirement removed with it (references/new-version.md step 2).
    removed_now = [str(r.get("req_id")) for r in pkg["requirements"] if r.get("version_change") == "Removed"]

    def removed_scenario(s):
        return s.get("status") == "Removed" and not as_list(s.get("covered_req_ids")) and any(
            re.search(rf"(?<![\w-]){re.escape(x)}(?![\w-])", str(s.get("description") or "")) for x in removed_now)

    # E2 / E3 ---------------------------------------------------------------
    for key in TAB_KEYS + ["existing_test_cases", "test_design_context"]:
        for i, row in enumerate(pkg.get(key) or []):
            label = row.get(ID_FIELDS.get(key, ""), None) or f"row {i + 1}"
            for f in REQUIRED_FIELDS.get(key, []):
                v = row.get(f)
                if v is None or v == "" or v == []:
                    if key == "test_scenarios" and f == "covered_req_ids":
                        if removed_scenario(row):
                            continue
                        err("E2", f"{key}[{label}].{f} is empty - if everything it covered was removed, set status "
                                  f"Removed and name the removed requirement in its description")
                        continue
                    err("E2", f"{key}[{label}].{f} is empty")
            for (coll, f), allowed in ENUMS.items():
                if coll != key or f not in row or row[f] in (None, ""):
                    continue
                if row[f] not in allowed:
                    err("E3", f"{key}[{label}].{f} = '{row[f]}' not in {sorted(allowed)}")

    # E4 --------------------------------------------------------------------
    for key, idf in ID_FIELDS.items():
        counts = Counter(r.get(idf) for r in pkg.get(key, []) if r.get(idf))
        for v, c in counts.items():
            if c > 1:
                err("E4", f"{key}: duplicate {idf} '{v}' ({c}x)")
    steps = Counter((r.get("flow_id"), str(r.get("step_no"))) for r in pkg.get("e2e_flows", []))
    for (fid, s), c in steps.items():
        if c > 1:
            err("E4", f"e2e_flows: duplicate step {fid}/{s}")

    # Reference sets ----------------------------------------------------------
    req_ids = {r.get("req_id") for r in pkg["requirements"] if r.get("req_id")}
    finding_ids = ({r.get("gap_id") for r in pkg["coverage_gaps"]} |
                   {r.get("amb_id") for r in pkg["ambiguities"]}) - {None}
    story_ids = {r.get("story_id") for r in pkg["user_stories"] if r.get("story_id")}
    scenario_ids = {r.get("scenario_id") for r in pkg["test_scenarios"]}
    tc_ids = {r.get("tc_id") for r in pkg.get("existing_test_cases") or [] if r.get("tc_id")}
    known_ids = req_ids | finding_ids | story_ids | scenario_ids | tc_ids
    for key, idf in ID_FIELDS.items():            # every collection's IDs (DEP-, E2E-, WF-, REL-, RSK-, TDC-)
        known_ids |= {r.get(idf) for r in pkg.get(key) or [] if r.get(idf)}
    for key, idf in (("e2e_flows", "flow_id"), ("workflows", "workflow_id")):   # IDs repeated per step/state
        known_ids |= {r.get(idf) for r in pkg.get(key) or [] if r.get(idf)}
    module_names = {m.get("module") for m in pkg.get("modules") or [] if m.get("module")}
    known_ids |= module_names | {"All modules"}   # scope-level findings name modules

    req_ref_fields = {"related_req_ids", "linked_rules", "linked_acs", "overlaps_with",
                      "covered_req_ids", "req_refs", "mapped_req_ids", "req_ids"}

    # E5 --------------------------------------------------------------------
    referenced_findings = set()
    for key in TAB_KEYS + ["existing_test_cases", "test_design_context"]:
        for i, row in enumerate(pkg.get(key) or []):
            label = row.get(ID_FIELDS.get(key, ""), None) or f"row {i + 1}"
            for f in row:
                if f not in LIST_FIELDS:
                    continue
                vals = as_list(row[f])
                if f in ("finding_refs", "blocking_findings", "open_findings"):
                    for v in vals:
                        referenced_findings.add(v)
                        if v not in finding_ids:
                            err("E5", f"{key}[{label}].{f} -> '{v}' does not exist")
                elif f in req_ref_fields:
                    for v in vals:
                        if v not in req_ids:
                            err("E5", f"{key}[{label}].{f} -> '{v}' is not a Req ID")
                elif f == "affected_items":
                    for v in vals:
                        if v not in known_ids:
                            warn("W3", f"{key}[{label}].affected_items -> '{v}' is not a known ID")

    # E6 --------------------------------------------------------------------
    for r in pkg["user_stories"]:
        if r.get("ac_id") and r["ac_id"] not in req_ids:
            err("E6", f"AC '{r['ac_id']}' is not in the Requirement Analysis inventory")
    for r in pkg["business_rules"]:
        if r.get("rule_id") and r["rule_id"] not in req_ids:
            err("E6", f"Rule '{r['rule_id']}' is not in the Requirement Analysis inventory")

    # E7 --------------------------------------------------------------------
    for key in ("requirements", "user_stories", "business_rules", "permissions",
                "workflows", "dependencies", "test_scenarios", "e2e_flows"):
        for i, row in enumerate(pkg[key]):
            status = row.get("status")
            flagged = status in FLAGGED_STATUSES or status in {"Partially Blocked", "Blocked"}
            if key == "permissions" and row.get("access") == "Undefined":
                flagged = True
            if flagged and not as_list(row.get("finding_refs")):
                label = row.get(ID_FIELDS.get(key, ""), None) or f"row {i + 1}"
                err("E7", f"{key}[{label}] is '{status}' but has no finding_refs")

    # E23 - AC / rule rows must agree with their requirements row -----------
    req_rows = {r.get("req_id"): r for r in pkg["requirements"] if r.get("req_id")}
    for key, idf, text in (("user_stories", "ac_id", "acceptance_criterion"), ("business_rules", "rule_id", "statement")):
        for row in pkg[key]:
            req = req_rows.get(row.get(idf))
            if req and row.get(text) and req.get("statement") and row.get(text) != req.get("statement"):
                err("E23", f"{key}[{row.get(idf)}].{text} differs from requirements[{row.get(idf)}].statement - "
                           f"an answer that changes the text changes both")
    for key, idf, fields in (("user_stories", "ac_id", ("status", "finding_refs")),
                             ("business_rules", "rule_id", ("status", "finding_refs", "basis"))):
        for row in pkg[key]:
            req = req_rows.get(row.get(idf))
            if not req:
                continue  # missing row is E6
            for f in fields:
                a, b = row.get(f), req.get(f)
                if f == "finding_refs":
                    a, b = sorted(set(as_list(a))), sorted(set(as_list(b)))
                if a != b:
                    err("E23", f"{key}[{row.get(idf)}].{f} = {a!r} but requirements[{row.get(idf)}].{f} = "
                               f"{b!r} - both rows describe the same item and must match")

    # E8 --------------------------------------------------------------------
    covered = set()
    for s in pkg["test_scenarios"]:
        covered.update(as_list(s.get("covered_req_ids")))
    for r in pkg["requirements"]:
        if r.get("testability") == "Not Testable":
            continue
        if r.get("req_id") not in covered:
            err("E8", f"requirement '{r.get('req_id')}' is not covered by any test scenario")

    # E9 --------------------------------------------------------------------
    if args.source_ids:
        src = json.loads(Path(args.source_ids).read_text(encoding="utf-8"))
        harvested = src["ids"] if isinstance(src, dict) else src
        present = set()
        for key in ("requirements", "user_stories", "business_rules"):
            for row in pkg[key]:
                for f in ("req_id", "story_id", "ac_id", "rule_id", "source_ref"):
                    v = row.get(f)
                    if v:
                        present.update(t.strip() for t in str(v).replace(";", ",").split(","))
        # An AC id like X-US-03-AC01 also proves X-US-03 is present.
        for v in list(present):
            if "-AC" in v:
                present.add(v.split("-AC")[0])
        missing = [i for i in harvested if i not in present]
        for m in missing:
            err("E9", f"source ID '{m}' was found in the documents but is missing from the package")

    # E10 -------------------------------------------------------------------
    if args.structure:
        struct = json.loads(Path(args.structure).read_text(encoding="utf-8"))
        traced = set()
        for key in TAB_KEYS:
            for row in pkg[key]:
                traced.update(as_list(row.get("source_section")))
        exempt = {str(x.get("section") if isinstance(x, dict) else x)
                  for x in (pkg.get("meta") or {}).get("non_testable_sections", [])}
        for s in struct["sections"]:
            if s["ids_found"] or s["chars"] <= 200:
                continue  # ID-bearing sections are reconciled by E9; tiny ones are headings
            sid = s["section_id"]
            if sid not in traced and sid not in exempt:
                err("E10", f"section {sid} '{s['title'][:50]}' ({s['chars']} chars, no IDs) "
                           f"is not traced by any row's source_section nor listed in meta.non_testable_sections")

    # E16 / E17 -------------------------------------------------------------
    if args.structure:
        norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[*`]+", "", str(s or ""))).strip()
        meta = pkg.get("meta") or {}
        # every sentence of an ID's defining text must reach the original_text of a row from that ID
        texts_by_source = {}
        for key in ("requirements", "user_stories", "business_rules"):
            for row in pkg[key]:
                keys = {row.get("req_id"), row.get("rule_id"), row.get("story_id"), *split_refs(row.get("source_ref"))}
                rid = row.get("req_id") or row.get("ac_id") or ""
                if "-AC" in rid:
                    keys.add(rid.split("-AC")[0])
                for k in keys - {None}:
                    texts_by_source.setdefault(k, []).append(norm(row.get("original_text")))
        excused = {}
        for u in meta.get("uncovered_statements") or []:
            excused.setdefault(u.get("source_ref"), []).append(norm(u.get("text")))
        for sid, sentences in (struct.get("statements") or {}).items():
            pool = texts_by_source.get(sid, []) + excused.get(sid, [])
            for s in sentences:
                ns = norm(s)
                if len(ns) < 8:
                    continue
                if not any(ns in t for t in pool):
                    err("E16", f"{sid}: sentence not in the original_text of any row derived from it, nor in "
                               f"meta.uncovered_statements: '{ns[:70]}'")
        # every embedded image must be viewed and recorded
        reviewed = {str(x.get("image_id")) for x in meta.get("images_reviewed") or [] if str(x.get("content", "")).strip()}
        for im in struct.get("images") or []:
            if im["image_id"] not in reviewed:
                err("E17", f"image {im['image_id']} ({im['member']}, {im.get('width', '?')}x{im.get('height', '?')}) "
                           f"has not been recorded in meta.images_reviewed - view it and record what it contains")
        for pg in struct.get("table_pages") or []:
            if pg["image_id"] not in reviewed:
                err("E26", f"PDF page {pg['page']} of {pg['source']} holds a table ({pg['file']}) and has not been "
                           f"recorded in meta.images_reviewed - read the table from the page image, not from the "
                           f"text layer, which misaligns its columns")

        # E21 - embedded files ---------------------------------------------
        reviewed_obj = {str(x.get("object_id")) for x in meta.get("embedded_objects_reviewed") or []
                        if isinstance(x, dict) and str(x.get("content", "")).strip()}
        for ob in struct.get("embedded") or []:
            if ob["object_id"] not in reviewed_obj:
                sheets = ", ".join(f"{s['name']} ({s['rows']}x{s['cols']})" for s in ob.get("sheets", []))
                err("E21", f"embedded file {ob['object_id']} ({Path(ob['member']).name}"
                           f"{', ' + sheets if sheets else ''}) has not been recorded in "
                           f"meta.embedded_objects_reviewed - open it and record what it holds; "
                           f"embedded workbooks often carry the only field, lookup or routing data there is")

        # W7 - mandatory columns nobody analysed ----------------------------
        pkg_blob = json.dumps(pkg, ensure_ascii=False).lower()
        excused = {str(x) for x in as_list(meta.get("unreferenced_fields"))}
        for f in struct.get("fields") or []:
            label = f"{f['table']}.{f['column']}"
            if not f.get("required") or label in excused or f["column"] in excused:
                continue
            # whole-name match: a short column such as "ID" must not count as found inside "Period_ID"
            if not re.search(r"(?<![\w])" + re.escape(f["column"].lower()) + r"(?![\w])", pkg_blob):
                warn("W7", f"mandatory column {label} is named nowhere in the package - either it drives "
                           f"a requirement, or its absence from every rule is itself a finding; excuse it "
                           f"in meta.unreferenced_fields once checked")

    # E20 - document control -------------------------------------------------
    dc = (pkg.get("meta") or {}).get("document_control")
    if not isinstance(dc, dict) or not str(dc.get("notes", "")).strip():
        err("E20", "meta.document_control is missing - record the source document's version, date, author, "
                   "approval and status (and raise a finding when they are absent), with a 'notes' line "
                   "saying what was found")

    # E18 / E19 - derived statuses -------------------------------------------
    findings_by_id = {f.get("gap_id") or f.get("amb_id"): f
                      for f in pkg["coverage_gaps"] + pkg["ambiguities"]}
    st_over = (pkg.get("meta") or {}).get("status_overrides") or {}
    for r in pkg["requirements"]:
        want = derive_requirement_status(as_list(r.get("blocking_findings")), findings_by_id)
        if r.get("status") != want and not str(st_over.get(r.get("req_id"), "")).strip():
            err("E18", f"{r.get('req_id')}: status '{r.get('status')}' but its blocking findings imply "
                       f"'{want}' - a finding's type sets the status of the rows it blocks; record a reason "
                       f"in meta.status_overrides['{r.get('req_id')}'] to keep a different value")

    sc_over = (pkg.get("meta") or {}).get("scenario_status_overrides") or {}
    readiness = {r.get("req_id"): r.get("readiness") for r in pkg["requirements"]}
    for s in pkg["test_scenarios"]:
        if s.get("status") == "Removed":
            if as_list(s.get("covered_req_ids")):
                err("E19", f"scenario '{s.get('scenario_id')}' is Removed but still covers {as_list(s.get('covered_req_ids'))} "
                           f"- take the mark off (status and description), or take the requirements out")
            continue
        if re.match(r"\s*Removed with\b", str(s.get("description") or "")):
            err("E19", f"scenario '{s.get('scenario_id')}' is live but its description still says 'Removed with ...' - "
                       f"take those words off")
        want = derive_scenario_status([readiness.get(x) for x in as_list(s.get("covered_req_ids"))])
        sid = s.get("scenario_id")
        if s.get("status") != want and not str(sc_over.get(sid, "")).strip():
            err("E19", f"scenario '{sid}': status '{s.get('status')}' but the requirements it covers imply "
                       f"'{want}' - record a reason in meta.scenario_status_overrides['{sid}'] to keep a "
                       f"different value")
    steps = {}
    for e in pkg["e2e_flows"]:
        steps.setdefault((e.get("flow_id"), e.get("step_no")), e)
    for (fid, no), e in steps.items():
        refs = as_list(e.get("req_refs"))
        if not refs:
            continue
        want = derive_scenario_status([readiness.get(x) for x in refs])
        key = f"{fid}#{no}"
        if e.get("status") != want and not str(sc_over.get(key, "")).strip():
            err("E19", f"E2E step {key}: status '{e.get('status')}' but its requirements imply '{want}' - "
                       f"record a reason in meta.scenario_status_overrides['{key}'] to keep a different value")

    # W10 - scenario findings that trace to nothing --------------------------
    module_names_all = {m.get("module") for m in pkg.get("modules") or [] if m.get("module")}
    scope_ids = {f.get("gap_id") or f.get("amb_id") for f in pkg["coverage_gaps"] + pkg["ambiguities"]
                 if as_list(f.get("affected_items"))
                 and all(x in module_names_all | {"All modules"} for x in as_list(f.get("affected_items")))}
    ref_by_req = {r.get("req_id"): set(as_list(r.get("finding_refs"))) for r in pkg["requirements"]}
    for s in pkg["test_scenarios"]:
        if s.get("status") == "Removed":
            continue                            # its findings stay as history
        own = set().union(*[ref_by_req.get(x, set()) for x in as_list(s.get("covered_req_ids"))] or [set()])
        for fid in set(as_list(s.get("finding_refs"))) - own - scope_ids:
            warn("W10", f"scenario '{s.get('scenario_id')}' cites {fid}, which no requirement it covers "
                        f"references - either the requirement should reference it, or the finding is "
                        f"scope-level and should name its modules in affected_items")

    # E24 - risk level follows the matrix -----------------------------------
    for r in pkg["risks"]:
        want = derive_risk_level(r.get("likelihood"), r.get("impact"))
        if r.get("risk_level") and r.get("risk_level") != want:
            err("E24", f"risk {r.get('risk_id')}: {r.get('likelihood')} x {r.get('impact')} gives '{want}', "
                       f"not '{r.get('risk_level')}'")

    # E25 - points the analysis settled itself are findings ------------------
    reviewed_a = (pkg.get("meta") or {}).get("assumptions_reviewed")
    if not isinstance(reviewed_a, list):
        err("E25", "meta.assumptions_reviewed is missing - list every point you settled while writing rows "
                   "(an actor not in the source's user list, a merged list split into values, a completion or "
                   "terminal condition, a default, one of two readings) with the finding that asks about it; "
                   "use [] only when you settled nothing")
    else:
        for i, a in enumerate(reviewed_a, 1):
            if not isinstance(a, dict) or not str(a.get("decision", "")).strip():
                err("E25", f"meta.assumptions_reviewed[{i}] must be an object with 'decision' and 'finding'")
            elif a.get("finding") not in finding_ids:
                err("E25", f"meta.assumptions_reviewed[{i}] '{str(a.get('decision'))[:50]}' names finding "
                           f"'{a.get('finding')}', which does not exist - a settled point must be raised as a finding")

    # E22 - analysis passes are records, not prose --------------------------
    passes = (pkg.get("meta") or {}).get("analysis_passes") or []
    if not isinstance(passes, list):
        passes = [passes]
    for i, a in enumerate(passes, 1):
        if not isinstance(a, dict) or not str(a.get("check", "")).strip() \
                or not str(a.get("what_compared", "")).strip() or "findings" not in a:
            err("E22", f"meta.analysis_passes[{i}] must be an object with 'check', 'what_compared' and "
                       f"'findings' (a list, empty when the pass produced none) - got "
                       f"{type(a).__name__}: {str(a)[:60]}")

    # W8 - conflicts hidden inside test design conditions --------------------
    conflict_rx = re.compile(r"conflict|contradict|unclear|ambiguous|undefined|not (?:stated|defined)"
                             r"|\u062a\u0639\u0627\u0631\u0636", re.I)
    for c in pkg["test_design_context"]:
        for f in c:
            if not f.endswith("_conditions"):
                continue
            for cond in as_list(c[f]):
                if conflict_rx.search(str(cond)):
                    warn("W8", f"test_design_context[{c.get('tdc_id')}].{f}: a condition states a conflict or "
                               f"an open point - conditions carry only what the source settles, the rest "
                               f"belongs in open_findings: '{str(cond)[:60]}'")

    # W9 - basis almost never assessed --------------------------------------
    reqs_all = pkg["requirements"]
    if len(reqs_all) >= 50:
        expl = sum(1 for r in reqs_all if r.get("basis") == "Explicit")
        if expl / len(reqs_all) >= 0.95:
            warn("W9", f"{expl} of {len(reqs_all)} requirements are basis Explicit - a row whose statement "
                       f"adds scope, a condition or a subject the source sentence does not state is Derived; "
                       f"re-check the rows that summarise or combine sentences")

    # E11 -------------------------------------------------------------------
    membership = {}
    for c in pkg["test_design_context"]:
        members = as_list(c.get("req_ids"))
        if not members:
            err("E11", f"test_design_context[{c.get('tdc_id')}] serves no requirement (req_ids empty)")
        for m in members:
            if m not in req_ids:
                err("E11", f"test_design_context[{c.get('tdc_id')}] lists unknown requirement '{m}'")
            if m in membership:
                err("E11", f"requirement '{m}' is in two contexts ({membership[m]}, {c.get('tdc_id')}) - merge them or split the requirement")
            membership.setdefault(m, c.get("tdc_id"))
        extra = set(c) - set(TDC_FIELDS)
        if extra:
            warn("W3", f"test_design_context[{c.get('tdc_id')}] has unknown fields {sorted(extra)}")
    for r in pkg["requirements"]:
        if r.get("testability") in ("Testable", "Partially Testable") and r.get("req_id") not in membership:
            err("E11", f"requirement '{r.get('req_id')}' is {r.get('testability')} but is in no Test Design Context")

    # E12 -------------------------------------------------------------------
    sev = {f.get("gap_id") or f.get("amb_id"): f for f in pkg["coverage_gaps"] + pkg["ambiguities"]}
    for r in pkg["requirements"]:
        rid, rd = r.get("req_id"), r.get("readiness")
        refs, blocking = as_list(r.get("finding_refs")), as_list(r.get("blocking_findings"))
        open_sev = {sev[f].get("severity") for f in refs
                    if f in sev and sev[f].get("status", "Open") == "Open"}
        for b in blocking:
            if b not in refs:
                err("E12", f"{rid}: blocking finding '{b}' is not also in finding_refs")
        if rd == "READY":
            if blocking:
                err("E12", f"{rid}: READY but lists blocking findings")
            if r.get("status") != "Clear" or r.get("testability") != "Testable":
                err("E12", f"{rid}: READY requires status Clear and testability Testable")
            if "High" in open_sev:
                warn("W6", f"{rid}: READY while carrying an open High finding as a concern - confirm the "
                           f"expected result is derivable without it, otherwise list it in blocking_findings")
        elif rd in ("PARTIALLY READY", "NOT READY"):
            if not blocking and r.get("version_change") != "Removed":    # removed by the source, no finding
                err("E12", f"{rid}: {rd} must name its blocking finding(s)")
        if rd != "NOT READY" and (r.get("status") == "Conflict" or "Critical" in open_sev
                                  or r.get("testability") == "Not Testable"):
            err("E12", f"{rid}: must be NOT READY (status {r.get('status')}, testability "
                       f"{r.get('testability')}, open severities {sorted(x for x in open_sev if x)})")

    # E13 -------------------------------------------------------------------
    req_by_id = {r.get("req_id"): r for r in pkg["requirements"]}
    for f in pkg["coverage_gaps"] + pkg["ambiguities"]:
        fid = f.get("gap_id") or f.get("amb_id")
        for item in as_list(f.get("affected_items")):
            r = req_by_id.get(item)
            if not r:
                continue
            if fid not in as_list(r.get("finding_refs")):
                err("E13", f"{fid} lists '{item}' as affected, but {item}.finding_refs does not include {fid}")
            if f.get("finding_type") == "Conflict" and f.get("status", "Open") != "Closed"                     and r.get("status") != "Conflict":
                err("E13", f"{fid} is a Conflict affecting '{item}', whose status is '{r.get('status')}'")

    # E30 / E31 - new version of the source (references/new-version.md) ---------
    # A Removed mark stays in every later version (owner decision 2026-11-16). Its `removed_in` names the version
    # that removed it: a removal of the current version (meta.version_update.current) is a change of this version
    # and is listed in meta; an earlier one is history and is not. This holds with or without --previous, so a
    # BA-answers round on a later version validates too.
    prev_pkg = load_package(args.previous) if args.previous else None
    old = {r.get("req_id"): r for r in (prev_pkg or {}).get("requirements") or [] if isinstance(r, dict)}
    vu = (pkg.get("meta") or {}).get("version_update") or {}
    def vname(v):        # version names compare without case or extra spaces ("BRD  v1.4" == "brd v1.4")
        return " ".join(str(v or "").split()).casefold()
    current = vname(vu.get("current"))

    def carried(r):
        return r.get("version_change") == "Removed" and vname(r.get("removed_in")) not in ("", current)
    # Taken out, or brought back, by a BA answer or a project decision (references/ba-answers.md step 3): removed_in
    # names it, not a source version, so it is no change of this version and need not be listed.
    by_answer = {r.get("req_id"): r.get("version_change") for r in pkg["requirements"]
                 if r.get("version_change") in ("Removed", "Restored")
                 and re.match(r"ka-\d+|ba answer\b", vname(r.get("removed_in")))}
    vchange = {r.get("req_id"): r.get("version_change") for r in pkg["requirements"]
               if r.get("version_change") and not carried(r)}
    listed = {c.get("req_id"): c.get("change") for c in vu.get("changes") or [] if isinstance(c, dict)}
    for rid in sorted(set(vchange) | set(listed), key=str):
        if vchange.get(rid) != listed.get(rid) and listed.get(rid) not in (None, by_answer.get(rid)) \
                or rid not in by_answer and vchange.get(rid) != listed.get(rid):
            hint = (f" (its removed_in {next((x.get('removed_in') for x in pkg['requirements'] if x.get('req_id') == rid), None)!r}"
                    f" is not this version {vu.get('current')!r}: if it was removed now, write removed_in as the current"
                    f" version; if earlier, do not list it again)"
                    if listed.get(rid) == "Removed" and vchange.get(rid) is None else "")
            err("E30", f"{rid}: version_change {vchange.get(rid)!r} but meta.version_update.changes says "
                       f"{listed.get(rid)!r} - record every Added / Changed / Removed / Restored requirement of this version "
                       f"in both{hint}")
    for r in pkg["requirements"]:
        rid, vc = r.get("req_id"), r.get("version_change")
        if vc == "Changed" and (not str(r.get("previous_statement") or "").strip()
                                or r.get("previous_statement") == r.get("statement")):
            err("E30", f"{rid}: Changed needs previous_statement (the old statement) different from statement")
        if vc == "Removed":
            if r.get("testability") != "Not Testable":
                err("E30", f"{rid}: Removed - set testability Not Testable with the reason in testability_note")
        if vc == "Restored" and not vname(r.get("removed_in")):
            err("E30", f"{rid}: Restored needs removed_in - the version that had removed it (kept as history)")
        if vc == "Removed":
            if current and not vname(r.get("removed_in")) and listed.get(rid) != "Removed":
                # listed in this version's changes: removed now, the version is known (packages made before removed_in)
                err("E30", f"{rid}: Removed needs removed_in - the version that removed it ({current!r} if this one)")
            used = [s.get("scenario_id") for s in pkg["test_scenarios"] if rid in as_list(s.get("covered_req_ids"))] + \
                   [c.get("tdc_id") for c in pkg["test_design_context"] if rid in as_list(c.get("req_ids"))] + \
                   [f"E2E {e.get('flow_id')} step {e.get('step_no')}" for e in pkg.get("e2e_flows") or []
                    if rid in as_list(e.get("req_refs"))] + \
                   [f"{k} row" for k in ("permissions", "workflows", "dependencies") for x in pkg.get(k) or []
                    if rid in as_list(x.get("source_refs"))]
            if used:
                err("E30", f"{rid}: Removed but still covered by {used} - a removed requirement is not tested")
    if args.previous:
        was = {s.get("scenario_id"): as_list(s.get("covered_req_ids")) for s in prev_pkg.get("test_scenarios") or []}
        for s in pkg["test_scenarios"]:
            live = [x for x in was.get(s.get("scenario_id"), []) if x not in removed_now]
            if s.get("status") == "Removed" and live:
                err("E31", f"scenario '{s.get('scenario_id')}' is Removed, but the previous version covered {live}, "
                           f"which is not Removed - keep the scenario for it")
        now = {r.get("req_id"): r for r in pkg["requirements"]}
        gone = [rid for rid in old if rid not in now]
        if gone:
            err("E31", f"requirements of the previous version are missing: {gone[:20]} - IDs are never dropped or "
                       f"renumbered; keep a removed one with version_change Removed")
        for rid, r in now.items():
            vc = r.get("version_change")
            if rid not in old:
                if vc != "Added":
                    err("E31", f"{rid} is new in this version - set version_change Added")
                continue
            if vc == "Added":
                err("E31", f"{rid} existed in the previous version - it cannot be Added")
            if r.get("statement") != old[rid].get("statement") and vc not in ("Changed", "Removed", "Restored"):
                err("E31", f"{rid}: statement differs from the previous version - set version_change Changed "
                           f"and previous_statement")
            if old[rid].get("version_change") == "Removed":
                # A package from before removed_in (v6.9) has none: the next version may write it once.
                if vc not in ("Removed", "Restored") or (vname(old[rid].get("removed_in"))
                                                         and vname(r.get("removed_in")) != vname(old[rid].get("removed_in"))):
                    err("E31", f"{rid} was Removed in {old[rid].get('removed_in')!r} - keep version_change Removed "
                               f"and removed_in as they were (a removal is kept for good), or mark it Restored if the "
                               f"source brought the behavior back")
            elif vc == "Restored":
                err("E31", f"{rid} is Restored but was not Removed in the previous version")
            elif vc == "Removed" and current and rid not in by_answer and vname(r.get("removed_in")) not in ("", current):
                # empty is E30's case (allowed only when listed in this version's changes, pre-removed_in packages)
                err("E31", f"{rid} is removed in this version (it was not Removed before) - removed_in must be "
                           f"{vu.get('current')!r}, and the row listed in meta.version_update.changes")
            if vc == "Changed" and r.get("previous_statement") != old[rid].get("statement"):
                err("E31", f"{rid}: previous_statement must be the previous version's statement, word for word")

    # E32 - the fields a BA reads (evaluation 2026-11-16) -----------------------------
    for r in pkg["requirements"]:
        if r.get("testability") in ("Partially Testable", "Not Testable") and not str(r.get("testability_note") or "").strip():
            err("E32", f"{r.get('req_id')}: {r.get('testability')} needs testability_note - what makes it so (references/method-classify.md)")
    for a in pkg["ambiguities"]:
        if a.get("finding_type") in ("Ambiguity", "Conflict") and not a.get("interpretations"):
            err("E32", f"{a.get('amb_id')}: {a.get('finding_type')} needs interpretations - the concrete readings, A/B/C "
                       f"(references/method-checks.md)")

    # E27 / E28 / E29 / W12 - BA answers -------------------------------------
    closed = {fid for fid, f in sev.items() if f.get("status") == "Closed"}
    for r in pkg["requirements"]:
        still = [b for b in as_list(r.get("blocking_findings")) if b in closed]
        if still:
            err("E27", f"{r.get('req_id')}: blocking finding(s) {still} are Closed - remove them and set "
                       f"status, testability and readiness again from what is left")
    for c in pkg["test_design_context"]:
        still = [b for b in as_list(c.get("open_findings")) if b in closed]
        if still:
            err("E27", f"test_design_context[{c.get('tdc_id')}]: open_findings {still} are Closed - turn the "
                       f"open condition into a normal one from the answer")
    applied = {}
    for i, a in enumerate((pkg.get("meta") or {}).get("answers_applied") or []):
        fid = a.get("finding") if isinstance(a, dict) else None
        if fid not in sev:
            err("E28", f"meta.answers_applied[{i}] names no existing finding: {a!r}"[:200])
        elif fid in applied:
            err("E28", f"meta.answers_applied lists {fid} twice - keep one entry")
        elif a.get("outcome") not in ("Closed", "Open"):
            err("E28", f"meta.answers_applied[{i}] ({fid}): outcome must be Closed or Open, got {a.get('outcome')!r}")
        elif a.get("outcome") != sev[fid].get("status", "Open"):
            err("E28", f"meta.answers_applied[{i}] says {fid} is {a.get('outcome')} but the finding is "
                       f"{sev[fid].get('status', 'Open')}")
        if fid in sev:
            applied.setdefault(fid, a)
    for fid, f in sev.items():
        ans = str(f.get("ba_answer") or "").strip()
        if not ans:
            continue
        status, entry = f.get("status", "Open"), applied.get(fid)
        if PENDING.match(ans):
            if status == "Closed":
                warn("W12", f"{fid} is Closed but its BA answer {ans!r} is not an answer yet - reopen it, or "
                            f"record why it is closed")
        elif not entry:
            err("E28", f"{fid} has a BA answer but no meta.answers_applied entry - record "
                       f"{{finding, outcome: Closed | Open, changed: [IDs], note}}")
        elif status != "Closed" and not str(entry.get("note") or "").strip():
            err("E28", f"{fid} has a BA answer but is still Open - apply it and close the finding, or say "
                       f"in its meta.answers_applied note why it stays open")
    for key in ("permissions", "workflows", "dependencies"):
        for row in pkg.get(key) or []:
            refs = as_list(row.get("finding_refs"))
            flagged = row.get("status") in FLAGGED_STATUSES or (key == "permissions"
                                                                 and row.get("access") == "Undefined")
            if flagged and refs and all(x in closed for x in refs):
                label = row.get("dep_id") or "/".join(str(row.get(k)) for k in ("role", "workflow_id", "state",
                                                                                  "operation") if row.get(k))
                err("E29", f"{key} row {label} is still {row.get('status')} / access {row.get('access')} but "
                           f"every finding it cites is Closed - set it from the answer")

    # E14 -------------------------------------------------------------------
    for r in pkg["requirements"]:
        if r.get("basis") == "Explicit" and r.get("confidence") not in (None, "", "High"):
            err("E14", f"{r.get('req_id')}: Explicit requirements carry confidence High "
                       f"(lower confidence means part of it was inferred -> basis Derived)")
        if r.get("basis") == "Derived" and r.get("confidence") == "Low" and not as_list(r.get("finding_refs")):
            err("E14", f"{r.get('req_id')}: Derived with Low confidence needs a clarification finding")

    # W13 - a document split line by line (method-decompose.md §1.1) ---------
    label = re.compile(r"^\s*(screen\s+fields?|exceptions?|pre-?conditions?|post-?conditions?|nfrs?"
                       r"|non-functional|logging|basic flows?|alternat(?:e|ive) flows?)\s*(?::|\s[\u2013\u2014-]\s)",
                       re.I)
    acs = [r for r in pkg["requirements"] if "-AC" in str(r.get("req_id") or "")]
    labelled = [r for r in acs if label.match(str(r.get("statement") or ""))]
    if acs and len(labelled) >= 10 and len(labelled) / len(acs) >= 0.10:
        kinds = Counter(label.match(r["statement"]).group(1).lower().rstrip("s") for r in labelled)
        warn("W13", f"{len(labelled)} of {len(acs)} AC rows ({len(labelled) / len(acs):.0%}) start with a source "
                    f"section label {dict(kinds.most_common(6))} - the document looks split line by line. One "
                    f"behavior is one row: merge a precondition, exception, NFR or logging line into the behavior "
                    f"row it restates (its sentence into that row's original_text); a screen field gets a row only "
                    f"with a rule of its own (e.g. {', '.join(r['req_id'] for r in labelled[:5])})")

    # W5 --------------------------------------------------------------------
    justified = (pkg.get("meta") or {}).get("uniform_field_justifications") or {}
    for key, fields in DISCRIMINATING_FIELDS.items():
        rows = pkg.get(key) or []
        if len(rows) < 10:
            continue
        for f in fields:
            values = {str(r.get(f)) for r in rows if r.get(f) not in (None, "")}
            jkey = f"{key}.{f}"
            if len(values) == 1 and not str(justified.get(jkey, "")).strip():
                warn("W5", f"{jkey} is '{values.pop()}' on all {len(rows)} rows - re-assess per row, "
                           f"or justify in meta.uniform_field_justifications['{jkey}']")

    # W1 / W4 ---------------------------------------------------------------------
    scope_level = {f.get("gap_id") or f.get("amb_id") for f in pkg["coverage_gaps"] + pkg["ambiguities"]
                   if as_list(f.get("affected_items"))
                   and all(x in module_names | {"All modules"} for x in as_list(f.get("affected_items")))}
    for fid in sorted(finding_ids - referenced_findings - scope_level):
        warn("W1", f"finding '{fid}' is not referenced by any item and names no module in affected_items")
    for s in pkg["test_scenarios"]:
        if s.get("basis") == "Recommended":
            reqs = [r for r in pkg["requirements"] if r.get("req_id") in as_list(s.get("covered_req_ids"))]
            if reqs and all(r.get("basis") == "Explicit" and r.get("status") == "Clear" for r in reqs):
                warn("W4", f"scenario '{s.get('scenario_id')}' is 'Recommended' but only covers clear explicit reqs - should it be 'Explicit'?")

    # Summary ---------------------------------------------------------------
    summary = {key: len(pkg[key]) for key in TAB_KEYS}
    summary["findings_by_severity"] = dict(Counter(
        r.get("severity") for r in pkg["coverage_gaps"] + pkg["ambiguities"]))
    summary["requirements_by_status"] = dict(Counter(r.get("status") for r in pkg["requirements"]))
    summary["requirements_by_testability"] = dict(Counter(r.get("testability") for r in pkg["requirements"]))
    summary["requirements_by_readiness"] = dict(Counter(r.get("readiness") for r in pkg["requirements"]))
    summary["test_design_contexts"] = len(pkg["test_design_context"])

    # Reviewed warnings: a warning checked and found to be a real concern, not a defect, is
    # recorded once in meta.reviewed_warnings [{warning, item, reason}] and no longer printed.
    reviewed_w = [x for x in (pkg.get("meta") or {}).get("reviewed_warnings") or []
                  if isinstance(x, dict) and str(x.get("reason", "")).strip()]
    used, kept, n_reviewed = set(), [], 0
    for w in warnings:
        hit = next((i for i, x in enumerate(reviewed_w)
                    if w.startswith(str(x.get("warning", "")) + " ") and str(x.get("item", "")) in w), None)
        if hit is None:
            kept.append(w)
        else:
            used.add(hit)
            n_reviewed += 1
    for i, x in enumerate(reviewed_w):
        if i not in used:
            kept.append(f"W11  meta.reviewed_warnings[{i + 1}] ({x.get('warning')} {x.get('item')}) matches no "
                        f"current warning - remove it")
    warnings = kept

    print(json.dumps({"errors": len(errors), "warnings": len(warnings), "warnings_reviewed": n_reviewed,
                      "summary": summary}, indent=2))
    for e in errors[:200]:
        print("ERROR  ", e)
    if len(errors) > 200:
        print(f"... {len(errors) - 200} more errors")
    for w in warnings[:100]:
        print("WARN   ", w)
    if len(warnings) > 100:
        print(f"... {len(warnings) - 100} more warnings")

    if args.write_merged and errors:
        print(f"Merged package NOT written to {args.write_merged}: fix the errors first, so the workbook is "
              f"never built from an invalid package")
    elif args.write_merged:
        pkg.setdefault("meta", {})["summary"] = summary
        Path(args.write_merged).write_text(json.dumps(pkg, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Merged package written to {args.write_merged}")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
