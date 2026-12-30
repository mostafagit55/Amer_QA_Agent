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


class TestCaseLinks(Case):
    """Teams link a story's test cases as Tested By, as children or as related items: all are existing tests."""

    def test_child_and_related_test_cases_are_existing_tests(self):
        self.item(1, "User Story", "Story", links=[
            ("System.LinkTypes.Hierarchy-Reverse", 9), ("System.LinkTypes.Hierarchy-Forward", 2),
            ("System.LinkTypes.Hierarchy-Forward", 3), ("System.LinkTypes.Related", 4),
            ("Microsoft.VSTS.Common.TestedBy-Reverse", 5), ("System.LinkTypes.Hierarchy-Forward", 5)])
        for i, kind in ((2, "Test Case"), (3, "Task"), (4, "Test Case"), (5, "Test Case"), (9, "Epic")):
            self.item(i, kind, f"Title{i}", Microsoft__VSTS__TCM__Steps="<steps>" + step(1, f"Act{i}") + "</steps>")
        self.route("/Coll/P/_apis/wit/workItems/9/comments", {"comments": []})
        out = self.fetch()
        tests, context = self.read(" - tests.md"), self.read(" - context.md")
        for i in (2, 4, 5):
            self.assertEqual(tests.count(f"### Test Case {i}: Title{i}"), 1)
            self.assertIn(f"1. Act{i}", tests)
            self.assertNotIn(f"Title{i}", context)
        for i in (3, 9):
            self.assertIn(f"Title{i}", context)
            self.assertNotIn(f"Title{i}", tests)
        self.assertNotIn("## Related items", context)                  # nothing left under it
        self.assertIn("- child: work item 2 (Test Case)", self.read(".md"))
        self.assertIn("test cases 3;", out)

    def test_only_child_test_cases(self):
        self.item(1, "User Story", "Story", links=[("System.LinkTypes.Hierarchy-Forward", 2)])
        self.item(2, "Test Case", "Case")
        self.fetch()
        self.assertIn("### Test Case 2: Case", self.read(" - tests.md"))
        self.assertFalse((self.out / "workitem-1 rev1 - context.md").exists())


class SecondFetch(Case):
    """A second fetch at the same revision of the story: a new set only when something differs."""
    ATT = Images.ATT

    def setUp(self):
        super().setUp()
        self.story()

    def story(self):
        self.item(1, "User Story", "Story", links=[("Microsoft.VSTS.Common.TestedBy-Reverse", 2)],
                  System__Description=f'<img src="{self.origin}{self.ATT}" alt="Image">')

    def files(self):
        return sorted(p.name for p in self.out.iterdir())

    def case(self, title, rev):
        self.item(2, "Test Case", title, rev=rev)

    def test_nothing_changed_writes_nothing(self):
        self.case("Case", 1)
        self.raw(self.ATT, PNG)
        self.fetch()
        before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.out.iterdir()}
        self.assertIn("Unchanged", self.fetch())
        self.assertEqual({p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.out.iterdir()}, before)

    def test_linked_item_changed(self):
        self.case("Old title", 1)
        self.raw(self.ATT, PNG)
        self.fetch()
        first = self.read(" - tests.md")
        self.case("New title", 2)
        out = self.fetch()
        self.assertEqual(self.read(" - tests.md"), first)
        self.assertIn("New title", self.read(" fetch 2 - tests.md"))
        self.assertIn("differs from the previous set in: tests, facts", out)
        self.assertIn("`workitem-1 rev1 fetch 2 - tests.md`", self.read(" fetch 2.md"))
        self.assertIn("Unchanged", self.fetch())                     # compared with the latest set
        self.case("Third title", 3)
        self.fetch()
        self.assertIn("Third title", self.read(" fetch 3 - tests.md"))

    def test_failed_image_is_fetched_later(self):
        self.case("Case", 1)
        self.fetch()
        self.assertIn("Unchanged", self.fetch())                     # still failing: no new set each time
        self.raw(self.ATT, PNG)
        self.fetch()
        self.assertEqual((self.out / "workitem-1 rev1 fetch 2 - image 1.png").read_bytes(), PNG)

    def test_image_that_fails_now_keeps_the_good_set(self):
        self.case("Case", 1)
        self.raw(self.ATT, PNG)
        self.fetch()
        before = self.files()
        self.raw(self.ATT, b"busy", "text/plain", 503)
        self.assertIn("Unchanged", self.fetch())
        self.assertEqual(self.files(), before)
        self.case("New title", 2)                                     # a real change: the image is carried over
        self.fetch()
        self.assertEqual((self.out / "workitem-1 rev1 fetch 2 - image 1.png").read_bytes(), PNG)

    def test_files_of_an_older_script(self):
        self.case("Case", 1)
        self.raw(self.ATT, PNG)
        (self.out / "workitem-1 rev1.md").write_text("old", encoding="utf-8")
        (self.out / "workitem-1 rev1.json").write_text('{"id": 1, "rev": 1, "linked_revs": {"2": 1}}', encoding="utf-8")
        self.fetch()
        self.assertEqual(self.read(".md"), "old")
        self.assertTrue((self.out / "workitem-1 rev1 fetch 2 - image 1.png").exists())

    def test_an_older_set_without_images_is_still_good(self):
        self.item(1, "User Story", "Story")
        self.fetch()
        facts = json.loads(self.read(".json"))
        del facts["image_files"]                                      # not written before 1.0.12
        (self.out / "workitem-1 rev1.json").write_text(json.dumps(facts), encoding="utf-8")
        self.assertIn("Unchanged", self.fetch())

    def test_windows_line_ends_in_the_text_are_no_difference(self):
        self.item(1, "User Story", "Ti\r\ntle", System__Description="<p>one</p>\r\n<p>two</p>",
                  Custom__Note="plain\r\ntext")
        self.fetch()
        self.assertNotIn(b"\r\r", (self.out / "workitem-1 rev1.md").read_bytes())
        self.assertIn("Unchanged", self.fetch())
        p = self.out / "workitem-1 rev1.md"                           # as the script before 1.0.15 stored it
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\r\n"))
        self.assertIn("Unchanged", self.fetch())

    def test_a_change_in_a_linked_item_is_not_called_the_work_item(self):
        self.item(1, "User Story", "Story", links=[("Microsoft.VSTS.Common.TestedBy-Reverse", 2)])
        self.case("Case", 1)
        self.fetch()
        self.raw(self.ATT, PNG)
        self.item(2, "Test Case", "Case", rev=2, System__Description=(
            f'<img src="{self.origin}{self.ATT}"> https://www.figma.com/file/abc'))
        out = self.fetch()
        self.assertIn("differs from the previous set in: tests, lines about linked items, facts, images", out)

    def test_a_failed_image_of_a_linked_item_is_not_called_the_work_item(self):
        self.item(1, "User Story", "Story", links=[("Microsoft.VSTS.Common.TestedBy-Reverse", 2)])
        self.item(2, "Test Case", "Case", System__Description=f'<img src="{self.origin}{self.ATT}">')
        self.fetch()
        self.raw(self.ATT, PNG)
        self.assertNotIn("work item,", self.fetch().split("differs", 1)[1].split("\n")[0])

    def test_a_bullet_of_the_story_is_not_taken_for_a_figma_line(self):
        self.case("Case", 1)
        self.item(1, "User Story", "Story", System__Description="- Amount (in SAR)")
        self.fetch()
        self.item(1, "User Story", "Story", System__Description="- Amount (in USD)")
        self.assertIn("differs from the previous set in: work item", self.fetch())

    def test_a_change_in_its_own_image_is_the_work_item(self):
        self.case("Case", 1)
        self.fetch()
        self.raw(self.ATT, PNG)
        self.assertIn("differs from the previous set in: work item, ", self.fetch())

    def test_an_incomplete_set_is_not_overwritten(self):
        self.case("Case", 1)
        (self.out / "workitem-1 rev1.md").write_text("cut off", encoding="utf-8")
        self.fetch()
        self.assertEqual(self.read(".md"), "cut off")
        self.assertTrue((self.out / "workitem-1 rev1 fetch 2.json").exists())


if __name__ == "__main__":
    unittest.main()
