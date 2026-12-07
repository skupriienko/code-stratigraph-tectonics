"""Core geological and materials-science code intelligence engine."""

from __future__ import annotations

import math
from collections import defaultdict
from itertools import combinations
from typing import Any

from .models import (
    CommitRecord,
    FatigueCycle,
    FatigueReport,
    ModuleCouplingInput,
    StratigraphReport,
    StratumFile,
    TectonicFault,
    TectonicReport,
    TopoPeak,
    TopoReport,
)


def classify_stratum(age_days: float) -> str:
    """Classify a file into a geological stratum by days since last commit."""
    if age_days <= 30.0:
        return "HOLOCENE"
    if age_days <= 180.0:
        return "PLEISTOCENE"
    if age_days <= 365.0:
        return "MIOCENE"
    return "ARCHEAN"


def miner_fatigue_damage(
    cycles: list[tuple[float, float]],
    c_const: float = 1000.0,
    slope_m: float = 2.0,
) -> float:
    """Compute Miner's rule cumulative fatigue damage D = sum(n_i / (C * S_i^-m))."""
    if c_const <= 0.0 or not math.isfinite(c_const):
        return 0.0
    damage = 0.0
    for n_cycles, stress in cycles:
        if (
            n_cycles > 0.0
            and stress > 0.0
            and math.isfinite(n_cycles)
            and math.isfinite(stress)
        ):
            n_fail = c_const * (stress ** (-slope_m))
            if n_fail > 0.0 and math.isfinite(n_fail):
                damage += n_cycles / n_fail
    return damage


def tectonic_shear_stress(cross_commits: int, total_commits: int) -> float:
    """Compute cross-boundary tectonic shear-stress ratio."""
    if total_commits <= 0:
        return 0.0
    return cross_commits / total_commits


def codetopo_elevation(fan_in: int, fan_out: int, churn: int) -> float:
    """Compute CodeTopo coupling elevation = (fan_in * fan_out) + churn."""
    return float((fan_in * fan_out) + churn)


def analyze_stratigraph(
    commits: list[CommitRecord],
    now_epoch: int,
    fossil_threshold_days: float = 365.0,
) -> StratigraphReport:
    """Analyze git commits into sedimentary strata and detect fossil APIs."""
    last_touch: dict[str, int] = {}
    touches: dict[str, int] = defaultdict(int)

    for commit in commits:
        for path in commit.files:
            cleaned = path.strip()
            if not cleaned:
                continue
            touches[cleaned] += 1
            if cleaned not in last_touch or commit.timestamp_epoch > last_touch[cleaned]:
                last_touch[cleaned] = commit.timestamp_epoch

    strata_counts: dict[str, int] = {
        "HOLOCENE": 0,
        "PLEISTOCENE": 0,
        "MIOCENE": 0,
        "ARCHEAN": 0,
    }
    file_entries: list[StratumFile] = []
    fossil_count = 0

    for path in sorted(last_touch):
        age_days = max(0.0, (now_epoch - last_touch[path]) / 86400.0)
        stratum = classify_stratum(age_days)
        strata_counts[stratum] += 1
        is_fossil = age_days >= fossil_threshold_days and touches[path] <= 2
        if is_fossil:
            fossil_count += 1
        file_entries.append(
            StratumFile(
                path=path,
                age_days=round(age_days, 2),
                stratum=stratum,
                touch_count=touches[path],
                fossil_candidate=is_fossil,
            )
        )

    return StratigraphReport(
        file_count=len(file_entries),
        fossil_count=fossil_count,
        strata_counts=strata_counts,
        files=tuple(file_entries),
    )


def predict_sn_fatigue(
    entries: list[FatigueCycle],
    c_const: float = 1000.0,
    slope_m: float = 2.0,
) -> FatigueReport:
    """Predict defect-prone modules using Basquin S-N curve & Miner's cumulative damage."""
    pairs = [(e.cycles, e.stress_amplitude) for e in entries]
    total_damage = round(miner_fatigue_damage(pairs, c_const=c_const, slope_m=slope_m), 6)

    per_module: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for e in entries:
        per_module[e.module].append((e.cycles, e.stress_amplitude))

    hotspots: list[dict[str, Any]] = []
    for mod, mod_pairs in per_module.items():
        dmg = round(miner_fatigue_damage(mod_pairs, c_const=c_const, slope_m=slope_m), 6)
        hotspots.append({"module": mod, "damage": dmg, "critical": dmg >= 1.0})
    hotspots.sort(key=lambda x: (-float(x["damage"]), str(x["module"])))

    return FatigueReport(
        cumulative_damage=total_damage,
        failure_predicted=total_damage >= 1.0,
        c_const=c_const,
        slope_m=slope_m,
        hotspots=tuple(hotspots),
    )


def _boundary_of(path: str) -> str:
    cleaned = path.strip().lstrip("./")
    if "/" in cleaned:
        return cleaned.split("/", 1)[0]
    return "<root>"


def detect_tectonic_faults(
    commits: list[CommitRecord],
    threshold: float = 0.25,
) -> TectonicReport:
    """Detect cross-boundary co-change shear-stress fault lines."""
    total = len(commits)
    pair_counts: dict[tuple[str, str], int] = defaultdict(int)

    for commit in commits:
        boundaries = sorted({_boundary_of(p) for p in commit.files if p.strip()})
        for a, b in combinations(boundaries, 2):
            pair_counts[(a, b)] += 1

    faults: list[TectonicFault] = []
    for (a, b), count in sorted(pair_counts.items()):
        shear = round(tectonic_shear_stress(count, total), 4)
        if shear >= threshold:
            faults.append(
                TectonicFault(
                    boundary_a=a,
                    boundary_b=b,
                    cross_commits=count,
                    total_commits=total,
                    shear_stress=shear,
                )
            )
    faults.sort(key=lambda f: (-f.shear_stress, f.boundary_a, f.boundary_b))

    return TectonicReport(
        total_commits=total,
        fault_count=len(faults),
        threshold=threshold,
        faults=tuple(faults),
    )


def compute_codetopo(modules: list[ModuleCouplingInput]) -> TopoReport:
    """Compute CodeTopo coupling elevation map and rank bottleneck peaks."""
    peaks = [
        TopoPeak(
            module=m.module,
            fan_in=m.fan_in,
            fan_out=m.fan_out,
            churn=m.churn,
            elevation=round(codetopo_elevation(m.fan_in, m.fan_out, m.churn), 2),
        )
        for m in modules
    ]
    peaks.sort(key=lambda p: (-p.elevation, p.module))
    max_elev = peaks[0].elevation if peaks else 0.0

    return TopoReport(
        module_count=len(peaks),
        max_elevation=max_elev,
        peaks=tuple(peaks),
    )
