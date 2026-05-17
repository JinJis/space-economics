"""Reliability block diagram + availability calculations."""

from math import comb
from typing import Dict, Tuple


def availability_unit(mtbf_h: float, mttr_h: float = 24.0) -> float:
    """Single-unit availability A = MTBF / (MTBF + MTTR).

    On-orbit MTTR is effectively infinite (no field repair) -- but we
    model 'soft repair' = software restart, redundant unit takeover etc.
    24h is conservative for autonomous fault recovery."""
    return mtbf_h / (mtbf_h + mttr_h)


def availability_n_of_k(A_unit: float, n_total: int, k_needed: int) -> float:
    """Probability that at least k of n redundant units are up.  Binomial."""
    p_up = 0.0
    for j in range(k_needed, n_total + 1):
        p_up += comb(n_total, j) * (A_unit ** j) * ((1 - A_unit) ** (n_total - j))
    return p_up


def system_availability_rbd(subsys_specs: Dict[str, Dict]
                            ) -> Tuple[float, Dict]:
    """RBD: serial subsystems × redundant units.

    Each entry: {"mtbf_h": x, "n": int, "k": int, "mttr_h": x_optional}.
    System availability = product of subsystem availabilities (serial).
    """
    detail = {}
    A_sys = 1.0
    for name, spec in subsys_specs.items():
        A_unit = availability_unit(spec["mtbf_h"], spec.get("mttr_h", 24.0))
        A_sub = availability_n_of_k(A_unit, spec["n"], spec["k"])
        detail[name] = {"A_unit": A_unit, "A_sub": A_sub,
                        "n": spec["n"], "k": spec["k"]}
        A_sys *= A_sub
    return A_sys, detail
