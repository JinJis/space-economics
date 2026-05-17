"""Micro-meteoroid / orbital-debris strikes."""

from __future__ import annotations
import numpy as np

from backend.space_dc.risks.base import RiskFactor, RiskOutcome


class MMODRisk(RiskFactor):
    name = "MMOD"

    def sample(self, rng, ctx) -> RiskOutcome:
        AN = self.db["anomalies"]["mmod"]
        orbit = self.db["orbits"][ctx["orbit_n"]]
        whipple = self.db["shielding"]["whipple_stuffed"]["mmod_stop_pct"]

        flux_mult = ctx.get("kessler_flux_mult", 1.0)
        flux = orbit["mmod_flux"] * flux_mult
        expected = flux * ctx["deployed_area_m2"] * ctx["mission_yrs"]
        n_strikes = rng.poisson(expected)
        n_pen = rng.binomial(n_strikes, 1.0 - whipple)

        sev_idx = rng.choice(len(AN["severity_pmf"]),
                             size=n_pen, p=AN["severity_pmf"])
        loss_pct = float(np.sum(np.asarray(AN["severity_loss"])[sev_idx]))
        downs = np.asarray(AN["severity_down"])[sev_idx]
        if any(d == -1 for d in downs):
            down_h = ctx["mission_yrs"] * 8760
            loss_pct = 1.0
        else:
            down_h = float(np.sum(downs))
        loss_pct = min(loss_pct, 1.0)

        return RiskOutcome(
            name=self.name,
            downtime_h=down_h,
            asset_loss_pct=loss_pct,
            fields={
                "mmod_strikes": int(n_pen),
                "mmod_value_loss_pct": loss_pct,
                "mmod_downtime_h": down_h,
            })
