"""
Shared definitions for the QA Requirements Analysis Package.

This module is the single source of truth for:
  * the 12 workbook tabs (exact names, order, and the package key behind each)
  * the columns of every tab (package field -> Excel header -> width)
  * the controlled vocabularies (enums) used by validate_package.py
  * loading a package from one JSON file OR from a directory of fragments

Keep references/package-schema.md in sync with this file.
"""

import json
from pathlib import Path

# ---------------------------------------------------------------------------
# Tabs: (sheet name, package key, [(field, header, width), ...])
# Sheet names marked (*) in SKILL.md are read by the
# business-requirements-test-cases-generator skill - do not rename them.
# ---------------------------------------------------------------------------
TABS = [
    ("Requirement Analysis", "requirements", [
        ("req_id", "Req ID", 18),
        ("module", "Module", 22),
        ("source_ref", "Source Ref", 26),
        ("source_type", "Source Type", 16),
        ("req_type", "Requirement Type", 16),
        ("statement", "Requirement Statement", 60),
        ("original_text", "Original Text", 55),
        ("actor", "Actor", 20),
        ("operation", "Operation", 14),
        ("basis", "Basis", 12),
        ("confidence", "Confidence", 12),
        ("testability", "Testability", 16),
        ("testability_note", "Testability Note", 40),
        ("qa_priority", "QA Priority", 12),
        ("status", "Status", 13),
        ("readiness", "Readiness", 17),
        ("blocking_findings", "Blocking Findings", 18),
        ("finding_refs", "Finding Refs", 18),
        ("related_req_ids", "Related / Overlapping Reqs", 22),
        ("existing_tc_coverage", "Existing TC Coverage", 16),
        ("existing_tc_refs", "Existing TC Refs", 18),
        ("version_change", "Version Change", 14),          # new source version only (new-version.md)
        ("previous_statement", "Previous Statement", 50),
    ]),
    ("User Stories & AC", "user_stories", [
        ("story_id", "Story ID", 14),
        ("module", "Module", 22),
        ("actor", "Actor", 20),
        ("user_story", "User Story", 45),
        ("ac_id", "AC ID", 18),
        ("acceptance_criterion", "Acceptance Criterion (Atomic)", 60),
        ("original_text", "Original Text", 55),
        ("linked_rules", "Linked Business Rules", 22),
        ("status", "Status", 13),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Business Rules & Validations", "business_rules", [
        ("rule_id", "Rule ID", 16),
        ("module", "Module", 22),
        ("rule_type", "Rule Type", 20),
        ("statement", "Rule Statement", 60),
        ("original_text", "Original Text", 55),
        ("applies_to", "Applies To (Operation)", 18),
        ("fields", "Fields / Entities", 24),
        ("expected_outcome", "Expected System Behavior", 40),
        ("linked_acs", "Linked ACs", 22),
        ("overlaps_with", "Duplicates / Overlaps", 20),
        ("basis", "Basis", 12),
        ("status", "Status", 13),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Roles & Permissions", "permissions", [
        ("role", "Role", 24),
        ("module", "Module", 22),
        ("operation", "Operation", 14),
        ("access", "Access", 13),
        ("condition", "Condition / Scope", 50),
        ("source_refs", "Source Refs", 24),
        ("status", "Status", 13),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Workflows & States", "workflows", [
        ("workflow_id", "Workflow ID", 14),
        ("entity", "Entity / Object", 24),
        ("state", "State / Condition", 26),
        ("entry_condition", "How the State Is Reached", 36),
        ("allowed_operations", "Allowed Operations", 30),
        ("blocked_operations", "Blocked Operations", 30),
        ("transition", "Next State / Transition", 28),
        ("source_refs", "Source Refs", 24),
        ("status", "Status", 13),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Entity Relationships", "entity_relationships", [
        ("rel_id", "Rel ID", 10),
        ("from_entity", "From Entity", 28),
        ("to_entity", "To Entity", 28),
        ("cardinality", "Cardinality", 12),
        ("description", "Relationship Description", 45),
        ("fk_column", "FK / Link Column", 20),
        ("source_refs", "Source Refs", 24),
        ("consistency", "Cross-Artifact Consistency", 22),
        ("integrity_rules", "Referential Integrity Rules", 40),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Dependencies", "dependencies", [
        ("dep_id", "Dep ID", 10),
        ("dep_type", "Dependency Type", 20),
        ("from_item", "Dependent Item", 28),
        ("to_item", "Depends On", 28),
        ("nature", "Nature", 20),
        ("description", "Description", 45),
        ("source_refs", "Source Refs", 22),
        ("testing_impact", "Impact on Testing", 40),
        ("status", "Status", 13),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Main Test Scenarios", "test_scenarios", [
        ("scenario_id", "Scenario ID", 14),
        ("module", "Module", 22),
        ("title", "Scenario Title", 45),
        ("description", "Scenario Description", 55),
        ("scenario_type", "Scenario Type", 16),
        ("basis", "Basis", 12),
        ("covered_req_ids", "Covered Req IDs", 30),
        ("preconditions", "Preconditions / Test Data", 40),
        ("qa_priority", "QA Priority", 12),
        ("status", "Status", 16),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("E2E Flow", "e2e_flows", [
        ("flow_id", "Flow ID", 10),
        ("flow_name", "Flow Name", 30),
        ("step_no", "Step", 7),
        ("actor", "Actor", 22),
        ("action", "Action", 45),
        ("module", "Module", 22),
        ("expected_outcome", "Expected Outcome", 45),
        ("req_refs", "Req Refs", 26),
        ("status", "Status", 16),
        ("finding_refs", "Finding Refs", 18),
    ]),
    ("Coverage Gaps", "coverage_gaps", [
        ("gap_id", "Gap ID", 10),
        ("category", "Gap Category", 22),
        ("description", "Description", 55),
        ("affected_items", "Affected Items", 26),
        ("evidence", "Source Evidence", 45),
        ("testing_impact", "Impact on Testing", 40),
        ("severity", "Severity", 11),
        ("clarification_question", "Clarification Question (for BA)", 50),
        ("recommended_action", "Recommended Action", 40),
        ("owner", "Owner", 10),
        ("status", "Status", 10),
        ("ba_answer", "BA Answer", 50),   # empty at first; the BA's answer is typed here (SKILL.md, BA answers)
    ]),
    ("Ambiguities", "ambiguities", [
        ("amb_id", "ID", 10),
        ("finding_type", "Type", 18),
        ("affected_items", "Affected Items", 26),
        ("evidence", "Source Evidence", 45),
        ("description", "Description", 55),
        ("interpretations", "Possible Interpretations", 45),
        ("testing_impact", "Impact on Testing", 40),
        ("severity", "Severity", 11),
        ("clarification_question", "Clarification Question (for BA)", 50),
        ("owner", "Owner", 10),
        ("status", "Status", 10),
        ("ba_answer", "BA Answer", 50),   # empty at first; the BA's answer is typed here (SKILL.md, BA answers)
    ]),
    ("Risk Areas", "risks", [
        ("risk_id", "Risk ID", 10),
        ("area", "Area / Module", 24),
        ("description", "Risk Description", 50),
        ("driver", "Risk Driver", 18),
        ("likelihood", "Likelihood", 11),
        ("impact", "Impact", 10),
        ("risk_level", "Risk Level", 11),
        ("related_req_ids", "Related Req IDs", 26),
        ("finding_refs", "Finding Refs", 18),
        ("test_focus", "Recommended Test Focus", 45),
    ]),
]

TAB_KEYS = [key for _, key, _ in TABS]
NON_TAB_KEYS = ["meta", "sources", "modules", "actors", "stories", "existing_test_cases",
                "test_design_context"]

# Test Design Context: one object per behavior; every Testable / Partially
# Testable requirement belongs to exactly one (listed in req_ids).
# JSON only (no tab). Condition fields are lists of short statements; each
# statement cites the Req IDs / Rule IDs it comes from, e.g. "End < Start is
# rejected [LV-BR-04]". Links already held elsewhere (related reqs, scenarios)
# are not repeated here.
TDC_FIELDS = [
    "tdc_id", "req_ids", "business_intent", "preconditions", "positive_conditions",
    "negative_conditions", "boundary_conditions", "state_conditions",
    "role_conditions", "data_conditions", "dependency_conditions",
    "exception_conditions", "open_findings",
]
LIST_FIELDS = {
    "finding_refs", "related_req_ids", "existing_tc_refs", "linked_rules",
    "fields", "linked_acs", "overlaps_with", "source_refs", "covered_req_ids",
    "req_refs", "affected_items", "mapped_req_ids", "blocking_findings",
    "open_findings", "source_section", "req_ids",
}

# Fields that must be non-empty on every row of a collection.
REQUIRED_FIELDS = {
    "requirements": ["req_id", "module", "source_ref", "source_type", "req_type",
                     "statement", "basis", "confidence", "testability", "qa_priority",
                     "status", "readiness"],
    "user_stories": ["story_id", "module", "ac_id", "acceptance_criterion", "status"],
    "business_rules": ["rule_id", "module", "rule_type", "statement", "basis", "status"],
    "permissions": ["role", "module", "operation", "access", "status"],
    "workflows": ["workflow_id", "entity", "state", "status"],
    "entity_relationships": ["rel_id", "from_entity", "to_entity", "consistency"],
    "dependencies": ["dep_id", "dep_type", "from_item", "to_item", "status"],
    "test_scenarios": ["scenario_id", "module", "title", "scenario_type", "basis",
                       "covered_req_ids", "qa_priority", "status"],
    "e2e_flows": ["flow_id", "flow_name", "step_no", "action", "status"],
    "coverage_gaps": ["gap_id", "category", "description", "evidence",
                      "testing_impact", "severity", "clarification_question",
                      "recommended_action", "status"],
    "ambiguities": ["amb_id", "finding_type", "affected_items", "evidence", "description",
                    "testing_impact", "severity", "clarification_question", "status"],
    "risks": ["risk_id", "area", "description", "likelihood", "impact", "risk_level"],
    "test_design_context": ["tdc_id", "req_ids", "business_intent"],
}

# Unique ID field per collection (None = uniqueness checked on a composite).
ID_FIELDS = {
    "requirements": "req_id",
    "user_stories": "ac_id",
    "business_rules": "rule_id",
    "entity_relationships": "rel_id",
    "dependencies": "dep_id",
    "test_scenarios": "scenario_id",
    "coverage_gaps": "gap_id",
    "ambiguities": "amb_id",
    "risks": "risk_id",
    "test_design_context": "tdc_id",
}

ENUMS = {
    ("requirements", "source_type"): {
        "User Story", "Acceptance Criterion", "Business Rule", "Data Dictionary",
        "Metadata", "Conceptual Model", "ERD", "Diagram", "Narrative", "FRS/SRS",
        "Wireframe", "Existing Test Case", "BA Answer", "Tracker Comment"},
    ("requirements", "req_type"): {
        "Functional", "Validation", "Permission", "Data", "Calculation",
        "Integration", "State", "UI", "Non-Functional", "Constraint"},
    ("requirements", "basis"): {"Explicit", "Derived"},
    ("requirements", "confidence"): {"High", "Medium", "Low"},
    ("requirements", "readiness"): {"READY", "PARTIALLY READY", "NOT READY"},
    ("requirements", "testability"): {"Testable", "Partially Testable", "Not Testable"},
    ("requirements", "qa_priority"): {"High", "Medium", "Low"},
    ("requirements", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("requirements", "existing_tc_coverage"): {"Covered", "Partially Covered", "Not Covered", "N/A"},
    ("requirements", "version_change"): {"Added", "Changed", "Removed", "Restored"},
    ("user_stories", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("business_rules", "rule_type"): {
        "Validation", "Mandatory Field", "Uniqueness", "Date Constraint", "State Constraint",
        "Referential Integrity", "Permission", "Calculation", "Filtering", "System Constant",
        "Default Value", "Edit Restriction", "Delete Restriction"},
    ("business_rules", "basis"): {"Explicit", "Derived"},
    ("business_rules", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("permissions", "access"): {"Allowed", "Denied", "Conditional", "Undefined"},
    ("permissions", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("workflows", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("entity_relationships", "consistency"): {
        "Consistent", "Mismatch", "Missing in ERD", "Missing in Data Dictionary",
        "Missing in Conceptual Model", "Not Verifiable"},
    ("dependencies", "dep_type"): {
        "Internal Entity", "Internal Module", "External Module", "External System",
        "Reference Data", "Configuration"},
    ("dependencies", "status"): {"Clear", "Ambiguous", "Conflict", "Gap", "Undefined"},
    ("test_scenarios", "scenario_type"): {
        "Positive", "Negative", "Boundary", "Permission", "State", "Integration",
        "Data Integrity", "UI", "Non-Functional"},
    ("test_scenarios", "basis"): {"Explicit", "Derived", "Recommended"},
    ("test_scenarios", "qa_priority"): {"High", "Medium", "Low"},
    ("test_scenarios", "status"): {"Ready", "Partially Blocked", "Blocked", "Removed"},
    ("e2e_flows", "status"): {"Ready", "Partially Blocked", "Blocked"},
    ("coverage_gaps", "category"): {
        "Missing Requirement", "Missing Data Definition", "Missing Negative Path",
        "Missing Error Handling", "Missing Non-Functional", "Missing Permission Model",
        "Dependency Gap", "Untested Requirement", "Orphan Test Case",
        "Obsolete Test Case", "Scope Gap"},
    ("coverage_gaps", "severity"): {"Critical", "High", "Medium", "Low"},
    ("coverage_gaps", "owner"): {"BA", "Dev", "QA", "PO", "Architect"},
    ("coverage_gaps", "status"): {"Open", "Closed"},
    ("ambiguities", "finding_type"): {
        "Ambiguity", "Conflict", "Inconsistency", "Undefined", "Editorial",
        "Undocumented Behavior", "Assumption Candidate"},
    ("ambiguities", "severity"): {"Critical", "High", "Medium", "Low"},
    ("ambiguities", "owner"): {"BA", "Dev", "QA", "PO", "Architect"},
    ("ambiguities", "status"): {"Open", "Closed"},
    ("risks", "likelihood"): {"High", "Medium", "Low"},
    ("risks", "impact"): {"High", "Medium", "Low"},
    ("risks", "risk_level"): {"Critical", "High", "Medium", "Low"},
    ("existing_test_cases", "mapping_status"): {
        "Mapped", "Partially Mapped", "Orphan", "Contradicts Source", "Obsolete Candidate"},
}

DISCRIMINATING_FIELDS = {
    "requirements": ["req_type", "basis", "confidence", "testability", "qa_priority",
                     "status", "readiness"],
    "test_scenarios": ["scenario_type", "basis", "qa_priority"],
    "business_rules": ["rule_type"],
}

# ---------------------------------------------------------------------------
# Derived values. Three fields are fully determined by other fields; they are
# computed here so the analysis, the validator and the workbook cannot drift.
# An analysis may override a derived value only by recording a reason in
# meta.status_overrides / meta.scenario_status_overrides (keyed by the row ID).

# A finding's type decides the status of the rows it blocks.
FINDING_TYPE_TO_STATUS = {
    "Conflict": "Conflict", "Inconsistency": "Gap", "Undefined": "Undefined",
    "Ambiguity": "Ambiguous", "Undocumented Behavior": "Ambiguous",
    "Assumption Candidate": "Ambiguous", "Editorial": "Clear",
}
STATUS_RANK = {"Conflict": 4, "Gap": 3, "Undefined": 2, "Ambiguous": 1, "Clear": 0}


def derive_requirement_status(blocking_findings, findings_by_id):
    """Worst status implied by the findings that block this row. Findings kept
    only as concerns (in finding_refs, not blocking_findings) do not set it."""
    status = "Clear"
    for fid in blocking_findings or []:
        f = findings_by_id.get(fid)
        if not f or f.get("status") == "Closed":        # an answered finding no longer blocks
            continue
        if fid.startswith("GAP"):
            s = "Gap"
        else:
            s = FINDING_TYPE_TO_STATUS.get(f.get("finding_type"), "Ambiguous")
        if STATUS_RANK.get(s, 0) > STATUS_RANK[status]:
            status = s
    return status


RISK_MATRIX = {("High", "High"): "Critical", ("High", "Medium"): "High", ("Medium", "High"): "High",
               ("Medium", "Medium"): "Medium", ("High", "Low"): "Medium", ("Low", "High"): "Medium"}


def derive_risk_level(likelihood, impact):
    """Likelihood x Impact -> Risk Level (method-views.md §8); anything else is Low."""
    return RISK_MATRIX.get((likelihood, impact), "Low")


def derive_scenario_status(readiness_values):
    """A scenario is only as testable as the requirements it covers."""
    vals = [v for v in readiness_values if v]
    if not vals:
        return "Ready"
    if all(v == "NOT READY" for v in vals):
        return "Blocked"
    if any(v in ("NOT READY", "PARTIALLY READY") for v in vals):
        return "Partially Blocked"
    return "Ready"


FLAGGED_STATUSES = {"Ambiguous", "Conflict", "Gap", "Undefined"}


def _merge(into, part, origin):
    """Deep merge: lists are concatenated and dicts merged at every level, so
    two fragments that both carry meta.analysis_passes or meta.images_reviewed
    keep both sets. A scalar given twice keeps the later value."""
    for key, value in part.items():
        if key not in into:
            into[key] = value
        elif isinstance(into[key], list) and isinstance(value, list):
            into[key].extend(value)
        elif isinstance(into[key], dict) and isinstance(value, dict):
            _merge(into[key], value, origin)
        elif isinstance(into[key], (list, dict)) or isinstance(value, (list, dict)):
            raise ValueError(f"Cannot merge key '{key}' from {origin}: type clash")
        else:
            into[key] = value


def load_package(path):
    """Load a package from a .json file, or merge every *.json in a directory
    (sorted by name) into one package. Lists are concatenated, dicts updated.
    The result is expanded (see expand_package), so a compact package and a
    fully written one load the same."""
    path = Path(path)
    if path.is_dir():
        files = sorted(path.glob("*.json"))
        if not files:
            raise FileNotFoundError(f"No .json fragments found in {path}")
        pkg = {}
        for f in files:
            with open(f, encoding="utf-8") as fh:
                _merge(pkg, json.load(fh), f.name)
    else:
        with open(path, encoding="utf-8") as fh:
            pkg = json.load(fh)
    if not isinstance(pkg, dict):     # [1, 2] is valid JSON but not a package
        raise ValueError(f"{path} holds a JSON {type(pkg).__name__}, not a package object")
    return expand_package(pkg)


# ---------------------------------------------------------------------------
# Compact packages. Writing the package is most of the cost of an analysis, and
# a quarter of a fully written package is the same rows twice: every AC is also
# a row of user_stories and every rule a row of business_rules, under the same
# ID, with the same statement, original_text, status and finding_refs (E23).
# A compact package writes each item once, in requirements, and the rest is
# filled in here:
#   * an AC row (source_type "Acceptance Criterion") becomes a user_stories row
#     when the package has a `stories` list [{story_id, module, actor,
#     user_story}] - the story text is written once per story, not per AC.
#     The AC row may carry `linked_rules` and `story_id` (default: the ID
#     before "-AC").
#   * a requirement carrying a `rule` object {rule_type, fields,
#     expected_outcome, linked_acs, overlaps_with, applies_to} becomes a
#     business_rules row (applies_to defaults to the row's operation).
#   * fields left out take their default: [] for lists, "" for
#     testability_note, "N/A" for existing_tc_coverage, High confidence for
#     Explicit rows; and the derived fields - requirement status, scenario and
#     E2E step status, risk_level - are computed when left out.
# Rows written out explicitly are kept as they are; the helper keys are removed
# so the delivered package has the usual shape.

REQ_DEFAULTS = {"testability_note": "", "blocking_findings": [], "finding_refs": [],
                "related_req_ids": [], "existing_tc_coverage": "N/A", "existing_tc_refs": []}


def expand_package(pkg):
    reqs = pkg.get("requirements")
    if not isinstance(reqs, list):
        return pkg
    findings = {f.get("gap_id") or f.get("amb_id"): f
                for f in (pkg.get("coverage_gaps") or []) + (pkg.get("ambiguities") or [])
                if isinstance(f, dict)}
    for r in reqs:
        if not isinstance(r, dict):
            continue
        for k, v in REQ_DEFAULTS.items():
            r.setdefault(k, list(v) if isinstance(v, list) else v)
        if r.get("basis") == "Explicit":
            r.setdefault("confidence", "High")
        if not r.get("status"):
            r["status"] = derive_requirement_status(as_list(r.get("blocking_findings")), findings)

    stories = {s.get("story_id"): s for s in pkg.get("stories") or [] if isinstance(s, dict)}
    if stories:
        have = {u.get("ac_id") for u in pkg.get("user_stories") or []}
        made = []
        for r in reqs:
            if not isinstance(r, dict) or r.get("req_id") in have or \
                    (r.get("source_type") != "Acceptance Criterion" and not r.get("story_id")):
                continue
            sid = r.get("story_id") or str(r.get("req_id", "")).split("-AC")[0]
            st = stories.get(sid, {})
            row = {"story_id": sid, "module": st.get("module") or r.get("module"),
                   "actor": st.get("actor") or r.get("actor", ""),
                   "user_story": st.get("user_story", ""), "ac_id": r.get("req_id"),
                   "acceptance_criterion": r.get("statement"),
                   "original_text": r.get("original_text", ""),
                   "linked_rules": as_list(r.get("linked_rules")), "status": r.get("status"),
                   "finding_refs": as_list(r.get("finding_refs"))}
            if r.get("source_section"):
                row["source_section"] = as_list(r.get("source_section"))
            made.append(row)
        pkg["user_stories"] = (pkg.get("user_stories") or []) + made
    rules = []
    for r in reqs:
        rule = r.get("rule") if isinstance(r, dict) else None
        if not isinstance(rule, dict):
            continue
        row = {"rule_id": r.get("req_id"), "module": r.get("module"), "rule_type": rule.get("rule_type"),
               "statement": r.get("statement"), "original_text": r.get("original_text", ""),
               "applies_to": rule.get("applies_to") or r.get("operation", ""),
               "fields": as_list(rule.get("fields")), "expected_outcome": rule.get("expected_outcome", ""),
               "linked_acs": as_list(rule.get("linked_acs")), "overlaps_with": as_list(rule.get("overlaps_with")),
               "basis": r.get("basis"), "status": r.get("status"), "finding_refs": as_list(r.get("finding_refs"))}
        if r.get("source_section"):
            row["source_section"] = as_list(r.get("source_section"))
        rules.append(row)
    if rules:
        have = {b.get("rule_id") for b in pkg.get("business_rules") or []}
        pkg["business_rules"] = (pkg.get("business_rules") or []) + [x for x in rules if x["rule_id"] not in have]
    for r in reqs:
        if isinstance(r, dict):
            for k in ("rule", "linked_rules", "story_id"):
                r.pop(k, None)

    for key in ("permissions", "workflows", "dependencies", "test_scenarios", "e2e_flows"):
        for row in pkg.get(key) or []:
            if isinstance(row, dict):
                row.setdefault("finding_refs", [])
    readiness = {r.get("req_id"): r.get("readiness") for r in reqs if isinstance(r, dict)}
    for s in pkg.get("test_scenarios") or []:
        if isinstance(s, dict) and not s.get("status"):
            s["status"] = derive_scenario_status([readiness.get(x) for x in as_list(s.get("covered_req_ids"))])
    for e in pkg.get("e2e_flows") or []:
        if isinstance(e, dict) and not e.get("status") and as_list(e.get("req_refs")):
            e["status"] = derive_scenario_status([readiness.get(x) for x in as_list(e.get("req_refs"))])
    for k in pkg.get("risks") or []:
        if isinstance(k, dict) and not k.get("risk_level") and k.get("likelihood") and k.get("impact"):
            k["risk_level"] = derive_risk_level(k["likelihood"], k["impact"])
    return pkg


def as_list(value):
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    return [v.strip() for v in str(value).split(",") if v.strip()]
