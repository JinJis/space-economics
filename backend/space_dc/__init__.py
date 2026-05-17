"""
backend.space_dc -- modular orbital LLM data-center simulation engine.

Subpackages:

    physics         physical constants
    tech_curves     time-indexed technology projections
    db              engineering database (per-domain modules)
    factors         engineering subsystem sizing classes
    risks           Monte Carlo risk factor classes
    synergies       cross-industry partnership revenue classes
    ops             operational metrics (PUE, gateway, latency)
    reliability     reliability block diagram
    monte_carlo     anomaly engine that aggregates risk factors
    finance         NPV / IRR / payback / depreciation
    cashflow        per-trial multi-year cashflow builder
    benchmark       terrestrial LCOE reference
    pipeline        per-stage helpers used by simulator.simulate()
    simulator       end-to-end simulate() orchestration
    sensitivity     tornado + 2-D break-even surface
    trajectory      multi-year tech-curve sweep
    scenarios       preset scenario suite

The CLI matplotlib dashboard lives in `backend.cli.dashboard` -- it is
a renderer, not engine code.

Numbers are order-of-magnitude defensible (commercial datasheets, NASA
debris flux models, public SpaceX/Maxar disclosures, EIA LCOE reports).
They are intended for trade-space exploration, not flight design.
"""

from backend.space_dc.physics import PHYSICS
from backend.space_dc.tech_curves import (
    TECH_CURVES, interp_tech, apply_tech_year, merge_db_overrides,
)
from backend.space_dc.db import DB
from backend.space_dc.simulator import simulate
from backend.space_dc.scenarios import run_all_scenarios

__all__ = [
    "PHYSICS", "TECH_CURVES", "interp_tech",
    "apply_tech_year", "merge_db_overrides",
    "DB", "simulate", "run_all_scenarios",
]
