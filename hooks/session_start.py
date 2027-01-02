"""SessionStart hook: tells Claude to use the QA Agent for QA work in this conversation.

It does what a line in the project's CLAUDE.md would do, without writing to the project. It runs
wherever the plugin is enabled: every project for a user-scope install, one project for a project
or local install. It reads nothing and writes nothing.
"""
import json
import sys

CONTEXT = (
    "The QA Agent plugin is installed. For QA work on business requirements - requirement "
    "analysis (a BRD, user stories, acceptance criteria, a work item), test cases designed from "
    "them, executing those test cases (AgenTeX or manual), or a bug report - use the qa-agent:qa-agent skill and follow it, even when the user "
    "does not name it. It is not for writing test code (unit tests, automation code) or for "
    "changing the QA skills themselves. If a QA skill or slash command the user names is not "
    "found, use qa-agent:qa-agent instead and never do it by hand. If the user asks for another "
    "way, do what they ask."
)


def main():
    sys.stdin.read()  # the hook input is not needed
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": CONTEXT}}))


if __name__ == "__main__":
    main()
