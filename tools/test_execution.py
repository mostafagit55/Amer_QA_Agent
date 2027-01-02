"""Execution phase (stage 2, owner decisions 2027-01-01/02). Run: python tools/test_execution.py

- agentex_results.py turns an AgenTeX run folder into the review table the agent stops with;
- the instructions keep the owner's rules: AgenTeX only on request, the user names the suite,
  a stop for review before any bug, manual results told in chat and written by the agent to
  manual-execution-result.md, one bugs/ folder without duplicates, a qa-run.md line per run,
  the test-case workbook not updated.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "skills" / "qa-agent"
SCRIPT = AGENT / "scripts" / "agentex_results.py"

SUMMARY = {
    "schemaVersion": 2, "title": "US-77 run", "date": "2027-01-05",
    "run": {"mode": "parallel", "environment": "qc", "targetUrl": "https://www.saucedemo.com/"},
    "summary": {"total": 4, "passed": 1, "failed": 1, "blocked": 1, "naDescoped": 0, "notRun": 0, "flaky": 1},
    "testCases": [
        {"name": "TC-001 Login", "spec": "test/us77/TC-001.md", "status": "passed",
         "steps": [{"desc": "Click Login", "status": "passed"}]},
        {"name": "TC-002 Add to cart", "spec": "test/us77/TC-002.md", "status": "failed",
         "screenshots": [{"path": "browser-sessions/tc002/screenshots/s3.png", "caption": "badge"}],
         "steps": [{"desc": "Click Login", "status": "passed"},
                   {"desc": "Click \"Add to cart\". Expect: the badge shows 1", "status": "failed",
                    "note": "badge shows 2",
                    "evidence": [{"path": "browser-sessions/tc002/screenshots/s3-badge.png"}]}]},
        {"name": "TC-003 Logout", "spec": "test/us77/TC-003.md", "status": "blocked",
         "steps": [{"desc": "Open the menu", "status": "blocked", "note": "menu button not found"}]},
        {"name": "REC-001 Long name", "spec": "test/us77/REC-001.md", "status": "flaky", "steps": []},
    ],
    "defects": [{"id": 1, "title": "Console errors on every page", "severity": "Low", "scenario": "TC-001",
                 "actual": "401 from telemetry"}],
}


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def text(path):
    return path.read_text(encoding="utf-8")


class Results(unittest.TestCase):
    def folder(self, data=SUMMARY, report=True):
        d = Path(tempfile.mkdtemp()) / "execu_2027-01-05_10-00-00"
        d.mkdir()
        (d / "run-summary.json").write_text(json.dumps(data), encoding="utf-8")
        if report:
            (d / "extent-report.html").write_text("<html></html>", encoding="utf-8")
        return d

    def test_review_table(self):
        d = self.folder()
        r = run(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = r.stdout
        self.assertIn("execu_2027-01-05_10-00-00", out)
        self.assertIn("total 4", out)
        for tid in ("TC-001", "TC-002", "TC-003", "REC-001"):
            self.assertIn(f"| {tid} |", out)
        row = next(l for l in out.splitlines() if l.startswith("| TC-002 |"))
        self.assertIn("failed", row)
        self.assertIn("badge shows 2", row)                           # AgenTeX's reason
        self.assertIn("browser-sessions/tc002/screenshots/s3-badge.png", row)
        self.assertIn("AgenTeX step 2", row)                          # its own step numbering
        row = next(l for l in out.splitlines() if l.startswith("| TC-003 |"))
        self.assertIn("menu button not found", row)
        self.assertIn("Console errors on every page", out)           # defects even on passed tests
        self.assertIn("extent-report.html", out)

    def test_review_edge_shapes(self):
        """Review of 1.0.21: one spec run as several scenarios (sequential mode), a step with no status, a flaky
        symptom, evidence listed twice."""
        data = dict(SUMMARY, testCases=[
            {"name": "TC-007 happy path", "spec": "test/s/TC-007.md", "status": "passed", "steps": []},
            {"name": "TC-007 negative", "spec": "test/s/TC-007.md", "status": "failed",
             "steps": [{"desc": "Save", "note": "boom", "evidence": [{"path": "y.png"}, {"path": "y.png"}]}]},
            {"name": "TC-008", "spec": "test/s/TC-008.md", "status": "flaky", "steps": [],
             "flaky": {"attempt1Symptom": "page timed out"}}])
        out = run(self.folder(data)).stdout
        self.assertIn("TC-007 (TC-007 negative)", out)
        row = next(l for l in out.splitlines() if "TC-007 negative" in l)
        self.assertIn("boom", row)
        self.assertEqual(row.count("y.png"), 1)
        self.assertIn("page timed out", out)

    def test_missing_summary_and_no_report(self):
        d = Path(tempfile.mkdtemp())
        r = run(d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("run-summary.json", r.stdout + r.stderr)
        d = self.folder(report=False)
        r = run(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("no extent-report.html", r.stdout)

    def test_unknown_shape_and_bad_json_fail_clearly(self):
        """Tester of 1.0.21: a real early run wrote specs/tally instead of testCases/summary - an empty table
        would read as 'nothing failed'."""
        r = run(self.folder({"schemaVersion": 2, "specs": [], "tally": {}, "defects": []}))
        self.assertEqual(r.returncode, 1)
        self.assertIn("testCases", r.stdout + r.stderr)
        self.assertIn("specs", r.stdout + r.stderr)
        d = self.folder()
        (d / "run-summary.json").write_text("{not json", encoding="utf-8")
        r = run(d)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)
        (d / "run-summary.json").write_bytes(b"\xef\xbb\xbf" + json.dumps(SUMMARY).encode())     # BOM
        self.assertEqual(run(d).returncode, 0)

    def test_reopen_rule(self):
        self.assertIn("Failed again", text(AGENT / "references" / "execution.md"))

    def test_legacy_summary_without_schema_version(self):
        data = {k: v for k, v in SUMMARY.items() if k not in ("schemaVersion", "run", "defects")}
        r = run(self.folder(data))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("| TC-002 |", r.stdout)


class Instructions(unittest.TestCase):
    def test_skill_points_to_execution(self):
        skill = text(AGENT / "SKILL.md")
        self.assertIn("references/execution.md", skill)
        self.assertRegex(skill.split("---")[1], r"(?i)execut")       # the description names it

    def test_owner_rules(self):
        ex = text(AGENT / "references" / "execution.md")
        for words in ("never starts an AgenTeX run", "suite name", "ask", "stop", "review",
                      "agentex_results.py", "to_agentex.py", "manual-execution-result.md",
                      "not updated", "Seen again", "Retest passed", "question for the BA",
                      "codegen", "bugs/"):
            with self.subTest(words=words):
                self.assertIn(words, ex)

    def test_owner_rules_as_sentences(self):
        """Review of 1.0.21: whole rules, not single words that a contradiction would still contain."""
        ex = " ".join(text(AGENT / "references" / "execution.md").split())
        for rule in ("never starts an AgenTeX run by itself",
                     "A bare \"continue\" never starts it",
                     "**The suite name comes from the user.** Not given: ask for it and wait - never invent one.",
                     "Nothing is written to `bugs/` before the user's answer.",
                     "The test-case workbook is **not updated** by execution",
                     "The user writes nothing else.",
                     "no new number"):
            with self.subTest(rule=rule):
                self.assertIn(rule, ex)
        self.assertNotIn("nothing is recorded before the user's answer", ex)

    def test_work_survives_a_closed_conversation(self):
        """Owner 2027-01-02: a review left open, and a manual run spread over days, are not lost."""
        ex = " ".join(text(AGENT / "references" / "execution.md").split())
        for rule in ("At this stop add the run's line to `qa-run.md` (§5) with `awaiting review` in its Bugs cell",
                     "and the run's line in `qa-run.md` with `in progress` in its Bugs cell",
                     "The file is updated at every result the user gives",
                     "Resuming it is not starting Execution",
                     "closed by the user <yyyy-mm-dd>",
                     "a continued run keeps the workbook it started on"):
            with self.subTest(rule=rule):
                self.assertIn(rule, ex)
        phases = text(AGENT / "references" / "phases.md")
        self.assertIn("an open Execution line (`awaiting review`, `in progress`): resume it", phases)
        for status in ("warning", "viewMismatch", "flaky", "not run", "N/A"):
            self.assertIn(status, ex.split("## 5.")[1])            # Other covers every AgenTeX status

    def test_phases_and_run_file(self):
        phases = text(AGENT / "references" / "phases.md")
        self.assertRegex(phases, r"\| Execution \|")
        self.assertNotIn("Planned: Execution", phases)                   # it is a phase now
        self.assertIn("| Run | Date | Mode |", phases)                  # qa-run.md Execution table
        self.assertIn("| Status |", phases.split("## 3.")[1].split("## 4.")[0].split("| Bug |")[1][:200])


if __name__ == "__main__":
    unittest.main()
