"""Tool save_note: keeps a note, and tells the AGI (event note_saved)."""

from ..agi import AgiClient
from ..clock import Clock
from ..notes import NoteStore
from .base import Tool


class SaveNote(Tool):
    name = "save_note"
    description = "Keep a short note in this module's notes."
    input_schema = {"type": "object", "properties": {"text": {"type": "string", "description": "the note, one or two sentences"}}, "required": ["text"]}
    read_only = False

    def __init__(self, store: NoteStore, clock: Clock, agi: AgiClient):
        self._store = store
        self._clock = clock
        self._agi = agi

    def call(self, args: dict) -> str:
        text = str(args.get("text", "")).strip()
        if not text:
            raise ValueError("text is empty")
        self._store.append(self._clock.now(), text)
        self._agi.event("note_saved", text)
        return "Saved."
