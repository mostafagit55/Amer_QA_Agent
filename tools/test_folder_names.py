"""Run-folder names in the QA Agent's instructions. Run: python tools/test_folder_names.py

New runs use `QA Activities/<scope>/` with `Requirements Analysis/` and `Test Cases/`; a run
made before 1.0.19 (`qa-runs/<scope>/` with `ra/` and `td/`) keeps its names where it is.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = ROOT / "skills" / "qa-agent"
DOCS = [AGENT / "SKILL.md", *sorted((AGENT / "references").glob("*.md")), ROOT / "README.md"]
OLD = re.compile(r"`(?:qa-runs|ra|td)[/\\]|qa-runs[/\\]<|qa-runs\\US|^├── (?:ra|td)\\", re.M)


def text(path):
    return path.read_text(encoding="utf-8")


class FolderNames(unittest.TestCase):
    def test_new_names_are_used(self):
        skill = text(AGENT / "SKILL.md")
        for name in ("`QA Activities/<scope>/`", "`Requirements Analysis/`", "`Test Cases/`"):
            self.assertIn(name, skill)

    def test_old_names_only_in_the_legacy_rule(self):
        for doc in DOCS:
            body = text(doc)
            if doc.name == "phases.md":   # the legacy rule itself, phases.md §6
                body = body[:body.index("## 6. Runs made before 1.0.19")]
            for line in body.splitlines():
                if OLD.search(line) and "§6" not in line:
                    with self.subTest(doc=doc.name, line=line[:90]):
                        self.assertRegex(line, r"(?i)before 1\.0\.19|old run|legacy")

    def test_legacy_runs_are_found_and_continued_in_place(self):
        phases = text(AGENT / "references" / "phases.md")
        section = phases[phases.index("Runs made before 1.0.19"):][:900]
        for words in ("`qa-runs/`", "`ra/`", "`td/`", "both", "where it is", "BUG-"):
            self.assertIn(words, section)


if __name__ == "__main__":
    unittest.main()
