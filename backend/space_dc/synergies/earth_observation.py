"""
Earth-observation (EO) imagery AI synergy.

Edge inference on Planet/Maxar/Capella/ICEYE/BlackSky imagery.  Two
revenue streams: per-scene feature-extraction fee and a bandwidth-saving
share when on-orbit compression+triage replaces raw downlink.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor
from backend.space_dc.tech_curves import interp_tech


class EarthObservationSynergy(SynergyFactor):
    name = "EarthObservation"
    db_key = "earth_observation"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_capex_usd"] * self.scale

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_kg"] * self.scale

    def power_delta_kw(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["model_kw"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        # Scenes processed grows with imagery PB/day curve
        pb_day_2026 = interp_tech("eo_imagery_pb_day", 2026)
        pb_day_now  = interp_tech("eo_imagery_pb_day", year)
        growth = pb_day_now / pb_day_2026

        scene_rev = (self.params["scenes_processed_yr"] * growth
                     * self.params["rev_per_scene_usd"] * self.scale)
        # Bandwidth savings rev share: PB/yr handled
        pb_yr = pb_day_now * 365 * self.scale
        bw_rev = pb_yr * self.params["compression_rev_usd_pb"]
        return scene_rev + bw_rev
