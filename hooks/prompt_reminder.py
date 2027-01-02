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
    r"(?:with|بـ|ب) ?agentex|manual execution|تنفيذ يدوي|"
    r"(?:هنفذ|نفذ|نفّذ|هشغلهم) (?:manual|مانيوال|يدوي)|"
    r"تحليل|حلل|ريكويرمنت|متطلب|تست(?:ات|س|ة)?\b|تيست|اختبار|باج|\bبق\b",
    re.I)
NOT_QA = re.compile(r"unit ?tests?|automation|playwright|selenium|pytest|jest|cypress", re.I)
NAMED = re.compile(r"qa-agent:|qa agent", re.I)   # the agent or one of its skills, named on purpose

REMINDER = (
    "QA Agent reminder: if this message is QA work on business requirements (requirement "
    "analysis, test cases designed from requirements, executing them, or a bug report), use the qa-agent:qa-agent "
    "skill and follow it; it runs the bundled QA skills itself, with the run folder. If a QA skill "
    "or slash command named in the message is not found, use qa-agent:qa-agent instead, not a "
    "bundled skill directly; never do this work by hand unless the user asks for another way. "
    "Not for writing test code or for changing the QA skills themselves."
)


def main():
    try:
        # bytes, not text: on Windows sys.stdin decodes as cp1252 and Arabic would never match
        prompt = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}").get("prompt") or ""
    except (ValueError, AttributeError, UnicodeDecodeError):
        return
    if not isinstance(prompt, str) or NAMED.search(prompt) or NOT_QA.search(prompt):
        return
    if QA.search(prompt):
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": REMINDER}}))


if __name__ == "__main__":
    main()
