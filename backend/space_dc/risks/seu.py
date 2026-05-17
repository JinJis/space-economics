"""Single-event upsets (SEU) on memory and logic."""

from __future__ import annotations

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class SEURisk(RiskFactor):
    name = "SEU"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["seu"]
        seu_total = rng.poisson(AN["rate_per_gbit_day"]
                                * ctx["total_ram_gb"] * 8
                                * ctx["mission_yrs"] * 365)
        seu_uncorr = rng.binomial(seu_total, 1 - AN["ecc_correction_pct"])
        recompute_h = seu_uncorr * AN["uncorrected_recompute_s"] / 3600
        return RiskOutcome(
            name=self.name,
            downtime_h=recompute_h,
            fields={
                "seu_uncorrected": int(seu_uncorr),
                "seu_recompute_h": float(recompute_h),
            })
