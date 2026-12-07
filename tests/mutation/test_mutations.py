"""Mutation-killing tests for fossil threshold, S-N slope, and single-boundary commits."""

from __future__ import annotations

from code_stratigraph_tectonics import (
    CommitRecord,
    FatigueCycle,
    analyze_stratigraph,
    detect_tectonic_faults,
    predict_sn_fatigue,
)


def test_mutation_frequently_touched_old_file_is_not_fossil() -> None:
    now = 1_700_000_000
    day = 86400
    commits = [
        CommitRecord("c1", now - 500 * day, ("stable.py",)),
        CommitRecord("c2", now - 450 * day, ("stable.py",)),
        CommitRecord("c3", now - 400 * day, ("stable.py",)),
    ]
    rep = analyze_stratigraph(commits, now_epoch=now, fossil_threshold_days=365.0)
    assert rep.fossil_count == 0


def test_mutation_higher_stress_increases_damage_nonlinearly() -> None:
    low = predict_sn_fatigue([FatigueCycle("m.py", 5.0, 10.0)], c_const=1000.0, slope_m=2.0)
    high = predict_sn_fatigue([FatigueCycle("m.py", 5.0, 20.0)], c_const=1000.0, slope_m=2.0)
    assert abs(high.cumulative_damage - 4.0 * low.cumulative_damage) < 1e-6


def test_mutation_same_boundary_cochange_produces_zero_faults() -> None:
    commits = [CommitRecord("c1", 100, ("auth/a.py", "auth/b.py"))]
    rep = detect_tectonic_faults(commits, threshold=0.1)
    assert rep.fault_count == 0
