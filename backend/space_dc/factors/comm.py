"""Optical inter-satellite link + RF backup sizing."""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class CommFactor(Factor):
    name = "Comm"

    def compute(self, target_tbps: float, **_) -> SubsystemReport:
        C = self.db["comm"]
        o = C["optical_isl"]
        r = C["rf_xband_bkup"]
        mass = target_tbps * o["kg_per_tbps"] + r["kg"]
        power = target_tbps * o["w_per_tbps"] + r["w"]
        cost  = target_tbps * o["cost_per_tbps"] + r["cost"]
        return SubsystemReport(self.name, mass, power, cost, detail={
            "optical_tbps": target_tbps, "rf_backup": True})
