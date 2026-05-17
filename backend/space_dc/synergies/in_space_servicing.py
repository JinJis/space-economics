"""
In-space servicing + refueling synergy (Astroscale, Northrop MEV, OrbitFab).

Adds a refuel-port adapter (already costed in the propulsion DB).  Two
big economic effects routed through ctx:
  * mission-life extension: refueling buys extra revenue years
  * obsolescence mitigation: robotic GPU module hot-swap cuts the
    expected value of TechObsolescenceRisk haircuts

Servicing visits cost USD per event.  Net only positive for high-value
nodes (sovereign / D2C tiers).
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class InSpaceServicingSynergy(SynergyFactor):
    name = "InSpaceServicing"
    db_key = "in_space_servicing"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["refuel_port_capex_usd"] * self.scale

    def opex_delta_yr(self, ctx) -> float:
        if not self.enabled: return 0.0
        # Amortize servicing visits over mission life
        events = self.params["service_events_in_life"]
        per_event = self.params["service_event_cost_usd"]
        # Paid back via opex over the (extended) mission life
        years = (ctx.get("mission_yrs", 5)
                 + self.params["life_extension_yrs"] * self.scale)
        return events * per_event * self.scale / max(1, years)

    def risk_modifier(self, ctx) -> None:
        """Inject obsolescence-haircut mitigation into MC ctx."""
        if not self.enabled: return
        ctx["obsolescence_mitigation_pct"] = max(
            ctx.get("obsolescence_mitigation_pct", 0.0),
            self.params["obsolescence_mitigation"] * self.scale)
        # Mission-life extension raises the cumulative revenue ceiling.
        ctx["life_extension_yrs"] = (
            ctx.get("life_extension_yrs", 0.0)
            + self.params["life_extension_yrs"] * self.scale)

    def revenue_yr(self, ctx, year) -> float:
        # Revenue lift comes via life extension, handled in cashflow engine
        return 0.0
