"""
Light-pollution / astronomy regulatory action.

Following IAU/SATCON pressure, a regulator may force constellations to
adopt darker coatings or accept partial decommissioning. We model this
as a Poisson event that triggers a one-shot retrofit cost = a fixed
fraction of capex.
"""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class LightPollutionRegRisk(RiskFactor):
    name = "LightPollution"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["light_pollution_reg"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        # Cost is a fraction of capex; passed through ctx so we don't
        # double-count if regulator demands multiple retrofits.
        capex = ctx.get("capex_proxy_usd", 0.0)
        cost = n * AN["dark_coat_retrofit_pct"] * capex
        return RiskOutcome(
            name=self.name,
            extra_cost_usd=float(cost),
            fields={
                "light_pollution_events": int(n),
                "light_pollution_retrofit_cost": float(cost),
            })
