"""
Direct-to-cell (D2C) telecom synergy.

Edge AI on-orbit serving voice/text/translation for D2C constellations
(AST SpaceMobile, SpaceX D2C, Apple/Globalstar, Skylo).  Revenue scales
with the global D2C subscriber base (TECH_CURVES.d2c_subscribers_b)
times our capture share.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor
from backend.space_dc.tech_curves import interp_tech


class DirectToCellSynergy(SynergyFactor):
    name = "DirectToCell"
    db_key = "direct_to_cell"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["edge_node_cost_usd"] * self.scale

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["edge_node_kg"] * self.scale

    def power_delta_kw(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["edge_node_kw"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        subs_b = interp_tech("d2c_subscribers_b", year)
        subs = subs_b * 1e9 * self.params["subscribers_share_pct"] * self.scale
        return subs * self.params["rev_per_sub_month_usd"] * 12
