"""CLI entrypoint for code-stratigraph-tectonics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    analyze_stratigraph,
    compute_codetopo,
    detect_tectonic_faults,
    predict_sn_fatigue,
)
from .license_guard import check_license
from .models import CommitRecord, FatigueCycle, ModuleCouplingInput


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="code-stratigraph-tectonics",
        description="Geological & Materials-Science Code Analyzer",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_st = sub.add_parser("stratigraph", help="Analyze sedimentary strata & fossil APIs")
    p_st.add_argument("--commits-json", required=True, type=Path)
    p_st.add_argument("--now-epoch", type=int, default=1765119000)

    p_fat = sub.add_parser("fatigue", help="Predict S-N cyclic churn fatigue defects")
    p_fat.add_argument("--cycles-json", required=True, type=Path)
    p_fat.add_argument("--c-const", type=float, default=1000.0)
    p_fat.add_argument("--slope-m", type=float, default=2.0)

    p_tec = sub.add_parser("tectonics", help="Detect cross-boundary co-change shear-stress faults")
    p_tec.add_argument("--commits-json", required=True, type=Path)
    p_tec.add_argument("--threshold", type=float, default=0.25)

    p_top = sub.add_parser("codetopo", help="Compute CodeTopo coupling elevation map")
    p_top.add_argument("--modules-json", required=True, type=Path)

    p_lic = sub.add_parser("check-license", help="Check commercial license status")
    p_lic.add_argument("--token", default=None)

    return parser


def _parse_commits(raw_list: list[dict[str, Any]]) -> list[CommitRecord]:
    return [
        CommitRecord(
            commit_hash=str(item.get("commit_hash", "")),
            timestamp_epoch=int(item.get("timestamp_epoch", 0)),
            files=tuple(str(f) for f in item.get("files", [])),
            message=str(item.get("message", "")),
        )
        for item in raw_list
    ]


def main(argv: list[str] | None = None) -> int:
    """Run CLI and return POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "stratigraph":
        raw = json.loads(args.commits_json.read_text(encoding="utf-8"))
        res = analyze_stratigraph(_parse_commits(raw), now_epoch=args.now_epoch)
        print(json.dumps(res.to_dict(), indent=2))
        return 0

    if args.command == "fatigue":
        raw = json.loads(args.cycles_json.read_text(encoding="utf-8"))
        entries = [
            FatigueCycle(
                module=str(item["module"]),
                cycles=float(item["cycles"]),
                stress_amplitude=float(item["stress_amplitude"]),
            )
            for item in raw
        ]
        f_res = predict_sn_fatigue(entries, c_const=args.c_const, slope_m=args.slope_m)
        print(json.dumps(f_res.to_dict(), indent=2))
        return 1 if f_res.failure_predicted else 0

    if args.command == "tectonics":
        raw = json.loads(args.commits_json.read_text(encoding="utf-8"))
        t_res = detect_tectonic_faults(_parse_commits(raw), threshold=args.threshold)
        print(json.dumps(t_res.to_dict(), indent=2))
        return 1 if t_res.fault_count > 0 else 0

    if args.command == "codetopo":
        raw = json.loads(args.modules_json.read_text(encoding="utf-8"))
        modules = [
            ModuleCouplingInput(
                module=str(item["module"]),
                fan_in=int(item["fan_in"]),
                fan_out=int(item["fan_out"]),
                churn=int(item["churn"]),
            )
            for item in raw
        ]
        c_res = compute_codetopo(modules)
        print(json.dumps(c_res.to_dict(), indent=2))
        return 0

    if args.command == "check-license":
        status = check_license(token=args.token)
        print(json.dumps(status.to_dict(), indent=2))
        return 0 if status.authorized else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
