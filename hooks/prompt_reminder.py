"""UserPromptSubmit hook: repeats the QA Agent rule on a message that looks like QA work.

The SessionStart context is read once; later in a session, or after a slash command that was
not found, Claude can drift into doing the work by hand. This puts the rule next to the message
itself. It prints nothing for other messages, for test code (unit tests, automation), and when
the message already names the QA Agent. It reads only the message and writes nothing.
"""
import json
import re
import sys

QA = re.compile(
    r"analy[sz]|requirement|\bBRD\b|\bSRS\b|\bRA\b|user stor|acceptance criteria|"
    r"test ?cases?|test scenarios?|test design|full qa|bug report|bug-report|"
    r"تحليل|حلل|ريكويرمنت|متطلب|تست|اختبار|باج",
    re.I)
NOT_QA = re.compile(r"unit ?tests?|automation|playwright|selenium|pytest|jest|cypress", re.I)
NAMED = re.compile(r"qa-agent:qa-agent|qa agent", re.I)

REMINDER = (
    "QA Agent reminder: if this message is QA work on business requirements (requirement "
    "analysis, test cases designed from requirements, or a bug report), use the qa-agent:qa-agent "
    "skill and follow it; it runs the bundled QA skills itself, with the run folder. If a QA skill "
    "or slash command named in the message is not found, use qa-agent:qa-agent instead, not a "
    "bundled skill directly; never do this work by hand unless the user asks for another way."
)


def main():
    try:
        prompt = json.loads(sys.stdin.read() or "{}").get("prompt") or ""
    except (ValueError, AttributeError):
        return
    if not isinstance(prompt, str) or NAMED.search(prompt) or NOT_QA.search(prompt):
        return
    if QA.search(prompt):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": REMINDER}}))


if __name__ == "__main__":
    main()
