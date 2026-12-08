# stratigraph

[![CI](https://github.com/skupriienko/stratigraph/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/stratigraph/actions/workflows/ci.yml)
![Version](https://img.shields.io/badge/version-0.1.1-blue.svg)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Safe Rust](https://img.shields.io/badge/rust-forbid(unsafe__code)-orange.svg)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-purple.svg)
![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-green.svg)
[![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-teal.svg)](https://skupriienko.github.io/#ai-lab)

> Stop shipping blind to hidden repository decay: pinpoint untouched fossil APIs, predict cyclic churn fatigue before defects hit production, expose cross-boundary co-change shear faults, and rank coupling bottlenecks.

## Why It Exists

Linters and type checkers inspect a single snapshot of your code, missing the temporal and structural stress that actually breaks releases:

- **Fossil APIs**: ancient, low-touch modules sitting untouched for >365 days that silently rot until a refactor hits them.
- **Cyclic churn fatigue**: high-stress files edited repeatedly under tight coupling until they fracture.
- **Tectonic shear faults**: unrelated module boundaries forced to co-change in the same commits, signaling hidden architectural coupling.
- **Topographic bottlenecks**: high `fan_in * fan_out + churn` hubs where every change ripples outward.

`stratigraph` models git history with geological stratigraphy, Basquin S-N fatigue & Miner's rule, tectonic shear-stress ratios, and CodeTopo elevation—with zero runtime dependencies and a `#![forbid(unsafe_code)]` Rust parity core.

## Installation

```bash
pip install "git+https://github.com/skupriienko/stratigraph.git"

# Optional: build the Pure Safe Rust parity core
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
stratigraph stratigraph --commits-json commits.json
stratigraph fatigue --cycles-json cycles.json
stratigraph tectonics --commits-json commits.json --threshold 0.25
stratigraph codetopo --modules-json modules.json
stratigraph check-license
```

## Python API Quickstart

Verified runnable example (see [`examples/quickstart.py`](examples/quickstart.py)):

```python
from stratigraph import (
    CommitRecord,
    FatigueCycle,
    ModuleCouplingInput,
    analyze_stratigraph,
    compute_codetopo,
    detect_tectonic_faults,
    predict_sn_fatigue,
)

now_epoch = 1765119000
commits = [
    CommitRecord(
        commit_hash="a1b2c3d",
        timestamp_epoch=now_epoch - (5 * 86400),
        files=("api/routes.py", "db/session.py"),
    ),
    CommitRecord(
        commit_hash="e4f5a6b",
        timestamp_epoch=now_epoch - (400 * 86400),
        files=("legacy/v1_adapter.py",),
    ),
]

strata = analyze_stratigraph(commits, now_epoch=now_epoch)
fatigue = predict_sn_fatigue(
    [FatigueCycle(module="api/routes.py", cycles=12.0, stress_amplitude=10.0)]
)
tectonics = detect_tectonic_faults(commits, threshold=0.25)
topo = compute_codetopo(
    [ModuleCouplingInput(module="api/routes.py", fan_in=4, fan_out=5, churn=10)]
)
```

## MCP Server Configuration

Add `stratigraph-mcp` (`protocolVersion: 2026-07-28`) to any stdio-compatible MCP client:

```json
{
  "mcpServers": {
    "stratigraph": {
      "command": "stratigraph-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`engine.py` & `models.py`**:
  - `analyze_stratigraph` & `classify_stratum` — Classifies files into `HOLOCENE` (`<=30d`), `PLEISTOCENE` (`<=180d`), `MIOCENE` (`<=365d`), and `ARCHEAN` (`>365d`) strata and flags fossil candidates (`age_days >= fossil_threshold_days` and `touch_count <= 2`).
  - `predict_sn_fatigue` & `miner_fatigue_damage` — Computes Basquin S-N cumulative damage `D = sum(n_i / (C * S_i^-m))` and flags critical modules when `D >= 1.0`.
  - `detect_tectonic_faults` & `tectonic_shear_stress` — Computes cross-boundary co-change shear ratio `cross_commits / total_commits` and reports fault lines at or above `threshold`.
  - `compute_codetopo` & `codetopo_elevation` — Ranks bottleneck peaks by `(fan_in * fan_out) + churn`.
- **`rust/`**: `#![forbid(unsafe_code)]` Pure Safe Rust parity core (`stratigraph_rs` in `rust/src/lib.rs`).
- **`cli.py` & `mcp_server.py`**: 5 CLI subcommands and 4 MCP `2026-07-28` stdio JSON-RPC 2.0 tools (4 MiB frame guard).
- **Full specification**: See [`docs/spec.md`](docs/spec.md).

## When NOT to Use

- **Single-commit or brand-new repositories**: Stratigraphy, S-N fatigue, and co-change shear require meaningful commit history; a repo with 1–5 commits has no temporal signal.
- **Syntax, type, or vulnerability scanning**: `stratigraph` measures historical churn, age, and boundary coupling—pair it with `ruff`, `mypy`, or a SAST scanner rather than replacing them.
- **Line-level AST dead-code removal**: Fossil detection identifies low-touch aged files at the commit level, not unreachable intra-file functions.

## License

Licensed under **Apache-2.0** for open-source and **Community Seed** use (free for organizations with `<200` employees and `<$10M` annual revenue). See [`LICENSE`](LICENSE) and [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) for commercial SLA and enterprise licensing terms.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/