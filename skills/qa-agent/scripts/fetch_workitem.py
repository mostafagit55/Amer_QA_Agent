#!/usr/bin/env python3
"""Read one work item from Azure DevOps (Services or Server) and write it as source files.

    python fetch_workitem.py --url <collection or organization URL> --project "<project>" --id 1535 --out "<folder>"
    python fetch_workitem.py ... --id 1535 --check      prints the current revisions only (no files)

Read only: every request is a GET, redirects are refused (the token is never sent to another
address), and the token is read from the AZURE_DEVOPS_PAT environment variable (a PAT with Work
Items: Read is enough); it is never printed or written anywhere.

Writes into --out, one set per revision, never over an existing file. A second fetch at the same
revision writes nothing when nothing differs; when a linked item, an image or a comment does, it
writes a further set named "workitem-<id> rev<N> fetch 2", "fetch 3" ...:
  workitem-<id> rev<N>.md          the work item itself: fields, description, acceptance criteria,
                                   other text fields, comments, Figma links, attachments and
                                   inline images, other links, and the list of linked items
  workitem-<id> rev<N> - tests.md  the linked test cases with their steps (existing tests), whatever
                                   the link: Tested By, child, related ...
                                   (shared steps are read and expanded in place)
  workitem-<id> rev<N> - image <K>.<ext>  the images inside the text, numbered as in the text
  workitem-<id> rev<N> - context.md  parent (with its comments), children, related and other
                                   linked work items (context, not the item's own requirements)
  workitem-<id> rev<N>.json        the facts the QA Agent records: id, revision, changed date, URL,
                                   linked items with their revisions, Figma links, attachments
--check prints the work item's revision and every linked item's revision as JSON.
Exit code 0 on success, 1 with an ERROR line otherwise.
"""
import argparse
import base64
import binascii
import html
import http.client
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
SHARED_REF = re.compile(r"<compref\b[^>]*?\bref=[\"'](\d+)")
ATTACHMENT = re.compile(r"/_apis/wit/attachments/[^/]+$|/WorkItemTracking/v[\d.]+/AttachFileHandler\.ashx$", re.I)
IMAGE_KINDS = ((b"\x89PNG\r\n\x1a\n", ".png"), (b"\xff\xd8\xff", ".jpg"), (b"GIF8", ".gif"), (b"BM", ".bmp"))
IMAGE_LIMIT = 25 * 1024 * 1024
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

    def image(self, src):
        """The bytes of an image inside the text. Only an attachment of this collection is requested:
        the token goes to no other address, and no other API is called because a text names it."""
        if src.lower().startswith("data:"):
            head, _, data = src.partition(",")
            try:
                data = re.sub(r"\s+", "", urllib.parse.unquote(data))
                return base64.b64decode(data, validate=True) if ";base64" in head.lower() else b""
            except (binascii.Error, ValueError):
                return b""
        base = urllib.parse.urlsplit(self.base)
        try:
            url = urllib.parse.urlsplit(urllib.parse.urljoin(self.base + "/", src))
        except ValueError:
            raise Failure("the address is not valid")
        path = urllib.parse.unquote(url.path)
        if ((url.scheme, url.netloc.lower()) != (base.scheme, base.netloc.lower()) or ".." in path
                or not path.lower().startswith(urllib.parse.unquote(base.path).lower() + "/") or not ATTACHMENT.search(path)):
            raise Failure("not an attachment of this collection")
        try:
            url = url._replace(path=urllib.parse.quote(path), query=urllib.parse.quote(url.query, safe="=&%+"), fragment="")
            req = urllib.request.Request(urllib.parse.urlunsplit(url), headers={"Authorization": self.auth})
            with OPENER.open(req, timeout=60) as r:
                raw = r.read(IMAGE_LIMIT + 1)
        except urllib.error.HTTPError as e:
            raise Failure(f"the server answered {e.code}")
        except (OSError, http.client.HTTPException, ValueError) as e:   # URLError and timeouts are OSError
            raise Failure(f"the download failed: {type(e).__name__}")
        if len(raw) > IMAGE_LIMIT:
            raise Failure("larger than 25 MB")
        return raw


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
            src = a.get("src") or ""
            if src not in self.images:
                self.images.append(src)
            self.out.append(f" [image {self.images.index(src) + 1}: {a.get('alt') or shown(src)}] ")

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


def shown(src):
    """An image address for the text; an image written into the text itself is not printed."""
    return "(embedded in the text)" if src.lower().startswith("data:") else src


STEM = "@@set-name@@"      # stands for the set's file name until it is known
NOT_DOWNLOADED = re.compile(r"\(not downloaded: .*?\)(?=$| \(in a linked item\)$)", re.M)
# lines of the work item's own file that speak of a linked item, and the headings that come and go with them
OF_LINKED = re.compile(r"- image \d+: .* \(in a linked item\)|- https?://\S+ \(in (?!this work item\)).*\)"
                       r"|## Images inside the text|\(none\)|Their (?:test steps|text): .*|")
SET_FILES = (("work item", ".md"), ("tests", " - tests.md"), ("context", " - context.md"))


def read_images(c, images, kept):
    """Read the images inside the text; returns (file name or None, reason or None, bytes) per image.
    An image that cannot be downloaded now is taken from the previous set when that one holds it."""
    done = []
    for n, src in enumerate(images, 1):
        try:
            raw = c.image(src)
            ext = next((e for magic, e in IMAGE_KINDS if raw.startswith(magic)), None)
            if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
                ext = ".webp"
            if not ext:
                raise Failure("not an image file")
        except Failure as e:
            if shown(src) not in kept:
                done.append((None, str(e), None))
                continue
            ext, raw = kept[shown(src)]
        done.append((f"{STEM} - image {n}{ext}", None, raw))
    return done


class Previous:
    """The latest set already written for this revision, to compare with; `free` is the next unused name."""

    def __init__(self, out, base):
        self.out, self.stem, self.free, n = out, None, base, 1
        while any(p for tail in (".*", " - *") for p in out.glob(self.free + tail)):
            n += 1
            self.stem, self.free = self.free, f"{base} fetch {n}"

    def read(self, tail):
        p = self.out / f"{self.stem}{tail}"
        return p.read_bytes().decode("utf-8", errors="replace") if self.stem and p.is_file() else None

    def facts(self):
        try:
            return json.loads(self.read(".json") or "{}")
        except ValueError:
            return {}

    def images(self):
        """{address in the text: (extension, bytes)}, for the images this set holds."""
        found = {}
        for n, src in enumerate(self.facts().get("images") or [], 1):
            if src == shown("data:"):                # no address to know it by
                continue
            for p in self.out.glob(f"{self.stem} - image {n}.*"):
                found[src] = (p.suffix, p.read_bytes())
        return found

    def differs(self, files, images):
        """What is not the same as in this set (the reason an image failed is not a difference)."""
        def plain(t):
            # "\r\r\n": a Windows line end inside a text, as stored before 1.0.15
            return None if t is None else NOT_DOWNLOADED.sub("(not downloaded)", re.sub(r"\r*\n|\r", "\n", t))

        def own(t):
            return [x for x in (plain(t) or "").split("\n") if not OF_LINKED.fullmatch(x)]
        new = {tail: t and t.replace(STEM, self.stem) for tail, t in files.items()}
        diff = [name for name, tail in SET_FILES if plain(self.read(tail)) != plain(new[tail])]
        if "work item" in diff and own(self.read(".md")) == own(new[".md"]):
            diff.remove("work item")
            diff.append("lines about linked items")
        # "image_files" was not written before 1.0.12: without images that is no difference
        if {"image_files": []} | self.facts() != json.loads(new[".json"]):
            diff.append("facts")
        old = {p.name: p.read_bytes() for p in self.out.glob(f"{self.stem} - image *")}
        if old != {name.replace(STEM, self.stem): raw for name, _, raw in images if name}:
            diff.append("images")
        return diff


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


def steps(xml_text, images=None, shared=None):
    """Test case steps (Microsoft.VSTS.TCM.Steps XML) to numbered action / expected lines.
    shared: the shared-steps work items by ID (None for one that cannot be read)."""
    if not xml_text:
        return []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return [text(xml_text, images)]
    out, n = [], 0

    def walk(parent):
        nonlocal n
        for el in parent:
            if el.tag == "compref":
                n += 1
                out.extend(shared_steps(el.get("ref"), n))
                walk(el)   # Azure nests the steps that follow a shared-steps reference inside it
            elif el.tag == "step":
                n += 1
                ps = [text(p.text, images) for p in el.findall("parameterizedString")]
                action, expected = (ps + ["", ""])[:2]
                out.append(f"{n}. {action}" + (f"\n   Expected: {expected}" if expected else ""))

    def shared_steps(ref, n):
        if shared is None:   # inside shared steps, which Azure does not nest
            return [f"{n}. (shared steps, work item {ref} - not expanded)"]
        f = (shared.get(ref) or {}).get("fields")
        if f is None:
            return [f"{n}. (shared steps, work item {ref} - not readable with this token)"]
        inner = steps(f.get("Microsoft.VSTS.TCM.Steps"), images) or ["(no steps)"]
        return [f"{n}. Shared steps {ref}: {f.get('System.Title', '')}"] + [
            "   " + (f"{n}." if re.match(r"\d+\. ", x) else "") + x.replace("\n", "\n   ") for x in inner]

    walk(root)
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
    shared = {}
    for x in list(fetched.values()):
        for ref in SHARED_REF.findall(((x or {}).get("fields") or {}).get("Microsoft.VSTS.TCM.Steps") or ""):
            if ref not in shared:
                try:
                    shared[ref] = item(c, int(ref))
                except LookupError:
                    shared[ref] = None
    revs = {str(i): (x or {}).get("rev") for i, x in list(fetched.items()) + list(shared.items())}
    if a.check:
        print(json.dumps({"id": a.id, "rev": w.get("rev"), "changed": f.get("System.ChangedDate"),
                          "type": f.get("System.WorkItemType"), "title": f.get("System.Title"), "linked_revs": revs},
                         ensure_ascii=False))
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    previous = Previous(out, f"workitem-{a.id} rev{w.get('rev')}")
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
    own_images = len(images)

    tests, context = [], []
    # teams link a story's test cases as Tested By, but also as its children or as related items
    def is_test(i):
        return ((fetched.get(i) or {}).get("fields") or {}).get("System.WorkItemType") == "Test Case"
    test_ids = list(dict.fromkeys((linked.get("tested_by") or []) + [
        i for kind, ids in linked.items() if kind != "parent" for i in ids if is_test(i)]))
    for kind, title in (("tested_by", "Linked test cases"),) + CONTEXT:
        ids = test_ids if kind == "tested_by" else [i for i in linked.get(kind) or [] if i not in test_ids]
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
            if kind == "tested_by" or is_test(i):
                st = steps(xf.get("Microsoft.VSTS.TCM.Steps"), images, shared)
                target += (["#### Steps", ""] + st + [""]) if st else []
            target += body(xf, "####", images)
            if kind == "parent":
                pc = comments(c, i)
                if pc:
                    target += ["#### Comments", ""] + [f"- {who} ({when}): {text(t, images)}" for who, when, t in pc] + [""]
            note_figma(f"{'test case' if kind == 'tested_by' else kind} {i}", *xf.values())

    for ref, x in shared.items():
        note_figma(f"shared steps {ref}", *((x or {}).get("fields") or {}).values())

    saved = read_images(c, images, previous.images())
    md += ["## Figma links", ""] + ([f"- {u} (in {where})" for u, where in sorted(figma.items())] or ["(none)"]) + [""]
    md += ["## Attachments", ""] + ([f"- {n}" for n in attachments] or ["(none)"]) + [""]
    if images:
        md += ["## Images inside the text", ""] + [
            f"- image {n}: " + (f"`{name}`" if name else f"{shown(src)} (not downloaded: {why})")
            + ("" if n <= own_images else " (in a linked item)")
            for n, (src, (name, why, _)) in enumerate(zip(images, saved), 1)] + [""]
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
        md += ["", f"Their test steps: `{STEM} - tests.md`."]
    if context:
        md += ["", f"Their text: `{STEM} - context.md`."]
    md.append("")

    meta = {"id": a.id, "rev": w.get("rev"), "changed": f.get("System.ChangedDate"), "type": f.get("System.WorkItemType"),
            "title": f.get("System.Title"), "url": link, "api_version": c.api, "linked": linked, "linked_revs": revs,
            "figma": figma, "attachments": attachments, "images": [shown(s) for s in images],
            "image_files": [name for name, _, _ in saved if name], "comments": len(cm)}
    files = {
        " - tests.md": tests and "\n".join([f"# Test cases linked to {a.id} (existing tests)", ""] + tests),
        " - context.md": context and "\n".join(
            [f"# Work items linked to {a.id} (context, not its own requirements)", ""] + context),
        ".md": "\n".join(md),
        ".json": json.dumps(meta, ensure_ascii=False, indent=2)}
    files = {tail: re.sub(r"\r\n?", "\n", t) if t else None for tail, t in files.items()}
    diff = previous.differs(files, saved) if previous.stem else []
    if previous.stem and not diff:
        print(f"Unchanged: {out / (previous.stem + '.md')} and its files already hold revision {w.get('rev')}")
        return
    stem = previous.free
    for name, _, raw in saved:
        if name:
            (out / name.replace(STEM, stem)).write_bytes(raw)
    for tail, t in files.items():
        if t is not None:
            (out / f"{stem}{tail}").write_text(t.replace(STEM, stem), encoding="utf-8")
    if diff:
        print(f"Same revision {w.get('rev')}, but it differs from the previous set in: {', '.join(diff)} "
              f"(previous: {previous.stem}.md, kept)")
    print(f"Wrote {out / (stem + '.md')}: {meta['type']} {a.id} rev {meta['rev']}, api {c.api}; comments {len(cm)}; "
          + ", ".join(f"{k} {len(v)}" for k, v in linked.items())
          + f"; test cases {len(test_ids)}; figma {len(figma)}; attachments {len(attachments)}; inline images {len(images)} ({len(meta['image_files'])} downloaded)")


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
