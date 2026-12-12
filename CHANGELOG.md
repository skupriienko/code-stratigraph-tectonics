# Changelog

All notable changes to `stratigraph` will be documented in this file.

## [0.1.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [0.1.1] - 2026-12-08

### Changed
- Renamed repository and distribution from `code-stratigraph-tectonics` to `stratigraph` (`src/stratigraph`, `stratigraph` / `stratigraph-mcp` CLI entrypoints, and `stratigraph_rs` Rust crate).
- Updated `pyproject.toml` with pain-first description and updated repository URLs.
- Polished `README.md` with version badge, verified typed quickstart examples, `Technical Architecture & Specialist Reference`, `When NOT to Use`, and `Maintainer` sections.

### Added
- `examples/quickstart.py` demonstrating `analyze_stratigraph`, `predict_sn_fatigue`, `detect_tectonic_faults`, and `compute_codetopo`.
- `docs/spec.md` documenting the analytical models, CLI contract, MCP `2026-07-28` server, and Rust parity core.
