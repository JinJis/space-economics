"""Primary / secondary structure + deployment mechanisms."""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport


class StructureFactor(Factor):
    name = "Structure"

    def compute(self, payload_dry_mass_kg: float, **_) -> SubsystemReport:
        S = self.db["structure"]
        parts = ["alli_primary", "cfrp_secondary", "ti_brackets",
                 "fasteners_misc"]
        mass = cost = 0.0
        detail = {}
        for p in parts:
            spec = S[p]
            m = payload_dry_mass_kg * spec["mass_pct_dry"]
            c = m * spec["cost_kg"]
            mass += m; cost += c
            detail[p] = {"mass": m, "cost": c}
        mech = S["mechanism_deploy"]
        mass += 2 * mech["unit_kg"]
        cost += 2 * mech["unit_cost"]
        detail["mechanisms"] = {"qty": 2, "mass": 2*mech["unit_kg"],
                                "cost": 2*mech["unit_cost"]}
        return SubsystemReport(self.name, mass, 0.0, cost, detail)
