"""Data models for Stratigraph, S-N Fatigue, Tectonic Analyzer, and CodeTopo."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class CommitRecord:
    """Single git commit metadata record."""

    commit_hash: str
    timestamp_epoch: int
    files: tuple[str, ...]
    message: str = ""


@dataclass(frozen=True, slots=True)
class StratumFile:
    """File classified into a geological stratum."""

    path: str
    age_days: float
    stratum: str
    touch_count: int
    fossil_candidate: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class StratigraphReport:
    """Result of Stratigraph sedimentary layer & fossil-API analysis."""

    file_count: int
    fossil_count: int
    strata_counts: dict[str, int]
    files: tuple[StratumFile, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "file_count": self.file_count,
            "fossil_count": self.fossil_count,
            "strata_counts": self.strata_counts,
            "files": [f.to_dict() for f in self.files],
        }


@dataclass(frozen=True, slots=True)
class FatigueCycle:
    """Cyclic churn amplitude entry for S-N fatigue calculation."""

    module: str
    cycles: float
    stress_amplitude: float


@dataclass(frozen=True, slots=True)
class FatigueReport:
    """Result of Miner's rule S-N material-fatigue defect prediction."""

    cumulative_damage: float
    failure_predicted: bool
    c_const: float
    slope_m: float
    hotspots: tuple[dict[str, Any], ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "cumulative_damage": self.cumulative_damage,
            "failure_predicted": self.failure_predicted,
            "c_const": self.c_const,
            "slope_m": self.slope_m,
            "hotspots": list(self.hotspots),
        }


@dataclass(frozen=True, slots=True)
class TectonicFault:
    """Cross-boundary co-change fault line between two modules."""

    boundary_a: str
    boundary_b: str
    cross_commits: int
    total_commits: int
    shear_stress: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TectonicReport:
    """Result of Tectonic Analyzer cross-boundary shear-stress detection."""

    total_commits: int
    fault_count: int
    threshold: float
    faults: tuple[TectonicFault, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_commits": self.total_commits,
            "fault_count": self.fault_count,
            "threshold": self.threshold,
            "faults": [f.to_dict() for f in self.faults],
        }


@dataclass(frozen=True, slots=True)
class ModuleCouplingInput:
    """Coupling and churn metrics for a single module."""

    module: str
    fan_in: int
    fan_out: int
    churn: int


@dataclass(frozen=True, slots=True)
class TopoPeak:
    """Module elevation entry in CodeTopo."""

    module: str
    fan_in: int
    fan_out: int
    churn: int
    elevation: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class TopoReport:
    """Result of CodeTopo coupling elevation & bottleneck topography."""

    module_count: int
    max_elevation: float
    peaks: tuple[TopoPeak, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "module_count": self.module_count,
            "max_elevation": self.max_elevation,
            "peaks": [p.to_dict() for p in self.peaks],
        }
