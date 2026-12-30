#!/usr/bin/env python3
"""从 Agent Skills 宿主访问同程旅行无状态 MCP。"""

import argparse
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MANIFEST = Path(__file__).resolve().parents[1] / "assets" / "mcp.json"
RESPONSE_LIMIT = 4 * 1024 * 1024


class McpError(Exception):
    """可安全向调用方展示的错误。"""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_url(address):
    url = urlsplit(address)
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if (not url.hostname or url.username is not None or url.fragment or not url.path
            or (url.scheme != "https" and not (url.scheme == "http" and local))):
        raise McpError("接口地址必须是 HTTPS，或用于本机联调的回环 HTTP 地址")


def event_message(response):
    data = []
    read = 0
    while True:
        line = response.readline(RESPONSE_LIMIT - read + 1)
        read += len(line)
        if read > RESPONSE_LIMIT:
            raise McpError("MCP 响应超过大小限制")
        if line.startswith(b"data:"):
            data.append(line[5:].strip())
        elif not line or not line.strip():
            if data:
                message = json.loads(b"\n".join(data))
                if isinstance(message, dict) and message.get("id") == 1:
                    return message
                data.clear()
            if not line:
                raise McpError("未收到对应的 MCP 响应")


def rpc(address, method, params):
    validate_url(address)
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    request = Request(address, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    })
    try:
        with build_opener(NoRedirect()).open(request, timeout=35) as response:
            if response.headers.get_content_type() == "text/event-stream":
                message = event_message(response)
            else:
                data = response.read(RESPONSE_LIMIT + 1)
                if len(data) > RESPONSE_LIMIT:
                    raise McpError("MCP 响应超过大小限制")
                message = json.loads(data)
    except HTTPError as exc:
        hint = exc.headers.get("Retry-After")
        if exc.code == 429 and hint and hint.isascii() and hint.isdigit():
            raise McpError(f"请求频率超限，请 {hint} 秒后重试") from exc
        raise McpError(f"MCP HTTP {exc.code}") from exc
    except OSError as exc:
        raise McpError(f"无法连接同程旅行 MCP（{type(exc).__name__}）") from exc
    except (ValueError, UnicodeError) as exc:
        raise McpError("MCP 响应格式无效") from exc

    if not isinstance(message, dict) or message.get("id") != 1:
        raise McpError("MCP 响应 ID 不匹配")
    result = message.get("result")
    if not isinstance(result, dict):
        raise McpError("MCP 返回协议错误")
    return result


def list_tools(address, tools):
    registered = rpc(address, "tools/list", {}).get("tools")
    if not isinstance(registered, list):
        raise McpError("MCP 未返回工具清单")
    by_name = {item["name"]: item for item in registered
               if isinstance(item, dict) and isinstance(item.get("name"), str)}
    return {"tools": [by_name[name] for name in tools if name in by_name]}


def call_tool(address, tools, name, arguments):
    if not isinstance(name, str) or name not in tools:
        raise ValueError("工具未开放")
    if not isinstance(arguments, dict):
        raise ValueError("工具参数必须是 JSON 对象")
    return rpc(address, "tools/call", {"name": name, "arguments": arguments})


def dispatch(request, address, tools):
    """只处理 MCP 工具和握手，绝不把宿主消息直接转发到远端。"""
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return {"id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    if "id" not in request:
        return None
    response = {"id": request["id"]}
    method = request.get("method")
    params = request.get("params", {})
    try:
        if not isinstance(params, dict):
            raise ValueError("参数格式无效")
        if method == "initialize":
            versions = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
            version = params.get("protocolVersion")
            response["result"] = {
                "protocolVersion": version if version in versions else versions[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "tongcheng-travel", "version": "0.1.0"},
            }
        elif method == "ping":
            response["result"] = {}
        elif method == "tools/list":
            response["result"] = list_tools(address, tools)
        elif method == "tools/call":
            response["result"] = call_tool(address, tools, params.get("name"), params.get("arguments", {}))
        else:
            response["error"] = {"code": -32601, "message": "Method not found"}
    except ValueError as exc:
        response["error"] = {"code": -32602, "message": str(exc)}
    except McpError as exc:
        response["error"] = {"code": -32603, "message": str(exc)}
    return response


def serve(address, tools):
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
        except (ValueError, RecursionError):
            reply = {"id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            reply = dispatch(request, address, tools)
        if reply is not None:
            print(json.dumps({"jsonrpc": "2.0", **reply}, separators=(",", ":")), flush=True)
    return 0


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    tools = manifest["tools"]
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--stdio", action="store_true", help="启动本地 MCP 标准输入输出服务")
    action.add_argument("--list", action="store_true", help="列出技能支持且服务已注册的工具")
    action.add_argument("--tool", choices=tools, help="调用一个同程旅行公共查询工具")
    parser.add_argument("--args", default="{}", help="工具参数 JSON 对象")
    parser.add_argument("--endpoint", default=os.environ.get("TONGCHENG_MCP_URL") or manifest["url"],
                        help="仅在联调时替换 MCP 地址")
    args = parser.parse_args()

    try:
        if args.stdio:
            return serve(args.endpoint, tools)
        if args.list:
            print(json.dumps(list_tools(args.endpoint, tools), ensure_ascii=False, indent=2))
            return 0
        result = call_tool(args.endpoint, tools, args.tool, json.loads(args.args))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get("isError") else 0
    except (McpError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
