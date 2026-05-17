"""Two-phase cooling loop + radiator sizing."""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport
from backend.space_dc.physics import PHYSICS


class CoolingFactor(Factor):
    name = "Cooling"

    def compute(self, q_heat_w: float, mode: str = "active", **_
                ) -> SubsystemReport:
        CL = self.db["cooling_loop"]
        R  = self.db["radiator"]

        # Size for peak heat, not average -- avoids thermal runaway during bursts
        q_peak_w = q_heat_w * CL["peak_factor"]
        q_kw = q_peak_w / 1000

        parts = ["fluid_ammonia", "compressor", "evaporator_cold", "condenser",
                 "accumulator", "valves_sensors", "tubing_titanium"]
        mass = cost = 0.0
        detail = {}
        for p in parts:
            spec = CL[p]
            m = spec["kg_per_kw_heat"] * q_kw
            c = m * spec.get("cost_kg", 0) + q_kw * spec.get("cost_kw_heat", 0)
            mass += m; cost += c
            detail[p] = {"mass_kg": m, "cost": c}

        n_loops, k_needed = CL["redundancy_n_of_k"]
        if n_loops > k_needed and mode == "active":
            redund_mult = n_loops / k_needed
            mass *= redund_mult; cost *= redund_mult

        if mode == "active":
            comp_w = CL["compressor"]["w_in_per_kw_heat"] * q_kw
            T_rad  = CL["T_radiator_K_active"]
        else:
            comp_w = 0.0
            T_rad  = CL["T_radiator_K_passive"]

        rad_per_m2 = R["emissivity"] * PHYSICS["sigma"] \
                     * (T_rad**4 - PHYSICS["T_space"]**4)
        rad_area   = (q_peak_w + comp_w) / rad_per_m2
        rad_mass   = rad_area * R["kg_per_m2"] * (1 + R["mmod_shield_pct"])
        rad_cost   = rad_mass * R["cost_kg"]
        mass += rad_mass; cost += rad_cost

        detail["radiator"] = {"area_m2": rad_area, "mass_kg": rad_mass,
                              "cost": rad_cost, "T_rad_K": T_rad}
        detail["compressor_power_w"] = comp_w
        detail["q_avg_w"] = q_heat_w
        detail["q_peak_w"] = q_peak_w
        detail["redundancy"] = f"{n_loops}-of-{k_needed}"
        return SubsystemReport(self.name, mass, comp_w, cost, detail)
