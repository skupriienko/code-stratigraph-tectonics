---
name: code-stratigraph-tectonics
description: Analyze git-history strata, S-N cyclic churn fatigue, tectonic co-change shear stress, and CodeTopo coupling elevation.
---

# code-stratigraph-tectonics

Zero-dependency Python 3.11+ & `#![forbid(unsafe_code)]` Rust engine for geological & materials-science code analysis.

## CLI Commands

- `code-stratigraph-tectonics stratigraph --commits-json <PATH> [--now-epoch <INT>]`
- `code-stratigraph-tectonics fatigue --cycles-json <PATH> [--c-const <FLOAT>] [--slope-m <FLOAT>]`
- `code-stratigraph-tectonics tectonics --commits-json <PATH> [--threshold <FLOAT>]`
- `code-stratigraph-tectonics codetopo --modules-json <PATH>`
- `code-stratigraph-tectonics check-license [--token <TOKEN>]`

## MCP Server (`code-stratigraph-tectonics-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `analyze_stratigraph`, `predict_sn_fatigue`, `detect_tectonic_faults`, `compute_codetopo`.
