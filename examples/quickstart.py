"""Quickstart example for stratigraph: strata, S-N fatigue, tectonic faults, and CodeTopo."""

from __future__ import annotations

from stratigraph import (
    CommitRecord,
    FatigueCycle,
    ModuleCouplingInput,
    analyze_stratigraph,
    compute_codetopo,
    detect_tectonic_faults,
    predict_sn_fatigue,
)


def main() -> None:
    now_epoch = 1765119000
    commits = [
        CommitRecord(
            commit_hash="a1b2c3d",
            timestamp_epoch=now_epoch - (5 * 86400),
            files=("api/routes.py", "db/session.py"),
            message="feat: wire session into routes",
        ),
        CommitRecord(
            commit_hash="e4f5a6b",
            timestamp_epoch=now_epoch - (400 * 86400),
            files=("legacy/v1_adapter.py",),
            message="init: legacy v1 adapter",
        ),
    ]

    strata = analyze_stratigraph(commits, now_epoch=now_epoch)
    assert strata.file_count == 3
    assert strata.fossil_count == 1
    print("Stratigraph:", strata.to_dict())

    fatigue = predict_sn_fatigue(
        [
            FatigueCycle(module="api/routes.py", cycles=12.0, stress_amplitude=10.0),
            FatigueCycle(module="db/session.py", cycles=2.0, stress_amplitude=5.0),
        ]
    )
    assert fatigue.failure_predicted is True
    print("Fatigue:", fatigue.to_dict())

    tectonics = detect_tectonic_faults(commits, threshold=0.25)
    assert tectonics.fault_count == 1
    print("Tectonics:", tectonics.to_dict())

    topo = compute_codetopo(
        [
            ModuleCouplingInput(module="api/routes.py", fan_in=4, fan_out=5, churn=10),
            ModuleCouplingInput(module="db/session.py", fan_in=8, fan_out=2, churn=4),
        ]
    )
    assert topo.max_elevation == 30.0
    print("CodeTopo:", topo.to_dict())


if __name__ == "__main__":
    main()
