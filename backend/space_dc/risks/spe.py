"""Solar particle events (SPE) -- proton storms forcing safe-mode."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class SPERisk(RiskFactor):
    name = "SPE"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["spe"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        h = (rng.gamma(2, AN["outage_hours_mean"]/2, size=n).sum()
             if n else 0.0)
        tid = n * AN["tid_extra_krad"]
        return RiskOutcome(
            name=self.name,
            downtime_h=float(h),
            fields={
                "spe_events": int(n),
                "spe_downtime_h": float(h),
                "spe_extra_tid_krad": float(tid),
            })
