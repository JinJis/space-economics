"""
Common base for cross-industry synergy factors.

A SynergyFactor describes one kind of partnership and exposes:

    .capex_delta(ctx)      -> USD adder/(reducer) at t=0
    .opex_delta_yr(ctx)    -> USD recurring per year
    .mass_delta_kg(ctx)    -> kg added (or saved if negative)
    .power_delta_kw(ctx)   -> extra IT load
    .revenue_yr(ctx, year) -> $ extra revenue in calendar year `year`
    .risk_modifier(ctx)    -> mutates ctx in place (e.g. obsolescence
                              mitigation, mission-life extension)

The simulator iterates over an enabled list of synergies and accumulates
the deltas before/during sizing and cashflow build.

Most synergies have one knob: `enabled` (true/false).  Use the helper
`scale` to dial any synergy down, e.g. `DirectToCellSynergy(scale=0.5)`
to model partial market capture.
"""

from __future__ import annotations
from abc import ABC
from typing import Dict


class SynergyFactor(ABC):
    name: str = "Synergy"
    db_key: str = ""           # key into DB['synergies']

    def __init__(self, db: Dict, scale: float = 1.0, enabled: bool = True):
        self.db = db
        self.scale = scale
        self.enabled = enabled
        self.params = db["synergies"].get(self.db_key, {})

    # ---- Default contributions are zero; override what's relevant -------
    def capex_delta(self, ctx: Dict) -> float:    return 0.0
    def opex_delta_yr(self, ctx: Dict) -> float:  return 0.0
    def mass_delta_kg(self, ctx: Dict) -> float:  return 0.0
    def power_delta_kw(self, ctx: Dict) -> float: return 0.0
    def revenue_yr(self, ctx: Dict, year: int) -> float: return 0.0
    def risk_modifier(self, ctx: Dict) -> None:   pass

    # ---- Convenience descriptor for dashboards --------------------------
    def describe(self, ctx: Dict, mission_yrs: int) -> Dict:
        """Per-mission summary: lifetime revenue, capex, mass, power."""
        rev = sum(self.revenue_yr(ctx, ctx["start_year"] + t)
                  for t in range(mission_yrs))
        return {
            "name":          self.name,
            "enabled":       self.enabled,
            "scale":         self.scale,
            "capex_$M":      self.capex_delta(ctx) / 1e6,
            "opex_$M_yr":    self.opex_delta_yr(ctx) / 1e6,
            "mass_kg":       self.mass_delta_kg(ctx),
            "power_kw":      self.power_delta_kw(ctx),
            "rev_$M_total":  rev / 1e6,
        }
