"""Combined ADCS + flight-avionics rollup."""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class ADCSAvionicsFactor(Factor):
    name = "ADCS+Avionics"

    def compute(self, **_) -> SubsystemReport:
        mass = power = cost = 0.0
        detail = {}
        for group in ("adcs", "avionics"):
            for sku, spec in self.db[group].items():
                qty = spec["qty"]
                mass  += qty * spec["kg"]
                power += qty * spec.get("w_avg", 0)
                cost  += qty * spec["cost"]
                detail[f"{group}.{sku}"] = {
                    "qty": qty, "kg": qty*spec["kg"],
                    "cost": qty*spec["cost"],
                }
        return SubsystemReport(self.name, mass, power, cost, detail)
