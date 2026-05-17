"""
Spectrum / ITU coordination interference dispute.

Triggers a temporary downlink throttle (bandwidth reduction) plus a finite
outage window while filings are reconciled.
"""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class SpectrumInterferenceRisk(RiskFactor):
    name = "Spectrum"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["spectrum_interference"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        h = (rng.gamma(2, AN["outage_hours_mean"]/2, size=n).sum()
             if n else 0.0)
        # Cumulative throttle reduces revenue (cap at 50% lost rev)
        throttle = min(0.50, n * AN["throttle_pct_mean"])
        return RiskOutcome(
            name=self.name,
            downtime_h=float(h),
            revenue_mult=float(1 - throttle),
            fields={
                "spectrum_events": int(n),
                "spectrum_outage_h": float(h),
                "spectrum_throttle_pct": float(throttle),
            })
