"""Unit tests for Stratigraph, S-N Fatigue, Tectonic Analyzer, and CodeTopo."""

from __future__ import annotations

import hashlib
import hmac

import pytest

from code_stratigraph_tectonics import (
    CommitRecord,
    FatigueCycle,
    ModuleCouplingInput,
    analyze_stratigraph,
    check_license,
    classify_stratum,
    compute_codetopo,
    detect_tectonic_faults,
    predict_sn_fatigue,
)


def test_stratigraph_layers_and_fossils() -> None:
    now = 1_700_000_000
    day = 86400
    commits = [
        CommitRecord("c1", now - 5 * day, ("api/routes.py",)),
        CommitRecord("c2", now - 100 * day, ("core/utils.py",)),
        CommitRecord("c3", now - 400 * day, ("legacy/old_soap.py",)),
    ]
    rep = analyze_stratigraph(commits, now_epoch=now)
    assert rep.file_count == 3
    assert rep.fossil_count == 1
    assert rep.strata_counts["HOLOCENE"] == 1
    assert rep.strata_counts["PLEISTOCENE"] == 1
    assert rep.strata_counts["ARCHEAN"] == 1
    assert classify_stratum(250.0) == "MIOCENE"


def test_sn_fatigue_miner_rule() -> None:
    cycles = [
        FatigueCycle("auth.py", cycles=5.0, stress_amplitude=10.0),  # D=0.5
        FatigueCycle("billing.py", cycles=6.0, stress_amplitude=10.0),  # D=0.6
    ]
    rep = predict_sn_fatigue(cycles, c_const=1000.0, slope_m=2.0)
    assert rep.cumulative_damage == 1.1
    assert rep.failure_predicted is True
    assert rep.hotspots[0]["module"] == "billing.py"


def test_tectonic_faults_cross_boundary() -> None:
    commits = [
        CommitRecord("c1", 100, ("auth/login.py", "billing/invoice.py")),
        CommitRecord("c2", 200, ("auth/token.py", "billing/charge.py")),
        CommitRecord("c3", 300, ("docs/readme.md",)),
    ]
    rep = detect_tectonic_faults(commits, threshold=0.5)
    assert rep.fault_count == 1
    assert rep.faults[0].boundary_a == "auth"
    assert rep.faults[0].boundary_b == "billing"
    assert rep.faults[0].shear_stress == round(2 / 3, 4)


def test_codetopo_elevation_ranking() -> None:
    rep = compute_codetopo(
        [
            ModuleCouplingInput("leaf.py", fan_in=1, fan_out=1, churn=2),
            ModuleCouplingInput("hub.py", fan_in=8, fan_out=6, churn=20),
        ]
    )
    assert rep.max_elevation == 68.0
    assert rep.peaks[0].module == "hub.py"


def test_license_guard_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STRATIGRAPH_ENFORCE_LICENSE", raising=False)
    assert check_license().authorized is True

    monkeypatch.setenv("STRATIGRAPH_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("STRATIGRAPH_LICENSE", raising=False)
    assert check_license().authorized is False

    secret = "geo-secret"
    payload = "stratigraph_live_org1"
    sig = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    monkeypatch.setenv("STRATIGRAPH_SIGNING_SECRET", secret)
    assert check_license(f"{payload}.{sig}").authorized is True
    assert check_license(f"{payload}.bad").authorized is False
