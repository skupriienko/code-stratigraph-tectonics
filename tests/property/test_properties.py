"""Property-based invariant tests for geological strata, S-N curve, and shear stress."""

from __future__ import annotations

from code_stratigraph_tectonics import (
    CommitRecord,
    ModuleCouplingInput,
    classify_stratum,
    compute_codetopo,
    detect_tectonic_faults,
    miner_fatigue_damage,
    tectonic_shear_stress,
)


def test_property_stratum_monotonic_with_age() -> None:
    order = {"HOLOCENE": 0, "PLEISTOCENE": 1, "MIOCENE": 2, "ARCHEAN": 3}
    ages = [0.0, 15.0, 31.0, 120.0, 181.0, 300.0, 366.0, 1000.0]
    ranks = [order[classify_stratum(a)] for a in ages]
    assert ranks == sorted(ranks)


def test_property_miner_damage_linear_in_cycles() -> None:
    d1 = miner_fatigue_damage([(5.0, 10.0)], c_const=1000.0, slope_m=2.0)
    d2 = miner_fatigue_damage([(10.0, 10.0)], c_const=1000.0, slope_m=2.0)
    assert abs(d2 - 2.0 * d1) < 1e-9


def test_property_tectonic_shear_bounded_zero_to_one() -> None:
    for cross in range(0, 11):
        val = tectonic_shear_stress(cross, 10)
        assert 0.0 <= val <= 1.0

    commits = [CommitRecord(f"c{i}", i, ("a/x.py", "b/y.py")) for i in range(5)]
    rep = detect_tectonic_faults(commits, threshold=0.0)
    assert rep.faults[0].shear_stress == 1.0


def test_property_codetopo_sorted_descending() -> None:
    rep = compute_codetopo(
        [
            ModuleCouplingInput("a.py", 1, 2, 3),
            ModuleCouplingInput("b.py", 5, 5, 5),
            ModuleCouplingInput("c.py", 2, 3, 4),
        ]
    )
    elevations = [p.elevation for p in rep.peaks]
    assert elevations == sorted(elevations, reverse=True)
