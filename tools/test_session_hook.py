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


def hook_command():
    config = json.loads(HOOKS.read_text(encoding="utf-8"))
    return config["hooks"]["SessionStart"][0]["hooks"][0]["command"]


def session_context():
    out = subprocess.run([sys.executable, str(SCRIPT)], input="{}", capture_output=True,
                         text=True, encoding="utf-8", check=True).stdout
    return json.loads(out)["hookSpecificOutput"]["additionalContext"]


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

    def test_context_leaves_out_test_code_and_work_on_the_skills(self):
        text = session_context()
        self.assertIn("business requirements", text)
        self.assertIn("unit tests", text)
        self.assertIn("automation code", text)
        self.assertIn("the QA skills themselves", text)

    def test_context_says_what_to_do_when_a_named_skill_is_missing(self):
        text = session_context()
        self.assertIn("not found", text)
        self.assertIn("never do it by hand", text)

    def run_command(self, command):
        command = command.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT).replace("\\", "/"))
        run = subprocess.run(command, shell=True, input="{}", capture_output=True, text=True,
                             encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_hook_command_runs_as_written(self):
        self.assertEqual(self.run_command(hook_command())["hookSpecificOutput"]["hookEventName"],
                         "SessionStart")

    def test_hook_command_falls_back_when_the_first_python_name_is_missing(self):
        command = hook_command()
        first = command.split()[0]
        broken = command.replace(first, "no-such-python-xyz", 1)
        self.assertIn("||", broken)
        self.assertEqual(self.run_command(broken)["hookSpecificOutput"]["hookEventName"],
                         "SessionStart")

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
