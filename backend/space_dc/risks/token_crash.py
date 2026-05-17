"""Token-price crash (open-weight model release floods market)."""

from __future__ import annotations
import numpy as np

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class TokenPriceCrashRisk(RiskFactor):
    name = "TokenCrash"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["token_price_crash"]
        n = rng.poisson(AN["events_per_yr"] * ctx["mission_yrs"])
        if n > 0:
            crash_factor = float(np.prod(np.clip(
                rng.normal(AN["crash_factor_mean"],
                           AN["crash_factor_std"], size=n),
                0.05, 1.0)))
        else:
            crash_factor = 1.0
        return RiskOutcome(
            name=self.name,
            revenue_mult=float(crash_factor),
            fields={"token_crash_factor": float(crash_factor)})
