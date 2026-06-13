#!/usr/bin/env python3
"""Minimal stdio MCP server for iraget.py."""

import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import iraget  # noqa: E402

PROTOCOL_VERSION = "2025-06-18"
SERVER_INFO = {
    "name": "iraget",
    "title": "Iraget",
    "version": "0.1.0",
}

TOOL = {
    "name": "iraget_search",
    "title": "Search Irasutoya",
    "description": "Search Irasutoya by keyword and return random illustration image URLs with title, page URL, and credit metadata. IMPORTANT: Do NOT request more than 1 image (count=1) unless the user explicitly requested multiple images.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search keyword. Japanese terms usually work best.",
            },
            "count": {
                "type": "integer",
                "description": "Number of random image candidates to return. Do NOT set this to greater than 1 unless the user explicitly asks for multiple images.",
                "minimum": 1,
                "default": 1,
            },
        },
        "required": ["query"],
    },
    "outputSchema": {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "results": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "image_url": {"type": "string"},
                        "title": {"type": "string"},
                        "page_url": {"type": "string"},
                    },
                    "required": ["image_url", "title", "page_url"],
                },
            },
            "credit": {"type": "object"},
        },
        "required": ["query", "results", "credit"],
    },
}


def write_message(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, ensure_ascii=False, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def result_response(message_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": message_id, "result": result}


def error_response(message_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    error = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return {"jsonrpc": "2.0", "id": message_id, "error": error}


def call_iraget(arguments: dict[str, Any]) -> dict[str, Any]:
    query = str(arguments.get("query", "")).strip()
    count = arguments.get("count", 1)

    if not query:
        return tool_error("query is required", "invalid_arguments")
    if not isinstance(count, int) or count < 1:
        return tool_error("count must be an integer greater than or equal to 1", "invalid_arguments")

    try:
        results = iraget.search(query, count)
    except iraget.DependencyError as e:
        return tool_error(str(e), "dependency")
    except iraget.NetworkError as e:
        return tool_error(str(e), "network")

    if not results:
        return tool_error(f"「{query}」に一致するイラストが見つかりませんでした", "not_found")

    payload = {
        "query": query,
        "results": results,
        "credit": iraget.CREDIT,
    }
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
        "structuredContent": payload,
        "isError": False,
    }


def tool_error(message: str, error_type: str) -> dict[str, Any]:
    payload = {"error": message, "error_type": error_type}
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
        "structuredContent": payload,
        "isError": True,
    }


def handle_request(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    message_id = message.get("id")

    if message_id is None:
        return None

    if method == "initialize":
        requested = message.get("params", {}).get("protocolVersion")
        protocol_version = requested or PROTOCOL_VERSION
        return result_response(
            message_id,
            {
                "protocolVersion": protocol_version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
                "instructions": "Use iraget_search to fetch random Irasutoya illustration URLs by keyword. IMPORTANT: Do NOT request more than 1 image (count=1) unless the user explicitly requested multiple images.",
            },
        )

    if method == "tools/list":
        return result_response(message_id, {"tools": [TOOL]})

    if method == "tools/call":
        params = message.get("params", {})
        if params.get("name") != TOOL["name"]:
            return error_response(message_id, -32602, "Unknown tool", {"name": params.get("name")})
        arguments = params.get("arguments", {})
        if not isinstance(arguments, dict):
            return error_response(message_id, -32602, "Tool arguments must be an object")
        return result_response(message_id, call_iraget(arguments))

    if method == "ping":
        return result_response(message_id, {})

    return error_response(message_id, -32601, "Method not found", {"method": method})


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as e:
            write_message(error_response(None, -32700, "Parse error", str(e)))
            continue
        response = handle_request(message)
        if response is not None:
            write_message(response)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
