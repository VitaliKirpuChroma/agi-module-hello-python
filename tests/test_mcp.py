import unittest

from app.mcp import McpServer
from app.tools import Tool, ToolRegistry


class Echo(Tool):
    name = "echo"
    description = "Says it back."
    input_schema = {"type": "object", "properties": {"text": {"type": "string"}}}

    def call(self, args):
        if args.get("text") == "fail":
            raise RuntimeError("it failed")
        return args.get("text", "")


class McpServerTest(unittest.TestCase):
    def setUp(self):
        self.mcp = McpServer(ToolRegistry([Echo()]), "test-module", "1.2.3")

    def call(self, method, params=None, mid=1):
        return self.mcp.answer({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}})

    def test_initialize(self):
        r = self.call("initialize", {"protocolVersion": "2025-03-26"})["result"]
        self.assertEqual(r["protocolVersion"], "2025-03-26")
        self.assertEqual(r["capabilities"], {"tools": {}})
        self.assertEqual(r["serverInfo"], {"name": "test-module", "version": "1.2.3"})

    def test_ping(self):
        self.assertEqual(self.call("ping"), {"jsonrpc": "2.0", "id": 1, "result": {}})

    def test_tools_list(self):
        tools = self.call("tools/list")["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["echo"])
        self.assertEqual(tools[0]["annotations"], {"readOnlyHint": True})

    def test_call(self):
        r = self.call("tools/call", {"name": "echo", "arguments": {"text": "hi"}})["result"]
        self.assertEqual(r, {"content": [{"type": "text", "text": "hi"}]})

    def test_call_failure_is_a_result(self):
        r = self.call("tools/call", {"name": "echo", "arguments": {"text": "fail"}})["result"]
        self.assertEqual(r, {"content": [{"type": "text", "text": "it failed"}], "isError": True})

    def test_unknown_tool(self):
        self.assertEqual(self.call("tools/call", {"name": "nope"})["error"]["code"], -32602)

    def test_unknown_method(self):
        self.assertEqual(self.call("nope/nope")["error"]["code"], -32601)

    def test_notification_has_no_answer(self):
        self.assertIsNone(self.mcp.answer({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_batch(self):
        answers = self.mcp.answer([
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 1, "method": "ping"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        ])
        self.assertEqual([a["id"] for a in answers], [1, 2])

    def test_batch_of_notifications_only(self):
        self.assertIsNone(self.mcp.answer([{"jsonrpc": "2.0", "method": "notifications/initialized"}]))


if __name__ == "__main__":
    unittest.main()
