"""Copy the latest QA skills into the qa-agent plugin and record their fingerprints.

Run after any change to the skills, from anywhere:
    python "<qa-agent folder>/tools/sync_skills.py" [--install] [--bump]

- source: the working folders in the Prompts&Skills workspace; where they are missing
  (another machine), or with --from-synced, the copies synced from claude.ai
  (~/.claude/skills/synced/*/<name>/);
- copies the skills into qa-agent/skills/<name>/ (whole folder,
  no __pycache__), then checks every file is byte-identical to its source; it never
  deletes - a file the source dropped is reported for removal by hand;
- writes each skill's changelog fingerprint into the table in skills/qa-agent/SKILL.md
  (the orchestrator skill; never overwritten by the copy);
- --bump raises the patch number of .claude-plugin/plugin.json;
- --install copies the whole plugin to ~/.claude/skills/qa-agent/ and checks it, without
  tools/ and without the stale root SKILL.md and references/ (moved to skills/qa-agent/;
  left in the source until the owner deletes them).
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
WORKSPACE = PLUGIN.parent
SKILLS = {
    "qa-requirements-analysis": (WORKSPACE / "Requirements Analysis" / "qa-requirements-analysis", "CHANGELOG.md"),
    "business-requirements-test-cases-generator": (
        WORKSPACE / "Test cases Generator" / "business-requirements-test-cases-generator", "V6-CHANGELOG.md"),
    "bug-report-writer": (WORKSPACE / "Bug Report Writer" / "bug-report-writer", "CHANGELOG.md"),
}
INSTALLED = Path.home() / ".claude" / "skills" / "qa-agent"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc")
ORCHESTRATOR = "qa-agent"                       # skills/qa-agent: written here, never copied over
NOT_INSTALLED = {"tools", ".git", "SKILL.md", "references"}   # plugin-root entries; the last two are stale


def install_ignore(d, names):
    skip = set(IGNORE(d, names))
    if Path(d).resolve() == PLUGIN:
        skip |= NOT_INSTALLED & set(names)
    return skip


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts}


def fingerprint(path):
    """Line endings do not count: a Git checkout may hold the file with LF or CRLF."""
    return hashlib.sha1(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def copy_tree(src, dst, ignore=IGNORE, expected=None):
    """Copy over dst (never deletes). A file left in dst that the source no longer
    has is reported, so the owner can remove it by hand."""
    shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)
    want = expected if expected is not None else files(src)
    have = files(dst)
    stale = sorted(set(have) - set(want))
    if stale:
        print(f"WARNING: {dst} holds files the source no longer has (remove by hand): {stale}")
    if any(have.get(k) != v for k, v in want.items()):
        sys.exit(f"ERROR: copy of {src} differs from its source")


def synced_copy(name):
    """The copy synced from claude.ai, if exactly one exists."""
    found = [p for p in (Path.home() / ".claude" / "skills" / "synced").glob(f"*/{name}") if (p / "SKILL.md").is_file()]
    if len(found) > 1:
        sys.exit(f"ERROR: more than one synced copy of {name}: {found}")
    return found[0] if found else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--bump", action="store_true")
    ap.add_argument("--from-synced", action="store_true",
                    help="take the skills from the copies synced from claude.ai even when the working folders exist")
    args = ap.parse_args()

    skill_md = PLUGIN / "skills" / ORCHESTRATOR / "SKILL.md"
    if ORCHESTRATOR in SKILLS:
        sys.exit(f"ERROR: {ORCHESTRATOR} must not be a synced skill")
    text = skill_md.read_text(encoding="utf-8")
    for name, (src, changelog) in SKILLS.items():
        if args.from_synced or not (src / "SKILL.md").is_file():
            synced = synced_copy(name)
            if synced is None:
                sys.exit(f"ERROR: {name}: no working folder at {src} and no copy synced from claude.ai")
            print(f"{name}: taking the copy synced from claude.ai ({synced})")
            src = synced
        if not (src / "SKILL.md").is_file():
            sys.exit(f"ERROR: no SKILL.md in {src}")
        copy_tree(src, PLUGIN / "skills" / name)
        fp = fingerprint(src / changelog)
        text, n = re.subn(rf"(\| `{re.escape(name)}` \|[^\n]*?\| )`[0-9a-f]{{12}}`", rf"\g<1>`{fp}`", text)
        if n != 1:
            sys.exit(f"ERROR: fingerprint row for {name} not found in {skill_md}")
        print(f"{name}: copied, fingerprint {fp}")
    skill_md.write_text(text, encoding="utf-8")

    if args.bump:
        manifest = PLUGIN / ".claude-plugin" / "plugin.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        major, minor, patch = (int(x) for x in data["version"].split("."))
        data["version"] = f"{major}.{minor}.{patch + 1}"
        manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print("version", data["version"])

    if args.install:
        expected = {k: v for k, v in files(PLUGIN).items()
                    if k.split("/")[0] not in NOT_INSTALLED}
        copy_tree(PLUGIN, INSTALLED, install_ignore, expected)
        print("installed to", INSTALLED)


if __name__ == "__main__":
    main()
