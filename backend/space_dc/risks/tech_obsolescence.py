"""GPU generational obsolescence -- competitor terrestrial generations
arrive at 2x perf/W and erode price premium."""

from __future__ import annotations
import numpy as np

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class TechObsolescenceRisk(RiskFactor):
    name = "TechObsolescence"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["tech_obsolescence"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        haircuts = (rng.normal(AN["price_haircut_pct_mean"],
                               AN["price_haircut_pct_std"], size=n)
                    if n else np.array([]))
        haircuts = np.clip(haircuts, 0.0, 0.7)
        # Compound: each generation eats some of the remaining price
        remain = 1.0
        for h in haircuts:
            remain *= (1 - h)
        haircut = 1 - remain

        # In-space servicing partnerships can mitigate via robotic GPU swap
        mitigation = ctx.get("obsolescence_mitigation_pct", 0.0)
        haircut = max(0.0, haircut * (1 - mitigation))

        return RiskOutcome(
            name=self.name,
            revenue_mult=float(1 - haircut),
            fields={"obsolescence_haircut": float(haircut)})
