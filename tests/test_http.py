"""HTTP-level tests on a random port, with fakes behind it, and a stub
that stands in for the AGI and remembers what it was sent (no real AGI)."""

import http.client
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from app.agi import HttpAgiClient
from app.auth import KeyAuth
from app.mcp import McpServer
from app.server import HttpApp, make_server
from app.tools import GetTime, ListNotes, SaveNote, ToolRegistry
from app.ui import NotesPage
from tests.fakes import FakeAgi, FixedClock, MemoryNoteStore

KEY = "test-key"


class HttpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store, cls.agi = MemoryNoteStore(), FakeAgi()
        save = SaveNote(cls.store, FixedClock(), cls.agi)
        tools = ToolRegistry([GetTime(FixedClock(), "Hi"), save, ListNotes(cls.store)])
        app = HttpApp("test-module", "1.2.3", McpServer(tools, "test-module", "1.2.3"),
                      KeyAuth(KEY), NotesPage(cls.store, save, cls.agi, "Hi"))
        cls.server = make_server("127.0.0.1", 0, app)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None, key=None, content_type="application/json"):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {"Content-Type": content_type}
        if key:
            headers["Authorization"] = "Bearer " + key
        conn.request(method, path, body=body, headers=headers)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r, data

    def test_health_needs_no_key(self):
        r, data = self.request("GET", "/health")
        self.assertEqual(r.status, 200)
        self.assertEqual(json.loads(data), {"ok": True, "module": "test-module", "version": "1.2.3"})

    def test_mcp_without_key_is_401(self):
        r, _ = self.request("POST", "/mcp", b'{"jsonrpc":"2.0","id":1,"method":"ping"}')
        self.assertEqual(r.status, 401)
        r, _ = self.request("POST", "/mcp", b'{"jsonrpc":"2.0","id":1,"method":"ping"}', key="wrong")
        self.assertEqual(r.status, 401)

    def test_mcp_with_key(self):
        r, data = self.request("POST", "/mcp", b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}', key=KEY)
        self.assertEqual(r.status, 200)
        self.assertEqual(len(json.loads(data)["result"]["tools"]), 3)

    def test_notification_is_202(self):
        r, data = self.request("POST", "/mcp", b'{"jsonrpc":"2.0","method":"notifications/initialized"}', key=KEY)
        self.assertEqual((r.status, data), (202, b""))

    def test_bad_json_is_400(self):
        r, data = self.request("POST", "/mcp", b"{nope", key=KEY)
        self.assertEqual(r.status, 400)
        self.assertEqual(json.loads(data)["error"]["code"], -32700)

    def test_unknown_path_is_404(self):
        self.assertEqual(self.request("GET", "/nope")[0].status, 404)

    def test_page_needs_the_key(self):
        self.assertEqual(self.request("GET", "/ui/")[0].status, 401)
        self.assertEqual(self.request("POST", "/ui/note", b"text=x", content_type="application/x-www-form-urlencoded")[0].status, 401)

    def test_page_saves_and_shows(self):
        r, _ = self.request("POST", "/ui/note", b"text=from+the+page", key=KEY,
                            content_type="application/x-www-form-urlencoded")
        self.assertEqual((r.status, r.getheader("Location")), (303, "./"))
        r, data = self.request("GET", "/ui/", key=KEY)
        self.assertEqual(r.status, 200)
        self.assertIn("<li>2026-12-07 09:05 from the page</li>", data.decode())


class StubAgi(BaseHTTPRequestHandler):
    got = []

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        StubAgi.got.append((self.path, self.headers["Authorization"], json.loads(body)))
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


class HttpAgiClientTest(unittest.TestCase):
    def test_sends_event_and_notice_with_the_key(self):
        stub = ThreadingHTTPServer(("127.0.0.1", 0), StubAgi)
        threading.Thread(target=stub.serve_forever, daemon=True).start()
        try:
            agi = HttpAgiClient(f"http://127.0.0.1:{stub.server_address[1]}", "k", background=False)
            agi.event("note_saved", "hi")
            agi.notify("Saved", "ok")
        finally:
            stub.shutdown()
            stub.server_close()
        self.assertEqual(StubAgi.got, [
            ("/api/v1/module/event", "Bearer k", {"type": "note_saved", "text": "hi"}),
            ("/api/v1/module/notify", "Bearer k", {"text": "Saved", "level": "ok"}),
        ])

    def test_alone_it_sends_nothing(self):
        HttpAgiClient("", "k", background=False).event("note_saved", "hi")


if __name__ == "__main__":
    unittest.main()
