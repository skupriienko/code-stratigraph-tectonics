# code-stratigraph-tectonics

[![CI](https://github.com/skupriienko/code-stratigraph-tectonics/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/code-stratigraph-tectonics/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Zero-dependency geological & materials-science code intelligence: Stratigraph sedimentary layers, S-N fatigue defect predictor, Tectonic co-change shear-stress detector, and CodeTopo elevation with Pure Safe Rust core.

## Why It Exists

Standard static analyzers miss temporal and structural stress: ancient untouched "Archean" fossils, modules accumulating cyclic churn fatigue, and hidden co-change shear faults across architectural boundaries. `code-stratigraph-tectonics` applies geological stratigraphy and Miner's S-N fatigue rule to repository history.

## First-Principles Architecture

- **`engine.py` & `models.py`**:
  - `analyze_stratigraph` & `classify_stratum` — Classifies files into geological strata (`HOLOCENE`, `PLEISTOCENE`, `MIOCENE`, `ARCHEAN`) by commit recency and flags fossil APIs.
  - `predict_sn_fatigue` & `miner_fatigue_damage` — Computes cyclic churn fatigue damage `D = sum(n_i / (C * S_i^-m))` to predict defect-prone modules (`D >= 1.0`).
  - `detect_tectonic_faults` — Detects cross-boundary co-change shear-stress faults.
  - `compute_codetopo` & `codetopo_elevation` — Maps coupling elevation (`fan_in * fan_out + churn`) to pinpoint bottleneck peaks.
- **`rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust parity core (`rust/src/lib.rs`).
- **`cli.py` & `mcp_server.py`**: 5 CLI subcommands (`stratigraph`, `fatigue`, `tectonics`, `codetopo`, `check-license`) and 5 MCP tools.

## Installation

```bash
pip install "git+https://github.com/skupriienko/code-stratigraph-tectonics.git"

# Optional: build the Pure Safe Rust worker core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
code-stratigraph-tectonics stratigraph --commits-json commits.json
code-stratigraph-tectonics fatigue --cycles-json cycles.json
code-stratigraph-tectonics tectonics --commits-json commits.json --threshold 0.25
code-stratigraph-tectonics codetopo --modules-json modules.json
```

## Python API Quickstart

```python
from code_stratigraph_tectonics import compute_codetopo, predict_sn_fatigue

topo = compute_codetopo([{"module": "hub.py", "fan_in": 4, "fan_out": 5, "churn": 10}])
fatigue = predict_sn_fatigue([{"module": "hub.py", "cycles": 10.0, "stress_amplitude": 10.0}])
```

## MCP Server Configuration

Add `code-stratigraph-tectonics-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "code-stratigraph-tectonics": {
      "command": "code-stratigraph-tectonics-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.
