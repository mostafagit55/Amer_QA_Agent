#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deterministic output check for business-requirements-test-cases-generator.

Every check below exists because a real run either broke it or could have.
Run it against the produced workbook before the Final Delivery Gate and paste
the output — the gate is then evidence, not self-attestation.

    python validate_output.py <workbook.xlsx> [--ra <original_RA.xlsx>]
    [--source-ids work/source_ids.json]   (V6: every source ID reaches the RTM; build_workbook.py requires it when work/source_ids.json exists)
    [--out-of-scope <json list>]          (Ref 10 §34.5: source IDs a run on part of the source leaves out)
    [--update]                            (Ref 12: an update against a previous delivery)
    (use python3 instead of python where only python3 is on PATH, e.g. Linux/macOS)

Exit code 0 = all checks passed, 1 = at least one failed.
"""
import sys, re, collections
from openpyxl import load_workbook

FIELDS = ["Module", "Main Test Scenario", "Test Case ID", "Test Case Title", "Test Type",
          "Priority", "Preconditions", "Test Data", "Test Steps", "Expected Result",
          "Requirement Traceability", "Priority Candidate", "Automation Candidate", "Status"]
REC_TAB = "Additional Edge Cases"                # "Recommended Tests" before 2026-12-07
TC_TABS = ["Detailed Test Cases", REC_TAB]
# Ref 05 Section 13 requires an RTM. A missing required tab is a failure, never a
# skipped check — silent skips were how three obligations went unverified.
REQUIRED_TABS = ["Detailed Test Cases", "RTM"]   # always present (Ref 05 S13, S25.2 item 7)
RATIONALE_TAB = "Additional Edge Cases Rationale"   # required only when additional edge cases exist
CHARTER_TAB = "Exploratory Charters"                 # Ref 05 §21.9, optional
CHARTER_FIELDS = ["Charter ID", "Module", "Charter", "Requirement Traceability", "Priority", "Timebox (min)", "Status"]
# ISO/IEC 25010 product quality characteristics (2011 names, as ISTQB CTFL v4.0.1 uses them; 2023 names accepted)
QUALITY = {"Functional Suitability", "Performance Efficiency", "Compatibility", "Usability", "Reliability", "Security",
           "Maintainability", "Portability", "Interaction Capability", "Flexibility", "Safety"}


def find_rationale(wb):
    """Locate the rationale tab by normalised name.

    Ref 05 pins the exact name, but separators and case are style, not substance.
    Real runs produced 'Recommended Tests Rationale' and 'Recommended Tests -
    Rationale' (the tab's earlier name; today 'Additional Edge Cases Rationale'); failing the second
    over a hyphen would be a false positive.
    """
    want = re.sub(r"[^a-z]", "", RATIONALE_TAB.lower())
    for t in wb.sheetnames:
        if re.sub(r"[^a-z]", "", t.lower()) == want:
            return t
    return None
RATIONALE_FIELDS = ["Source Status", "Reason for Recommendation", "Potential Risk", "Risk Level"]
PC_VOCAB = {"P1 (smoke)", "P2 (regression)", "P3 (nice-to-have)", "N/A"}
REC_LABEL = "Additional Edge Case — Not Explicitly Defined in Source"
SOURCE_STATUS = {"Implicit expectation", "Business decision"}   # Ref 05 §21.4.1
CONFIRM = re.compile(r"requires confirmation from the Business", re.I)
# Ref 05 §13: the RTM Requirement Type vocabulary, and the ID shapes a few of its values go with.
RTM_TYPES = {"User Story", "Use Case", "Acceptance Criteria", "Business Rule", "Data Requirement",
             "Relationship Requirement", "Dependency", "Workflow State", "E2E Flow", "Finding"}
RTM_TYPE_BY_ID = [(re.compile(r"^(DEP)-\d+$", re.I), "Dependency"), (re.compile(r"^E2E-\d+$", re.I), "E2E Flow"),
                  (re.compile(r"^(GAP|AMB|TCQ)-\d+$", re.I), "Finding"),          # TCQ: Ref 05 §25.1 TC Clarifications
                  (re.compile(r"^(UC|USECASE)(?=[-_\d])[-_]?[A-Z0-9]+(-\d+)?$", re.I), "Use Case")]  # UC001, UC-MFC-003; not UCR-001
VERDICTS = {"Pass", "Passed", "Fail", "Failed", "Blocked", "Pass/Fail", "Not Run", "Executed"}

VAGUE_ER = re.compile(
    r"\b(works? (correctly|properly|fine|as expected)|as expected"
    r"|(handled|processed|behaves?|performed|completed) (correctly|properly|as expected)"
    r"|(operation|action|process|functionality) (is|was) successful|displayed correctly|correctly handled"
    r"|without (any )?(issues|errors?)\b)", re.I)
# `GAP (<finding ID>): ...` (Ref 09 §1.7): the IDs inside the parentheses, one or a list. The builder's answer
# check also reads `GAP: <ID>` and `GAP, see <ID>`, so those are checked too. Lower-case "gap (" is English
# ("a sequence gap (10 then 50)") unless an ID follows; quoted text is the source's wording and is skipped.
GAP_REF = re.compile(r"\bGAP\s*\(([^)]*)\)", re.I)
FINDING_ID = re.compile(r"(?<![\w-])[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*-\d+(?![\w-])")
GAP_COLON = re.compile(r"\bGAP\s*(?::|,\s*see)\s*(" + FINDING_ID.pattern + ")", re.I)
FINDING_TABS = ("Coverage Gaps", "Ambiguities", "TC Clarifications")
# A quote opens after a non-word character, so the apostrophe of "user's" never pairs with a later quote.
QUOTED = re.compile(r"(?<!\w)'(?:[^']|(?<=\w)'(?=\w))*'(?!\w)|\"[^\"]*\"|‘[^’]*’|“[^”]*”")   # 'can't' inside stays quoted
PERM_TYPE = re.compile(r"permission|authori[sz]ation", re.I)
DENIED = re.compile(r"\b(cannot|can not|can't|is not able to)\b|gets 'access restricted|unauthori[sz]ed user", re.I)
STOP_OBJ = set("a an the any of for to in on at by with is are be his her its their own and or".split())
GENERIC_OBJ = set("field fields request requests record records value values line lines data item items".split())
# Ref 04 "Per-step expected results" (owner decision 2026-11-30): an Expected Result line may start with the step
# it follows ("Step 3: ...", also after a list number or bullet). Steps are counted the way the builder numbers them.
STEP_REF = re.compile(r"^\s*(?:\d+[.)]\s*|[-*•]\s*)?Step\s+(\d+)\s*:\s*", re.I)
STEP_NO = re.compile(r"^\s*\d+[.)]\s*")
# A step number (or range) followed by reference-like punctuation: "Step 3. x", "Step 3 - x", "Steps 2-3:", "(Step 3):",
# "Step2:", "Step 3a:". Not source wording: "Step 2 of 4 is highlighted", '"Step 2" label', "Steps 1-3 are marked".
STEP_LIKE = re.compile(r"^\s*(?:\d+[.)]\s*|[-*•]\s*)?\(?\s*steps?\s*\d+[a-z]?(?:\s*(?:-|–|and|to|&|,)\s*\d+[a-z]?)*"
                       r"\s*\)?\s*(?::|\.(?!\d)|\s[-–]\s|,)", re.I)


def malformed_ref(line):
    return bool(STEP_LIKE.match(line)) and not STEP_REF.match(line)


def points(cell):
    """Expected Result lines that are points of their own; an indented line continues the one above."""
    out = []
    for ln in str(cell or "").splitlines():
        if not ln.strip():
            continue
        if out and ln[:1].isspace() and not STEP_NO.match(ln) and not STEP_REF.match(ln):
            continue
        out.append(ln)
    return out


def step_count(cell):
    """Numbered lines of a Test Steps cell; unnumbered text is one step (as to_agentex.py reads it)."""
    lines = str(cell or "").splitlines()
    return sum(1 for ln in lines if STEP_NO.match(ln)) or (1 if str(cell or "").strip() else 0)

# Ref 03 "Mandatory and Unique Fields": the field(s) a step leaves empty - "with X empty", "leave X empty",
# "reopened with X cleared". "an empty body" and "the empty state" name no field.
# After a comma or semicolon only the part next to "empty" counts: "(Quantity 3; ISSUED TO empty)" empties one field.
_NOT_WORD = r"(?!\b(?:with|leave|leaving|keep|keeping|empty|blank|cleared)\b)"
EMPTIED = re.compile(rf"(?:\b(?:with|leave|leaving|keep|keeping|and)\s+((?:{_NOT_WORD}.)+?)|[,;]\s*((?:{_NOT_WORD}[^,;])+?))"
                     r"\s+(?:left\s+)?(?:empty|blank|cleared)\b", re.I)


def emptied_fields(step, test_data=""):
    """The fields one step leaves empty, lower case. A name the Test Data labels ("Terms and Conditions: ...")
    is one field even when it holds "and"; "all mandatory fields" counts as several. A part that gives a value
    ("Quantity = 5", "Name filled") is not empty."""
    step = re.sub(r"\s+", " ", step)      # padding made the search slow
    out, quoted = [], []
    restore = lambda x: re.sub(r"\x00(\d+)\x00", lambda q: quoted[int(q.group(1))], x)
    for m in EMPTIED.finditer(QUOTED.sub(lambda q: quoted.append(q.group(0)) or f"\x00{len(quoted) - 1}\x00", step)):
        part = m.group(1) or m.group(2)
        name = re.sub(r"^(?:only|both|the)\s+|\s+field$", "", part.strip(), flags=re.I)
        if re.search(r"(?:^|\s)(?:an?|the|is|are)$", part):      # "and an empty body"
            continue
        if re.search(r"\bfields$", name, re.I) or re.match(r"(?:every|each|all)\s", name, re.I):
            out += [name.lower(), "(several)"]
        elif re.search(re.escape(restore(name)) + r"\s*[:=]", test_data, re.I):
            out.append(restore(name).lower())
        else:
            out += [restore(x).strip().lower() for x in re.split(r"\s*[,،;]\s*(?:and\s+|و\s+)?|\s+(?:and|&|و)\s+", name)
                    if x.strip() and not re.search(r"=|\b(?:filled|valid|set to)\b", x, re.I)]
    return list(dict.fromkeys(out))


fails = []
warns = []


def warn(offenders, msg):
    """A finding for the author to look at; never fails the run."""
    for o in offenders:
        print(f"WARN  {msg}  -> {o}")
        warns.append(msg)


def denied_action(title):
    """(verb, first two object words) of the action a denied permission test refuses, or None.

    'the Technician cannot edit the Store field' -> ('edit', ['store', 'field']);
    'Site Name cannot be edited by the Requester' -> ('edit', ['site', 'name']);
    'an unauthorized user creating a labor record gets ...' -> ('creat', ['labor', 'record']).
    """
    t = str(title)
    m = re.search(r"^Verify that (.*?) (?:cannot|can not|can't|is not able to) be (\w+?)(?:ed|d)\b", t, re.I)
    if m:
        return stem(m.group(2)), obj_words(re.sub(r"^(a|an|the)\s+", "", m.group(1), flags=re.I))
    m = re.search(r"\b(?:cannot|can not|can't|is not able to)\s+(\w+)\s+(.*)", t, re.I)
    if not m:
        m = re.search(r"\b(?:user|role)\s+(\w+?)ing\s+(.*?)\s+gets\b", t, re.I)
    return (stem(m.group(1)), obj_words(m.group(2))) if m else None


def stem(verb):
    """edit/create -> edit/creat; passive or gerund leftovers: cancell -> cancel, submitt -> submit,
    modifi -> modif (matches modify); 'see' / 'use' keep their letters."""
    v = verb.lower()
    if len(v) > 4 and v.endswith("e"):
        v = v[:-1]
    if len(v) > 4 and v[-1] == v[-2] and v[-1] not in "aeiou":
        v = v[:-1]
    if len(v) > 4 and v.endswith("i"):
        v = v[:-1]
    return v


def obj_words(text):
    words = []
    for w in re.findall(r"[A-Za-z0-9\-]+", text):
        lw = w.lower()
        if lw in ("while", "when", "after", "before", "unless", "if", "because", "once", "without", "gets", "by"):
            break
        if lw not in STOP_OBJ:
            words.append(lw)
    return words[:2]


def missing_positive(rows):
    """Denied permission tests whose action no other test performs (Ref 03, positive test per
    restricted action), grouped per action: {'edit store': ['TC-1', 'TC-2']}.

    A test answers it when it has the verb's stem (edit/edits/edited, cancel/cancels/cancelled) and
    either of the first two object words - 'cannot cancel a patched request' is answered by 'can cancel
    a returned request' - or, with any verb, every specific object word ('field', 'request' and the like
    left out) - 'cannot edit the Store field' is answered by 'area manager ... assigning ... a store'. A warning,
    not a failure: some actions are permitted to no role (system fields), and the permitted role's
    test may sit in a module outside the run's scope.
    """
    den = [r for r in rows if PERM_TYPE.search(str(r[4])) and DENIED.search(str(r[3]))]
    others = [(str(r[3]).lower(), False) for r in rows if r not in den]
    # A per-role access title "can edit A, B and cannot edit C" (Ref 04 Title Rules) answers another role's denial
    # with its "can" part, read strictly: the verb and a specific object word (review 2026-11-30).
    others += [(p, True) for r in den for p in [can_part(str(r[3]))] if p]
    out = {}
    for r in den:
        act = denied_action(r[3])
        if not act:
            continue
        verb, obj = act
        specific = [w for w in obj if w not in GENERIC_OBJ]
        # "field" alone answers nothing: per-role access titles all say "can edit the X field" (2026-11-30)
        named = [w for w in obj if w not in ("field", "fields")] or obj
        if not any((re.search(rf"\b{re.escape(verb)}\w*", t) and any(w in t for w in (specific or obj if strict else named)))
                   or (specific and all(w in t for w in specific)) for t, strict in others
                   if not (strict and t == can_part(str(r[3])))):
            out.setdefault(f"{verb} {' '.join(obj)}", []).append(r[2])
    return out


def can_part(title):
    """The permitted part of a title that also denies: 'X can edit A and cannot edit C' -> 'x can edit a and',
    '... cannot edit C but can edit D' -> 'edit d'; '' when it has none."""
    t = str(title).lower()
    m = DENIED.search(t)
    if not m:
        return ""
    before = t[:m.start()] if re.search(r"\bcan\b", t[:m.start()]) else ""
    after = re.search(r"\b(?:but|and)\s+can\s+(.*)", t[m.end():])
    return (before + " " + (after.group(1) if after else "")).strip()


def data_rows(ws):
    """Rows that actually carry a test case ID.

    max_row counts formatted-but-empty rows and stray cells, so a workbook with
    50 test cases and trailing formatting reports 100. Count IDs instead.
    """
    return [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[2] and str(r[2]).strip()]


def chk(offenders, msg):
    """Report every offending row, never a single collapsed boolean.

    The first version of this script used all(...) per tab. It reported one
    violation and hid a second one in the same column.
    """
    ok = not offenders
    print(("PASS  " if ok else "FAIL  ") + msg + ("" if ok else f"  -> {offenders}"))
    if not ok:
        fails.append(msg)


def main(path, ra_path=None, no_ra=False, source_ids=None, update=False, out_of_scope=None):
    wb = load_workbook(path, data_only=True)

    present_tc_tabs = [t for t in TC_TABS if t in wb.sheetnames]
    chk([] if any(data_rows(wb[t]) for t in present_tc_tabs) else ["no test cases in any tab"],
        "the workbook holds at least one test case (no test cases is not a delivery)")
    # Owner decision 2026-11-17 (option 3): recommendations only is a delivery, but never a quiet one.
    if "Detailed Test Cases" in present_tc_tabs and not data_rows(wb["Detailed Test Cases"]) \
            and any(data_rows(wb[t]) for t in present_tc_tabs):
        warn(["Detailed Test Cases is empty"], "no source-based test case - every test is a recommendation: the "
                                               "requirements need clarifying before execution")
    for tab in present_tc_tabs:
        ws = wb[tab]
        rows = data_rows(ws)
        header = [c.value for c in ws[1]]

        # Ref 04 Section 10 — the authoritative field list, in order.
        # An update for a new source version (Ref 12) adds 'N/A Reason' after Status.
        chk([] if header == FIELDS or (update and header == FIELDS + ["N/A Reason"]) else [f"got {header}"],
            f"{tab}: 14 fields present and in Ref 04 Section 10 order")
        chk([r[2] for r in rows if not str(r[3] or "").startswith("Verify that")],
            f"{tab}: every title starts with 'Verify that'")
        chk([r[2] for r in rows if r[5] not in ("P1", "P2", "P3")],
            f"{tab}: Priority is P1, P2 or P3 only")
        chk([r[2] for r in rows if r[11] not in PC_VOCAB],
            f"{tab}: Priority Candidate uses the allowed vocabulary")
        chk([r[2] for r in rows if (r[13] != "Not Executed" and not
             (update and r[13] == "N/A" and len(r) > 14 and str(r[14] or "").strip()))
             or (r[13] != "N/A" and len(r) > 14 and str(r[14] or "").strip())],       # no stale N/A Reason
            f"{tab}: Status is 'Not Executed' on every row" + (" (or N/A with an N/A Reason, update)" if update else ""))
        chk([r[2] for r in rows if not (r[8] and str(r[8]).strip())],
            f"{tab}: no empty Test Steps")
        chk([r[2] for r in rows if not (r[9] and str(r[9]).strip())],
            f"{tab}: no empty Expected Result")
        chk([r[2] for r in rows if not (r[10] and str(r[10]).strip())],
            f"{tab}: no empty Requirement Traceability")

        # No fabricated execution results anywhere in the tab, not only in Status.
        # Status is checked above; this catches a verdict smuggled into another
        # cell, or an added results column such as "Actual Result".
        chk([h for h in header if h and re.search(r"actual|result of execution|execution result",
                                                  str(h), re.I) and h != "Expected Result"],
            f"{tab}: no execution-result column added to the field list")
        chk([f"{r[2]}:{FIELDS[i]}" for r in rows for i, v in enumerate(r[:len(FIELDS)])
             if i not in (6, 7, 13) and str(v).strip() in VERDICTS],
            f"{tab}: no execution verdict recorded in any field")
        # Ref 04 Expected Result rules: "works correctly", "as expected", "the operation is successful"
        # say nothing a tester can check. Quoted text (a system message, a list value) is the source's
        # own wording and is skipped. Calibrated on 2,309 generated tests (2026-11-15): no hit, so a
        # hit is a real regression, not noise; the single words "successfully" / "properly" alone
        # are not checked - all 21 of their hits were quoted messages or reason values.
        chk([r[2] for r in rows if VAGUE_ER.search(QUOTED.sub("", str(r[9] or "")))],
            f"{tab}: no vague Expected Result (works correctly / as expected / is successful, Ref 04)")
        bad_refs, no_refs, odd = [], [], []
        for r in rows:
            n, lines = step_count(r[8]), points(r[9])
            refs = [int(m.group(1)) for m in map(STEP_REF.match, lines) if m]
            bad_refs += [f"{r[2]}: Step {k}" for k in refs if not 1 <= k <= n]
            odd += [f"{r[2]}: {ln.strip()}" for ln in str(r[9] or "").splitlines() if malformed_ref(ln)]
            if not refs and n > 1 and len(lines) > 1:
                no_refs.append(r[2])
        chk(bad_refs, f"{tab}: every `Step N:` in an Expected Result names a step the test has (Ref 04)")
        chk(odd, f"{tab}: no malformed step reference - write `Step N: ...` (one step, a colon) (Ref 04)")
        if no_refs:
            warn([", ".join(no_refs)], f"{tab}: several steps and expected lines but no `Step N:` reference - "
                                      "start each expected line with the step it follows (Ref 04)")
        shape = []      # issue #7: one refusal hides another when one save carries several empty fields
        for r in rows:
            seen, why = {}, []
            n = 0
            for ln in str(r[8] or "").splitlines():
                n += bool(STEP_NO.match(ln)) or not n
                names = emptied_fields(STEP_NO.sub("", ln), str(r[7] or ""))
                if len(names) > 1:
                    why.append(f"step {n} leaves several fields empty")
                for x in set(names) - {"(several)"}:
                    if x in seen:
                        why.append(f"steps {seen[x]} and {n} both leave '{x}' empty")
                    seen.setdefault(x, n)
            if why:
                shape.append(f"{r[2]}: {'; '.join(why)}")
        warn(shape, f"{tab}: an empty mandatory field is tried once, alone in its step (Ref 03 Mandatory and Unique "
                    "Fields) - split the step, or ignore when the fields are optional")
        if tab == "Detailed Test Cases":
            warn([f"{', '.join(ids)} ({act})" for act, ids in missing_positive(rows).items()],
                 "denied permission test without a positive test of the same action - add the permitted "
                 "role's test (Ref 03), or ignore when no role may do it")

    # A BA answer reaches a test through the finding ID in its GAP flag (Ref 11): an ID with no finding row
    # (a typo, a finding never written) leaves that test out of the update silently.
    findings = {str(r[0]).strip() for t in FINDING_TABS if t in wb.sheetnames
                for r in wb[t].iter_rows(min_row=2, values_only=True) if r and r[0]}
    bad_gaps = []
    for tab in present_tc_tabs:
        for r in data_rows(wb[tab]):
            for v in r[:len(FIELDS)]:
                text = QUOTED.sub("", str(v or ""))
                for m in GAP_REF.finditer(text):
                    ids = FINDING_ID.findall(m.group(1))
                    bad_gaps += [f"{r[2]}: {i}" for i in ids if i not in findings] or \
                        ([] if ids or not m.group(0).startswith("GAP") else [f"{r[2]}: no finding ID"])
                bad_gaps += [f"{r[2]}: {i}" for i in GAP_COLON.findall(text) if i not in findings]
    chk(sorted(set(bad_gaps)), "every GAP (<ID>) names a finding row (Coverage Gaps / Ambiguities / "
                               "TC Clarifications) - a BA answer reaches the test by that ID (Ref 11)")

    # Priority Candidate vs Priority is NOT checked — by decision, not by omission.
    # The conflict that once blocked this was resolved in V5.3 and closed in V5.10:
    # the suites are nested, so the label names the NARROWEST suite a test earns a
    # place in, not a restatement of Priority. A P1 test that is a poor smoke
    # candidate (heavy setup, seeded data, slow) legitimately carries
    # "P2 (regression)". Enforcing a one-to-one mapping would fail correct output.

    if present_tc_tabs:
        ids = [r[2] for t in present_tc_tabs for r in data_rows(wb[t])]
        chk([i for i in set(ids) if ids.count(i) > 1], f"Test Case IDs unique across all tabs ({len(ids)} ids)")
        # The rule is "one sequence per tab, continuing across modules" (Ref 04
        # Section 10, Ref 02 Section 6 ID numbering, V5.21): the number never resets or
        # repeats when the module prefix changes. Each tab has its own sequence —
        # not "monotonic across tabs"; an earlier version conflated the two and
        # failed a correct workbook whose tabs were written in two passes.
        resets = []
        for tab in present_tc_tabs:
            nums = [(str(r[2]).strip(), int(m.group(1))) for r in data_rows(wb[tab])
                    for m in [re.search(r"-(\d+)$", str(r[2]).strip())] if m]
            resets += [f"{tab}: {b[0]} after {a[0]}" for a, b in zip(nums, nums[1:]) if b[1] <= a[1]]
        chk(resets, "Test Case ID sequence never resets or repeats within a tab")
    # Additional Edge Cases is conditional (Ref 05 S25.2 item 7): required only when
    # there are any. Its absence is not a failure; an inconsistent pair is.
    if REC_TAB in wb.sheetnames:
        rec_rows = data_rows(wb[REC_TAB])
        chk([r[2] for r in rec_rows if r[1] != REC_LABEL],
            "every additional edge case carries the mandatory source-separation label")
        rat = find_rationale(wb)
        chk([] if rat else [f"{RATIONALE_TAB} missing"],
            f"'{RATIONALE_TAB}' accompanies the {REC_TAB} tab")
        if rat:
            ws = wb[rat]
            header = [str(c.value).strip() for c in ws[1] if c.value]
            chk([f for f in RATIONALE_FIELDS if f not in header],
                f"{RATIONALE_TAB}: carries the four recommendation-specific fields")
            keyed = {str(r[0]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]}
            rec_ids = {str(r[2]).strip() for r in rec_rows}
            chk(sorted(rec_ids - keyed), "every additional edge case has a rationale row")
            chk(sorted(k for k in keyed - rec_ids if k),
                "every rationale row maps to an existing additional edge case")
            if "Source Status" in header:   # Ref 05 §21.4.1: the kind decides the Expected Result
                si = header.index("Source Status")
                kind = {str(r[0]).strip(): str(r[si] or "").strip()
                        for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]}
                chk([f"{k}: {v!r}" for k, v in kind.items() if v not in SOURCE_STATUS],
                    f"{RATIONALE_TAB}: Source Status is Implicit expectation or Business decision")
                er = {str(r[2]).strip(): str(r[9] or "") for r in rec_rows}
                chk([k for k, v in kind.items() if v == "Business decision" and k in er and not CONFIRM.search(er[k])],
                    "a Business decision edge case carries the BA confirmation sentence")
                chk([k for k, v in kind.items() if v == "Implicit expectation" and k in er and CONFIRM.search(er[k])],
                    "an Implicit expectation edge case states its outcome without the BA confirmation sentence")
            if "Quality Characteristic" in header:   # Ref 05 §21.4: ISO/IEC 25010, one per row
                qi = header.index("Quality Characteristic")
                rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]]
                chk([f"{r[0]}: {r[qi]}" for r in rows if r[qi] and str(r[qi]).strip() not in QUALITY],
                    f"{RATIONALE_TAB}: Quality Characteristic is an ISO/IEC 25010 characteristic")
                empty = [str(r[0]) for r in rows if not str(r[qi] or "").strip()]
                if empty:
                    print(f"WARN  {RATIONALE_TAB}: no Quality Characteristic on {', '.join(empty[:10])} (Ref 05 §21.4)")
    elif find_rationale(wb):
        chk([find_rationale(wb)], f"a rationale tab exists without an {REC_TAB} tab")
    if CHARTER_TAB in wb.sheetnames:   # Ref 05 §21.9
        ws = wb[CHARTER_TAB]
        header = [str(c.value).strip() for c in ws[1] if c.value]
        chk([f for f in CHARTER_FIELDS if f not in header], f"{CHARTER_TAB}: carries its fields")
        if all(f in header for f in CHARTER_FIELDS):
            ix = {f: header.index(f) for f in CHARTER_FIELDS}
            rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]]
            ids = [str(r[ix["Charter ID"]]).strip() for r in rows]
            chk([i for i in ids if not re.match(r"^EXP-([A-Z0-9]+-)?\d+$", i)], f"{CHARTER_TAB}: Charter ID is EXP-<n>")
            chk(sorted({i for i in ids if ids.count(i) > 1}), f"{CHARTER_TAB}: Charter IDs are unique")
            chk([str(r[ix["Charter ID"]]) for r in rows if not re.match(r"\s*Explore\b.+\bwith\b.+\bto discover\b",
                                                                        str(r[ix["Charter"]] or ""), re.I | re.S)],
                f"{CHARTER_TAB}: each charter reads 'Explore <target> with <resources> to discover <information>'")
            chk([str(r[ix["Charter ID"]]) for r in rows if not str(r[ix["Requirement Traceability"]] or "").strip()],
                f"{CHARTER_TAB}: each charter names what triggered it")
            chk([str(r[ix["Charter ID"]]) for r in rows if not isinstance(r[ix["Timebox (min)"]], (int, float))
                 and not str(r[ix["Timebox (min)"]] or "").strip().isdigit()],
                f"{CHARTER_TAB}: each charter has a timebox in minutes")
            val = lambda r, f: str(r[header.index(f)] or "").strip() if f in header else ""
            chk([val(r, "Charter ID") for r in rows if val(r, "Priority") not in ("P1", "P2", "P3")],
                f"{CHARTER_TAB}: Priority is P1, P2 or P3 only")
            chk([val(r, "Charter ID") for r in rows if not val(r, "Module")], f"{CHARTER_TAB}: each charter names its Module")
            chk([val(r, "Charter ID") for r in rows
                 if not (val(r, "Status") == "Not Executed" and not val(r, "N/A Reason"))
                 and not (update and val(r, "Status") == "N/A" and val(r, "N/A Reason"))],
                f"{CHARTER_TAB}: Status is 'Not Executed'" + (" (or N/A with an N/A Reason, update)" if update else ""))

    chk([t for t in REQUIRED_TABS if t not in wb.sheetnames], "every required tab is present")

    if all(t in wb.sheetnames for t in REQUIRED_TABS):
        det = list(wb["Detailed Test Cases"].iter_rows(min_row=2, values_only=True))
        all_rtm = [r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r and r[0]]
        chk([r[0] for r in all_rtm if not str(r[1] or "").strip()], "every RTM row has a Requirement Type")
        rtm = [r for r in all_rtm if r[1]]
        rtm_ids = {r[0] for r in rtm}
        all_tc = {r[2] for t in TC_TABS if t in wb.sheetnames
                  for r in wb[t].iter_rows(min_row=2, values_only=True) if r[2]}

        # forward: a test case may not trace to a requirement the RTM does not carry
        # Every token of Requirement Traceability is an ID the RTM holds. A token with a space is a locator
        # ("Metadata: Acd_Period_Types", Ref 10 §34.2), not an ID, and is left to the agent. The earlier shape
        # regex (XX-...-digits) let BR01 and F-1 through: found in the 2026-11-16 evaluation.
        # A token with a space is read for the ID-like words in it ("UC001-AC01 / UC001-AC99", "BR99 (rule 3)");
        # a locator with no digit ("Metadata: Acd_Period_Types") yields none and is left to the agent.
        def trace_ids(cell):
            out = set()
            for t in (x.strip() for x in re.split(r"[,;\n]+", str(cell or ""))):
                if not t or t in ("—", "-"):
                    continue
                out |= {t} if " " not in t else {w for w in re.findall(r"(?<![\w-])[A-Za-z][\w-]*\d[\w-]*", t)
                                                  if not re.fullmatch(r"v\d+", w, re.I)}   # "BRD v1.3 §7": v1 is not an ID
            return out
        traced = {t for r in det for t in trace_ids(r[10])}
        chk(sorted(traced - rtm_ids), "every requirement traced by a test case appears in the RTM")

        # reverse: an RTM row may not cite a test case that does not exist
        ghosts = sorted({m for r in rtm for m in re.findall(r"(?<![\w-])(?:TC|REC)-[\w-]*\d(?![\w-])", str(r[3] or ""))
                         if m not in all_tc})
        chk(ghosts, "every test case cited by the RTM exists in a test case tab")

        # Ref 05 §13: one vocabulary for Requirement Type, and the rows whose ID says their type use it
        # (a UC row typed Relationship Requirement filters wrong). An AC ID (UC001-AC03) is not a UC row.
        # Ref 10 §34.2: with no AC IDs in the source, each AC / rule / table row is its own RTM row under the
        # use-case ID and typed by its kind - so a use-case-shaped ID takes Use Case or one of those kinds
        # (found by a no-RA run 2026-11-17, which had to invent locator IDs to pass). With an RA the ACs have
        # their own IDs, so a use-case-shaped row stays Use Case.
        UC_KINDS = {"Use Case", "Acceptance Criteria", "Business Rule", "Data Requirement"}

        def allowed_types(rid):
            if re.search(r"-AC\d+$", rid, re.I):
                return {"Acceptance Criteria"}
            t = next((t for p, t in RTM_TYPE_BY_ID if p.match(rid)), None)
            return (UC_KINDS if not ra_path else {"Use Case"}) if t == "Use Case" else ({t} if t else None)
        chk([f"{r[0]} ({r[1]})" for r in rtm
             if str(r[1] or "").strip() not in RTM_TYPES
             or (allowed_types(str(r[0]).strip()) is not None
                 and str(r[1] or "").strip() not in allowed_types(str(r[0]).strip()))],
            f"RTM Requirement Type is one of {sorted(RTM_TYPES)} and matches the row's ID shape (Ref 05 §13)")

        # Ref 05 §25.1 / Ref 12: an "N/A:" note says the requirement has no test; on a linked row it contradicts
        # the status (a restored requirement that kept its removal note, review 2026-11-17).
        head = [str(h or "") for h in next(wb["RTM"].iter_rows(max_row=1, values_only=True))]
        if "Coverage Note" in head:
            ci = head.index("Coverage Note")
            chk([r[0] for r in rtm if len(r) > ci and re.match(r"\s*N/A\s*:", str(r[ci] or "")) and r[4] != "Not Covered"],
                "an 'N/A:' Coverage Note only on a Not Covered RTM row")

        # reverse: a row marked Not Covered must name no test case, and any other
        # status (Covered, Partially Covered) must name at least one (Ref 05 Section 13)
        # Only a Detailed Test Case covers (Ref 05 §13, 2026-11-20): a row naming recommendations only is Not Covered.
        det_ids = {str(r[2]).strip() for r in det if r and r[2] and r[13] != "N/A"}   # an N/A test covers nothing
        chk([r[0] for r in rtm
             if any(i in det_ids for i in re.split(r"[,;\s]+", str(r[3] or ""))) == (r[4] == "Not Covered")],
            "RTM coverage status agrees with the linked test case list on every row (an Additional Edge Case "
            "alone does not cover)")

    # Statistics / dashboard reconciliation — TOTALS ONLY.
    #
    # Per-type and per-priority counts are deliberately not reconciled. Ref 05
    # Section 16 fixes only the builder's tab layout, and real workbooks
    # legitimately count the same label two ways: a statistics tab counting a test
    # case under its primary type, a dashboard counting it under every type it is
    # tagged with, plus per-module sub-tables repeating the same labels. A generic
    # check cannot tell which definition a given cell uses, and an earlier version
    # of it failed three correct workbooks. Pin the layout in Ref 05 first, then
    # this can be widened.
    #
    # Whole-set totals carry no such ambiguity, and they are what actually goes
    # stale when rows are appended after the statistics were written.
    if "Detailed Test Cases" in wb.sheetnames:
        n_det = len(data_rows(wb["Detailed Test Cases"]))
        n_rec = len(data_rows(wb[REC_TAB])) if REC_TAB in wb.sheetnames else 0
        TOTAL = re.compile(r"^(total test cases|test cases \(source[- ]based\)|source[- ]based test cases"
                           r"|total source[- ]based test cases|source[- ]based test cases generated)", re.I)
        RECOM = re.compile(r"^(recommended tests?|total recommended tests?|recommended tests? generated"
                           r"|recommended test count|(total )?additional edge cases?)$", re.I)
        bad = []
        for tab in [t for t in wb.sheetnames if re.search(r"statistic|dashboard|overview", t, re.I)]:
            for row in wb[tab].iter_rows(values_only=True):
                cells = [c for c in row if c is not None]
                if len(cells) < 2 or not isinstance(cells[1], int):
                    continue
                label, value = str(cells[0]).strip(), cells[1]
                exp = n_det if TOTAL.match(label) else n_rec if RECOM.match(label) else None
                if exp is not None and exp != value:
                    bad.append(f"{tab}/{label}: says {value}, actual {exp}")
        chk(bad, "stated total test case counts match the generated rows")

    if ra_path:
        src = load_workbook(ra_path, read_only=True)
        bad = []
        for t in src.sheetnames:
            if t not in wb.sheetnames:
                bad.append(f"{t}: tab missing")
                continue
            a, b = src[t], wb[t]
            if (a.max_row, a.max_column) != (b.max_row, b.max_column):
                bad.append(f"{t}: {a.max_row}x{a.max_column} -> {b.max_row}x{b.max_column}")
                continue
            for i, (ra, rb) in enumerate(zip(a.iter_rows(values_only=True),
                                             b.iter_rows(values_only=True)), 1):
                if ra != rb:
                    bad.append(f"{t}: row {i} changed")
                    break
        chk(bad, "original Requirement Analysis content preserved cell for cell")
    elif no_ra:
        # Without an RA the questions for the BA are workbook tabs (SKILL.md V6.4).
        chk([t for t in ("Coverage Gaps", "Ambiguities") if t not in wb.sheetnames],
            "without an RA, the Coverage Gaps and Ambiguities tabs are present")
    else:
        chk(["--ra not supplied"],
            "Requirement Analysis preservation asserted (pass --ra <file>, or --no-ra when no RA workbook was an input)")

    # Optional (V6): every requirement ID harvested from the source by map_source.py
    # must reach the RTM, as a row of its own or inside a row's ID or description
    # (UC001 is reached by UC001-AC03 or APP-UC001-R05). Without an RA this is the
    # only proof that no story or use case was dropped between the BRD and the tests.
    if source_ids and "RTM" in wb.sheetnames:
        import json
        src = json.loads(open(source_ids, encoding="utf-8").read())
        harvested = src["ids"] if isinstance(src, dict) else src
        if out_of_scope:   # Ref 10 §34.5: a run on part of the source names what it leaves out, with a reason
            oos = json.loads(open(out_of_scope, encoding="utf-8").read())
            oos = oos.get("out_of_scope", []) if isinstance(oos, dict) else oos
            left_out = {str(x.get("Source ID")).strip() for x in oos if str(x.get("Reason") or "").strip()}
            print(f"INFO  {len(left_out)} source ID(s) out of the requested scope (listed in the JSON, not the workbook)")
            harvested = [i for i in harvested if i not in left_out]
        rows = [r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r and r[0]]
        rtm_text = " ".join(f"{r[0]} {r[2] if len(r) > 2 else ''}" for r in rows)
        id_text = " ".join(str(r[0]) for r in rows)
        # Review 2026-11-29: an API operation (map_source.py "api_operations") may not run on into a longer one -
        # createUser is not reached by createUsersWithListInput, GET:/pet not by GET:/pet/{petId} - and is reached
        # only by a Requirement ID, since operationIds are often plain words ("login"). Every other ID keeps the
        # old rule: UC001 by UC001-AC03, F-1 by F-1.2, REQ-12 by REQ-12a, "Covers BR-01/BR-02".
        api_ops = set(src.get("api_operations") or []) if isinstance(src, dict) else set()
        reach = lambda i, text: re.search(r"(?<![A-Za-z0-9])" + re.escape(i)
                                          + (r"(?![A-Za-z0-9_/{])" if i in api_ops else r"(?![0-9])"), text)
        chk([i for i in harvested if not reach(i, id_text if i in api_ops else rtm_text)],
            f"every source ID from {source_ids} reaches the RTM ({len(harvested)} ids)")

    if update:
        chk([] if "Test Change Log" in wb.sheetnames else ["Test Change Log missing"],
            "an update carries the Test Change Log tab (Ref 12)")
        if "RTM" in wb.sheetnames:
            na = {str(r[2]) for t in TC_TABS if t in wb.sheetnames for r in data_rows(wb[t]) if r[13] == "N/A"}
            chk(sorted({f"{r[0]}: {m}" for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r and r[0]
                        for m in re.split(r"[,;\s]+", str(r[3] or "")) if m in na}),
                "no RTM row counts an N/A test as coverage")

    print("\nRESULT:", "ALL CHECKS PASSED" if not fails else f"{len(fails)} CHECK(S) FAILED",
          f"({len(warns)} warning(s) to review)" if warns else "")
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    ra = sys.argv[sys.argv.index("--ra") + 1] if "--ra" in sys.argv else None
    ids = sys.argv[sys.argv.index("--source-ids") + 1] if "--source-ids" in sys.argv else None
    oos = sys.argv[sys.argv.index("--out-of-scope") + 1] if "--out-of-scope" in sys.argv else None
    sys.exit(main(sys.argv[1], ra, "--no-ra" in sys.argv, ids, "--update" in sys.argv, oos))
