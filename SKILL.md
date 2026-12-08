---
name: stratigraph
description: Analyze git-history strata, S-N cyclic churn fatigue, tectonic co-change shear stress, and CodeTopo coupling elevation.
---

# stratigraph

Zero-dependency Python 3.11+ & `#![forbid(unsafe_code)]` Rust engine for geological & materials-science code analysis.

## CLI Commands

- `stratigraph stratigraph --commits-json <PATH> [--now-epoch <INT>]`
- `stratigraph fatigue --cycles-json <PATH> [--c-const <FLOAT>] [--slope-m <FLOAT>]`
- `stratigraph tectonics --commits-json <PATH> [--threshold <FLOAT>]`
- `stratigraph codetopo --modules-json <PATH>`
- `stratigraph check-license [--token <TOKEN>]`

## MCP Server (`stratigraph-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `analyze_stratigraph`, `predict_sn_fatigue`, `detect_tectonic_faults`, `compute_codetopo`.
