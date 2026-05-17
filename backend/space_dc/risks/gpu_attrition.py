"""Random GPU random failure attrition over mission life."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class GPUAttritionRisk(RiskFactor):
    name = "GPUAttrition"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["gpu_random_failure"]
        attr = (rng.beta(2, 6) * AN["annual_attrition_pct"]
                * ctx["mission_yrs"] * 5)
        attr = min(attr, 0.30)
        # Use 40% of attrition pct as effective asset_loss contribution
        return RiskOutcome(
            name=self.name,
            asset_loss_pct=attr * 0.4,
            fields={"gpu_attrition_pct": float(attr)})
