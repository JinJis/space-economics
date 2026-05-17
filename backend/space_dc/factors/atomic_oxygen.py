"""
Atomic-oxygen erosion (VLEO/LEO).

Atomic oxygen at 200-500km altitude rapidly erodes Kapton, paint, polymer
MLI outer layer.  Mitigation is a thin SiOx coating + extra MLI sacrificial
layer.  We charge a per-m^2-deployed mass / cost penalty proportional to
the orbit's atomic-oxygen flux.
"""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class AtomicOxygenFactor(Factor):
    name = "AtomicOxygen"

    # Above this fluence (atoms / cm^2 over mission), require coating
    THRESH_FLUENCE = 1.0e21

    # Mitigation kg / cost per m^2 of deployed thin-film surface
    KG_PER_M2 = 0.12
    COST_PER_M2 = 800

    def compute(self, orbit_n: str, mission_yrs: int,
                solar_area_m2: float, rad_area_m2: float, **_
                ) -> SubsystemReport:
        O = self.db["orbits"][orbit_n]
        flux = O.get("atox_flux_atoms_cm2_s", 0.0)
        seconds = mission_yrs * 365.25 * 24 * 3600
        fluence = flux * seconds   # atoms / cm^2

        deployed_m2 = solar_area_m2 + rad_area_m2
        if fluence <= self.THRESH_FLUENCE or deployed_m2 <= 0:
            return SubsystemReport(self.name, 0.0, 0.0, 0.0, detail={
                "fluence_atoms_cm2": fluence,
                "above_threshold": False,
                "deployed_m2": deployed_m2,
            })

        # Mass scales with sqrt of fluence above threshold (diminishing returns)
        excess = (fluence / self.THRESH_FLUENCE) ** 0.5
        mass = deployed_m2 * self.KG_PER_M2 * excess
        cost = deployed_m2 * self.COST_PER_M2 * excess

        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "fluence_atoms_cm2": fluence,
            "above_threshold": True,
            "excess_factor": excess,
            "deployed_m2": deployed_m2,
        })
