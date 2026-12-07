import pathlib
import tempfile
import unittest

from app.notes import FileNoteStore
from app.tools import GetTime, ListNotes, SaveNote, Tool, ToolRegistry
from tests.fakes import FakeAgi, FixedClock, MemoryNoteStore


class GetTimeTest(unittest.TestCase):
    def test_greets_and_tells_the_time(self):
        out = GetTime(FixedClock(), "Hi").call({})
        self.assertEqual(out, "Hi! It is Monday 07 December 2026, 09:05 (EET)")

    def test_read_only(self):
        self.assertTrue(GetTime(FixedClock(), "Hi").definition()["annotations"]["readOnlyHint"])


class SaveNoteTest(unittest.TestCase):
    def setUp(self):
        self.store, self.agi = MemoryNoteStore(), FakeAgi()
        self.tool = SaveNote(self.store, FixedClock(), self.agi)

    def test_saves_and_tells_the_agi(self):
        self.assertEqual(self.tool.call({"text": "  buy milk "}), "Saved.")
        self.assertEqual(self.store.notes, ["2026-12-07 09:05 buy milk"])
        self.assertEqual(self.agi.events, [("note_saved", "buy milk")])

    def test_empty_text_fails(self):
        with self.assertRaisesRegex(ValueError, "text is empty"):
            self.tool.call({"text": "  "})
        self.assertEqual(self.store.notes, [])
        self.assertEqual(self.agi.events, [])

    def test_not_read_only(self):
        d = self.tool.definition()
        self.assertFalse(d["annotations"]["readOnlyHint"])
        self.assertEqual(d["inputSchema"]["required"], ["text"])


class ListNotesTest(unittest.TestCase):
    def test_no_notes(self):
        self.assertEqual(ListNotes(MemoryNoteStore()).call({}), "No notes yet.")

    def test_notes_one_per_line(self):
        out = ListNotes(MemoryNoteStore(["a", "b"])).call({})
        self.assertEqual(out, "a\nb\n")


class FileNoteStoreTest(unittest.TestCase):
    def test_append_and_list(self):
        with tempfile.TemporaryDirectory() as d:
            store = FileNoteStore(pathlib.Path(d) / "data")
            self.assertEqual(store.list(), [])
            store.append(FixedClock().now(), "één")
            store.append(FixedClock().now(), "two")
            self.assertEqual(store.list(), ["2026-12-07 09:05 één", "2026-12-07 09:05 two"])
            raw = (pathlib.Path(d) / "data" / "notes.txt").read_text(encoding="utf-8")
            self.assertEqual(raw, "2026-12-07 09:05 één\n2026-12-07 09:05 two\n")


class RegistryTest(unittest.TestCase):
    def test_every_tool_is_a_tool_with_a_full_definition(self):
        store = MemoryNoteStore()
        tools = [GetTime(FixedClock(), "Hi"), SaveNote(store, FixedClock(), FakeAgi()), ListNotes(store)]
        reg = ToolRegistry(tools)
        self.assertEqual([d["name"] for d in reg.definitions()], ["get_time", "save_note", "list_notes"])
        for t in tools:
            self.assertIsInstance(t, Tool)
            self.assertIs(reg.find(t.name), t)
            d = t.definition()
            self.assertEqual(set(d), {"name", "description", "inputSchema", "annotations"})
            self.assertEqual(d["inputSchema"]["type"], "object")
            self.assertIsInstance(t.call({"text": "x"}), str)
        self.assertIsNone(reg.find("nope"))

    def test_two_tools_with_one_name(self):
        with self.assertRaises(ValueError):
            ToolRegistry([ListNotes(MemoryNoteStore()), ListNotes(MemoryNoteStore())])


if __name__ == "__main__":
    unittest.main()
