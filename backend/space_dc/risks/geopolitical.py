"""Geopolitical / export-control freeze (ITAR, GPU ban, spectrum revoke)."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class GeopoliticalRisk(RiskFactor):
    name = "Geopolitical"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["geopolitical"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        stall_m = (rng.gamma(2, AN["stall_months_mean"]/2, size=n).sum()
                   if n else 0.0)
        cost = n * AN["compliance_cost_usd"]
        downtime_h = stall_m * 30 * 24
        return RiskOutcome(
            name=self.name,
            downtime_h=float(downtime_h),
            extra_cost_usd=float(cost),
            fields={
                "geo_events": int(n),
                "geo_stall_months": float(stall_m),
                "geo_compliance_cost": float(cost),
            })
