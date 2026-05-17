"""Stage 5: deterministic capex / opex / NRE roll-up + synergy capex deltas.

Produces the CostsResult feeding both the Monte Carlo loop (capex_proxy)
and the summary report.  Variable cashflow (revenue, anomaly cost,
synergy revenue) lives in the MC stage, not here.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List

from backend.space_dc.pipeline.sizing import SizingResult
from backend.space_dc.pipeline.structure import BusResult


@dataclass
class CostsResult:
    hw_cost_usd:           float
    launch_cost_usd:       float
    insurance_cost_usd:    float
    opex_yr_usd:           float
    opex_total_usd:        float
    nre_cost_usd:          float
    synergy_capex_usd:     float
    deterministic_capex:   float
    syn_ctx_proto:         Dict[str, Any]


def compute_static_costs(sizing: SizingResult,
                         bus: BusResult,
                         db: Dict[str, Any],
                         orbit_n: str,
                         launcher_n: str,
                         target_tbps: float,
                         mission_yrs: int,
                         synergies: List) -> CostsResult:
    O = db["orbits"][orbit_n]
    L = db["launchers"][launcher_n]
    E = db["economics"]

    hw_cost = (sizing.compute.cost_usd + sizing.comm.cost_usd
               + sizing.cooling.cost_usd + sizing.power.cost_usd
               + sizing.shielding.cost_usd + sizing.aac.cost_usd
               + bus.structure.cost_usd + bus.propulsion.cost_usd
               + sizing.thcyc.cost_usd + sizing.atox.cost_usd
               + sizing.deploy.cost_usd + sizing.extra_subsys_cost_usd)
    launch_cost   = bus.total_wet_kg * L["cost_kg"] * O["launch_penalty"]
    insurance     = (hw_cost + launch_cost) * E["insurance_pct"]
    opex_yr       = E["ground_ops_yr"] + E["downlink_tbps_yr"] * target_tbps
    opex_total    = opex_yr * mission_yrs
    nre_cost      = (E["nre_cost_fixed"] + E["regulatory_filing"]
                     + E["ground_station_setup"])

    syn_ctx_proto = {
        "bus_capex_proxy_usd":   hw_cost,
        "bus_dry_mass_proxy_kg": bus.payload_dry_kg,
        "solar_mass_proxy_kg":   sizing.power.detail["solar_mass_kg"],
    }
    synergy_capex = sum(s.capex_delta(syn_ctx_proto) for s in synergies)

    deterministic_capex = nre_cost + hw_cost + launch_cost + insurance + synergy_capex

    return CostsResult(
        hw_cost_usd=hw_cost,
        launch_cost_usd=launch_cost,
        insurance_cost_usd=insurance,
        opex_yr_usd=opex_yr,
        opex_total_usd=opex_total,
        nre_cost_usd=nre_cost,
        synergy_capex_usd=synergy_capex,
        deterministic_capex=deterministic_capex,
        syn_ctx_proto=syn_ctx_proto,
    )
