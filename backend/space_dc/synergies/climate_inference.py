"""
Climate / weather / agritech inference-as-a-service tier.

Subscription-priced enterprise tier for parametric weather insurance,
climate-risk finance, and precision agriculture customers.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class ClimateInferenceSynergy(SynergyFactor):
    name = "ClimateInference"
    db_key = "climate_inference"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_dev_capex_usd"] * self.scale

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_kg"] * self.scale

    def power_delta_kw(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_kw"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        return (self.params["subscriber_count"]
                * self.params["rev_per_sub_yr_usd"] * self.scale)
