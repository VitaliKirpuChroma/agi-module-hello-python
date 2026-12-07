import unittest

from app.tools import SaveNote
from app.ui import NotesPage
from app.ui.page import render_page
from tests.fakes import FakeAgi, FixedClock, MemoryNoteStore


class RenderPageTest(unittest.TestCase):
    def test_newest_first_and_escaped(self):
        page = render_page("Hi <b>", ["old", "new <x>"])
        self.assertIn("<h3>Hi &lt;b&gt;: your notes</h3>", page)
        self.assertIn("<ul><li>new &lt;x&gt;</li><li>old</li></ul>", page)
        self.assertIn("width:55%", page)

    def test_no_notes(self):
        self.assertIn("<li>No notes yet.</li>", render_page("Hi", []))


class NotesPageTest(unittest.TestCase):
    def setUp(self):
        self.store, self.agi = MemoryNoteStore(), FakeAgi()
        save = SaveNote(self.store, FixedClock(), self.agi)
        self.page = NotesPage(self.store, save, self.agi, "Hi")

    def test_routes(self):
        self.assertIsNotNone(self.page.route("GET", "/ui/"))
        self.assertIsNotNone(self.page.route("GET", "/ui/?x=1"))
        self.assertIsNotNone(self.page.route("POST", "/ui/note"))
        self.assertIsNone(self.page.route("GET", "/ui/note"))
        self.assertIsNone(self.page.route("POST", "/mcp"))

    def test_show(self):
        self.store.notes = ["a note"]
        r = self.page.show(b"")
        self.assertEqual((r.status, r.content_type), (200, "text/html; charset=utf-8"))
        self.assertIn("<li>a note</li>", r.body.decode())

    def test_save(self):
        r = self.page.save(b"text=buy+milk")
        self.assertEqual((r.status, r.headers), (303, {"Location": "./"}))
        self.assertEqual(self.store.notes, ["2026-12-07 09:05 buy milk"])
        self.assertEqual(self.agi.events, [("note_saved", "buy milk")])
        self.assertEqual(self.agi.notices, [])

    def test_save_and_tell_me(self):
        self.page.save(b"text=buy+milk&notice=1")
        self.assertEqual(self.agi.notices, [("Saved the note: buy milk", "ok")])

    def test_save_empty_does_nothing(self):
        r = self.page.save(b"text=+&notice=1")
        self.assertEqual(r.status, 303)
        self.assertEqual((self.store.notes, self.agi.events, self.agi.notices), ([], [], []))


if __name__ == "__main__":
    unittest.main()
