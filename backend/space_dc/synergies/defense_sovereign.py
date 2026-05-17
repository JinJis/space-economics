"""
Defense / sovereign-cloud premium tier.

A reserved share of compute capacity is sold to defense / intel /
sovereign-cloud customers at a multiple of retail token price under
multi-year contracts.  Adds isolation capex (trust zone, audit logging,
ITAR-clean toolchain) but pricing premium more than compensates.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class DefenseSovereignSynergy(SynergyFactor):
    name = "DefenseSovereign"
    db_key = "defense_sovereign"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["isolation_capex_usd"] * self.scale

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["isolation_kg"] * self.scale

    def power_delta_kw(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["isolation_kw"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        # Take a fraction of base annual revenue and apply a multiplier
        # uplift; the remaining (1-share) capacity earns base price.
        base_rev = ctx.get("base_revenue_yr_max", 0.0)
        share = self.params["tier_share_of_capacity"] * self.scale
        uplift = self.params["price_multiplier"] - 1.0
        return base_rev * share * uplift
