"""Tests for the bundled-skill fingerprints. Run: python tools/test_sync_skills.py

A Git checkout may hold the changelogs with LF or CRLF line endings; the QA Agent's check of its
bundled skills must give the same answer for both.
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_skills  # noqa: E402

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SKILL_MD = (SKILLS / "qa-agent" / "SKILL.md").read_text(encoding="utf-8")


class Fingerprints(unittest.TestCase):
    def both(self, data):
        lf = data.replace(b"\r\n", b"\n")
        for name, raw in (("LF", lf), ("CRLF", lf.replace(b"\n", b"\r\n"))):
            with tempfile.TemporaryDirectory() as d:
                p = Path(d, "changelog.md")
                p.write_bytes(raw)
                yield name, p

    def documented(self, path):
        """The fingerprint as the command written in SKILL.md computes it."""
        code = re.search(r'python -c "(import hashlib[^"]+)" <file>', SKILL_MD).group(1)
        return subprocess.run([sys.executable, "-c", code, str(path)], capture_output=True, text=True, check=True).stdout.strip()

    def test_table_matches_the_bundled_skills_for_both_line_endings(self):
        rows = re.findall(r"\| `([\w-]+)` \| `([\w.-]+)` \|[^\n|]*\| `([0-9a-f]{12})` \|", SKILL_MD)
        self.assertEqual({r[0] for r in rows}, set(sync_skills.SKILLS))
        for skill, changelog, expected in rows:
            for ending, path in self.both((SKILLS / skill / changelog).read_bytes()):
                with self.subTest(skill=skill, ending=ending):
                    self.assertEqual(sync_skills.fingerprint(path), expected)
                    self.assertEqual(self.documented(path), expected)


if __name__ == "__main__":
    unittest.main()
