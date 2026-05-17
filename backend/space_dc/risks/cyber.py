"""Cyber attack on payload / ground control."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class CyberAttackRisk(RiskFactor):
    name = "Cyber"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["cyber_attack"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        h = (rng.gamma(2, AN["outage_hours_mean"]/2, size=n).sum()
             if n else 0.0)
        cost = n * AN["remediation_cost_usd"]
        rev_dent = min(0.50, n * AN["reputation_revenue_pct"])
        return RiskOutcome(
            name=self.name,
            downtime_h=float(h),
            extra_cost_usd=float(cost),
            revenue_mult=float(1 - rev_dent),
            fields={
                "cyber_events": int(n),
                "cyber_outage_h": float(h),
                "cyber_remediation_cost": float(cost),
                "cyber_rev_dent_pct": float(rev_dent),
            })
