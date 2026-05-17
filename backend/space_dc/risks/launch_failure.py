"""Launch failure -- catastrophic; short-circuits the rest of the trial."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class LaunchFailureRisk(RiskFactor):
    name = "LaunchFailure"

    def sample(self, rng, ctx) -> RiskOutcome:
        L = self.db["launchers"][ctx["launcher_n"]]
        failed = bool(rng.random() < L["fail_p"])
        return RiskOutcome(
            name=self.name,
            downtime_h=ctx["mission_yrs"] * 8760 if failed else 0.0,
            asset_loss_pct=1.0 if failed else 0.0,
            extra_cost_usd=0.0,
            revenue_mult=0.0 if failed else 1.0,
            fields={"launch_failed": failed},
        )
