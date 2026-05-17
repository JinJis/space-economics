"""Battery shock events (capacity loss)."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class BatteryShockRisk(RiskFactor):
    name = "BatteryShock"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["battery_shock"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        loss = n * AN["soh_loss_pct"]
        return RiskOutcome(
            name=self.name,
            fields={"bat_shocks": int(n), "bat_soh_loss_pct": float(loss)})
