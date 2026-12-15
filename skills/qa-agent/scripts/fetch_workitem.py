#!/usr/bin/env python3
"""Read one work item from Azure DevOps (Services or Server) and write it as source files.

    python fetch_workitem.py --url <collection or organization URL> --project "<project>" --id 1535 --out "<folder>"
    python fetch_workitem.py ... --id 1535 --check      prints the current revisions only (no files)

Read only: every request is a GET, redirects are refused (the token is never sent to another
address), and the token is read from the AZURE_DEVOPS_PAT environment variable (a PAT with Work
Items: Read is enough); it is never printed or written anywhere.

Writes into --out, one set per revision, never over an existing file:
  workitem-<id> rev<N>.md          the work item itself: fields, description, acceptance criteria,
                                   other text fields, comments, Figma links, attachments and
                                   inline images, other links, and the list of linked items
  workitem-<id> rev<N> - tests.md  the linked test cases with their steps (existing tests)
  workitem-<id> rev<N> - context.md  parent (with its comments), children, related and other
                                   linked work items (context, not the item's own requirements)
  workitem-<id> rev<N>.json        the facts the QA Agent records: id, revision, changed date, URL,
                                   linked items with their revisions, Figma links, attachments
--check prints the work item's revision and every linked item's revision as JSON.
Exit code 0 on success, 1 with an ERROR line otherwise.
"""
import argparse
import base64
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

API_VERSIONS = ("7.0", "6.0", "5.1", "5.0")
COMMENT_VERSIONS = ("7.0-preview.3", "6.0-preview.3", "5.1-preview.3", "5.0-preview.2")
FIGMA = re.compile(r"https?://(?:www\.)?figma\.com/[^\s\"'<>)\]]+", re.I)
TEXT_SKIP = {"System.Description", "Microsoft.VSTS.Common.AcceptanceCriteria", "System.History",
             "Microsoft.VSTS.TCM.Steps", "System.Title", "Microsoft.VSTS.TCM.LocalDataSource",
             "Microsoft.VSTS.TCM.Parameters"}
REL_NAMES = {
    "System.LinkTypes.Hierarchy-Reverse": "parent",
    "System.LinkTypes.Hierarchy-Forward": "child",
    "System.LinkTypes.Related": "related",
    "Microsoft.VSTS.Common.TestedBy-Forward": "tested_by",
    "Microsoft.VSTS.Common.TestedBy-Reverse": "tested_by",   # a story-to-test link is found under either name
    "System.LinkTypes.Dependency-Forward": "successor",
    "System.LinkTypes.Dependency-Reverse": "predecessor",
    "System.LinkTypes.Duplicate-Forward": "duplicate",
    "System.LinkTypes.Duplicate-Reverse": "duplicate_of",
}
CONTEXT = (("parent", "Parent"), ("child", "Children (stories, tasks, sub-tasks)"), ("related", "Related items"),
           ("predecessor", "Predecessors"), ("successor", "Successors"),
           ("duplicate", "Duplicates"), ("duplicate_of", "Duplicate of"))


class Failure(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        host = urllib.parse.urlsplit(newurl).netloc
        raise Failure(f"the server redirected ({code}) to {host}; the token is not sent to another address - "
                      f"use the address it redirects to as --url")


OPENER = urllib.request.build_opener(NoRedirect)


class Client:
    def __init__(self, base, project, token):
        self.base = base.rstrip("/")
        self.project = project
        self.auth = "Basic " + base64.b64encode((":" + token).encode()).decode()
        self.api = None

    def get(self, path, params=None, versions=None):
        """GET <base>/<project>/_apis/<path>; tries the API versions the server may support."""
        last = None
        for v in (versions or ([self.api] if self.api else API_VERSIONS)):
            q = dict(params or {}, **{"api-version": v})
            url = f"{self.base}/{urllib.parse.quote(self.project)}/_apis/{path}?{urllib.parse.urlencode(q)}"
            req = urllib.request.Request(url, headers={"Authorization": self.auth, "Accept": "application/json"})
            try:
                with OPENER.open(req, timeout=60) as r:
                    raw = r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")[:300]
                if e.code in (401, 403):
                    raise Failure(f"the server refused the token ({e.code}). Check AZURE_DEVOPS_PAT: valid, not "
                                  f"expired, with Work Items: Read on this collection and project.")
                if e.code == 404 and "VersionNotSupported" not in body and "api-version" not in body.lower():
                    raise LookupError(path) from None
                last = f"{e.code} {body}"
                continue
            except urllib.error.URLError as e:
                raise Failure(f"cannot reach {self.base}: {e.reason}")
            except (TimeoutError, ConnectionError) as e:
                raise Failure(f"the connection to {self.base} failed: {e}")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                raise Failure("the server answered with a web page, not data - check the URL (collection or "
                              "organization) and that the token is accepted")
            if versions is None:
                self.api = v
            return data
        raise Failure(f"the server supports none of the API versions tried for {path}: {last}")


class Text(HTMLParser):
    """HTML (Azure rich text) to plain text that keeps paragraphs, lists, tables, links and images."""

    def __init__(self, images):
        super().__init__(convert_charrefs=True)
        self.out, self.href, self.lists, self.images = [], None, [], images

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("p", "div", "br", "tr", "h1", "h2", "h3", "h4"):
            if not (self.out and self.out[-1].endswith(("- ", ". "))):   # no blank line right after a bullet
                self.out.append("\n")
        elif tag == "li":
            indent = "  " * max(len(self.lists) - 1, 0)
            if self.lists and self.lists[-1][0] == "ol":
                self.lists[-1][1] += 1
                self.out.append(f"\n{indent}{self.lists[-1][1]}. ")
            else:
                self.out.append(f"\n{indent}- ")
        elif tag in ("ul", "ol"):
            self.lists.append([tag, 0])
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag == "a":
            self.href = a.get("href")
        elif tag == "img":
            src = a.get("src", "")
            self.images.append(src)
            self.out.append(f" [image: {a.get('alt') or src}] ")

    def handle_endtag(self, tag):
        if tag in ("ul", "ol") and self.lists:
            self.lists.pop()
            self.out.append("\n")
        elif tag == "a" and self.href:
            self.out.append(f" <{self.href}>")
            self.href = None
        elif tag in ("p", "div", "h1", "h2", "h3", "h4", "table"):
            self.out.append("\n")

    def handle_data(self, data):
        self.out.append(data)


def text(value, images=None):
    if value is None:
        return ""
    s = str(value)
    if "<" in s and ">" in s:
        p = Text(images if images is not None else [])
        p.feed(s)
        s = "".join(p.out)
    s = html.unescape(s).replace("\xa0", " ")
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def figma_in(value):
    return [u.rstrip(".,;") for u in FIGMA.findall(html.unescape(value))] if isinstance(value, str) else []


def steps(xml_text):
    """Test case steps (Microsoft.VSTS.TCM.Steps XML) to numbered action / expected lines."""
    if not xml_text:
        return []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return [text(xml_text)]
    out, n = [], 0
    for el in root:
        n += 1
        if el.tag == "compref":
            out.append(f"{n}. (shared steps, work item {el.get('ref')} - not expanded)")
            continue
        ps = [text(p.text) for p in el.findall("parameterizedString")]
        action, expected = (ps + ["", ""])[:2]
        out.append(f"{n}. {action}" + (f"\n   Expected: {expected}" if expected else ""))
    return out


def comments(c, wid):
    for v in COMMENT_VERSIONS:
        try:
            got, token = [], None
            for _ in range(20):   # 200 per page
                params = {"$top": 200, **({"continuationToken": token} if token else {})}
                d = c.get(f"wit/workItems/{wid}/comments", params, versions=(v,))
                got += [(x.get("createdBy", {}).get("displayName", ""), x.get("createdDate", "")[:10], x.get("text"))
                        for x in d.get("comments", [])]
                token = d.get("continuationToken")
                if not token:
                    break
            return got
        except (Failure, LookupError):
            continue
    # older servers: comments are the System.History values of the revisions
    d = c.get(f"wit/workitems/{wid}/updates", {"$top": 1000})
    return [(u.get("revisedBy", {}).get("displayName", ""), str(u.get("revisedDate", ""))[:10],
             (u.get("fields") or {}).get("System.History", {}).get("newValue"))
            for u in d.get("value", []) if (u.get("fields") or {}).get("System.History", {}).get("newValue")]


def item(c, wid):
    return c.get(f"wit/workitems/{wid}", {"$expand": "relations"})


def wid_of(url):
    m = re.search(r"/workItems/(\d+)$", url or "", re.I)
    return int(m.group(1)) if m else None


def field_block(f):
    lines = []
    for label, key in (("Type", "System.WorkItemType"), ("State", "System.State"), ("Area", "System.AreaPath"),
                       ("Iteration", "System.IterationPath"), ("Tags", "System.Tags"),
                       ("Assigned to", "System.AssignedTo"), ("Priority", "Microsoft.VSTS.Common.Priority")):
        v = f.get(key)
        if isinstance(v, dict):
            v = v.get("displayName")
        if v not in (None, ""):
            lines.append(f"- {label}: {v}")
    return lines


def body(f, heading, images):
    out = []
    for label, key in (("Description", "System.Description"), ("Acceptance Criteria", "Microsoft.VSTS.Common.AcceptanceCriteria")):
        t = text(f.get(key), images)
        if t:
            out += [f"{heading} {label}", "", t, ""]
    for key, v in sorted(f.items()):   # other rich-text fields (custom fields such as business rules)
        if key in TEXT_SKIP or not isinstance(v, str) or "<" not in v or ">" not in v:
            continue
        t = text(v, images)
        if t:
            out += [f"{heading} {key.split('.')[-1]}", "", t, ""]
    return out


def links(w):
    linked, attachments, hyperlinks, other = {}, [], [], []
    for r in w.get("relations") or []:
        kind = REL_NAMES.get(r.get("rel"))
        attrs = r.get("attributes") or {}
        if kind and wid_of(r.get("url")):
            linked.setdefault(kind, []).append(wid_of(r["url"]))
        elif r.get("rel") == "AttachedFile":
            attachments.append(attrs.get("name") or r.get("url"))
        elif r.get("rel") == "Hyperlink":
            hyperlinks.append(r.get("url"))
        else:
            other.append(f"{attrs.get('name') or r.get('rel')}: {r.get('url')}")
    return linked, attachments, hyperlinks, other


def run(a, c):
    w = item(c, a.id)
    f = w.get("fields", {})
    linked, attachments, hyperlinks, other = links(w)
    fetched = {}
    for kind, ids in linked.items():
        for i in ids:
            try:
                fetched[i] = item(c, i)
            except LookupError:
                fetched[i] = None
    revs = {str(i): (x or {}).get("rev") for i, x in fetched.items()}
    if a.check:
        print(json.dumps({"id": a.id, "rev": w.get("rev"), "changed": f.get("System.ChangedDate"),
                          "type": f.get("System.WorkItemType"), "title": f.get("System.Title"), "linked_revs": revs},
                         ensure_ascii=False))
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"workitem-{a.id} rev{w.get('rev')}"
    if (out / f"{stem}.md").exists() and (out / f"{stem}.json").exists():
        print(f"Unchanged: {out / (stem + '.md')} already holds revision {w.get('rev')}")
        return
    link = f"{a.url.rstrip('/')}/{urllib.parse.quote(a.project)}/_workitems/edit/{a.id}"
    images, figma = [], {}

    def note_figma(where, *values):
        for v in values:
            for u in figma_in(v):
                figma.setdefault(u, where)

    md = [f"# {f.get('System.WorkItemType', 'Work item')} {a.id}: {f.get('System.Title', '')}", ""]
    md += field_block(f) + [f"- Revision: {w.get('rev')} (changed {str(f.get('System.ChangedDate', ''))[:10]})",
                            f"- Link: {link}", ""]
    md += body(f, "##", images)
    cm = comments(c, a.id)
    md += ["## Comments", ""] + ([f"- {who} ({when}): {text(t, images)}" for who, when, t in cm] or ["(none)"]) + [""]
    note_figma("this work item", *f.values(), *[t for _, _, t in cm], *hyperlinks)

    tests, context = [], []
    for kind, title in (("tested_by", "Linked test cases"),) + CONTEXT:
        ids = linked.get(kind) or []
        if not ids:
            continue
        target = tests if kind == "tested_by" else context
        target += [f"## {title}", ""]
        for i in ids:
            x = fetched.get(i)
            if x is None:
                target += [f"### {i} (not readable with this token)", ""]
                continue
            xf = x.get("fields", {})
            target += [f"### {xf.get('System.WorkItemType', '')} {i}: {xf.get('System.Title', '')}", ""] + field_block(xf) + [""]
            if kind == "tested_by" or xf.get("System.WorkItemType") == "Test Case":
                st = steps(xf.get("Microsoft.VSTS.TCM.Steps"))
                target += (["#### Steps", ""] + st + [""]) if st else []
            target += body(xf, "####", images)
            if kind == "parent":
                pc = comments(c, i)
                if pc:
                    target += ["#### Comments", ""] + [f"- {who} ({when}): {text(t, images)}" for who, when, t in pc] + [""]
            note_figma(f"{kind} {i}", *xf.values())

    md += ["## Figma links", ""] + ([f"- {u} (in {where})" for u, where in sorted(figma.items())] or ["(none)"]) + [""]
    md += ["## Attachments", ""] + ([f"- {n}" for n in attachments] or ["(none)"]) + [""]
    if images:
        md += ["## Images inside the text", ""] + [f"- {s}" for s in dict.fromkeys(images)] + [""]
    rest = [u for u in hyperlinks if not FIGMA.search(u or "")] + other
    if rest:
        md += ["## Other links", ""] + [f"- {u}" for u in rest] + [""]
    names = {"tested_by": "test case"} | {k: k.replace("_", " ") for k, _ in CONTEXT}
    md += ["## Linked items", ""]
    # number and type only: a linked item's title often carries its own requirement ID, which would
    # be mapped as an ID of this work item (titles are in the tests and context files)
    md += [f"- {names[k]}: work item {i} ({((fetched.get(i) or {}).get('fields') or {}).get('System.WorkItemType', 'not readable')})"
           for k, ids in linked.items() for i in ids] or ["(none)"]
    if tests:
        md += ["", f"Their test steps: `{stem} - tests.md`."]
    if context:
        md += ["", f"Their text: `{stem} - context.md`."]
    md.append("")

    meta = {"id": a.id, "rev": w.get("rev"), "changed": f.get("System.ChangedDate"), "type": f.get("System.WorkItemType"),
            "title": f.get("System.Title"), "url": link, "api_version": c.api, "linked": linked, "linked_revs": revs,
            "figma": figma, "attachments": attachments, "images": list(dict.fromkeys(images)), "comments": len(cm)}
    if tests:
        (out / f"{stem} - tests.md").write_text("\n".join([f"# Test cases linked to {a.id} (existing tests)", ""] + tests),
                                               encoding="utf-8")
    if context:
        (out / f"{stem} - context.md").write_text(
            "\n".join([f"# Work items linked to {a.id} (context, not its own requirements)", ""] + context), encoding="utf-8")
    (out / f"{stem}.md").write_text("\n".join(md), encoding="utf-8")
    (out / f"{stem}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out / (stem + '.md')}: {meta['type']} {a.id} rev {meta['rev']}, api {c.api}; comments {len(cm)}; "
          + ", ".join(f"{k} {len(v)}" for k, v in linked.items())
          + f"; figma {len(figma)}; attachments {len(attachments)}; inline images {len(meta['images'])}")


def main():
    try:   # Arabic titles on a Windows console
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="collection URL (Server) or organization URL (Services)")
    ap.add_argument("--project", required=True)
    ap.add_argument("--id", required=True, type=int)
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true", help="print the current revisions only")
    a = ap.parse_args()
    if not a.check and not a.out:
        ap.error("--out is required unless --check is given")
    token = os.environ.get("AZURE_DEVOPS_PAT", "").strip()
    if not token:
        sys.exit("ERROR: AZURE_DEVOPS_PAT is not set (setx AZURE_DEVOPS_PAT \"<token>\", then reopen the editor)")
    if a.url.lower().startswith("http://"):
        print("WARNING: the URL is http - the token travels unencrypted; keep it read-only and short-lived",
              file=sys.stderr)
    try:
        run(a, Client(a.url, a.project, token))
    except LookupError:
        sys.exit(f"ERROR: not found - work item {a.id}, or project \"{a.project}\" at this URL")
    except Failure as e:
        sys.exit(f"ERROR: {e}")


if __name__ == "__main__":
    main()
