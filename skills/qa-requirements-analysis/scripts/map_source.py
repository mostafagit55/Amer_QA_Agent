#!/usr/bin/env python3
"""
Map the source documents before analysis. One command produces three files:

  <out>/source.md        full extracted text of every source, one after another,
                         with a banner line per source (read it by line range)
  <out>/structure.json   section map: id, source, level, title, start/end line,
                         size, and the source IDs found inside each section
  <out>/source_ids.json  every source ID found (the reconciliation baseline)
  structure.json also holds:
    "statements"  for each ID, the sentences of the text that defines it. An ID
                  defined in a table row takes that row's last cell; an ID that
                  heads a section takes the section's content lines, since that
                  is where its acceptance criteria live. E16 checks every one of
                  those sentences reaches a row.
    "images"      every embedded image, extracted to <out>/images/; each must
                  be viewed and recorded in meta.images_reviewed (E17). EMF/WMF
                  vector images are converted to PNG so they can be viewed;
                  the PNG path is in "file" and the original in "member".
    "fields"      data-dictionary rows (table, column, key, required) - from the
                  classic data-dictionary layout or any markdown table with a
                  field-name column and an optionality column (Optionality /
                  Mandatory / Required / Nullable); mandatory columns no row
                  ever names raise W7
    "doc_control" version / date / author / approval / status found as labels
                  ("Version: 1.2", a revision-history table) on the cover page
                  or in a revision-history / document-control section, or
                  a tracker work item's State (its status);
                  the analysis records what it found in meta.document_control (E20)
    "embedded"    files embedded inside the document (spreadsheets, CSVs, scripts,
                  OLE objects) extracted to <out>/embedded/. They are part of the
                  source and often hold the only field, lookup or routing data
                  there is; each must be opened and recorded in
                  meta.embedded_objects_reviewed (E21). Byte-identical copies are
                  grouped, since documents commonly embed the same workbook twice.

Usage:
  python map_source.py SOURCE [SOURCE ...] --out work [--pattern REGEX ...]

SOURCE may be .md/.txt (use this for text pasted in chat: save it to a file
first), .docx/.odt/.rtf/.xlsx (via `extract-text`, falling back to pandoc), or
.pdf (via pdftotext, falling back to PyMuPDF; raster images inside the PDF are
extracted with their page number), or an OpenAPI 3 / Swagger 2 spec in .json
(.yaml/.yml too when PyYAML is installed): it is written as markdown, one section
per operation headed by its ID - the operationId, else "METHOD:/path" (no space;
webhooks "METHOD:webhook/<name>") - and those IDs are the source IDs. An ID inside a
URL is ignored unless it is the whole last path segment (a Jira link). In a right-to-left PDF the numbered
headings are found, and a number whose levels pdftotext reversed (2.1.1.6 for
6.1.1.2) is corrected when the heading order proves it ("number_as_extracted"
keeps the original).

Sections come from headings that structure the document: converter noise such
as "## As a ...", "## Acceptance Criteria:" or a "Public" header on every page
is treated as body text, and in plain text (PDF output) a numbered line is a
heading only when it reads like one - not a numbered acceptance criterion.

Why: large BRDs should be read section by section, not all at once, and
documents without requirement IDs still need a "nothing was skipped" check -
the section map gives both. Small inputs cost one command.

Without --pattern, IDs with a separator (LV-BR-04) and without one (US01) are
found, and standards shaped like IDs (UTF-8, ISO-9001, SHA-256) are ignored;
check `by_prefix` in the output and re-run with one or more --pattern values
if it still caught noise.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import warnings
from collections import Counter, OrderedDict

# openpyxl warns about Excel features it drops on read (data validation, conditional
# formatting); they do not change the cell values the analysis reads.
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
from pathlib import Path

GENERIC = r"\b[A-Z][A-Z0-9]*(?:[-_][A-Z0-9]+)*[-_]\d+(?:[-_]?[A-Z]{1,3}\d*)?\b"
# IDs written without a separator (US01, BR12, FR003): 2-6 letters + 2-5 digits,
# not glued to a longer token, so "US01-AC01" yields US01 but not AC01.
NOSEP = r"(?<![-_A-Za-z0-9])[A-Z]{2,6}\d{2,5}(?![A-Za-z0-9_])"
# Standards and encodings shaped like IDs (UTF-8, ISO-9001, SHA-256, COVID-19)
# are never requirement IDs; matches with these prefixes are dropped.
NOISE_PREFIXES = {"UTF", "ISO", "IEC", "SHA", "MD", "COVID", "HTTP", "HTTPS", "TLS", "SSL", "IPV", "RFC", "IEEE",
                  "AES", "RSA", "WCAG", "PCI", "DSS", "ANSI", "ASCII", "UTC", "GMT", "CVE", "OWASP", "WIN", "USB"}
MD_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
NUMBERED_HEADING = re.compile(r"^((?:\d+\.){1,4}\d*)\s+(\S.{0,120})$")


def is_noise(token: str) -> bool:
    return re.sub(r"[-_]?\d.*$", "", token).upper() in NOISE_PREFIXES


# A URL is never a requirement ID: https://www.apache.org/licenses/LICENSE-2.0.html gave LICENSE-2 (API trial,
# 2026-11-29). URLs are blanked out, same length, before IDs are matched.
# Review 2026-11-29: a URL ends at , and ; and loses a trailing full stop; "www." starts one only before a host name
# with a dot; and an ID that is the whole last path segment, with no file extension, is kept (a Jira link
# .../browse/PROJ-1203 names its story), while LICENSE-2.0.html is still masked.
URL = re.compile(r"(?:\bhttps?://|\bwww\.(?=[\w-]+\.[A-Za-z]))[^\s<>\"'`|)\],;]+", re.I)
FILE_EXT = re.compile(r"\.[A-Za-z][A-Za-z0-9]{1,4}$")


def _mask_url(m):
    url = m.group(0)
    keep = len(url) - len(url.rstrip(".:!?"))
    url = url[:len(url) - keep]
    host_end = url.find("/", url.find("//") + 2 if "//" in url else 0)
    last = url.rsplit("/", 1)[-1] if host_end >= 0 else ""
    if last and not FILE_EXT.search(last) and host_end < len(url) - len(last):
        return " " * (len(url) - len(last)) + last + m.group(0)[len(url):]
    return " " * len(url) + m.group(0)[len(url):]


def id_finditer(rx, text):
    masked = URL.sub(_mask_url, text)
    return (m for m in rx.finditer(masked) if not is_noise(m.group(0)))


HTTP_METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
CONSTRAINT_KEYS = ("format", "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "minLength", "maxLength",
                   "pattern", "minItems", "maxItems", "uniqueItems", "multipleOf", "default", "nullable", "readOnly",
                   "writeOnly", "example")


def read_api_spec(path: Path):
    """An OpenAPI 3 / Swagger 2 spec (top-level openapi or swagger, and paths) as a dict, else None.
    YAML needs PyYAML; without it only JSON specs are read."""
    suffix = path.suffix.lower()
    if suffix not in {".json", ".yaml", ".yml"}:
        return None
    raw = path.read_text(encoding="utf-8-sig", errors="replace")             # a BOM broke json.loads (review)
    try:
        if suffix == ".json":
            data = json.loads(raw)
        else:
            try:
                import yaml
            except ImportError:
                sys.exit(f"{path} is YAML: run python -m pip install pyyaml, or convert it to JSON")
            data = yaml.safe_load(raw)
    except Exception as e:
        if re.search(r"""(?m)^\s*["']?(openapi|swagger)["']?\s*:""", raw[:5000]) or \
                re.search(r"""["'](openapi|swagger)["']\s*:""", raw[:5000]):
            print(f"WARNING: {path.name} looks like an OpenAPI / Swagger spec but could not be parsed "
                  f"({type(e).__name__}: {str(e)[:120]}) - it was read as plain text; fix the file and map again.")
        return None
    if isinstance(data, dict) and ("openapi" in data or "swagger" in data) and \
            (isinstance(data.get("paths"), dict) or isinstance(data.get("webhooks"), dict)):   # 3.1: webhooks only
        return data
    return None


def api_markdown(spec):
    """OpenAPI 3 / Swagger 2 -> (markdown, operation IDs). One section per operation, headed by its ID
    (operationId, else 'METHOD:/path'), with its parameters, request body, responses and security; then the
    schemas and security schemes. Schema $refs are named (and listed under Schemas); parameter, request-body
    and response $refs are resolved."""
    warned = set()

    def warn(msg):
        if msg not in warned:
            warned.add(msg)
            print(f"WARNING: {msg}")

    def deref(obj, depth=0):
        while isinstance(obj, dict) and "$ref" in obj and depth < 10:
            ref = str(obj["$ref"])
            if not ref.startswith("#/"):
                warn(f"$ref {ref} points outside the spec and was not read - map that file too or inline it")
                return {}
            node = spec
            for part in ref[2:].split("/"):
                node = node.get(part.replace("~1", "/").replace("~0", "~"), {}) if isinstance(node, dict) else {}
            if not node:
                warn(f"$ref {ref} names nothing in the spec")
            obj, depth = node, depth + 1
        return obj if isinstance(obj, dict) else {}

    def val(v):
        return json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v).lower() \
            if isinstance(v, bool) else str(v)

    def schema(s, depth=0):
        if not isinstance(s, dict) or not s:
            return "any"
        if "$ref" in s:
            if not str(s["$ref"]).startswith("#/"):
                warn(f"$ref {s['$ref']} points outside the spec and was not read - map that file too or inline it")
            return str(s["$ref"]).rsplit("/", 1)[-1]
        for key, word in (("oneOf", "one of"), ("anyOf", "any of"), ("allOf", "all of")):
            if key in s:
                return f"{word} " + " | ".join(schema(x, depth) for x in s[key])
        t = s.get("type", "object" if "properties" in s else "any")
        t = " or ".join(map(str, t)) if isinstance(t, list) else str(t)
        if t == "array":
            out = "array of " + schema(s.get("items"), depth)
        elif isinstance(s.get("properties"), dict) and depth < 2:
            req = set(s.get("required") or [])
            out = "object {" + "; ".join(f"{k}{' (required)' if k in req else ''}: {schema(v, depth + 1)}"
                                         for k, v in s["properties"].items()) + "}"
        elif isinstance(s.get("additionalProperties"), dict):
            out = "map of " + schema(s["additionalProperties"], depth)
        else:
            out = t
        rules = ([f"enum {' | '.join(map(val, s['enum']))}"] if isinstance(s.get("enum"), list) else []) + \
            [f"{k} {val(s[k])}" for k in CONSTRAINT_KEYS if k in s]
        return out + (", " + ", ".join(rules) if rules else "")

    def text_lines(label, text):
        rows = [re.sub(r"^\s*#+\s*", "", l).rstrip() for l in str(text).strip().splitlines()]
        return [f"{label}: {rows[0]}"] + [r for r in rows[1:] if r.strip()] if rows and rows[0] else []

    def security(req):
        if req is None:
            return "not stated"
        if not req:
            return "none"
        return " or ".join(" and ".join(f"{name} ({', '.join(scopes)})" if scopes else name
                                        for name, scopes in alt.items()) for alt in req if isinstance(alt, dict))

    info = spec.get("info") or {}
    out = [f"# {info.get('title', 'API')}", ""]
    out += [f"Version: {info.get('version', '')}", f"{'OpenAPI' if 'openapi' in spec else 'Swagger'}: "
            f"{spec.get('openapi', spec.get('swagger'))}"]
    out += text_lines("Description", info.get("description", ""))
    if info.get("termsOfService"):
        out.append(f"Terms of service: {info['termsOfService']}")
    for key in ("contact", "license"):
        if isinstance(info.get(key), dict):
            out.append(f"{key.title()}: " + ", ".join(f"{v}" for v in info[key].values()))
    if "servers" in spec:
        out.append("Servers: " + (", ".join(f"{s.get('url', '')}" + (f" ({s['description']})" if s.get("description")
                                                                       else "") for s in spec["servers"]) or "none"))
    elif "host" in spec or "basePath" in spec:
        schemes = spec.get("schemes") or []
        host = f"{spec.get('host', '')}{spec.get('basePath', '')}"
        out.append("Servers: " + (", ".join(f"{s}://{host}" for s in schemes) or host))
    else:
        out.append("Servers: not stated")
    for key in ("consumes", "produces"):
        if spec.get(key):
            out.append(f"{key.title()}: {', '.join(spec[key])}")
    out.append(f"Security (default): {security(spec.get('security'))}")
    if spec.get("tags"):
        out += ["", "Tags:"] + [f"- {t.get('name')}" + (f": {t['description']}" if t.get("description") else "")
                                for t in spec["tags"] if isinstance(t, dict)]

    # The ID of an operation with no operationId is METHOD:/path - no space, since the traceability cells and the
    # RTM builder split IDs on spaces (review 2026-11-29). OpenAPI 3.1 webhooks: METHOD:webhook/<name>.
    ids = []
    items = [(p, f"{p}", item) for p, item in (spec.get("paths") or {}).items()] + \
            [(f"webhook/{n}", f"webhook {n}", item) for n, item in (spec.get("webhooks") or {}).items()]
    for path, shown, item in items:
        item = deref(item)
        shared = item.get("parameters") or []
        for method in HTTP_METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            given = str(op.get("operationId") or "").strip()
            if given and given in ids:
                warn(f"duplicate operationId {given} ({method.upper()} {shown}) - mapped as {method.upper()}:{path}")
                given = ""
            oid = given or f"{method.upper()}:{path}"
            ids.append(oid)
            head = f"{oid}: {method.upper()} {shown}" if given else oid
            out += ["", f"## {head}", ""]
            out += text_lines("Summary", op.get("summary", "")) + text_lines("Description", op.get("description", ""))
            if op.get("tags"):
                out.append(f"Tags: {', '.join(map(str, op['tags']))}")
            if op.get("deprecated"):
                out.append("Deprecated: yes")
            out.append(f"Security: {security(op.get('security', spec.get('security')))}")
            for key in ("consumes", "produces"):
                if op.get(key):
                    out.append(f"{key.title()}: {', '.join(op[key])}")
            params = {}
            for p in [deref(p) for p in shared + (op.get("parameters") or [])]:
                if not p.get("name"):
                    continue                                    # unresolved or nameless: warned above, no empty line
                params[(p.get("name"), p.get("in"))] = p               # an operation's parameter overrides the path's
            if params:
                out += ["", "Parameters:"]
                for (name, where), p in params.items():
                    line = f"- {name} ({where}, {'required' if p.get('required') else 'optional'}): " \
                           f"{schema(p.get('schema') or p)}"
                    out.append(line + (f". {p['description']}" if p.get("description") else ""))
            body = deref(op.get("requestBody"))
            if body:
                content = "; ".join(f"{ct}: {schema((c or {}).get('schema'))}"
                                    for ct, c in (body.get("content") or {}).items())
                out += ["", f"Request body ({'required' if body.get('required') else 'optional'}): {content}"
                        + (f". {body['description']}" if body.get("description") else "")]
            out += ["", "Responses:"]
            for code, r in (op.get("responses") or {}).items():
                r = deref(r)
                content = "; ".join(f"{ct}: {schema((c or {}).get('schema'))}" for ct, c in (r.get("content") or {}).items())
                if "schema" in r:
                    content = schema(r["schema"])
                out.append(f"- {code}: {r.get('description', '')}" + (f". Body {content}" if content else ""))
                for h, hv in (r.get("headers") or {}).items():
                    hv = deref(hv)
                    out.append(f"  - header {h}: {schema(hv.get('schema') or hv)}"
                               + (f". {hv['description']}" if hv.get("description") else ""))

    comps = spec.get("components") or {}
    schemas, where = (comps.get("schemas"), "components") if "openapi" in spec else (spec.get("definitions"), "definitions")
    if schemas:
        out += ["", f"## Schemas ({where})"]
        for name, s in schemas.items():
            s = s if isinstance(s, dict) else {}
            req = set(s.get("required") or [])
            out += ["", f"### {name}", "", f"Type: {schema({k: v for k, v in s.items() if k != 'properties'})}"]
            out += text_lines("Description", s.get("description", ""))
            for prop, ps in (s.get("properties") or {}).items():
                ps = ps if isinstance(ps, dict) else {}
                out.append(f"- {prop}{' (required)' if prop in req else ''}: {schema(ps, 1)}"
                           + (f". {ps['description']}" if ps.get("description") else ""))
    schemes = comps.get("securitySchemes") if "openapi" in spec else spec.get("securityDefinitions")
    if schemes:
        out += ["", "## Security schemes", ""]
        for name, s in schemes.items():
            s = s if isinstance(s, dict) else {}
            parts = [str(s.get("type", ""))] + [f"{k} {s[k]}" for k in ("scheme", "bearerFormat", "in", "name",
                                                                         "flow", "authorizationUrl", "tokenUrl",
                                                                         "openIdConnectUrl") if k in s]
            for flow, f in (s.get("flows") or {}).items():
                parts.append(f"{flow} flow " + ", ".join(f"{k} {f[k]}" for k in ("authorizationUrl", "tokenUrl",
                                                                                   "refreshUrl") if k in f))
                parts += [f"scope {sc} ({d})" for sc, d in (f.get("scopes") or {}).items()]
            parts += [f"scope {sc} ({d})" for sc, d in (s.get("scopes") or {}).items()]
            out.append(f"- {name}: {', '.join(p for p in parts if p)}"
                       + (f". {s['description']}" if s.get("description") else ""))
    # Each field line and bullet is a sentence of its own, so statements (E16) do not run two lines together.
    out = [l + "." if re.match(r"\s*- |[A-Z][\w ()]*: ", l) and not re.search(r"[.:!?]$", l) else l for l in out]
    return "\n".join(out) + "\n", ids


def read_source(path: Path):
    """(text, operation IDs): an OpenAPI / Swagger spec becomes markdown with its operation IDs; any other
    source is its text, with no IDs given."""
    spec = read_api_spec(path)
    return api_markdown(spec) if spec else (read_text(path), [])


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt", ".csv", ".json", ".yaml", ".yml"}:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix in {".docx", ".odt", ".rtf", ".xlsx", ".pptx"}:
        if shutil.which("extract-text"):
            out = subprocess.run(["extract-text", str(path)], capture_output=True, text=True)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout
        if shutil.which("pandoc"):
            out = subprocess.run(["pandoc", str(path), "-t", "markdown"], capture_output=True, text=True)
            if out.returncode == 0:
                return out.stdout
        if suffix == ".docx":
            return docx_to_markdown(path)
        sys.exit(f"Could not extract text from {path}; convert it to .txt first.")
    if suffix == ".pdf":
        return read_pdf(path)
    sys.exit(f"Unsupported file type: {path} (convert to .txt first)")


W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC_FALLBACK = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"


def table_parts(el, tag):
    """The rows of a table, or the cells of a row, in order - also those Word wraps in a content control
    (w:sdt: a repeating row, a drop-down cell of a template) or in custom XML."""
    for child in el:
        if child.tag == W_NS + tag:
            yield child
        elif child.tag in (f"{W_NS}sdt", f"{W_NS}sdtContent", f"{W_NS}customXml"):
            yield from table_parts(child, tag)


def docx_cell_colours(path: Path) -> tuple:
    """Coloured cells of the Word tables, grouped by table and colour: a meaning such as "yellow = mandatory"
    held only by the colour is lost in the extracted text. Colours that look like layout - a first row, a colour
    that fills a whole column below it, every-second-row bands - are returned apart, by colour, with their tables,
    so nothing is left out unseen. Returns (groups, layout)."""
    import xml.etree.ElementTree as ET
    import zipfile
    try:
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
    except (KeyError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"WARNING: the table cell colours of {path.name} were not read ({e}); look at its tables yourself",
              file=sys.stderr)
        return [], []
    groups, layout = OrderedDict(), OrderedDict()

    def as_layout(fill, what, number):
        tables = layout.setdefault((fill, what), {"fill": fill, "taken_as": what, "tables": []})["tables"]
        if number not in tables:
            tables.append(number)

    for number, tbl in enumerate(root.iter(f"{W_NS}tbl"), 1):
        rows = []                                  # per row: {grid column: (text, fill, continues a merged cell)}
        for tr in table_parts(tbl, "tr"):
            row, col = {}, 0
            for tc in table_parts(tr, "tc"):
                pr = tc.find(f"{W_NS}tcPr")
                get = lambda tag, key="val": (None if pr is None or pr.find(W_NS + tag) is None
                                              else pr.find(W_NS + tag).get(W_NS + key, ""))
                fill = (get("shd", "fill") or "").upper()
                words = " ".join("".join(t.text or "" for t in p.iter(f"{W_NS}t")) for p in tc.iter(f"{W_NS}p"))
                merged = get("vMerge") is not None and get("vMerge") != "restart"
                row[col] = (" ".join(words.split()), "" if fill in {"AUTO", "FFFFFF"} else fill, merged)
                span = get("gridSpan") or "1"
                col += int(span) if span.isdigit() else 1
            rows.append(row)
        if not rows:
            continue
        whole = {i: fills.pop() for i, fills in ((i, {c[1] for c in r.values()}) for i, r in enumerate(rows))
                 if len(fills) == 1 and fills != {""}}
        body = range(1, len(rows))
        bands = [i for i in body if i in whole]
        if len(body) >= 4 and bands in (list(body[::2]), list(body[1::2])) and len({whole[i] for i in bands}) == 1:
            as_layout(whole[bands[0]], "alternating rows", number)
            for i in bands:
                rows[i] = {}
        column_fill = {}
        for col in {c for r in rows for c in r}:
            fills = {r[col][1] for r in rows[1:] if col in r}
            one = fills.pop() if len(fills) == 1 else ""
            # one row below the first is a full column only when the first row has the colour too (a label column)
            column_fill[col] = one if len(rows) > 2 or rows[0].get(col, ("", ""))[1] == one else ""
            if column_fill[col]:
                as_layout(one, "full column", number)
        header = rows[0]
        for i, row in enumerate(rows):
            first = next((c[0] for c in row.values() if c[0]), "")
            if i == 0 and i in whole:
                as_layout(whole[0], "first row", number)
                continue
            if not first:
                continue
            marked = [(col, c) for col, c in row.items() if c[1] and not c[2] and c[1] != column_fill[col]]
            if i in whole and marked and len(row) > 1:
                marked = [(None, (first, whole[i], False))]
            for col, (words, fill, _) in marked:
                near = max((c for c in header if col is not None and c <= col), default=None)
                name = "(whole row)" if col is None else header[near][0] if near is not None else ""
                group = groups.setdefault((number, fill), {
                    "table": number, "fill": fill,
                    "header": " / ".join(c[0] for c in header.values() if c[0]), "cells": []})
                group["cells"].append({"row": i + 1, "column": name, "text": words or f"(empty, beside: {first})"})
    order = ("first row", "full column", "alternating rows")
    return list(groups.values()), sorted(layout.values(), key=lambda x: order.index(x["taken_as"]))


def docx_to_markdown(path: Path) -> str:
    """Dependency-free .docx -> markdown, used when neither extract-text nor
    pandoc is installed (typical on Windows). Keeps what the analysis relies
    on: headings (from the style's outline level, so localized style names
    work), list items, and tables as markdown rows."""
    import xml.etree.ElementTree as ET
    import zipfile
    with zipfile.ZipFile(path) as z:
        body = ET.fromstring(z.read("word/document.xml")).find(f"{W_NS}body")
        styles = ET.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
        # Review comments often carry answered questions and agreed changes the
        # body never received; they are kept as [^cN] markers plus a closing list.
        comments_xml = ET.fromstring(z.read("word/comments.xml")) if "word/comments.xml" in z.namelist() else None

    def val(el, tag):
        node = el.find(tag) if el is not None else None
        return node.get(f"{W_NS}val") if node is not None else None

    levels, based = {}, {}                         # styleId -> heading level (1-6)
    for st in (styles.findall(f"{W_NS}style") if styles is not None else []):
        sid = st.get(f"{W_NS}styleId")
        name = (val(st, f"{W_NS}name") or "").lower()
        lvl = val(st.find(f"{W_NS}pPr"), f"{W_NS}outlineLvl")
        m = re.fullmatch(r"heading (\d)", name)
        if lvl is not None and lvl.isdigit() and int(lvl) < 6:
            levels[sid] = int(lvl) + 1
        elif m:
            levels[sid] = int(m.group(1))
        elif name == "title":
            levels[sid] = 1
        based[sid] = val(st, f"{W_NS}basedOn")

    def style_level(sid, depth=0):
        if not sid or depth > 10:
            return None
        return levels.get(sid) or style_level(based.get(sid), depth + 1)

    def text_of(el, br=" "):
        parts = []

        def visit(node):
            if node.tag == MC_FALLBACK:                   # text boxes are stored twice (Choice + Fallback)
                return
            if node.tag == f"{W_NS}t":
                parts.append(node.text or "")
            elif node.tag == f"{W_NS}tab":
                parts.append(" ")
            elif node.tag in (f"{W_NS}br", f"{W_NS}cr"):
                parts.append(br)
            elif node.tag == f"{W_NS}commentReference":
                parts.append(f"[^c{node.get(f'{W_NS}id')}]")
            for child in node:
                visit(child)

        visit(el)
        return re.sub(r"[ \t]+", " ", "".join(parts)).strip()

    def paragraph(p):
        text = text_of(p)
        if not text:
            return None
        ppr = p.find(f"{W_NS}pPr")
        direct = val(ppr, f"{W_NS}outlineLvl")
        level = int(direct) + 1 if direct and direct.isdigit() and int(direct) < 6 \
            else style_level(val(ppr, f"{W_NS}pStyle"))
        if level:
            return f"{'#' * level} {text}"
        if ppr is not None and ppr.find(f"{W_NS}numPr") is not None:
            return f"- {text}"
        return text

    def table(tbl):
        rows = []
        for tr in table_parts(tbl, "tr"):
            cells = [" <br> ".join(filter(None, (text_of(p) for p in tc.iter(f"{W_NS}p")))).replace("|", "/")
                     for tc in table_parts(tr, "tc")]
            if any(cells):
                rows.append("| " + " | ".join(cells) + " |")
        if rows:
            width = rows[0].count(" | ") + 1
            rows.insert(1, "|" + " --- |" * width)
        return rows

    out = []

    def walk(container):
        for el in container:
            if el.tag == f"{W_NS}p":
                line = paragraph(el)
                if line:
                    out.extend(["", line] if line.startswith("#") else [line])
            elif el.tag == f"{W_NS}tbl":
                out.extend([""] + table(el) + [""])
            elif el.tag == f"{W_NS}sdt":
                content = el.find(f"{W_NS}sdtContent")
                if content is not None:
                    walk(content)
            elif el.tag == f"{W_NS}customXml":
                walk(el)

    walk(body)
    if comments_xml is not None:
        notes = [f"[^c{c.get(f'{W_NS}id')}] {c.get(f'{W_NS}author', '')}: "
                 + " ".join(filter(None, (text_of(p) for p in c.iter(f"{W_NS}p"))))
                 for c in comments_xml.findall(f"{W_NS}comment")]
        if notes:
            out.extend(["", "## Review comments (from the Word file)"] + notes)
    return "\n".join(out).strip() + "\n"


def read_pdf(path: Path) -> str:
    """pdftotext (poppler or xpdf) keeps the page layout; PyMuPDF is the fallback."""
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(path), "-"], capture_output=True)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.decode("utf-8", errors="replace").replace("\f", "\n")
    fitz = _pymupdf()
    if fitz:
        with fitz.open(path) as doc:
            return "\n".join(page.get_text() for page in doc)
    sys.exit(f"Could not read {path}: install pdftotext (poppler-utils) or run: python -m pip install pymupdf")


def _pymupdf():
    try:
        import pymupdf
        return pymupdf
    except ImportError:
        try:
            import fitz                                   # PyMuPDF before 1.24
            return fitz
        except ImportError:
            return None


def extract_pdf_images(path: Path, src_id: str, out: Path):
    """Raster images inside a PDF -> out/images/, with the page they sit on.
    PyMuPDF when installed; otherwise a dependency-free scan of the image
    streams (JPEG as-is, Flate via PIL). Icons under 150 px are skipped.
    Diagrams drawn as vector graphics are not images - view those pages."""
    dest_dir = out / "images"
    found, seen = [], set()

    def add(data_path, member, w, h, page, size):
        found.append({"image_id": f"{src_id}-IMG{len(found) + 1:02d}", "source": path.name, "member": member,
                      "file": str(data_path), "bytes": size, "width": w, "height": h, "page": page})

    fitz = _pymupdf()
    if fitz:
        with fitz.open(path) as doc:
            for pno, page in enumerate(doc, start=1):
                for img in page.get_images(full=True):
                    xref, w, h = img[0], img[2], img[3]
                    if xref in seen or w < 150 or h < 150:
                        continue
                    seen.add(xref)
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n - pix.alpha >= 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    p = dest_dir / f"{src_id}-IMG{len(found) + 1:02d}.png"
                    pix.save(p)
                    add(p, f"page {pno} xref {xref}", w, h, pno, p.stat().st_size)
        return found

    import zlib
    data = path.read_bytes()
    objs = {int(m.group(1)): m.group(2) for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", data, re.S)}

    def num(key, body):
        m = re.search(rb"/" + key + rb"\s+(\d+)(\s+0\s+R)?", body)
        if not m:
            return 0
        if m.group(2):
            n = re.search(rb"(\d+)", objs.get(int(m.group(1)), b""))
            return int(n.group(1)) if n else 0
        return int(m.group(1))

    for oid, body in sorted(objs.items()):
        if not re.search(rb"/Subtype\s*/Image", body):
            continue
        sm = re.search(rb"stream\r?\n", body)
        w, h = num(b"Width", body), num(b"Height", body)
        if not sm or w < 150 or h < 150:
            continue
        raw = body[sm.end():]
        raw = raw[: raw.rfind(b"endstream")].rstrip(b"\r\n")
        dest_dir.mkdir(parents=True, exist_ok=True)
        stem = dest_dir / f"{src_id}-IMG{len(found) + 1:02d}"
        if b"/DCTDecode" in body:
            p = stem.with_suffix(".jpg")
            p.write_bytes(raw)
        elif b"/FlateDecode" in body:
            mode = "RGB" if b"/DeviceRGB" in body else "L" if b"/DeviceGray" in body else None
            try:
                from PIL import Image
                px = zlib.decompress(raw)
                ch = 3 if mode == "RGB" else 1
                if not mode or num(b"BitsPerComponent", body) not in (0, 8) or len(px) < w * h * ch:
                    continue
                p = stem.with_suffix(".png")
                Image.frombytes(mode, (w, h), px[: w * h * ch]).save(p)
            except (ImportError, zlib.error, ValueError):
                continue
        else:
            continue
        add(p, f"obj {oid}", w, h, None, p.stat().st_size)
    return found


SENTENCE_SPLIT = re.compile(r"(?<=[.؟!؛?])\s+|<br\s*/?>|\n")


def split_sentences(text: str):
    return [s.strip() for s in SENTENCE_SPLIT.split(text) if s and s.strip()]


def is_statement(s: str) -> bool:
    """Keep a fragment as a statement to trace (E16). Long fragments always
    count; a short one counts when it looks like a code or value - GRP-OPS-EAST,
    PAT_REJECT, 30 days - so short list items such as group names are traced
    too. Short plain words ("Site Name", "Assign to") are column labels."""
    core = s.strip(" -:|")
    if len(core) > 12:
        return True
    if len(core) < 6 or s.strip().endswith(":"):
        return False
    return bool(re.search(r"\w[-_/]\w|\d", core))


# A table's header says which cells of an ID's row are its text (feedback and review, 2026-11-22). The header only
# adds what the 4-word rule missed and never drops what it kept: a cell of 4+ words stays unless its header is
# metadata alone (Owner, Status, Due Date); a short cell stays when its header names content (Risk, Description,
# Impact...) and no metadata ("Story Points"). A rating (High) or a placeholder (TBD, Not applicable) is never text.
CONTENT_COL = re.compile(r"risk|descri|requirement|statement|rule|impact|mitigat|expected|behavio|acceptance|"
                         r"criteri|condition|consequence|effect|cause|outcome|scenario|story|detail", re.I)
META_WORDS = (r"id|no|priority|severity|likelihood|probability|status|owner|assignee|responsible|author|date|due|"
              r"version|ver|rev|revision|moscow|category|type|level|rating|score|points?")
META_COL = re.compile(rf"\b({META_WORDS})\b", re.I)
META_ONLY = re.compile(rf"\W*(?:(?:{META_WORDS})\W*)+", re.I)
RATING = re.compile(r"(very\s+)?(high|medium|low|critical|major|minor|moderate|none|n/?a)|tb[dc]|-+|"
                    r"not applicable|to be (defined|confirmed|decided|determined)", re.I)
TABLE_RULE = re.compile(r":?-{3,}:?")


def table_headers(lines):
    """For each line, the header cells of the markdown table it is a body row of (the row above the |---| rule),
    else None."""
    out, header = [], None
    for i, line in enumerate(lines):
        s = line.strip()
        if not s.startswith("|"):
            header = None
            out.append(None)
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if any(cells) and all(TABLE_RULE.fullmatch(c) for c in cells if c) and i and lines[i - 1].strip().startswith("|"):
            header = [re.sub(r"[*`]+", "", c).strip() for c in lines[i - 1].strip().strip("|").split("|")]
            out.append(None)
            continue
        out.append(header)
    return out


def defining_text(line: str, id_rx_list, header=None):
    """If the line defines an ID (table row headed by it, or a line starting
    with it), return (id, defining text)."""
    s = line.strip()
    if s.startswith("|"):
        raw = [c.strip() for c in s.strip("|").split("|")]
        cells = [c for c in raw if c]
        if len(cells) >= 2:
            head = re.sub(r"[*`]+", "", cells[0]).strip()
            for rx in id_rx_list:
                if rx.fullmatch(head) and not is_noise(head):
                    keep = []
                    if header and len(header) == len(raw) and raw[0]:
                        for h, c in zip(header[1:], raw[1:]):
                            c = re.sub(r"\*\*", "", c).strip()
                            if not c or RATING.fullmatch(c) or META_ONLY.fullmatch(h):
                                continue
                            if len(c.split()) >= 4 or (CONTENT_COL.search(h) and not META_COL.search(h)):
                                keep.append(c)
                    if not keep:
                        # Without a usable header: every cell that reads as a sentence (4+ words), one per line for
                        # split_sentences (a manufacturing SRS's R-05 kept only its last cell, the mitigation, and lost the risk);
                        # a row with no sentence cell keeps its last cell, as before.
                        body = [re.sub(r"\*\*", "", c).strip() for c in cells[1:]]
                        keep = [c for c in body if len(c.split()) >= 4] or body[-1:]
                    return head, "\n".join(keep)
        return None
    plain = re.sub(r"^[-*\d.)\s#>]+", "", re.sub(r"[*`]+", "", s))
    for rx in id_rx_list:
        m = rx.match(plain)
        if m and not is_noise(m.group(0)):
            rest = plain[m.end():].lstrip(" :-–—\t")
            if len(rest) > 10:
                return m.group(0), rest
    return None


def vertical_definitions(lines, id_rx_list):
    """Use-case style key/value tables ("| Use Case ID | UC001 |", then
    "| Description | ... |" rows): the ID sits in the value column, so the whole
    table defines it. Returns {id: [value cell texts]}."""
    found, i = {}, 0
    while i < len(lines):
        if not lines[i].lstrip().startswith("|"):
            i += 1
            continue
        rows = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            cells = [re.sub(r"[*`]+", "", c).strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
            i += 1
        if not rows or any(len(r) != 2 for r in rows):
            continue
        ident = next((r[1] for r in rows if re.search(r"(?i)\bid\b", r[0])
                      and any(rx.fullmatch(r[1]) for rx in id_rx_list) and not is_noise(r[1])), None)
        if ident:
            # Name / title / actor rows are labels of the use case, not statements to trace.
            found[ident] = [part.strip() for key, value in rows
                            if value != ident and not LABEL_KEY.search(key)
                            for part in re.split(r"<br\s*/?>", value) if part.strip()]
    return found


LABEL_KEY = re.compile(r"(?i)\b(name|title|actor|actors|actor\s*\(s\)|priority|version|owner)\b")


FIELD_ROW = re.compile(
    r"^\|\s*([A-Za-z_][\w]*)\s*\|\s*([^|]+?)\s*\|\s*([^|]*)\|\s*([A-Za-z_][\w? ]*?)\s*\|\s*([^|]*)\|\s*([^|]*?)\s*\|\s*(Yes|No|\u0646\u0639\u0645|\u0644\u0627)\s*\|", re.M)

# Document-control markers count only as *labels* - "Version: 1.2", "| Approved by | ... |",
# a revision-history header row - never as words inside a rule ("end date",
# "after approval"), which made every BRD look dated and approved.
DOC_LABELS = {
    "version": r"(?:document\s+)?version(?:\s+no\.?)?|ver\.?|rev(?:ision)?\.?(?:\s+no\.?)?"
               r"|\u0627?\u0644?\u0625\u0635\u062f\u0627\u0631|\u0631\u0642\u0645 \u0627\u0644\u0625\u0635\u062f\u0627\u0631"
               r"|\u0627?\u0644?\u0646\u0633\u062e\u0629",
    "date": r"(?:document\s+|issue\s+|revision\s+|release\s+)?date|last\s+updated"
            r"|\u0627?\u0644?\u062a\u0627\u0631\u064a\u062e(?: \u0627\u0644\u0625\u0635\u062f\u0627\u0631)?",
    "author": r"author|prepared\s+by|written\s+by|document\s+owner"
              r"|\u0627?\u0644?\u0645\u0624\u0644\u0641|\u0625\u0639\u062f\u0627\u062f|\u0627\u0644\u0645\u0639\u062f|\u0623\u0639\u062f\u0647",
    "approval": r"approv(?:ed|al|er)(?:\s+by)?|sign(?:ed)?[\s-]*off(?:\s+by)?|reviewed\s+and\s+approved\s+by"
                r"|\u0627?\u0644?\u0627\u0639\u062a\u0645\u0627\u062f|\u0645\u0639\u062a\u0645\u062f(?: \u0645\u0646)?|\u0627\u0644\u0645\u0639\u062a\u0645\u062f",
    "status": r"(?:document\s+)?status|\u0627?\u0644?\u062d\u0627\u0644\u0629(?: \u0627\u0644\u0648\u062b\u064a\u0642\u0629| \u0627\u0644\u0645\u0633\u062a\u0646\u062f)?",
}
DOC_LABEL_RX = {k: re.compile(rf"(?:{rx})", re.I) for k, rx in DOC_LABELS.items()}
DOC_CONTROL_SECTION = re.compile(
    r"(?i)revision|version\s+history|change\s+(?:log|history)|document\s+(?:control|information|history)"
    r"|\u0633\u062c\u0644 \u0627\u0644\u062a\u0639\u062f\u064a\u0644\u0627\u062a|\u0633\u062c\u0644 \u0627\u0644\u0625\u0635\u062f\u0627\u0631\u0627\u062a|\u0645\u0639\u0644\u0648\u0645\u0627\u062a \u0627\u0644\u0648\u062b\u064a\u0642\u0629")
# A work item saved from a tracker (QA Agent fetch_workitem.py): its header links to the item. Only there is
# "State" the document's status - in a specification it is as likely a field of an address.
WORK_ITEM_LINK = re.compile(r"^-\s*Link:\s*\S+/_workitems/edit/\d+\s*$", re.I | re.M)
WORK_ITEM_STATE = re.compile(r"^-\s*State:[ \t]*\S", re.I | re.M)
DRAFT_WORD = re.compile(r"(?i)\bdraft\b|\u0645\u0633\u0648\u062f\u0629")


def extract_fields(text: str):
    """Data-dictionary rows: (table, column, key, required)."""
    out, seen = [], set()
    for m in FIELD_ROW.finditer(text):
        table, column = m.group(1).strip(), m.group(4).strip()
        req = m.group(7) in ("Yes", "\u0646\u0639\u0645")
        if (table, column) in seen or column.lower() in {"column", "type"}:
            continue
        seen.add((table, column))
        out.append({"table": table, "column": column, "key": m.group(6).strip(), "required": req})
    return out


FIELD_HEADER = re.compile(r"(?i)^(field(\s*name)?|field\s*/\s*\w+|column(\s*name)?|attribute(\s*name)?|data\s*element|"
                          r"اسم الحقل|الحقل)$")
REQUIRED_HEADER = re.compile(r"(?i)optionality|mandatory|required|nullable|"
                             r"إلزامي|مطلوب")
REQUIRED_VALUE = re.compile(r"(?i)\b(mandatory|required|yes|y)\b|نعم|إلزامي")
# Access matrices with one column per role mark optionality inside each cell:
# "Text (R/W)-M", "DDL (R)-O". A field is mandatory when any role's cell says -M.
ROLE_CELL = re.compile(r"\)\s*-\s*([MO])\b")
PERMISSION_WORDS = re.compile(r"(?i)\s*\b(read[-\s]?write|read[-\s]?only)\b\s*")


def extract_table_fields(lines):
    """Field tables in any layout: a markdown table whose header has a field-name
    column (Field / Field Name / Column / Attribute) and an optionality column
    (Optionality / Mandatory / Required / Nullable). A table that follows with the
    same width and no heading in between continues it (page-split tables)."""
    out, table_name, last = [], "Table", None
    titles = [clean_title(m.group(2)) for m in map(MD_HEADING.match, lines) if m]
    repeated = {t for t in titles if titles.count(t) >= 3}
    i = 0
    while i < len(lines):
        m = MD_HEADING.match(lines[i])
        if m and is_section_heading(clean_title(m.group(2)), [], repeated):   # a page header does not end a table
            table_name, last = clean_title(m.group(2)), None
        if not lines[i].lstrip().startswith("|"):
            i += 1
            continue
        rows = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
            i += 1
        if not rows:
            continue
        head = [re.sub(r"[*`]+", "", c).strip() for c in rows[0]]
        f_idx = next((k for k, c in enumerate(head) if FIELD_HEADER.match(c)), None)
        r_idx = next((k for k, c in enumerate(head) if REQUIRED_HEADER.search(c)), None)
        if f_idx is not None and r_idx is None and any(ROLE_CELL.search(c) for r in rows[1:] for c in r):
            last = (len(head), f_idx, None, False, table_name)    # role matrix
            data = rows[1:]
        elif f_idx is not None and r_idx is not None:
            last = (len(head), f_idx, r_idx, "nullable" in head[r_idx].lower(), table_name)
            data = rows[1:]
        elif last and last[0] == len(head):
            data = rows                                   # continuation: its first row is data
        else:
            last = None
            continue
        width, f_idx, r_idx, nullable, name = last
        for cells in data:
            if f_idx >= len(cells):
                continue
            column = PERMISSION_WORDS.sub(" ", re.sub(r"[*`]+", "", cells[f_idx])).strip()
            if not column:
                continue
            if r_idx is None:                             # role matrix: -M in any role's cell
                out.append({"table": name, "column": column, "key": "",
                            "required": any(m.group(1) == "M" for c in cells for m in ROLE_CELL.finditer(c))})
                continue
            value = cells[r_idx] if r_idx < len(cells) else ""
            if not value.strip():                         # misaligned row: look across the row
                value = " ".join(c for k, c in enumerate(cells) if k != f_idx)
            if nullable:
                required = bool(re.search(r"(?i)^\s*(no|n|false)\s*$", value))
            else:
                required = bool(REQUIRED_VALUE.search(value)) and not re.search(r"(?i)\boptional\b", value)
            out.append({"table": name, "column": column, "key": "", "required": required})
    return out


def _doc_control_lines(lines):
    """The cover page (first 80 lines) plus the body of any revision-history /
    document-control section, wherever it sits - also when its title is a
    plain short line rather than a heading ("Revision History" above a table)."""
    picked = list(lines[:80])
    for i, line in enumerate(lines):
        m = MD_HEADING.match(line) or NUMBERED_HEADING.match(line.strip()) or len(line.strip()) <= 40
        if m and DOC_CONTROL_SECTION.search(line):
            picked.extend(lines[i:i + 30])
    return picked


def _is_label(cell: str, rx) -> bool:
    cell = re.sub(r"[*`_#>]+", "", cell).strip().rstrip(":：").strip()
    return bool(cell) and bool(rx.fullmatch(cell))


def doc_control(text: str, file_name: str):
    lines = text.splitlines()
    found = {k: False for k in DOC_LABELS}
    for line in _doc_control_lines(lines):
        s = line.strip()
        if s.startswith("|"):                                   # table row: any cell that is a label
            cells = [c for c in s.strip("|").split("|")]
            for k, rx in DOC_LABEL_RX.items():
                if any(_is_label(c, rx) for c in cells):
                    found[k] = True
            continue
        plain = re.sub(r"^[-*#>\s•]+", "", s)
        m = re.match(r"([^:：]{1,40})[:：]", plain)        # "Label: value"
        if m:
            for k, rx in DOC_LABEL_RX.items():
                if _is_label(m.group(1), rx):
                    found[k] = True
    header = re.split(r"^##\s", text, maxsplit=1, flags=re.M)[0]
    if WORK_ITEM_LINK.search(header) and WORK_ITEM_STATE.search(header):
        found["status"] = True
    if not found["status"]:                                     # "DRAFT" stamped on the cover page
        found["status"] = any(DRAFT_WORD.search(l) for l in lines[:15])
    found["draft_in_file_name"] = bool(re.search(r"(?i)draft", file_name))
    return found


def extract_images(path: Path, src_id: str, out: Path):
    """Embedded images of zip-based office files and PDFs -> out/images/."""
    import zipfile
    found = []
    if path.suffix.lower() == ".pdf":
        return extract_pdf_images(path, src_id, out)
    if path.suffix.lower() not in {".docx", ".pptx", ".xlsx", ".odt"}:
        return found
    with zipfile.ZipFile(path) as z:
        media = sorted(n for n in z.namelist()
                       if re.search(r"(^|/)(media|Pictures)/", n) and not n.endswith("/"))
        for k, name in enumerate(media, start=1):
            data = z.read(name)
            image_id = f"{src_id}-IMG{k:02d}"
            ext = Path(name).suffix.lower() or ".bin"
            dest = out / "images" / f"{image_id}{ext}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            info = {"image_id": image_id, "source": path.name, "member": name,
                    "file": str(dest), "bytes": len(data)}
            try:
                from PIL import Image
                with Image.open(dest) as im:
                    info["width"], info["height"] = im.size
            except Exception:
                pass
            found.append(info)
    return found


EMBED_DIR = re.compile(r"(^|/)(embeddings|objects)/", re.I)


def extract_embedded(path: Path, src_id: str, out: Path):
    """Files embedded inside an office document: spreadsheets, CSVs, scripts,
    OLE objects. Copies with the same content share one object_id - documents
    routinely embed the same workbook at several places, and the copies are
    rarely byte-identical (zip timestamps differ), so workbooks are compared on
    their cell values."""
    import hashlib
    import zipfile
    found, by_hash = [], {}
    if path.suffix.lower() not in {".docx", ".pptx", ".xlsx", ".docm", ".pptm", ".xlsm", ".odt"}:
        return found
    with zipfile.ZipFile(path) as z:
        members = sorted(n for n in z.namelist() if EMBED_DIR.search(n) and not n.endswith("/"))
        for name in members:
            data = z.read(name)
            tmp = out / "embedded" / f"_tmp{Path(name).suffix}"
            tmp.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_bytes(data)
            sheets, digest = None, hashlib.sha256(data).hexdigest()[:12]
            if tmp.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
                try:
                    from openpyxl import load_workbook
                    wb = load_workbook(tmp, read_only=True, data_only=True)
                    try:                                  # read-only mode holds the file open; Windows
                        sheets = [{"name": ws.title, "rows": ws.max_row, "cols": ws.max_column}
                                  for ws in wb.worksheets]
                        h = hashlib.sha256()
                        for ws in wb.worksheets:
                            h.update(ws.title.encode())
                            for row in ws.iter_rows(values_only=True):
                                h.update(repr(row).encode())
                        digest = h.hexdigest()[:12]      # content, not bytes
                    finally:
                        wb.close()                        # cannot rename it until it is closed
                except ImportError:
                    sheets = None
                    print(f"WARNING: openpyxl is not installed - embedded workbook {name} was "
                          f"extracted but not read; run: python -m pip install openpyxl",
                          file=sys.stderr)
                except Exception:
                    sheets = None
            if digest in by_hash:
                by_hash[digest]["duplicate_members"].append(name)
                tmp.unlink(missing_ok=True)
                continue
            obj_id = f"{src_id}-OBJ{len(found) + 1:02d}"
            dest = out / "embedded" / f"{obj_id}_{Path(name).name}"
            tmp.replace(dest)
            info = {"object_id": obj_id, "source": path.name, "member": name,
                    "file": str(dest), "bytes": len(data), "content_hash": digest,
                    "duplicate_members": []}
            if sheets is not None:
                info["sheets"] = sheets
            dump = dump_embedded(dest)
            if dump.get("file"):
                info["dump"] = dump["file"]
            if dump.get("note"):
                info["note"] = dump["note"]
            if dump.get("profile"):
                info["profile"] = dump["profile"]
            found.append(info)
            by_hash[digest] = info
    return found


FILL_IGNORE = {None, "00000000", "FFFFFFFF", "FFFFFF"}
PAYLOAD_MAGIC = [(b"\xff\xd8\xff", ".jpg"), (b"\x89PNG", ".png"), (b"%PDF", ".pdf"), (b"PK\x03\x04", ".zip")]


def dump_embedded(dest: Path) -> dict:
    """Make an embedded file readable: a workbook becomes a markdown dump next
    to it (every non-empty cell, with {fill:RRGGBB} on coloured cells, since
    documents sometimes mark meaning - "inherited", "mandatory" - by colour
    alone); a legacy .xls is read with xlrd when installed; an OLE package has
    its payload (image, PDF, workbook) cut out when one can be found."""
    suffix = dest.suffix.lower()
    md = dest.with_suffix(dest.suffix + ".md")
    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
            wb = load_workbook(dest, data_only=True)        # not read-only: fills are needed
        except Exception as e:
            return {"note": f"workbook could not be read ({type(e).__name__}); open it manually"}
        sheets = []
        for ws in wb.worksheets:
            rows = []
            for row in ws.iter_rows(max_row=min(ws.max_row, 3000)):
                cells = []
                for c in row:
                    v = "" if c.value is None else str(c.value)
                    rgb = c.fill.fgColor.rgb if c.fill is not None and c.fill.fill_type == "solid" else None
                    fill = rgb[-6:] if v and isinstance(rgb, str) and rgb.upper() not in FILL_IGNORE else None
                    cells.append((v, fill))
                rows.append(cells)
            sheets.append((ws.title, ws.max_row, ws.max_column, rows))
        wb.close()
        return write_dump(md, sheets)
    if suffix == ".xls":
        try:
            import xlrd
        except ImportError:
            return {"note": "legacy .xls - run: python -m pip install xlrd, then re-run map_source to read it"}
        book = xlrd.open_workbook(str(dest))
        sheets = []
        for sh in book.sheets():
            rows = [[(str(v), None) for v in sh.row_values(r)] for r in range(min(sh.nrows, 3000))]
            sheets.append((sh.name, sh.nrows, sh.ncols, rows))
        return write_dump(md, sheets)
    if suffix == ".bin":
        data = dest.read_bytes()
        hits = sorted((data.find(magic), ext) for magic, ext in PAYLOAD_MAGIC if data.find(magic) > 0)
        if hits:
            offset, ext = hits[0]
            payload = dest.with_suffix(".payload" + ext)
            payload.write_bytes(data[offset:])
            return {"file": str(payload), "note": f"OLE package: payload cut out as {payload.name} - open it"}
        return {"note": "OLE object with no recognisable payload - ask for the original file"}
    return {}


KEY_HEADER = re.compile(r"(?i)(\bid\b|code|\bno\.?$|number|\bkey\b|#)")


def profile_sheet(rows):
    """Facts a reader would otherwise count by hand: the header row, how many
    distinct values each key-like column holds, which of its values repeat
    (a lookup keyed by that column cannot be one-to-one), and which fill
    colours mark rows. Returns a list of markdown lines."""
    data = [[v.strip() for v, _ in r] for r in rows]
    start = next((i for i, r in enumerate(data) if sum(1 for v in r if v) >= 2), None)
    if start is None:
        return []
    header, body = data[start], [r for r in data[start + 1:] if any(r)]
    out = [f"- header row {start + 1}: {' / '.join(h for h in header if h)}; {len(body)} data rows"]
    for ci, h in enumerate(header):
        if not h or not KEY_HEADER.search(h):
            continue
        vals = [r[ci] for r in body if ci < len(r) and r[ci]]
        counts = {}
        for v in vals:
            counts[v] = counts.get(v, 0) + 1
        dups = sorted(((v, c) for v, c in counts.items() if c > 1), key=lambda x: (-x[1], x[0]))
        line = f"- key-like column '{h}': {len(vals)} values, {len(counts)} distinct"
        if dups:
            shown = ", ".join(f"{v} x{c}" for v, c in dups[:15])
            line += f"; REPEATED: {shown}{' ...' if len(dups) > 15 else ''}"
        empty = len(body) - len(vals)
        if empty:
            line += f"; {empty} empty"
        out.append(line)
    fills = {}
    for i, r in enumerate(rows[start + 1:], start=start + 2):
        for _, f in r:
            if f:
                fills.setdefault(f, set()).add(i)
    for f, at in sorted(fills.items()):
        rows_at = sorted(at)
        out.append(f"- fill {f} on {len(rows_at)} row(s): {', '.join(map(str, rows_at[:20]))}"
                   f"{' ...' if len(rows_at) > 20 else ''} - find what the colour means")
    return out


def write_dump(md: Path, sheets) -> dict:
    """Write the markdown dump: a profile per sheet first, then every non-empty row."""
    profile, lines = [], []
    for title, nrows, ncols, rows in sheets:
        prof = profile_sheet(rows)
        profile += [f"### {title} ({nrows} x {ncols})"] + (prof or ["- empty"])
        lines += ["", f"## Sheet: {title} ({nrows} x {ncols})"]
        for r in rows:
            cells = [(v.replace("|", "/").replace("\n", " <br> ") + (f" {{fill:{f}}}" if f else "")) for v, f in r]
            if any(v for v, _ in r):
                lines.append("| " + " | ".join(cells) + " |")
    text = "\n".join(["## Profile (computed - check it against the rows below)"] + profile + lines)
    md.write_text(text.strip() + "\n", encoding="utf-8")
    return {"file": str(md), "profile": [l for l in profile if "REPEATED" in l or "fill " in l]}


def render_table_pages(path: Path, src_id: str, out: Path):
    """PDF text extraction keeps words but loses column alignment, so a table
    comes out with values under the wrong headers. Every page that holds a
    table is rendered to out/pages/ to be read as an image (E26)."""
    fitz = _pymupdf()
    if not fitz:
        print(f"WARNING: PyMuPDF is not installed - pages of {path.name} with tables were not rendered; run: "
              f"python -m pip install pymupdf (until then, read every table in this PDF from the page itself)",
              file=sys.stderr)
        return []
    pages = []
    with fitz.open(path) as doc:
        for pno, page in enumerate(doc, start=1):
            try:
                has_table = bool(page.find_tables().tables)
            except Exception:
                has_table = False
            if not has_table:
                continue
            dest = out / "pages" / f"{src_id}-P{pno:02d}.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(dpi=110).save(dest)
            pages.append({"image_id": f"{src_id}-P{pno:02d}", "source": path.name, "page": pno, "file": str(dest)})
    return pages


def rasterize(images, out: Path):
    """EMF/WMF cannot be viewed directly - convert them to PNG with
    LibreOffice (one call for all of them) and point "file" at the PNG."""
    vec = [im for im in images if Path(im["file"]).suffix.lower() in {".emf", ".wmf"}]
    if not vec:
        return
    import shutil
    import subprocess
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        for im in vec:
            im["note"] = "vector image (EMF/WMF); no converter available - open it outside the sandbox"
        return
    dest = out / "images"
    try:
        subprocess.run([soffice, "--headless", "--convert-to", "png", "--outdir", str(dest)]
                       + [im["file"] for im in vec],
                       capture_output=True, timeout=300, check=False)
    except Exception:
        pass
    for im in vec:
        png = dest / (Path(im["file"]).stem + ".png")
        if png.exists():
            im["converted_from"] = Path(im["file"]).name
            im["file"] = str(png)
        else:
            im["note"] = "vector image (EMF/WMF); conversion failed - open it outside the sandbox"


def natural_key(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def clean_title(t):
    return re.sub(r"[*`]+", "", t).strip()


LIST_ITEM = re.compile(r"^(?:[-•*]\s+|\(?\d{1,2}[.)](?:\d{1,2}[.)]?)?\s+|\(?[A-Za-z][.)]\s+)")
BOILERPLATE_HEADINGS = {"public", "internal", "confidential", "restricted", "acceptance criteria",
                        "additional information", "additional info"}
STORY_LINE = re.compile(r"(?i)^(as an?|i want|so that)\b")
PAGE_MARK = re.compile(r"(?i)^(p\s?a\s?g\s?e\s+\d+(\s*(\||of|/)\s*\d+)?|page\s+\d+(\s*(\||of|/)\s*\d+)?|"
                       r"\d+\s*(\||of|/)\s*\d+)(\s+\S+)?$")


def has_id(text, patterns):
    return any(next(id_finditer(rx, text), None) for rx in patterns)


def is_section_heading(title, patterns, repeated):
    """A markdown heading structures the document unless it is really body text
    promoted by a converter: a story line ("As a ..."), a label ending in ':' or
    ',', a page header repeated on every page, or a boilerplate label.
    A heading that carries an ID always counts."""
    if has_id(title, patterns):
        return True
    t = title.strip()
    return not (t.endswith((":", ",")) or STORY_LINE.match(t) or t in repeated
                or t.lower().rstrip(":") in BOILERPLATE_HEADINGS)


def is_numbered_heading(title, patterns):
    """In plain text (PDF output), a numbered line is a heading only when it reads
    like one: it carries an ID, or it is short, unpunctuated and mostly
    capitalised. Numbered acceptance criteria and TOC lines are not headings."""
    if has_id(title, patterns):
        return True
    t = title.strip()
    if len(t) > 80 or re.search(r"_{3,}|\.{4,}", t) or t.endswith((".", ",", ";", ":")):
        return False
    words = re.findall(r"[A-Za-z][\w'-]*", t)
    long_words = [w for w in words if len(w) > 3]
    if not long_words:
        return 0 < len(words) <= 4
    return sum(w[0].isupper() for w in long_words) / len(long_words) >= 0.5


# Right-to-left PDFs (mobile trial, 2026-11-29): pdftotext wraps a heading's number in bidi marks, puts it before
# the text with no space, and writes its levels in reverse - 6.1.1.2 as "2.1.1.6", "1." as ".1". Right-aligned
# lines are indented, so the indent rule of English headings does not apply.
BIDI = re.compile("[‎‏‪-‮⁦-⁩]")
RTL_CHARS = "֐-ࣿיִ-﷿ﹰ-ﻼ"
RTL_NUMBERED = re.compile(rf"^(\.?\d{{1,3}}(?:\.\d{{1,3}}){{0,5}}\.?)\s*([{RTL_CHARS}].{{0,120}})$")


def rtl_numbered(line):
    """(levels as extracted, text, number as extracted) of a numbered right-to-left line, else None."""
    m = RTL_NUMBERED.match(BIDI.sub("", line).strip())
    return ([p for p in m.group(1).split(".") if p], m.group(2).strip(), m.group(1)) if m else None


def is_rtl_heading(text):
    """A numbered right-to-left line is a heading when it reads like a title: short, no TOC leader, no colon
    (a numbered list item 'Add button: ...'), no closing full stop or comma."""
    t = text.strip()
    return (len(t) <= 80 and len(t.split()) <= 10 and not re.search(r"_{3,}|\.{4,}|[:：]", t)
            and not t.endswith((".", ",", ";", "،", "؛")))


def rtl_reversed(numbers):
    """True when the multi-level heading numbers run in order only with their levels reversed. With too few
    numbers, or no clear winner, the order is unclear and the numbers stay as extracted."""
    multi = [[int(p) for p in n] for n in numbers if len(n) > 1]
    up = lambda seq: sum(b > a for a, b in zip(seq, seq[1:]))
    rev = up([n[::-1] for n in multi])
    return len(multi) > 1 and rev > up(multi) and rev >= 0.75 * (len(multi) - 1)


def numbered_heads(lines, patterns):
    """Headings of plain text (PDF output) that has no markdown headings: numbered lines that read like
    headings. Returns (line index, level, title, number as extracted when its levels were reversed, else None).
    Review 2026-11-29: right-to-left lines count only where they are most of the numbered lines (Arabic table
    rows in an English PDF are not headings); a single-level one needs its dot (1. or .1); a line repeated on
    three or more pages and a number with a 0 level (the version "1.0" in a page header) are not headings."""
    seen = Counter(BIDI.sub("", l).strip() for l in lines if l.strip())
    cands = []                                            # [line index, levels, text, number as extracted, rtl?]
    for i, line in enumerate(lines):
        r = rtl_numbered(line)
        if r:
            parts, text, raw = r
            if ((len(parts) > 1 or "." in raw) and is_rtl_heading(text) and seen[BIDI.sub("", line).strip()] < 3
                    and all(int(p) for p in parts)):
                cands.append([i, parts, text, raw.strip("."), True])
            continue
        m = NUMBERED_HEADING.match(line.strip())
        indent = len(line) - len(line.lstrip())           # list items are indented, headings are not
        if m and indent <= 2 and is_numbered_heading(m.group(2), patterns):
            cands.append([i, [p for p in m.group(1).split(".") if p], m.group(2), None, False])
    rtl_count = sum(c[4] for c in cands)
    if rtl_count <= len(cands) - rtl_count:
        cands = [c for c in cands if not c[4]]
    flip = rtl_reversed([c[1] for c in cands if c[4]])
    for c in cands:
        if c[4] and flip:
            c[1] = c[1][::-1]
    # A numbered list (1, 2, 3 ...) that opens the numbered lines, on lines of its own with no text between them
    # (steps, a contents list) and then restarts at 1, is a list, not chapters: the chapters after it are kept.
    # Only that leading list (review 2026-11-29): a restart later on (an appendix, a second document, steps
    # inside a chapter) is read as before.
    single = lambda c: len(c[1]) == 1 and not has_id(c[2], patterns)
    ones = [k for k, c in enumerate(cands) if single(c) and int(c[1][0]) == 1]
    drop = set()
    if len(ones) > 1 and ones[0] == 0:
        run = cands[:ones[1]]
        adjacent = all(not any(l.strip() for l in lines[p[0] + 1:q[0]]) for p, q in zip(run, run[1:]))
        if len(run) >= 2 and adjacent and all(single(c) for c in run) \
                and [int(c[1][0]) for c in run] == list(range(1, len(run) + 1)):
            drop.update(range(len(run)))
    heads, chapter = [], None                             # chapters count up 1, 2, 3 ...; a list item breaks the run
    for k, (i, parts, text, raw, rtl) in enumerate(cands):
        if k in drop:
            continue
        if len(parts) == 1 and not has_id(text, patterns):
            if chapter is not None and int(parts[0]) != chapter + 1:
                continue
            chapter = int(parts[0])
        title = clean_title(f"{'.'.join(parts)}{'.' if len(parts) == 1 else ''} {text}") if rtl \
            else clean_title(lines[i].strip())
        heads.append((i, len(parts), title, raw if rtl and flip and len(parts) > 1 else None))
    return heads


def main():
    # Windows consoles default to a legacy code page that cannot print Arabic titles.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out", required=True, help="Output directory (e.g. work)")
    ap.add_argument("--pattern", action="append", default=None,
                    help="ID regex; repeat for several ID schemes")
    ap.add_argument("--force", action="store_true",
                    help="Map again even when --out already holds a mapping of the same sources")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # Resume: a work/ folder left by an earlier run of the same sources (same bytes,
    # same patterns, same version of this script) is reused instead of mapped again.
    import hashlib
    h = hashlib.sha1(Path(__file__).read_bytes())
    for src in args.sources:
        h.update(Path(src).name.encode("utf-8"))
        h.update(Path(src).read_bytes())
    h.update(repr(args.pattern).encode("utf-8"))
    fingerprint = h.hexdigest()
    report, stamp = out / "map_report.txt", out / "map_fingerprint.txt"
    if (not args.force and report.exists() and stamp.exists() and (out / "structure.json").exists()
            and stamp.read_text(encoding="utf-8").strip() == fingerprint):
        print(f"{out} already holds the mapping of these sources - reusing it (use --force to map again). "
              f"Continue from any fragments already in {out / 'pkg'}.\n")
        print(report.read_text(encoding="utf-8"))
        return
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        run_map(args, out)
    sys.stdout.write(buf.getvalue())
    report.write_text(buf.getvalue(), encoding="utf-8")
    stamp.write_text(fingerprint, encoding="utf-8")


def run_map(args, out):
    patterns = [re.compile(p) for p in (args.pattern or [GENERIC, NOSEP])]

    all_lines, sections, found = [], [], OrderedDict()
    statements, images, fields, docctl, embedded = OrderedDict(), [], [], {}, []
    table_pages, api_ids, colours, layout_colours = [], set(), [], []
    for s_idx, src in enumerate(args.sources, start=1):
        src_id = f"SRC{s_idx:02d}"
        text, op_ids = read_source(Path(src))
        api_ids.update(op_ids)
        src_patterns = patterns + ([re.compile(r"(?<![\w/{}-])(?:" + "|".join(
            map(re.escape, sorted(op_ids, key=len, reverse=True))) + r")(?![\w/{}-])")] if op_ids else [])
        all_lines.append(f"===== {src_id}: {Path(src).name} =====")
        base = len(all_lines)
        lines = text.splitlines()
        all_lines.extend(lines)
        for line, header in zip(lines, table_headers(lines)):
            d = defining_text(line, src_patterns, header)
            if d and d[0] not in statements:
                statements[d[0]] = split_sentences(d[1])
        for ident, values in vertical_definitions(lines, src_patterns).items():
            statements[ident] = [s for v in values for s in split_sentences(v) if is_statement(s)]
        images.extend(extract_images(Path(src), src_id, out))
        if Path(src).suffix.lower() == ".pdf":
            table_pages.extend(render_table_pages(Path(src), src_id, out))
        embedded.extend(extract_embedded(Path(src), src_id, out))
        if Path(src).suffix.lower() == ".docx":
            marked, as_layout = docx_cell_colours(Path(src))
            colours.extend({"source_id": src_id, **g} for g in marked)
            layout_colours.extend({"source_id": src_id, **g} for g in as_layout)
        dd = extract_fields(text)
        known = {(f["table"], f["column"]) for f in dd}
        dd += [f for f in extract_table_fields(lines) if (f["table"], f["column"]) not in known]
        fields.extend({"source_id": src_id, **f} for f in dd)
        docctl[src_id] = doc_control(text, Path(src).name)

        # Section boundaries: markdown headings, else numbered headings - but only
        # headings that structure the document (see is_section_heading).
        stripped = Counter(l.strip() for l in lines if l.strip())
        page_furniture = {l for l, c in stripped.items() if c >= 3 and len(l) < 40
                          and not LIST_ITEM.match(l) and not STORY_LINE.match(l.lstrip("#* "))}
        heads = []
        md_titles = [clean_title(m.group(2)) for m in map(MD_HEADING.match, lines) if m]
        repeated = {t for t in md_titles if md_titles.count(t) >= 3}
        for i, line in enumerate(lines):
            m = MD_HEADING.match(line)
            if m and is_section_heading(clean_title(m.group(2)), src_patterns, repeated):
                heads.append((i, len(m.group(1)), clean_title(m.group(2))))
        extracted = {}
        if not heads:
            numbered = numbered_heads(lines, src_patterns)
            heads = [(i, level, title) for i, level, title, _ in numbered]
            extracted = {i: raw for i, _, _, raw in numbered if raw}
        if not heads or heads[0][0] > 0:
            heads.insert(0, (0, 0, "(document start)"))

        for h_idx, (start, level, title) in enumerate(heads):
            end = heads[h_idx + 1][0] - 1 if h_idx + 1 < len(heads) else len(lines) - 1
            body = "\n".join(lines[start:end + 1])
            ids = []
            for rx in src_patterns:
                for m in id_finditer(rx, body):
                    ids.append(m.group(0))
                    found.setdefault(m.group(0), src_id)
            # An ID that heads a section is defined by the section body.
            head_ids = []
            for rx in src_patterns:
                head_ids += [m.group(0) for m in id_finditer(rx, lines[start]) if m.group(0) not in head_ids]
            if head_ids:
                # Consecutive non-blank lines are one paragraph (a story's
                # "As a ... I want ... so that ..." spans three lines); join
                # them before splitting into sentences.
                # A line that does not end in terminal punctuation continues on
                # the next one - user-story templates are written both ways
                # ("As a requester," on its own line, with or without a blank
                # line after it), so join on punctuation, not on blank lines.
                # A list item ("- ", "1. ", "a) ") always starts a new block, and
                # a short label line ("Acceptance Criteria:") stands alone, so an
                # unpunctuated AC never swallows the next one.
                # Page furniture (footers, a header repeated on every page) is skipped;
                # in PDF text a heading that wrapped leaves its tail as the first
                # body line - a short, unpunctuated, capitalised line before any
                # content - which is dropped rather than glued to "As a ...".
                blocks, buf = [], []
                for raw in lines[start + 1:end + 1]:
                    line = re.sub(r"[*`]+", "", raw).strip().strip("|").strip()
                    line = re.sub(r"^#{1,6}\s+", "", line)        # demoted heading lines
                    if not line or PAGE_MARK.match(line) or line in page_furniture:
                        continue
                    starts_item = bool(LIST_ITEM.match(line)) or bool(re.match(r"(?i)as an?\b", line))
                    line = re.sub(r"^(?:[-\u2022*\uf0b7]\s*)+", "", line).strip()
                    if not line:
                        continue
                    if not blocks and not buf and len(line) <= 60 and not re.search(r"[.,;:!?]$", line) \
                            and not STORY_LINE.match(line) and is_numbered_heading(line, []):
                        continue                                   # wrapped heading tail
                    is_label = line.endswith(":") and len(line) < 45
                    if (starts_item or is_label) and buf:
                        blocks.append(" ".join(buf)); buf = []
                    if is_label:
                        blocks.append(line)
                        continue
                    buf.append(line)
                    if re.search(r"[.!?:\u061f\u061b]$", line):
                        blocks.append(" ".join(buf)); buf = []
                if buf:
                    blocks.append(" ".join(buf))
                sents = []
                for b in blocks:
                    if len(b) < 13 or (b.endswith(":") and len(b) < 45):
                        continue
                    sents.extend(x for x in split_sentences(b) if is_statement(x))
                for hid in head_ids:
                    # The heading line itself was picked up by the line scan as
                    # this ID's "defining text"; the section title is a label,
                    # not a statement, so drop it and keep the body.
                    label = title.strip()
                    pos = label.find(hid)                      # "6.1 US01: Create a request" -> "Create a request"
                    if pos >= 0:
                        label = label[pos + len(hid):].lstrip(" :-\u2013\u2014\t").strip() or label
                    drop = {title.strip(), label}
                    prev = [x for x in statements.get(hid, []) if x.strip() not in drop]
                    statements[hid] = prev + sents
            sections.append({
                "section_id": f"{src_id}-S{h_idx + 1:03d}",
                "source": Path(src).name,
                "level": level,
                "title": title,
                "start_line": base + start + 1,   # 1-based line numbers in source.md
                "end_line": base + end + 1,
                "chars": len(body),
                "ids_found": sorted(set(ids), key=natural_key),
                **({"number_as_extracted": extracted[start]} if start in extracted else {}),
            })

    rasterize(images, out)

    (out / "source.md").write_text("\n".join(all_lines) + "\n", encoding="utf-8")
    (out / "structure.json").write_text(
        json.dumps({"sections": sections, "statements": statements, "images": images,
                    "fields": fields, "doc_control": docctl, "embedded": embedded,
                    "table_pages": table_pages, "cell_colours": colours,
                    "layout_colours": layout_colours},
                   indent=2, ensure_ascii=False), encoding="utf-8")

    ids = sorted(found, key=natural_key)
    by_prefix = OrderedDict()
    for i in ids:
        prefix = "API operation" if i in api_ids else re.sub(r"[-_]?\d+.*$", "", i)
        by_prefix[prefix] = by_prefix.get(prefix, 0) + 1
    (out / "source_ids.json").write_text(json.dumps(
        {"patterns": [p.pattern for p in patterns], "count": len(ids),
         "by_prefix": by_prefix, "ids": ids,
         # API operation IDs reach the RTM only as a Requirement ID, never as a word of a description (validate_output)
         "api_operations": [i for i in ids if i in api_ids]}, indent=2, ensure_ascii=False), encoding="utf-8")

    total_chars = sum(len(l) + 1 for l in all_lines)
    print(json.dumps({
        "sources": len(args.sources),
        "total_lines": len(all_lines),
        "total_chars": total_chars,
        # An API operation maps to ~500 characters, far less than a story, so a spec of more than a few
        # operations is not a Small input whatever its length (Petstore: 19 operations in 11K characters).
        "size_class": "small" if total_chars < 15000 and len(api_ids) <= 5 else "medium" if total_chars < 120000
                      else "large",
        "sections": len(sections),
        "sections_without_ids": sum(1 for s in sections if not s["ids_found"] and s["chars"] > 200),
        "id_count": len(ids),
        "by_prefix": by_prefix,
        "ids_with_defining_text": len(statements),
        "defining_sentences": sum(len(v) for v in statements.values()),
        "images": len(images),
        "embedded_objects": len(embedded),
        "pdf_table_pages": len(table_pages),
        "data_dictionary_fields": len(fields),
        "mandatory_fields": sum(1 for f in fields if f["required"]),
        "document_control_markers": {k: sum(1 for d in docctl.values() if d.get(k))
                                     for k in ("version", "date", "author", "approval", "status")},
    }, indent=2, ensure_ascii=False))
    if not ids:
        print("\nWARNING: no requirement IDs found. If the document numbers its requirements, re-run with "
              "--pattern matching them (e.g. --pattern 'US\\d{2}'); otherwise trace rows by source_section.")
    if images:
        print("\nEmbedded images (view each one; record it in meta.images_reviewed):")
        for im in images:
            dims = f"{im.get('width', '?')}x{im.get('height', '?')}"
            page = f" | page {im['page']}" if im.get("page") else ""
            print(f"  {im['image_id']} | {im['member']} | {dims} | {im['bytes']} bytes{page} | {im['file']}")
    if any(Path(s).suffix.lower() == ".pdf" for s in args.sources):
        print("\nPDF source: diagrams drawn as vector graphics are not extracted as images - view the pages "
              "that hold diagrams (e.g. workflow charts, BPMN) as well.")
    if embedded:
        print("\nEmbedded files (open each one; record it in meta.embedded_objects_reviewed):")
        for ob in embedded:
            sheets = ", ".join(f"{s['name']} {s['rows']}x{s['cols']}" for s in ob.get("sheets", []))
            dup = f" | +{len(ob['duplicate_members'])} identical copy(ies)" if ob["duplicate_members"] else ""
            print(f"  {ob['object_id']} | {Path(ob['member']).name} | {ob['bytes']} bytes{dup}"
                  f"{' | ' + sheets if sheets else ''} | {ob.get('dump', ob['file'])}"
                  f"{' | ' + ob['note'] if ob.get('note') else ''}")
            for line in ob.get("profile", []):
                print(f"      {line}")
    if colours:
        print("\nColoured cells in Word tables (the colour is not in source.md; a colour that carries a meaning is "
              "a requirement held only in formatting, C14; all cells in structure.json cell_colours):")
        for g in colours:
            cells = "; ".join(f"row {c['row']} [{c['column'][:30]}] {c['text'][:40]}" for c in g["cells"][:6])
            more = f"; +{len(g['cells']) - 6} more" if len(g["cells"]) > 6 else ""
            print(f"  {g['source_id']} | table {g['table']} ({g['header'][:60]}) | {g['fill']} | "
                  f"{len(g['cells'])} cell(s): {cells}{more}")
    if layout_colours:
        def tables(g):
            t = ", ".join(map(str, g["tables"][:12])) + (", ..." if len(g["tables"]) > 12 else "")
            return f"table{'s' if len(g['tables']) > 1 else ''} {t}"
        print("\nTable colours taken as layout (check one that the source gives a meaning, such as \"yellow = mandatory\"): "
              + "; ".join(f"{g['source_id']} {g['fill']} {g['taken_as']} ({tables(g)})" for g in layout_colours))
    if table_pages:
        print("\nPDF pages with tables (read each table from the image; record it in meta.images_reviewed):")
        for pg in table_pages:
            print(f"  {pg['image_id']} | page {pg['page']} | {pg['file']}")
    print("\nSection map (id | lines | chars | ids | title):")
    for s in sections:
        print(f"  {s['section_id']} | {s['start_line']}-{s['end_line']} | {s['chars']} | "
              f"{len(s['ids_found'])} | {'  ' * max(s['level'] - 1, 0)}{s['title'][:70]}")
    print(f"\nWrote {out/'source.md'}, {out/'structure.json'}, {out/'source_ids.json'}")


if __name__ == "__main__":
    main()
