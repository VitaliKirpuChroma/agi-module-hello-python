"""Tool list_notes: the notes kept so far."""

from ..notes import NoteStore
from .base import Tool


class ListNotes(Tool):
    name = "list_notes"
    description = "The notes kept so far, newest last."
    input_schema = {"type": "object", "properties": {}}
    read_only = True

    def __init__(self, store: NoteStore):
        self._store = store

    def call(self, args: dict) -> str:
        notes = self._store.list()
        return "".join(n + "\n" for n in notes) if notes else "No notes yet."
