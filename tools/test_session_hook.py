"""Tests for the plugin's SessionStart hook. Run: python tools/test_session_hook.py

The hook tells Claude, at the start of every conversation where the plugin is enabled, to use the
QA Agent for QA work - the same effect as a CLAUDE.md line, without writing to the user's project.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_skills  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "hooks" / "hooks.json"
SCRIPT = ROOT / "hooks" / "session_start.py"


class SessionStartHook(unittest.TestCase):
    def test_hooks_json_runs_the_script_at_session_start(self):
        config = json.loads(HOOKS.read_text(encoding="utf-8"))
        commands = [h["command"] for group in config["hooks"]["SessionStart"] for h in group["hooks"]]
        self.assertEqual(len(commands), 1)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/session_start.py", commands[0])

    def test_script_prints_session_start_context_naming_the_skill(self):
        out = subprocess.run([sys.executable, str(SCRIPT)], input="{}", capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
        spec = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(spec["hookEventName"], "SessionStart")
        self.assertIn("qa-agent:qa-agent", spec["additionalContext"])

    def test_script_ignores_bad_input(self):
        run = subprocess.run([sys.executable, str(SCRIPT)], input="not json", capture_output=True,
                             text=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0)
        json.loads(run.stdout)

    def test_install_copies_the_hooks_folder(self):
        self.assertNotIn("hooks", sync_skills.NOT_INSTALLED)

    def test_readme_gives_both_install_scopes(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("--scope user", readme)
        self.assertIn("--scope project", readme)


if __name__ == "__main__":
    unittest.main()
