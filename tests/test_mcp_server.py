#!/usr/bin/env python3
"""Tests for the turkish-verbs-fa MCP server (stdio JSON-RPC)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = (HERE.parent / "mcp-server" / "turkish_verbs_mcp_server.py")


def call(requests):
    """Run the MCP server with the given JSON-RPC requests, return the
    list of parsed responses."""
    proc = subprocess.run(
        [sys.executable, str(SERVER)],
        input="\n".join(json.dumps(r) for r in requests) + "\n",
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise AssertionError(f"server failed: {proc.stderr}")
    return [json.loads(line) for line in proc.stdout.splitlines()
            if line.strip()]


def init_seq():
    return [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]


def tool_call(name, args, req_id=3):
    return {"jsonrpc": "2.0", "id": req_id, "method": "tools/call",
            "params": {"name": name, "arguments": args}}


def tool_text(resp):
    return "\n".join(block.get("text", "")
                     for block in resp["result"]["content"])


class TestMCPServer(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        responses = call(init_seq())
        init = responses[0]
        self.assertEqual(init["result"]["serverInfo"]["name"],
                         "turkish-verbs-fa")
        tools = responses[1]["result"]["tools"]
        names = sorted(t["name"] for t in tools)
        self.assertEqual(names, ["anki_export", "check_sentence",
                                 "conjugate", "list_verbs", "quiz",
                                 "rules"])

    def test_conjugate(self):
        responses = call(init_seq() +
                         [tool_call("conjugate", {"verb": "gelmek"})])
        text = tool_text(responses[-1])
        self.assertIn("Geniş zaman", text)
        self.assertIn("gelirim", text)
        self.assertIn("geliyorum", text)

    def test_conjugate_tense(self):
        responses = call(init_seq() + [tool_call(
            "conjugate", {"verb": "gitmek", "tense": "simdiki"})])
        text = tool_text(responses[-1])
        self.assertIn("gidiyorum", text)
        self.assertNotIn("Geniş zaman", text)

    def test_conjugate_unknown(self):
        responses = call(init_seq() + [tool_call(
            "conjugate", {"verb": "zzz"})])
        text = tool_text(responses[-1])
        self.assertIn("فهرست", text)

    def test_check_sentence(self):
        responses = call(init_seq() + [tool_call(
            "check_sentence", {"sentence": "Ben gelerim"})])
        text = tool_text(responses[-1])
        self.assertIn("gelirim", text)

    def test_rules(self):
        responses = call(init_seq() + [tool_call(
            "rules", {"verb": "yemek"})])
        text = tool_text(responses[-1])
        self.assertIn("yiyecek", text)
        self.assertIn("yiyin", text)

    def test_quiz_seeded(self):
        responses = call(init_seq() + [tool_call(
            "quiz", {"n": 2, "seed": 7})])
        text = tool_text(responses[-1])
        self.assertIn("سؤال 1", text)

    def test_anki_export(self):
        responses = call(init_seq() + [tool_call(
            "anki_export", {"level": "A1"})])
        text = tool_text(responses[-1])
        self.assertIn("anki exit code: 0", text)
        self.assertIn("744 cards", text)

    def test_list_verbs(self):
        responses = call(init_seq() + [tool_call(
            "list_verbs", {"level": "A1"})])
        text = tool_text(responses[-1])
        self.assertIn("gelmek", text)
        self.assertIn("62 فعل", text)

    def test_unknown_tool(self):
        responses = call(init_seq() + [tool_call("nope", {})])
        self.assertEqual(responses[-1]["error"]["code"], -32602)


if __name__ == "__main__":
    unittest.main()
