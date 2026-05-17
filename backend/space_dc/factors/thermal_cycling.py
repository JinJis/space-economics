"""
Eclipse-driven thermal cycling fatigue.

Each orbit thermal cycle stresses solder joints (BGA/SMT), connectors, and
adhesive bonds.  We model this as a derating multiplier on subsystem MTBF
proportional to cumulative cycle count vs. a 50k-cycle Coffin-Manson budget.
The factor itself contributes a small mitigation mass (extra strain relief
+ underfill) for high-cycle orbits.
"""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class ThermalCyclingFactor(Factor):
    name = "ThermalCycling"

    # Cycles a typical commercial-grade BGA solder joint can survive at
    # eclipse-class delta-T (~80K swing) before 1% pop-off rate.
    CYCLE_BUDGET = 50_000

    # Mass overhead per kg of compute payload to add underfill, strain
    # relief, and conformal coat for high-cycle orbits (linear).
    KG_PER_KG_COMPUTE = 0.015
    COST_PER_KG = 1_200

    def compute(self, orbit_n: str, mission_yrs: int,
                compute_mass_kg: float, **_) -> SubsystemReport:
        O = self.db["orbits"][orbit_n]
        cycles = O["thermal_cycles_yr"] * mission_yrs
        usage_ratio = cycles / self.CYCLE_BUDGET

        # Mitigation mass scales with cycle pressure (capped at 3x).
        scale = min(3.0, max(0.5, usage_ratio))
        mass = compute_mass_kg * self.KG_PER_KG_COMPUTE * scale
        cost = mass * self.COST_PER_KG

        # Coffin-Manson MTBF derating: A = exp(-n / N_budget) loosely
        mtbf_derate = max(0.35, 1.0 - 0.5 * usage_ratio)

        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "cycles_total": cycles,
            "cycle_budget": self.CYCLE_BUDGET,
            "usage_ratio":  usage_ratio,
            "mtbf_derate":  mtbf_derate,
            "mitigation_scale": scale,
        })
