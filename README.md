# code-stratigraph-tectonics

Consolidated 4-Idea Geological & Materials-Science Code Intelligence Engine:
1. **Stratigraph**: Classifies files into geological strata (`HOLOCENE`, `PLEISTOCENE`, `MIOCENE`, `ARCHEAN`) by commit recency and detects fossil APIs.
2. **Fatigue (S-N Curve & Miner's Rule)**: Computes cyclic churn fatigue damage `D = sum(n_i / (C * S_i^-m))` to predict defect-prone modules (`D >= 1.0`).
3. **Tectonic Analyzer**: Detects cross-boundary co-change shear-stress faults across module boundaries.
4. **CodeTopo**: Maps coupling elevation (`fan_in * fan_out + churn`) to pinpoint architectural bottleneck peaks.
5. **Rust + Python Fallback Parity**: `#![forbid(unsafe_code)]` zero-dependency Rust crate (`rust/src/lib.rs`) with 100% mathematical parity against Python.

## Quick Start

```bash
PYTHONPATH=src pytest -W error
cargo test --manifest-path rust/Cargo.toml
```
