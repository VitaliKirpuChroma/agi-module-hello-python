"""The notes store: keeps notes and gives them back, oldest first, one
"YYYY-MM-DD HH:MM text" line each (FileNoteStore: <folder>/notes.txt)."""

import datetime
import pathlib
from typing import List, Protocol


class NoteStore(Protocol):
    def append(self, when: datetime.datetime, text: str) -> None: ...

    def list(self) -> List[str]: ...


class FileNoteStore:
    def __init__(self, folder: pathlib.Path):
        self._folder = pathlib.Path(folder)
        self._file = self._folder / "notes.txt"

    def append(self, when: datetime.datetime, text: str) -> None:
        self._folder.mkdir(parents=True, exist_ok=True)
        with open(self._file, "a", encoding="utf-8") as f:
            f.write(f"{when:%Y-%m-%d %H:%M} {text}\n")

    def list(self) -> List[str]:
        if not self._file.exists():
            return []
        return self._file.read_text(encoding="utf-8").splitlines()
