"""Tests for the UserPromptSubmit reminder. Run: python tools/test_prompt_hook.py

A SessionStart context alone was ignored in a real run (2026-12-31): the first message was a
slash command for a QA skill that was not installed, and Claude did the analysis by hand for the
rest of the session. The reminder repeats the rule on the message itself when it looks like QA work.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "hooks" / "hooks.json"
SCRIPT = ROOT / "hooks" / "prompt_reminder.py"


def remind(prompt, raw=None):
    # raw UTF-8 bytes, as Claude Code sends them, with no Python encoding override in force
    data = raw if raw is not None else json.dumps({"prompt": prompt}, ensure_ascii=False)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    run = subprocess.run([sys.executable, str(SCRIPT)], input=data.encode("utf-8"),
                         capture_output=True, env=env)
    assert run.returncode == 0, run.stderr
    out = run.stdout.decode("utf-8")
    if not out.strip():
        return None
    spec = json.loads(out)["hookSpecificOutput"]
    assert spec["hookEventName"] == "UserPromptSubmit"
    return spec["additionalContext"]


class PromptReminder(unittest.TestCase):
    def test_registered_for_user_prompt_submit(self):
        config = json.loads(HOOKS.read_text(encoding="utf-8"))
        commands = [h["command"] for g in config["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        self.assertEqual(len(commands), 1)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/prompt_reminder.py", commands[0])
        self.assertIn("||", commands[0])

    def test_qa_requests_get_the_reminder(self):
        for prompt in ("/qa-requirements-analysis:qa-requirements-analysis",
                       "MFG-BOM-001 اعمل Analysis للريكويرمنت دى",
                       "write test cases for story.md",
                       "Full QA for story 1535",
                       "اكتب bug report للمشكلة دي",
                       "حلل المتطلبات دي",
                       "اعمل تستات للستوري",
                       "اعمل تيست كيسز للموديول ده",
                       "سجل بق في الحفظ",
                       "execute the tests with AgenTeX, suite us77",
                       "نفذ التست كيسز بتاعة SD-PILOT بـ AgenTeX",
                       "هنفذ manual النهارده",
                       "هنفذ مانيوال النهارده"):
            with self.subTest(prompt=prompt):
                text = remind(prompt)
                self.assertIsNotNone(text)
                self.assertIn("qa-agent:qa-agent", text)
                self.assertIn("not found", text)
                self.assertIn("executing", text)

    def test_other_requests_get_nothing(self):
        for prompt in ("write unit tests for calc.py",
                       "add playwright automation for the login page",
                       "fix the typo in the README",
                       "Use the QA agent: Full QA for story 1535",
                       "/qa-agent:qa-agent test cases for UC002",
                       "/qa-agent:qa-requirements-analysis BRD.docx",
                       "انت تستخدم ايه هنا؟",
                       "هو ده بقى شغال؟",
                       "run the tests",
                       "please run the tests and fix failures",
                       "agentex plugin install error",
                       "مانيوال الجهاز فين"):
            with self.subTest(prompt=prompt):
                self.assertIsNone(remind(prompt))

    def test_bad_input_gives_nothing_and_exit_0(self):
        self.assertIsNone(remind(None, raw="not json"))
        self.assertIsNone(remind(None, raw=""))


if __name__ == "__main__":
    unittest.main()
