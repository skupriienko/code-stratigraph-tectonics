"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for code-stratigraph-tectonics."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .engine import (
    analyze_stratigraph,
    compute_codetopo,
    detect_tectonic_faults,
    predict_sn_fatigue,
)
from .models import CommitRecord, FatigueCycle, ModuleCouplingInput

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_FRAME_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "analyze_stratigraph",
        "description": "Classify git-history files into geological strata and detect fossil APIs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "commits": {"type": "array", "items": {"type": "object"}},
                "now_epoch": {"type": "integer"},
                "fossil_threshold_days": {"type": "number"},
            },
            "required": ["commits", "now_epoch"],
        },
    },
    {
        "name": "predict_sn_fatigue",
        "description": "Predict defect-prone modules using Basquin S-N curve & Miner's rule.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cycles": {"type": "array", "items": {"type": "object"}},
                "c_const": {"type": "number"},
                "slope_m": {"type": "number"},
            },
            "required": ["cycles"],
        },
    },
    {
        "name": "detect_tectonic_faults",
        "description": "Detect cross-boundary co-change shear-stress fault lines.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "commits": {"type": "array", "items": {"type": "object"}},
                "threshold": {"type": "number"},
            },
            "required": ["commits"],
        },
    },
    {
        "name": "compute_codetopo",
        "description": "Compute CodeTopo coupling elevation map and rank bottleneck peaks.",
        "inputSchema": {
            "type": "object",
            "properties": {"modules": {"type": "array", "items": {"type": "object"}}},
            "required": ["modules"],
        },
    },
]


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _parse_commits(raw_list: Any) -> list[CommitRecord]:
    if not isinstance(raw_list, list):
        raise ValueError("'commits' must be a list")
    return [
        CommitRecord(
            commit_hash=str(item.get("commit_hash", "")),
            timestamp_epoch=int(item.get("timestamp_epoch", 0)),
            files=tuple(str(f) for f in item.get("files", [])),
            message=str(item.get("message", "")),
        )
        for item in raw_list
    ]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "analyze_stratigraph":
        commits = _parse_commits(args.get("commits"))
        return analyze_stratigraph(
            commits=commits,
            now_epoch=int(args["now_epoch"]),
            fossil_threshold_days=float(args.get("fossil_threshold_days", 365.0)),
        ).to_dict()

    if name == "predict_sn_fatigue":
        raw_cycles = args.get("cycles")
        if not isinstance(raw_cycles, list):
            raise ValueError("'cycles' must be a list")
        entries = [
            FatigueCycle(
                module=str(item["module"]),
                cycles=float(item["cycles"]),
                stress_amplitude=float(item["stress_amplitude"]),
            )
            for item in raw_cycles
        ]
        return predict_sn_fatigue(
            entries=entries,
            c_const=float(args.get("c_const", 1000.0)),
            slope_m=float(args.get("slope_m", 2.0)),
        ).to_dict()

    if name == "detect_tectonic_faults":
        commits = _parse_commits(args.get("commits"))
        return detect_tectonic_faults(
            commits=commits,
            threshold=float(args.get("threshold", 0.25)),
        ).to_dict()

    if name == "compute_codetopo":
        raw_mods = args.get("modules")
        if not isinstance(raw_mods, list):
            raise ValueError("'modules' must be a list")
        modules = [
            ModuleCouplingInput(
                module=str(item["module"]),
                fan_in=int(item["fan_in"]),
                fan_out=int(item["fan_out"]),
                churn=int(item["churn"]),
            )
            for item in raw_mods
        ]
        return compute_codetopo(modules).to_dict()

    raise KeyError(f"Unknown tool: {name}")


def handle_request(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line."""
    if len(raw_line.encode("utf-8")) > MAX_FRAME_BYTES:
        return _jsonrpc_error(None, -32000, "Frame exceeds 4 MiB limit")

    try:
        msg = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "code-stratigraph-tectonics-mcp",
                    "version": __version__,
                },
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict) or "name" not in params:
            return _jsonrpc_error(req_id, -32602, "Missing tool name")
        tool_name = str(params["name"])
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Tool arguments must be an object")
        try:
            payload = _call_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, f"Invalid arguments: {exc}")
        return _jsonrpc_result(
            req_id,
            {
                "content": [{"type": "text", "text": json.dumps(payload)}],
                "structuredContent": payload,
                "isError": False,
            },
        )

    if req_id is None:
        return None
    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run MCP 2026-07-28 stdio loop until EOF."""
    while True:
        line = stdin.readline(MAX_FRAME_BYTES + 2)
        if not line:
            break
        stripped = line.rstrip("\r\n")
        if not stripped:
            continue
        response = handle_request(stripped)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0


def main() -> int:
    """Entrypoint for code-stratigraph-tectonics-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
