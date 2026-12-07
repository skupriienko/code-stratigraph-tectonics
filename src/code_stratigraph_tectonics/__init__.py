"""Geological and Materials-Science Code Analyzer (Stratigraph, Fatigue, Tectonics, CodeTopo)."""

from .engine import (
    analyze_stratigraph,
    classify_stratum,
    codetopo_elevation,
    compute_codetopo,
    detect_tectonic_faults,
    miner_fatigue_damage,
    predict_sn_fatigue,
    tectonic_shear_stress,
)
from .license_guard import LicenseStatus, check_license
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

__all__ = [
    "CommitRecord",
    "FatigueCycle",
    "FatigueReport",
    "LicenseStatus",
    "ModuleCouplingInput",
    "StratigraphReport",
    "StratumFile",
    "TectonicFault",
    "TectonicReport",
    "TopoPeak",
    "TopoReport",
    "analyze_stratigraph",
    "check_license",
    "classify_stratum",
    "codetopo_elevation",
    "compute_codetopo",
    "detect_tectonic_faults",
    "miner_fatigue_damage",
    "predict_sn_fatigue",
    "tectonic_shear_stress",
]

__version__ = "0.1.0"
