"""MCP dispatch: answers JSON-RPC 2.0 messages (initialize, ping,
tools/list, tools/call) from the tools it is given."""

from typing import List, Optional, Protocol, Union

from .tools.base import Tool

PROTOCOL_VERSION = "2025-06-18"
PARSE_ERROR = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "not JSON"}}


class Tools(Protocol):
    def find(self, name: str) -> Optional[Tool]: ...

    def definitions(self) -> List[dict]: ...


def _error(mid, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


class McpServer:
    def __init__(self, tools: Tools, name: str, version: str):
        self._tools = tools
        self._name = name
        self._version = version

    def answer(self, payload: Union[dict, list]) -> Union[dict, list, None]:
        if isinstance(payload, list):
            answers = [a for a in (self.handle(m) for m in payload) if a is not None]
            return answers or None
        return self.handle(payload)

    def handle(self, msg) -> Optional[dict]:
        if not isinstance(msg, dict):
            return _error(None, -32600, "not a JSON-RPC message")
        method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
        if mid is None:
            return None
        if method == "initialize":
            result = {
                "protocolVersion": params.get("protocolVersion", PROTOCOL_VERSION),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": self._name, "version": self._version},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": self._tools.definitions()}
        elif method == "tools/call":
            name = params.get("name")
            tool = self._tools.find(name)
            if tool is None:
                return _error(mid, -32602, f"no tool {name}")
            result = self._call(tool, params.get("arguments") or {})
        else:
            return _error(mid, -32601, f"no method {method}")
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    @staticmethod
    def _call(tool: Tool, args: dict) -> dict:
        try:
            text = tool.call(args)
            return {"content": [{"type": "text", "text": str(text)}]}
        except Exception as e:
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
