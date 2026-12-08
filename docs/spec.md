# Stratigraph Technical Specification

## 1. Overview

`stratigraph` applies geological stratigraphy, materials-science fatigue modeling, tectonic fault-line analysis, and topographic coupling metrics to software repository history.

It ships as:
- A zero-dependency Python 3.11+ package (`stratigraph`)
- A CLI (`stratigraph`) with 5 subcommands
- An MCP `2026-07-28` stdio JSON-RPC 2.0 server (`stratigraph-mcp`) with 4 tools
- A zero-dependency Pure Safe Rust parity crate (`stratigraph_rs`, `#![forbid(unsafe_code)]`)

## 2. Core Analytical Models

### 2.1 Stratigraph Sedimentary Layers
Files are classified by days elapsed since their last commit (`age_days = max(0.0, (now_epoch - last_touch_epoch) / 86400.0)`):
- `HOLOCENE`: `age_days <= 30.0`
- `PLEISTOCENE`: `30.0 < age_days <= 180.0`
- `MIOCENE`: `180.0 < age_days <= 365.0`
- `ARCHEAN`: `age_days > 365.0`

A file is flagged as `fossil_candidate = True` when `age_days >= fossil_threshold_days` (default `365.0`) and `touch_count <= 2`.

### 2.2 S-N Fatigue & Miner's Rule
Cyclic churn damage is modeled using Basquin's S-N relation and Palmgren-Miner linear damage accumulation:

$$D = \sum_i \frac{n_i}{C \cdot S_i^{-m}}$$

Where:
- $n_i$ is `cycles`
- $S_i$ is `stress_amplitude`
- $C$ is `c_const` (default `1000.0`)
- $m$ is `slope_m` (default `2.0`)

A module or system is flagged `failure_predicted = True` (and `critical = True`) when $D \ge 1.0$.

### 2.3 Tectonic Shear Stress
Repository paths are mapped to top-level boundaries (`_boundary_of(path)`, or `<root>` for top-level files). For each commit touching multiple boundaries, every unique boundary pair `(a, b)` accumulates a cross-boundary co-change count:

$$\text{shear\_stress} = \frac{\text{cross\_commits}}{\text{total\_commits}}$$

Pairs with `round(shear_stress, 4) >= threshold` (default `0.25`) are reported as `TectonicFault` entries.

### 2.4 CodeTopo Elevation
Module coupling elevation is defined as:

$$\text{elevation} = (\text{fan\_in} \times \text{fan\_out}) + \text{churn}$$

Modules are ranked in descending order of `elevation` (tie-broken lexicographically by `module`).

## 3. CLI Contract (`stratigraph`)

- `stratigraph stratigraph --commits-json <PATH> [--now-epoch <INT>]` -> exit `0`
- `stratigraph fatigue --cycles-json <PATH> [--c-const <FLOAT>] [--slope-m <FLOAT>]` -> exit `1` if `failure_predicted`, else `0`
- `stratigraph tectonics --commits-json <PATH> [--threshold <FLOAT>]` -> exit `1` if `fault_count > 0`, else `0`
- `stratigraph codetopo --modules-json <PATH>` -> exit `0`
- `stratigraph check-license [--token <TOKEN>]` -> exit `0` if authorized, else `1`

## 4. MCP Server (`stratigraph-mcp`)

- Transport: newline-delimited JSON-RPC 2.0 over stdio
- Protocol Version: `2026-07-28`
- Frame Guard: `MAX_FRAME_BYTES = 4 * 1024 * 1024` (4 MiB)
- Tools: `analyze_stratigraph`, `predict_sn_fatigue`, `detect_tectonic_faults`, `compute_codetopo`

## 5. Rust Parity Core (`rust/src/lib.rs`)

- Crate name: `stratigraph_rs`
- Safety: `#![forbid(unsafe_code)]`
- Functions: `classify_stratum`, `miner_fatigue_damage`, `tectonic_shear_stress`, `codetopo_elevation`
