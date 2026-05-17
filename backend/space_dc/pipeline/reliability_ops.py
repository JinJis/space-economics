"""Stage 4: reliability block diagram + operational metrics.

System availability via the RBD, PUE, latency premium factor, and
gateway throughput all consume already-sized subsystems.  No DB writes;
this stage is read-only against the working DB.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict

from backend.space_dc.reliability import system_availability_rbd
from backend.space_dc.ops import (
    compute_pue, gateway_throughput_check, latency_premium_factor,
)
from backend.space_dc.pipeline.sizing import SizingResult


@dataclass
class RbdOpsResult:
    a_sys:          float
    rbd_detail:     Dict[str, Any]
    pue:            float
    latency_factor: float
    gateway:        Dict[str, Any]


def compute_reliability_and_ops(sizing: SizingResult,
                                db: Dict[str, Any],
                                orbit_n: str,
                                target_tbps: float,
                                n_satellites: int) -> RbdOpsResult:
    mtbf_derate = sizing.thcyc.detail["mtbf_derate"]
    rbd_spec = {
        "Compute":  {"mtbf_h": (db["it_components"]["gpu_b200"]["mtbf_h"]
                                * mtbf_derate)
                                / max(1, sizing.compute.detail["total_gpus"] / 100),
                     "n": 5, "k": 4},
        "Cooling":  {"mtbf_h": db["cooling_loop"]["compressor"]["mtbf_h"],
                     "n": 2, "k": 1},
        "Power":    {"mtbf_h": db["power_chain"]["mppt"]["mtbf_h"] * mtbf_derate,
                     "n": 3, "k": 2},
        "Comm":     {"mtbf_h": db["comm"]["optical_isl"]["mtbf_h"],
                     "n": 2, "k": 1},
        "ADCS":     {"mtbf_h": db["adcs"]["reaction_wheel"]["mtbf_h"],
                     "n": 4, "k": 3},
        "Avionics": {"mtbf_h": db["avionics"]["flight_computer"]["mtbf_h"],
                     "n": 2, "k": 1},
    }
    a_sys, rbd_detail = system_availability_rbd(rbd_spec)

    pue = compute_pue(sizing.compute.power_w / 1000,
                      sizing.cooling.power_w / 1000,
                      sizing.comm.power_w / 1000,
                      sizing.aac.power_w / 1000)
    O = db["orbits"][orbit_n]
    latency_factor = latency_premium_factor(O["alt_km"],
                                            O["gateway_visibility_pct"])
    gateway = gateway_throughput_check(target_tbps,
                                       O["gateway_visibility_pct"],
                                       n_satellites,
                                       gateway_count=6)
    return RbdOpsResult(a_sys=a_sys, rbd_detail=rbd_detail, pue=pue,
                        latency_factor=latency_factor, gateway=gateway)
