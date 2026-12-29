"""Tests for skills/qa-agent/scripts/fetch_workitem.py, against a local fake server.

    python tools/test_fetch_workitem.py

No network and no real token: the server listens on 127.0.0.1 and every value is made up.
"""
import base64
import contextlib
import io
import json
import sys
import tempfile
import threading
import types
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "qa-agent" / "scripts"))
import fetch_workitem as fw  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 20
TOKEN = "fake-token"


def step(n, action, expected=""):
    return (f'<step id="{n}" type="ActionStep"><parameterizedString isformatted="true">{action}</parameterizedString>'
            f'<parameterizedString isformatted="true">{expected}</parameterizedString><description/></step>')


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):   # a client that stops reading is part of the tests
        pass


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        self.server.seen.append((path, self.headers.get("Authorization")))
        status, ctype, data = self.server.routes.get(path, (404, "text/plain", b"not found"))
        self.send_response(status)
        if status == 302:
            self.send_header("Location", data.decode())
            data = b""
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def serve():
    s = Server(("127.0.0.1", 0), Handler)
    s.routes, s.seen = {}, []
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_port}"


class Case(unittest.TestCase):
    def setUp(self):
        self.server, self.origin = serve()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = self.origin + "/Coll"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.item(1, "User Story", "Story")
        self.route("/Coll/P/_apis/wit/workItems/1/comments", {"comments": []})

    def route(self, path, value):
        self.server.routes[path] = (200, "application/json", json.dumps(value).encode())

    def raw(self, path, data, ctype="image/png", status=200):
        self.server.routes[path] = (status, ctype, data)

    def item(self, i, kind, title, rev=1, links=(), **fields):
        rel = [{"rel": r, "url": f"{self.base}/_apis/wit/workItems/{n}", "attributes": {}} for r, n in links]
        f = {"System.WorkItemType": kind, "System.Title": title}
        f.update({k.replace("__", "."): v for k, v in fields.items()})
        self.route(f"/Coll/P/_apis/wit/workitems/{i}", {"id": i, "rev": rev, "fields": f, "relations": rel})

    def fetch(self, check=False):
        a = types.SimpleNamespace(url=self.base, project="P", id=1, out=str(self.out), check=check)
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            fw.run(a, fw.Client(self.base, "P", TOKEN))
        return stdout.getvalue()

    def read(self, suffix):
        return (self.out / f"workitem-1 rev1{suffix}").read_text(encoding="utf-8")


class SharedSteps(Case):
    def setUp(self):
        super().setUp()
        self.item(1, "User Story", "Story", links=[("Microsoft.VSTS.Common.TestedBy-Reverse", 2)])
        # Azure nests the steps that follow a shared-steps reference inside the reference
        self.item(2, "Test Case", "Case", Microsoft__VSTS__TCM__Steps=(
            '<steps id="0" last="4">' + step(1, "Open the page")
            + '<compref id="2" ref="50">' + step(3, "Press Save", "Saved") + "</compref></steps>"))

    def test_expanded_and_following_steps_kept(self):
        self.item(50, "Shared Steps", "Log in", rev=4, Microsoft__VSTS__TCM__Steps=(
            "<steps>" + step(1, "Enter the user name") + step(2, "Press Enter", "Home page opens") + "</steps>"))
        self.fetch()
        t = self.read(" - tests.md")
        self.assertIn("1. Open the page\n2. Shared steps 50: Log in\n   2.1. Enter the user name\n"
                      "   2.2. Press Enter\n      Expected: Home page opens\n3. Press Save\n   Expected: Saved", t)
        self.assertNotIn("not expanded", t)

    def test_revision_is_recorded_and_checked(self):
        self.item(50, "Shared Steps", "Log in", rev=4, Microsoft__VSTS__TCM__Steps="<steps>" + step(1, "A") + "</steps>")
        self.assertEqual(json.loads(self.fetch(check=True))["linked_revs"], {"2": 1, "50": 4})
        self.fetch()
        self.assertEqual(json.loads(self.read(".json"))["linked_revs"], {"2": 1, "50": 4})

    def test_unreadable_shared_steps_are_named(self):
        self.fetch()
        t = self.read(" - tests.md")
        self.assertIn("2. (shared steps, work item 50 - not readable with this token)\n3. Press Save", t)

    def test_self_reference_ends(self):
        self.item(50, "Shared Steps", "Loop", Microsoft__VSTS__TCM__Steps='<steps><compref id="1" ref="50"/></steps>')
        self.fetch()
        self.assertIn("Shared steps 50: Loop", self.read(" - tests.md"))


class Images(Case):
    ATT = "/Coll/guid/_apis/wit/attachments/abc"

    def story(self, *srcs):
        self.item(1, "User Story", "Story",
                  System__Description="<div>Before " + "".join(f'<img src="{s}" alt="Image">' for s in srcs) + " after</div>")

    def test_downloaded_with_token_and_named_in_the_text(self):
        self.raw(self.ATT, PNG)
        self.story(self.origin + self.ATT + "?fileName=image.png")
        self.fetch()
        self.assertEqual((self.out / "workitem-1 rev1 - image 1.png").read_bytes(), PNG)
        auth = dict(self.server.seen)[self.ATT]
        self.assertEqual(auth, "Basic " + base64.b64encode((":" + TOKEN).encode()).decode())
        md = self.read(".md")
        self.assertIn("[image 1: Image]", md)
        self.assertIn("- image 1: `workitem-1 rev1 - image 1.png`", md)
        self.assertEqual(json.loads(self.read(".json"))["image_files"], ["workitem-1 rev1 - image 1.png"])

    def test_other_host_never_contacted(self):
        other, origin = serve()
        self.addCleanup(other.server_close)
        self.addCleanup(other.shutdown)
        self.story(origin + self.ATT)
        self.fetch()
        self.assertEqual(other.seen, [])
        self.assertIn(f"- image 1: {origin}{self.ATT} (not downloaded: ", self.read(".md"))

    def test_redirect_refused(self):
        other, origin = serve()
        self.addCleanup(other.server_close)
        self.addCleanup(other.shutdown)
        self.raw(self.ATT, (origin + "/x").encode(), status=302)
        self.story(self.origin + self.ATT)
        self.fetch()
        self.assertEqual(other.seen, [])
        self.assertIn("(not downloaded: ", self.read(".md"))

    def test_only_attachment_addresses_are_requested(self):
        self.story(self.origin + "/Coll/P/_apis/wit/workitems/9", self.origin + "/Other/_apis/wit/attachments/abc",
                   self.origin + "/Coll/../Other/_apis/wit/attachments/abc")
        self.fetch()
        self.assertEqual([p for p, _ in self.server.seen if "/9" in p or "attachments" in p], [])

    def test_not_an_image_or_missing_does_not_stop_the_fetch(self):
        self.raw(self.ATT, b"<html>sign in</html>", "text/html")
        self.story(self.origin + self.ATT, self.origin + self.ATT + "-missing")
        self.fetch()
        md = self.read(".md")
        self.assertEqual(md.count("(not downloaded: "), 2)
        self.assertEqual(list(self.out.glob("*image*")), [])

    def test_embedded_data_image_is_saved_not_printed(self):
        data = base64.b64encode(PNG).decode()
        self.story("data:image/png;base64," + data)
        self.fetch()
        self.assertEqual((self.out / "workitem-1 rev1 - image 1.png").read_bytes(), PNG)
        self.assertNotIn(data, self.read(".md") + self.read(".json"))

    def test_unencoded_file_name_is_downloaded(self):
        self.raw(self.ATT, PNG)
        for name in ("image 1.png", "\u0635\u0648\u0631\u0629.png", "image%201.png"):
            with self.subTest(name=name):
                self.assertEqual(fw.Client(self.base, "P", TOKEN).image(f"{self.origin}{self.ATT}?fileName={name}"), PNG)

    def test_embedded_data_image_with_line_breaks(self):
        data = base64.b64encode(PNG).decode()
        self.assertEqual(fw.Client(self.base, "P", TOKEN).image(f"data:image/png;base64,{data[:10]}\n {data[10:]}"), PNG)

    def test_address_that_cannot_be_encoded_is_a_reason_not_a_crash(self):
        with self.assertRaises(fw.Failure):
            fw.Client(self.base, "P", TOKEN).image(f"{self.origin}{self.ATT}\ud800")

    def test_image_in_a_step_is_numbered_and_listed(self):
        self.raw(self.ATT, PNG)
        img = f'&lt;img src="{self.origin + self.ATT}"&gt;'
        self.item(1, "User Story", "Story", links=[("Microsoft.VSTS.Common.TestedBy-Reverse", 2)])
        self.item(2, "Test Case", "Case", Microsoft__VSTS__TCM__Steps="<steps>" + step(1, "Look " + img) + "</steps>")
        self.fetch()
        self.assertRegex(self.read(" - tests.md"), r"1\. Look +\[image 1: ")
        self.assertIn("- image 1: `workitem-1 rev1 - image 1.png` (in a linked item)", self.read(".md"))

    def test_image_of_a_linked_item_is_marked(self):
        self.raw(self.ATT, PNG)
        img = f'<p><img src="{self.origin + self.ATT}"></p>'
        self.item(1, "User Story", "Story", links=[("System.LinkTypes.Related", 3)])
        self.item(3, "User Story", "Other", System__Description=img)
        self.fetch()
        self.assertIn("- image 1: `workitem-1 rev1 - image 1.png` (in a linked item)", self.read(".md"))


if __name__ == "__main__":
    unittest.main()
