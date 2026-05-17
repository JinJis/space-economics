"""Kessler-style cascade jump in MMOD flux (rare tail event)."""

from __future__ import annotations
import math

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class KesslerCascadeRisk(RiskFactor):
    name = "Kessler"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["kessler_cascade"]
        yrs = ctx["mission_yrs"]
        p = 1 - math.exp(-AN["events_per_yr"] * yrs)
        triggered = bool(rng.random() < p)
        flux_mult = AN["flux_multiplier"] if triggered else 1.0
        # 5% extra value-loss tail when cascade occurs (debris cloud)
        extra_loss = 0.05 if triggered else 0.0
        ctx["kessler_active"] = triggered      # share with MMOD risk
        ctx["kessler_flux_mult"] = flux_mult
        return RiskOutcome(
            name=self.name,
            asset_loss_pct=extra_loss,
            fields={
                "kessler_event": triggered,
                "kessler_extra_loss_pct": extra_loss,
            })
