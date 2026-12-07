"""Fuzz tests for empty/degenerate inputs and MCP 4 MiB frame guard."""

from __future__ import annotations

import json

from code_stratigraph_tectonics import (
    CommitRecord,
    analyze_stratigraph,
    compute_codetopo,
    detect_tectonic_faults,
    miner_fatigue_damage,
)
from code_stratigraph_tectonics.mcp_server import MAX_FRAME_BYTES, handle_request


def test_fuzz_empty_inputs_never_crash() -> None:
    assert analyze_stratigraph([], now_epoch=1000).file_count == 0
    assert detect_tectonic_faults([]).fault_count == 0
    assert compute_codetopo([]).module_count == 0
    assert miner_fatigue_damage([(0.0, 0.0), (-1.0, 10.0)], c_const=0.0) == 0.0
    assert analyze_stratigraph([CommitRecord("c", 10, ("", "  "))], now_epoch=100).file_count == 0


def test_fuzz_mcp_frame_guard_and_bad_json() -> None:
    oversized = "g" * (MAX_FRAME_BYTES + 1)
    err = handle_request(oversized)
    assert err is not None
    assert err["error"]["code"] == -32000

    bad = handle_request("{bad")
    assert bad is not None
    assert bad["error"]["code"] == -32700

    bad_rpc = handle_request(json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping"}))
    assert bad_rpc is not None
    assert bad_rpc["error"]["code"] == -32600
