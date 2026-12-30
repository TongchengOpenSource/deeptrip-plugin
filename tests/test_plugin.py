"""Offline checks for the plugin's public tool surface."""

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/tongcheng-travel-mcp"
SCRIPT = SKILL / "scripts/query.py"
SPEC = importlib.util.spec_from_file_location("query", SCRIPT)
query = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(query)
EXPECTED = {
    "flight_search", "flight_search_v2", "flight_detail",
    "hotel_search", "hotel_search_v2", "hotel_detail",
    "train_search", "train_search_v2", "site_search",
}
EXCLUDED = ("ai_search", "flight_estimate", "future_tool")
MANIFEST = json.loads(query.MANIFEST.read_bytes())


def request(method, **params):
    return {"jsonrpc": "2.0", "id": "txn-1", "method": method, "params": params}


def server(path):
    return json.loads((ROOT / path).read_bytes())["mcpServers"]["tongcheng-travel"]


class PluginTest(unittest.TestCase):
    def dispatch(self, message):
        return query.dispatch(message, MANIFEST["url"], MANIFEST["tools"])

    def test_client_configs_and_docs(self):
        self.assertEqual(set(MANIFEST["tools"]), EXPECTED)
        for file, endpoint, names in [(".codex-plugin/mcp.json", "url", "enabled_tools"),
                                      ("gemini-extension.json", "httpUrl", "includeTools")]:
            cfg = server(file)
            self.assertEqual(cfg[endpoint], MANIFEST["url"])
            self.assertCountEqual(cfg[names], EXPECTED)
        for file in (".mcp.json", "mcp.json", "mcp_config.json"):
            cfg = server(file)
            root = "${CLAUDE_PLUGIN_ROOT}" if file == ".mcp.json" else "${PLUGIN_ROOT}"
            self.assertEqual(cfg["command"], "python3")
            self.assertEqual(cfg["args"], [f"{root}/{SCRIPT.relative_to(ROOT).as_posix()}", "--stdio"])
        for doc in (ROOT / "README.md", SKILL / "SKILL.md", SKILL / "references/queries.md"):
            text = doc.read_text(encoding="utf-8")
            for name in EXPECTED:
                self.assertIn(name, text)
            for name in EXCLUDED:
                self.assertNotIn(name, text)

    def test_install_guide(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(MANIFEST["url"], readme)
        headings = re.findall(r"^#{1,3} (.+)$", readme, re.MULTILINE)
        anchors = {name.lower().replace(" ", "-") for name in headings}
        for link in re.findall(r'\]\(([^)]+)\)', readme):
            if link.startswith("#"):
                self.assertIn(link[1:], anchors)
            elif not link.startswith("https://"):
                self.assertTrue((ROOT / link).exists(), link)
        icons = re.findall(r'<img src="(assets/platforms/[^"]+\.svg)"', readme)
        self.assertEqual(len(set(icons)), 10)
        for path in icons:
            self.assertEqual(ElementTree.parse(ROOT / path).getroot().tag, "{http://www.w3.org/2000/svg}svg")
        repository = "TongchengOpenSource/deeptrip-plugin"
        for prefix in ("codex plugin marketplace add ", "claude plugin marketplace add ",
                       "openclaw plugins install deeptrip-plugin --marketplace ", "hermes plugins install ",
                       "gemini extensions install https://github.com/", "agy plugin install https://github.com/"):
            self.assertIn(prefix + repository, readme)

    def test_plugin_icons(self):
        codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_bytes())["interface"]
        antigravity = json.loads((ROOT / ".antigravity-plugin/plugin.json").read_bytes())
        for path in (codex["logo"], codex["composerIcon"], antigravity["logo"]):
            self.assertEqual(ROOT / path, ROOT / "assets/icon.png")
        self.assertTrue((ROOT / "assets/icon.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    @patch.object(query, "rpc")
    def test_discovery_preserves_schema_and_filters_new_tools(self, rpc):
        tools = [{"name": name, "inputSchema": {"type": "object"}} for name in [*EXPECTED, *EXCLUDED]]
        rpc.return_value = {"tools": tools + [tools[0]]}
        listed = self.dispatch(request("tools/list"))["result"]["tools"]
        self.assertCountEqual(listed, tools[:len(EXPECTED)])
        rpc.return_value = {"tools": []}
        self.assertEqual(self.dispatch(request("tools/list"))["result"]["tools"], [])

    @patch.object(query, "rpc")
    def test_all_nine_calls(self, rpc):
        rpc.return_value = {"isError": False, "content": []}
        for name in EXPECTED:
            args = {"keyword": "苏州"}
            result = self.dispatch(request("tools/call", name=name, arguments=args))
            rpc.assert_called_with(MANIFEST["url"], "tools/call", {"name": name, "arguments": args})
            self.assertEqual(result, {"id": "txn-1", "result": rpc.return_value})

    @patch.object(query, "rpc")
    def test_rejection_before_network(self, rpc):
        for name in (*EXCLUDED, None, [], "site"):
            self.assertEqual(self.dispatch(request("tools/call", name=name))["error"]["code"], -32602)
        bad = request("tools/call", name="site_search", arguments=[])
        self.assertEqual(self.dispatch(bad)["error"]["code"], -32602)
        self.assertEqual(self.dispatch(request("unrecognized"))["error"]["code"], -32601)
        rpc.assert_not_called()

    def test_cli_rejects_excluded_names(self):
        for name in EXCLUDED:
            result = subprocess.run([sys.executable, str(SCRIPT), "--tool", name],
                                    capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"invalid choice", result.stderr)

    def test_stdio_handshake_and_recovery(self):
        messages = [request("initialize", protocolVersion="2025-06-18"),
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    request("tools/call", name=EXCLUDED[0]), request("ping")]
        payload = "invalid\n" + "".join(json.dumps(m) + "\n" for m in messages)
        run = subprocess.run([sys.executable, str(SCRIPT), "--stdio"], input=payload.encode(),
                             capture_output=True, check=True, timeout=5)
        parse_error, init, reject, pong = [json.loads(line) for line in run.stdout.splitlines()]
        self.assertEqual(parse_error["error"]["code"], -32700)
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(reject["error"]["code"], -32602)
        self.assertEqual(pong, {"jsonrpc": "2.0", "id": "txn-1", "result": {}})


if __name__ == "__main__":
    unittest.main()
