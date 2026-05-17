"""
Hosted-payload + ISL-mesh-relay synergy.

Two-sided: (a) we host on a partner constellation bus (Starlink / Kuiper
/ Telesat / IRIS^2) -- saves bus capex + dry mass; (b) we host third-
party payloads on our spare capacity AND charge a fee for relaying their
traffic across our optical mesh.  Together this is the strongest single
margin lever because it mutates capex/mass directly.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class HostedPayloadSynergy(SynergyFactor):
    name = "HostedPayload"
    db_key = "hosted_payload"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        # Net capex = integration cost - bus-share savings (× bus capex)
        bus_capex = ctx.get("bus_capex_proxy_usd", 0.0)
        savings = (bus_capex * self.params["bus_share_capex_savings_pct"]
                   * self.scale)
        return (self.params["host_integration_capex_usd"] * self.scale
                - savings)

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        bus_mass = ctx.get("bus_dry_mass_proxy_kg", 0.0)
        return -bus_mass * self.params["bus_share_mass_savings_pct"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        return ((self.params["isl_relay_rev_usd_yr"]
                 + self.params["third_party_payload_rev_yr"])
                * self.scale)
