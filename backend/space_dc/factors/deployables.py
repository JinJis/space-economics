"""
Deployable boom / yoke mass for solar wings and radiator panels.

The base PowerFactor only counts the panel itself; in reality each m^2
of deployed area needs structural booms / hinges that are non-trivial
mass.  We charge it as a separate factor so it shows up in the cascade.
"""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class DeployablesFactor(Factor):
    name = "Deployables"

    def compute(self, solar_area_m2: float, rad_area_m2: float, **_
                ) -> SubsystemReport:
        S = self.db["structure"]
        boom = S["deployable_boom"]
        deployed = solar_area_m2 + rad_area_m2
        mass = deployed * boom["kg_per_m2_deployed"]
        cost = mass * boom["cost_kg"]
        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "deployed_m2": deployed,
            "deploy_fail_p_per_event": boom["deploy_fail_p"],
        })
