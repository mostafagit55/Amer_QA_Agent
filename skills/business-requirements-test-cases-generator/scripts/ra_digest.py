#!/usr/bin/env python3
"""Condense a Requirement Analysis Package (JSON, from qa-requirements-analysis)
into a per-module digest for test design.

    python ra_digest.py "<Project> - Analysis Package.json" --out work

Writes work/ra_digest.md and prints a short summary. The digest holds what test
design needs from the package, one line per item, grouped by module:

  * every requirement: ID, readiness, status, blocking findings, statement
  * its Test Design Context: the positive / negative / boundary / state / role /
    data / dependency / exception conditions already gathered for it
  * the RA's Main Test Scenarios and E2E flow steps (reuse them as the scenario
    and E2E baseline), permissions, workflow states, dependencies
  * every finding with severity, type and the clarification question

Read the digest instead of the package. Open the package or the source BRD only
for a specific row when the digest is not enough (test data, exact wording).
The digest is a view of the package; it adds and decides nothing.
"""
import argparse
import json
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from read_answers import PENDING  # noqa: E402  ("TBD" is not an answer)

COND = ("preconditions", "positive_conditions", "negative_conditions", "boundary_conditions",
        "state_conditions", "role_conditions", "data_conditions", "dependency_conditions",
        "exception_conditions")


def lst(v):
    return ", ".join(v) if isinstance(v, list) else str(v or "")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--out", default="work")
    args = ap.parse_args()
    pkg = json.loads(Path(args.package).read_text(encoding="utf-8"))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    reqs = pkg.get("requirements") or []
    tdc_of = {}
    for c in pkg.get("test_design_context") or []:
        for rid in c.get("req_ids") or []:
            tdc_of[rid] = c
    modules = OrderedDict((m.get("module"), []) for m in pkg.get("modules") or [])
    for r in reqs:
        modules.setdefault(r.get("module") or "(no module)", []).append(r)

    meta = pkg.get("meta") or {}
    L = [f"# RA digest - {meta.get('project_name', '')}", "",
         f"Source: {Path(args.package).name}. Readiness: READY = expected result derivable; "
         "PARTIALLY READY = test the derivable part, flag the blocking finding in the expected result; "
         "NOT READY = no source-based expected result (classify the condition, do not invent one).", ""]
    vu = meta.get("version_update") or {}
    if vu.get("current"):     # Ref 12 step 2: a removal of this version vs an earlier one (its removed_in)
        L += [f"Version update: {vu.get('previous', '?')} -> {vu.get('current')}. A VERSION REMOVED line whose "
              f"version is not {vu.get('current')} was removed earlier: its tests are already N/A - except one removed in "
              f"a KA- decision or a BA answer: check that its tests are N/A. A VERSION RESTORED "
              f"line is a behavior brought back: the builder restores its N/A tests.", ""]

    L += ["## Findings (Open: flag them, never answer them in a test; Closed with a BA answer: use the answer)", ""]
    for f in (pkg.get("coverage_gaps") or []) + (pkg.get("ambiguities") or []):
        fid = f.get("gap_id") or f.get("amb_id")
        ans = " ".join(str(f.get("ba_answer") or "").split())
        answer = f" | BA answer: {ans}" if ans and not PENDING.match(ans) else ""
        L.append(f"- {fid} [{f.get('severity')}] {f.get('finding_type') or f.get('category')} "
                 f"({f.get('status', 'Open')}): {f.get('description', '')} | Q: {f.get('clarification_question', '')} "
                 f"| affects: {lst(f.get('affected_items'))}{answer}")
    L.append("")

    done_tdc = set()
    for mod, rows in modules.items():
        if not rows:
            continue
        L += [f"## Module: {mod}", "", "### Requirements", ""]
        for r in rows:
            block = lst(r.get("blocking_findings")) or "-"
            concern = [f for f in r.get("finding_refs") or [] if f not in (r.get("blocking_findings") or [])]
            mark = r.get("version_change")    # the header names meta.version_update.current: compare removed_in to it
            if mark:
                L.append(f"- {r.get('req_id')} | VERSION {mark.upper()}"
                         + (f" | was: {r.get('previous_statement')}" if mark == "Changed" else "")
                         + (f" in {r.get('removed_in')}" if mark == "Removed" and r.get("removed_in") else "")
                         + (f" (had been removed in {r.get('removed_in')})" if mark == "Restored" else "")
                         + (f" | {r.get('testability_note')}" if mark == "Removed" else ""))
            L.append(f"- {r.get('req_id')} | {r.get('readiness')} | {r.get('status')} | blocks: {block}"
                     f"{' | concerns: ' + lst(concern) if concern else ''} | {r.get('req_type')} | "
                     f"{'source type: ' + str(r['source_type']) + ' | ' if r.get('source_type') else ''}"
                     f"{r.get('actor', '')} {r.get('operation', '')} | {r.get('statement', '')}")
        L += ["", "### Test design context", ""]
        for r in rows:
            c = tdc_of.get(r.get("req_id"))
            if not c or c.get("tdc_id") in done_tdc:
                continue
            done_tdc.add(c.get("tdc_id"))
            L.append(f"- {c.get('tdc_id')} for {lst(c.get('req_ids'))}: {c.get('business_intent', '')}")
            for k in COND:
                for cond in c.get(k) or []:
                    L.append(f"    - {k.replace('_conditions', '')}: {cond}")
            if c.get("open_findings"):
                L.append(f"    - open findings: {lst(c.get('open_findings'))}")
        scen = [s for s in pkg.get("test_scenarios") or [] if s.get("module") == mod]
        if scen:
            L += ["", "### Main test scenarios (RA)", ""]
            for s in scen:
                if s.get("status") == "Removed":
                    L.append(f"- {s.get('scenario_id')} REMOVED - design no test: {s.get('title')} | {s.get('description', '')}")
                    continue
                L.append(f"- {s.get('scenario_id')} [{s.get('scenario_type')}, {s.get('qa_priority')}, {s.get('status')}] "
                         f"{s.get('title')} - covers {lst(s.get('covered_req_ids'))} | pre: {s.get('preconditions', '')} "
                         f"| findings: {lst(s.get('finding_refs'))}")
        perm = [p for p in pkg.get("permissions") or [] if p.get("module") == mod]
        if perm:
            L += ["", "### Permissions", ""]
            for p in perm:
                L.append(f"- {p.get('role')} | {p.get('operation')} | {p.get('access')} | {p.get('condition', '')} "
                         f"| {lst(p.get('source_refs'))} | {p.get('status')} {lst(p.get('finding_refs'))}")
        L.append("")

    L += ["## Workflows & states", ""]
    for w in pkg.get("workflows") or []:
        L.append(f"- {w.get('workflow_id')} {w.get('entity')} / {w.get('state')}: entry {w.get('entry_condition', '')}; "
                 f"allowed {w.get('allowed_operations', '')}; blocked {w.get('blocked_operations', '')}; "
                 f"next {w.get('transition', '')} | {w.get('status')} {lst(w.get('finding_refs'))}")
    L += ["", "## Dependencies & integration", ""]
    for d in pkg.get("dependencies") or []:
        L.append(f"- {d.get('dep_id')} [{d.get('dep_type')}] {d.get('from_item')} -> {d.get('to_item')}: "
                 f"{d.get('description', '')} | test data: {d.get('testing_impact', '')} | {d.get('status')} "
                 f"{lst(d.get('finding_refs'))}")
    L += ["", "## Entity relationships", ""]
    for e in pkg.get("entity_relationships") or []:
        L.append(f"- {e.get('rel_id')} {e.get('from_entity')} -> {e.get('to_entity')} ({e.get('cardinality')}): "
                 f"{e.get('description', '')} | {e.get('integrity_rules', '')}")
    L += ["", "## E2E flows (RA)", ""]
    for e in pkg.get("e2e_flows") or []:
        L.append(f"- {e.get('flow_id')}#{e.get('step_no')} {e.get('flow_name')}: {e.get('actor')} - {e.get('action')} "
                 f"-> {e.get('expected_outcome', '')} | reqs {lst(e.get('req_refs'))} | {e.get('status')}")
    L += ["", "## Risk areas", ""]
    for k in pkg.get("risks") or []:
        L.append(f"- {k.get('risk_id')} [{k.get('risk_level')}] {k.get('area')}: {k.get('test_focus', '')}")

    missing = [r.get("req_id") for r in reqs if r.get("testability") in ("Testable", "Partially Testable")
               and r.get("req_id") not in tdc_of]
    text = "\n".join(L) + "\n"
    (out / "ra_digest.md").write_text(text, encoding="utf-8")
    counts = OrderedDict()
    for r in reqs:
        counts[r.get("readiness")] = counts.get(r.get("readiness"), 0) + 1
    print(json.dumps({"requirements": len(reqs), "by_readiness": counts, "test_design_contexts": len(done_tdc),
                      "findings": len((pkg.get("coverage_gaps") or []) + (pkg.get("ambiguities") or [])),
                      "scenarios": len(pkg.get("test_scenarios") or []), "e2e_steps": len(pkg.get("e2e_flows") or []),
                      "testable_without_context": missing, "digest_chars": len(text),
                      "package_chars": Path(args.package).stat().st_size}, indent=2, ensure_ascii=False))
    print(f"Wrote {out / 'ra_digest.md'}")


if __name__ == "__main__":
    main()
