"""Supply chain disruption (rad-hard FPGAs, optics)."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class SupplyChainRisk(RiskFactor):
    name = "SupplyChain"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["supply_chain"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        delay_m = (rng.gamma(2, AN["delay_months_mean"]/2, size=n).sum()
                   if n else 0.0)
        premium = n * AN["cost_premium_pct"]
        return RiskOutcome(
            name=self.name,
            fields={
                "supply_events": int(n),
                "supply_delay_months": float(delay_m),
                "supply_cost_premium": float(premium),
            })
