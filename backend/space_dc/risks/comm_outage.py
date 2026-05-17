"""Routine ground/ISL communication outages."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class CommOutageRisk(RiskFactor):
    name = "CommOutage"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["comm_outage"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        h = (rng.gamma(2, AN["outage_hours_mean"]/2, size=n).sum()
             if n else 0.0)
        return RiskOutcome(
            name=self.name,
            downtime_h=float(h),
            fields={
                "comm_outages": int(n),
                "comm_outage_h": float(h),
            })
