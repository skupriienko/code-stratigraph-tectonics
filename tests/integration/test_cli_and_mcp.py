"""Integration tests for CLI subcommands, MCP 2026-07-28 stdio, and Rust cargo test."""

from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

from code_stratigraph_tectonics.cli import main as cli_main
from code_stratigraph_tectonics.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio


def test_integration_cli_end_to_end(tmp_path: Path) -> None:
    commits_path = tmp_path / "commits.json"
    commits_path.write_text(
        json.dumps(
            [
                {
                    "commit_hash": "a1",
                    "timestamp_epoch": 1765000000,
                    "files": ["api/a.py", "db/b.py"],
                },
                {"commit_hash": "a2", "timestamp_epoch": 1765100000, "files": ["api/c.py"]},
            ]
        ),
        encoding="utf-8",
    )
    assert cli_main(["stratigraph", "--commits-json", str(commits_path)]) == 0
    assert cli_main(["tectonics", "--commits-json", str(commits_path), "--threshold", "0.25"]) == 1

    cycles_path = tmp_path / "cycles.json"
    cycles_path.write_text(
        json.dumps([{"module": "api/a.py", "cycles": 2.0, "stress_amplitude": 10.0}]),
        encoding="utf-8",
    )
    assert cli_main(["fatigue", "--cycles-json", str(cycles_path)]) == 0

    mods_path = tmp_path / "modules.json"
    mods_path.write_text(
        json.dumps([{"module": "api/a.py", "fan_in": 3, "fan_out": 4, "churn": 5}]),
        encoding="utf-8",
    )
    assert cli_main(["codetopo", "--modules-json", str(mods_path)]) == 0
    assert cli_main(["check-license"]) == 0


def test_integration_mcp_stdio_session() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "compute_codetopo",
                "arguments": {
                    "modules": [{"module": "hub.py", "fan_in": 4, "fan_out": 5, "churn": 10}]
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "predict_sn_fatigue",
                "arguments": {
                    "cycles": [{"module": "hub.py", "cycles": 10.0, "stress_amplitude": 10.0}]
                },
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 5
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert lines[1]["result"] == {}
    assert len(lines[2]["result"]["tools"]) >= 4
    assert lines[3]["result"]["structuredContent"]["max_elevation"] == 30.0
    assert lines[4]["result"]["structuredContent"]["failure_predicted"] is True


def test_integration_rust_cargo_test_passes() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    manifest = repo_root / "rust" / "Cargo.toml"
    proc = subprocess.run(
        ["cargo", "test", "--manifest-path", str(manifest)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
