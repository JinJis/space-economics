"""
Space-based solar power (SBSP) demonstrator partnership.

Co-deploy with a SBSP demonstrator (Caltech SSPP, Virtus Solis,
ESA Solaris).  Shared bus + structure overhead amortized; eventually
beam power back via rectenna PPA.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class SpaceBasedSolarPowerSynergy(SynergyFactor):
    name = "SpaceSolarPower"
    db_key = "space_based_solar_power"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        # Joint capex (shared payload IF) minus capex savings from SBSP partner
        bus_capex = ctx.get("bus_capex_proxy_usd", 0.0)
        savings = (bus_capex * self.params["shared_bus_capex_savings_pct"]
                   * self.scale)
        return self.params["joint_capex_usd"] * self.scale - savings

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        # Solar wing share is donated by SBSP partner (negative mass delta)
        solar_mass = ctx.get("solar_mass_proxy_kg", 0.0)
        return -solar_mass * self.params["shared_solar_kg_savings_pct"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        kw = self.params["power_export_kw"]
        cf = self.params["power_export_capacity_factor"]
        kwh_yr = kw * 8760 * cf
        return kwh_yr * self.params["power_export_rev_usd_kwh"] * self.scale
