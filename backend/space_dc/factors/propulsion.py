"""Hall-effect electric propulsion sizing for drag makeup."""

from __future__ import annotations
import math

from backend.space_dc.factors.base import Factor, SubsystemReport
from backend.space_dc.physics import PHYSICS


class PropulsionFactor(Factor):
    name = "Propulsion"

    def compute(self, total_dry_mass_kg: float, drag_force_n: float,
                mission_yrs: int, include_refuel_port: bool = False,
                **_) -> SubsystemReport:
        P = self.db["propulsion"]
        H = P["hall_thruster"]
        delta_v_yr = (drag_force_n / total_dry_mass_kg) * (365 * 24 * 3600)
        total_dv   = delta_v_yr * mission_yrs * 1.3

        wet_mass = total_dry_mass_kg * math.exp(total_dv / (H["isp_s"] * PHYSICS["g0"]))
        prop_kg  = wet_mass - total_dry_mass_kg
        tank_mass = prop_kg * P["propellant_tank"]["kg_per_kg_prop"]
        tank_cost = prop_kg * P["propellant_tank"]["cost_kg"]

        thruster_mass = H["dry_mass_kg"] * H["qty"]
        thruster_cost = H["cost"]        * H["qty"]
        prop_cost = prop_kg * P["xenon_cost_kg"]

        mass = thruster_mass + tank_mass + prop_kg
        cost = thruster_cost + tank_cost + prop_cost

        if include_refuel_port:
            rp = P["refuel_port"]
            mass += rp["kg"]
            cost += rp["cost"]

        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "delta_v_yr_drag": delta_v_yr, "total_delta_v_mps": total_dv,
            "propellant_kg": prop_kg, "wet_mass_kg": wet_mass,
            "tank_mass_kg": tank_mass, "thruster_mass_kg": thruster_mass,
            "refuel_port": include_refuel_port,
        })
