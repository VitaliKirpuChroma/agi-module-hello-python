"""The AGI client: sends the AGI events and notices with the module's key,
in the background; run alone (no AGI address or key), it sends nothing."""

import json
import threading
import urllib.request
from typing import Protocol


class AgiClient(Protocol):
    def event(self, type_: str, text: str) -> None: ...

    def notify(self, text: str, level: str = "info") -> None: ...


class HttpAgiClient:
    def __init__(self, agi_url: str, key: str, background: bool = True):
        self._url = agi_url.rstrip("/")
        self._key = key
        self._background = background

    def event(self, type_: str, text: str) -> None:
        self._post("/api/v1/module/event", {"type": type_, "text": text})

    def notify(self, text: str, level: str = "info") -> None:
        self._post("/api/v1/module/notify", {"text": text, "level": level})

    def _post(self, path: str, body: dict) -> None:
        if not self._url or not self._key:
            return
        if self._background:
            threading.Thread(target=self._send, args=(path, body), daemon=True).start()
        else:
            self._send(path, body)

    def _send(self, path: str, body: dict) -> None:
        req = urllib.request.Request(
            self._url + path, data=json.dumps(body).encode(), method="POST",
            headers={"Authorization": "Bearer " + self._key, "Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=5).close()
        except Exception as e:
            print(f"could not tell the AGI: {e}", flush=True)
