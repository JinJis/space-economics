"""
Sandboxed runtime for user-defined factors / risks / synergies.

Each spec persists in SQLite as JSON: a dict of named formulas (strings).
At simulate time we instantiate concrete classes whose methods evaluate
those strings via asteval.Interpreter against a context dict that holds
known engine variables (compute_mass_kg, target_tps, etc.).

Available context variables documented in CONTEXT_VARS.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

import numpy as np
from asteval import Interpreter

from backend.space_dc.factors.base import Factor, SubsystemReport
from backend.space_dc.risks.base import RiskFactor, RiskOutcome
from backend.space_dc.synergies.base import SynergyFactor


# Variables exposed in formulas.  This is the contract advertised to users.
CONTEXT_VARS: Dict[str, str] = {
    # ---- scenario inputs ----
    "target_tps":          "tokens / second target",
    "target_tbps":         "comm bandwidth target (Tb/s)",
    "mission_yrs":         "mission duration (years)",
    "start_year":          "calendar launch year",
    "year":                "current calendar year (in revenue formulas)",
    "n_satellites":        "constellation size",

    # ---- engineering rollups (factor formulas) ----
    "compute_mass_kg":     "compute subsystem mass (kg)",
    "compute_power_w":     "compute subsystem power (W)",
    "total_gpus":          "total GPUs deployed",
    "solar_area_m2":       "deployed solar area (m^2)",
    "rad_area_m2":         "radiator area (m^2)",
    "deployed_area_m2":    "solar + radiator area (m^2)",
    "payload_dry_mass_kg": "payload dry mass (kg)",
    "altitude_km":         "orbit altitude (km)",
    "thermal_cycles":      "lifetime thermal cycles",

    # ---- finance proxies ----
    "capex_proxy_usd":     "deterministic capex estimate (USD)",
    "base_revenue_yr_max": "max annual revenue at full price (USD)",
    "bus_capex_proxy_usd": "bus-share capex proxy (USD)",
}


def _interp() -> Interpreter:
    """asteval interpreter with math + np helpers, no I/O, no exec."""
    a = Interpreter(minimal=True, with_listcomp=True, with_setcomp=False,
                    with_dictcomp=False, with_assign=False)
    # Whitelist a few math helpers
    for name in ("pi", "e", "sqrt", "log", "log10", "exp",
                 "sin", "cos", "tan", "floor", "ceil", "fabs",
                 "pow", "min", "max"):
        if hasattr(math, name):
            a.symtable[name] = getattr(math, name)
    a.symtable["np"] = np
    a.symtable["abs"] = abs
    a.symtable["round"] = round
    return a


def _eval(formula: Optional[str], ctx: Dict[str, Any],
          default: float = 0.0) -> float:
    if formula is None or str(formula).strip() == "":
        return default
    a = _interp()
    a.symtable.update(ctx)
    try:
        v = a(formula)
    except Exception as e:           # pragma: no cover -- defensive
        raise ValueError(f"Formula error: {e!r} in {formula!r}")
    if a.error:
        msg = "; ".join(err.get_error()[1] for err in a.error)
        raise ValueError(f"Formula error: {msg} in {formula!r}")
    if v is None or (isinstance(v, float) and (math.isnan(v))):
        return default
    return float(v)


def validate_formula(formula: str, context_keys: List[str]) -> Dict[str, Any]:
    """Lightweight syntax / variable check used by the UI."""
    ctx = {k: 1.0 for k in context_keys}
    try:
        v = _eval(formula, ctx)
        return {"ok": True, "value_at_ones": v}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ---- Custom subsystem Factor -------------------------------------------
class _CustomFactorClass(Factor):
    def __init__(self, db, name, spec):
        self.db = db
        self.name = name
        self.spec = spec

    def compute(self, **kwargs) -> SubsystemReport:
        ctx = dict(kwargs)
        # Add passthrough engine values when present
        ctx.setdefault("year", kwargs.get("start_year", 2026))
        mass = _eval(self.spec.get("mass_kg_formula"), ctx)
        cost = _eval(self.spec.get("cost_usd_formula"), ctx)
        power = _eval(self.spec.get("power_w_formula"), ctx)
        return SubsystemReport(self.name, mass_kg=mass, power_w=power,
                               cost_usd=cost,
                               detail={"custom": True, "spec": self.spec})


# ---- Custom Risk -------------------------------------------------------
class _CustomRiskClass(RiskFactor):
    def __init__(self, db, name, spec):
        super().__init__(db)
        self.name = name
        self.spec = spec

    def sample(self, rng, ctx) -> RiskOutcome:
        c = dict(ctx)
        c.setdefault("year", c.get("start_year", 2026))
        events_per_yr = _eval(self.spec.get("events_per_yr_formula"), c)
        n = int(rng.poisson(events_per_yr * c.get("mission_yrs", 1)))
        if n == 0:
            return RiskOutcome(self.name, fields={f"{self.name}_events": 0})
        per_event_h    = _eval(self.spec.get("downtime_hours_per_event_formula"), c)
        per_event_loss = _eval(self.spec.get("asset_loss_per_event_formula"), c)
        per_event_cost = _eval(self.spec.get("extra_cost_per_event_formula"), c)
        per_event_rev  = _eval(self.spec.get("revenue_mult_per_event_formula"), c,
                               default=1.0)
        downtime = n * per_event_h
        loss = min(1.0, n * per_event_loss)
        cost = n * per_event_cost
        # Compound revenue multiplier per event (clipped)
        rev_mult = max(0.0, min(2.0, per_event_rev)) ** n
        return RiskOutcome(
            name=self.name,
            downtime_h=float(downtime),
            asset_loss_pct=float(loss),
            extra_cost_usd=float(cost),
            revenue_mult=float(rev_mult),
            fields={
                f"{self.name}_events": n,
                f"{self.name}_downtime_h": float(downtime),
                f"{self.name}_extra_cost": float(cost),
            })


# ---- Custom Synergy ----------------------------------------------------
class _CustomSynergyClass(SynergyFactor):
    def __init__(self, db, name, spec, scale=1.0, enabled=True):
        self.db = db
        self.name = name
        self.spec = spec
        self.params = {}
        self.scale = scale
        self.enabled = enabled
        self.db_key = f"_custom_{name}"

    def capex_delta(self, ctx):
        if not self.enabled: return 0.0
        return _eval(self.spec.get("capex_delta_formula"), ctx) * self.scale

    def opex_delta_yr(self, ctx):
        if not self.enabled: return 0.0
        return _eval(self.spec.get("opex_delta_yr_formula"), ctx) * self.scale

    def mass_delta_kg(self, ctx):
        if not self.enabled: return 0.0
        return _eval(self.spec.get("mass_kg_formula"), ctx) * self.scale

    def power_delta_kw(self, ctx):
        if not self.enabled: return 0.0
        return _eval(self.spec.get("power_w_formula"), ctx) * self.scale / 1000.0

    def revenue_yr(self, ctx, year):
        if not self.enabled: return 0.0
        c = dict(ctx); c["year"] = year
        return _eval(self.spec.get("revenue_yr_formula"), c) * self.scale


def build_custom_runtime(db: Dict[str, Any],
                         specs: List[Dict[str, Any]]) -> Dict[str, List]:
    """Instantiate (factor, risk, synergy) classes from a list of stored specs.

    Returns dict with three lists (factors / risks / synergies) ready for
    splicing into the simulator call."""
    factors, risks, synergies = [], [], []
    for s in specs:
        kind = s["kind"]
        name = s["name"]
        spec = s["spec"]
        if kind == "factor":
            factors.append(_CustomFactorClass(db, name, spec))
        elif kind == "risk":
            risks.append(_CustomRiskClass(db, name, spec))
        elif kind == "synergy":
            synergies.append(_CustomSynergyClass(db, name, spec,
                                                  scale=1.0, enabled=True))
    return {"factors": factors, "risks": risks, "synergies": synergies}
