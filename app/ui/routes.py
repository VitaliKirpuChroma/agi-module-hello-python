"""The page's routes: GET /ui/ shows the notes; POST /ui/note saves one
(through the save_note tool, so the AGI hears note_saved too) and, for
"Save and tell me", sends the AGI a notice. The key is checked by the
HTTP layer before these run."""

import urllib.parse
from typing import Callable, Optional

from ..agi import AgiClient
from ..notes import NoteStore
from ..server import Response
from ..tools.base import Tool
from .page import render_page


class NotesPage:
    def __init__(self, store: NoteStore, save_note: Tool, agi: AgiClient, greeting: str):
        self._store = store
        self._save_note = save_note
        self._agi = agi
        self._greeting = greeting

    def route(self, method: str, path: str) -> Optional[Callable[[bytes], Response]]:
        if method == "GET" and path.split("?")[0] == "/ui/":
            return self.show
        if method == "POST" and path == "/ui/note":
            return self.save
        return None

    def show(self, _body: bytes) -> Response:
        page = render_page(self._greeting, self._store.list())
        return Response(200, page.encode(), "text/html; charset=utf-8")

    def save(self, body: bytes) -> Response:
        form = urllib.parse.parse_qs(body.decode())
        text = (form.get("text") or [""])[0].strip()
        if text:
            self._save_note.call({"text": text})
            if form.get("notice"):
                self._agi.notify(f"Saved the note: {text}", "ok")
        return Response(303, headers={"Location": "./"})
