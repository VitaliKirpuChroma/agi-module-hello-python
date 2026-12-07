"""HTTP transport: GET /health, POST /mcp (with the key), and the page's
routes (with the key). HttpApp decides the answer; Handler only moves
bytes, so HttpApp can be tested without a socket."""

import json
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable, Dict, Optional, Protocol

from .mcp import PARSE_ERROR


@dataclass
class Response:
    status: int
    body: bytes = b""
    content_type: str = ""
    headers: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def json(cls, status: int, value) -> "Response":
        return cls(status, json.dumps(value).encode(), "application/json")


class Authenticator(Protocol):
    def allows(self, authorization: str) -> bool: ...


class McpHandler(Protocol):
    def answer(self, payload): ...


class Page(Protocol):
    def route(self, method: str, path: str) -> Optional[Callable[[bytes], Response]]: ...


class HttpApp:
    def __init__(self, module_id: str, version: str, mcp: McpHandler,
                 auth: Authenticator, page: Optional[Page] = None):
        self._health = {"ok": True, "module": module_id, "version": version}
        self._mcp = mcp
        self._auth = auth
        self._page = page

    def respond(self, method: str, path: str, authorization: str, body: bytes) -> Response:
        if method == "GET" and path == "/health":
            return Response.json(200, self._health)
        route = self._page.route(method, path) if self._page else None
        if route is not None:
            if not self._auth.allows(authorization):
                return Response.json(401, {"error": "not authorized"})
            return route(body)
        if method == "POST" and path == "/mcp":
            if not self._auth.allows(authorization):
                return Response.json(401, {"error": "send the module's key: Authorization: Bearer <AGI_MODULE_KEY>"})
            return self._answer_mcp(body)
        return Response.json(404, {"error": "not found"})

    def _answer_mcp(self, body: bytes) -> Response:
        try:
            payload = json.loads(body or b"{}")
        except ValueError:
            return Response.json(400, PARSE_ERROR)
        answer = self._mcp.answer(payload)
        return Response(202) if answer is None else Response.json(200, answer)


class Handler(BaseHTTPRequestHandler):
    app: HttpApp

    def do_GET(self):
        self._reply(self.app.respond("GET", self.path, self.headers.get("Authorization", ""), b""))

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n > 0 else b""
        self._reply(self.app.respond("POST", self.path, self.headers.get("Authorization", ""), body))

    def _reply(self, r: Response):
        self.send_response(r.status)
        if r.content_type:
            self.send_header("Content-Type", r.content_type)
        for k, v in r.headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(r.body)))
        self.end_headers()
        self.wfile.write(r.body)

    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path} {args[1] if len(args) > 1 else ''}", flush=True)


def make_server(host: str, port: int, app: HttpApp) -> ThreadingHTTPServer:
    handler = type("BoundHandler", (Handler,), {"app": app})
    return ThreadingHTTPServer((host, port), handler)
