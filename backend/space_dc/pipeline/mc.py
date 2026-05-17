"""Stage 6: Monte Carlo loop + per-trial multi-year cashflow.

Runs the anomaly engine `mc_trials` times.  For each non-launch-failure
trial it builds a full-horizon cashflow (capex, deflated revenue,
synergy revenue, anomaly cost, salvage) and computes per-trial NPV /
IRR / payback.

The synergy roster gets a chance to push obsolescence-mitigation and
life-extension into the shared MC context BEFORE the anomaly draws so
the engine can see those modifiers.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from backend.space_dc.monte_carlo import monte_carlo
from backend.space_dc.cashflow import build_cashflow
from backend.space_dc.benchmark import terrestrial_lcoe
from backend.space_dc.finance import npv

from backend.space_dc.pipeline.sizing import SizingResult
from backend.space_dc.pipeline.structure import BusResult
from backend.space_dc.pipeline.static_costs import CostsResult


@dataclass
class MCResult:
    df_mc:                pd.DataFrame
    cashflow_matrix:      np.ndarray
    outcomes:             List
    horizon_yrs:          int
    revenue_yr_max:       float
    it_kw:                float
    syn_ctx:              Dict[str, Any]
    bench:                Dict[str, Any]
    orbital_p50_tco:      float
    orbital_cost_per_m_token: float


def run_mc_and_cashflow(sizing: SizingResult, bus: BusResult,
                        costs: CostsResult,
                        db: Dict[str, Any],
                        model_n: str, orbit_n: str, launcher_n: str,
                        target_tps: float, target_tbps: float,
                        mission_yrs: int, mc_trials: int, seed: int,
                        start_year: int, apply_deflation: bool,
                        latency_factor: float,
                        synergies: List,
                        extra_risks: Optional[List]) -> MCResult:
    E = db["economics"]

    # Carbon credit revenue tracked through cashflow (not used directly here).
    it_kw = (sizing.compute.power_w + sizing.extra_compute_power_w) / 1000

    mc_spec: Dict[str, Any] = {
        "mission_yrs":      mission_yrs,
        "deployed_area_m2": sizing.solar_area_m2 + sizing.rad_area_m2,
        "total_gpus":       sizing.compute.detail["total_gpus"],
        "total_ram_gb":     sizing.compute.detail["items"]["ecc_dimm_64gb"] * 64,
        "orbit_n":          orbit_n,
        "launcher_n":       launcher_n,
        "capex_proxy_usd":  costs.deterministic_capex,
    }

    syn_ctx = dict(costs.syn_ctx_proto)
    syn_ctx.update(mc_spec)
    syn_ctx["start_year"] = start_year
    syn_ctx["solar_capex_for_itc"] = sizing.power.detail["solar_cost"]
    for s in synergies:
        s.risk_modifier(syn_ctx)
    mc_spec["obsolescence_mitigation_pct"] = syn_ctx.get(
        "obsolescence_mitigation_pct", 0.0)

    outcomes = monte_carlo(mc_spec, db=db, trials=mc_trials, seed=seed,
                           extra_risks=extra_risks)

    tokens_per_yr_max = target_tps * 60 * 60 * 24 * 365
    revenue_yr_max = (tokens_per_yr_max / 1_000_000
                      * db["llm_models"][model_n]["price_per_1m_tokens"])
    syn_ctx["base_revenue_yr_max"] = revenue_yr_max
    syn_ctx["mission_yrs"] = mission_yrs

    horizon_yrs = mission_yrs + int(round(syn_ctx.get("life_extension_yrs", 0)))
    cashflow_matrix = np.zeros((len(outcomes), horizon_yrs + 1))
    trial_rows: List[Dict[str, Any]] = []

    for k, o in enumerate(outcomes):
        if o.launch_failed:
            cf = np.zeros(horizon_yrs + 1)
            cf[0] = -(costs.deterministic_capex - costs.launch_cost_usd) \
                    * (1 - E["insurance_pct"])
            cashflow_matrix[k] = cf
            trial_rows.append({
                "trial": o.trial, "launch_failed": True,
                "downtime_h": o.total_downtime_h,
                "asset_loss_pct": 1.0,
                "revenue":         0.0,
                "synergy_revenue": 0.0,
                "tco":             costs.deterministic_capex,
                "profit":         -costs.deterministic_capex,
                "npv":             npv(cf, E["wacc"]),
                "irr":             float("nan"),
                "payback_yrs":     float("inf"),
                "tco_per_revenue": float("inf"),
            })
            continue

        cfd = build_cashflow(
            capex=costs.deterministic_capex, opex_yr=costs.opex_yr_usd,
            revenue_max_yr=revenue_yr_max,
            mission_yrs=mission_yrs, start_year=start_year,
            model_n=model_n, anomaly=o, db=db,
            it_kw=it_kw, latency_factor=latency_factor,
            carbon_kw=E["carbon_credit_kw"],
            apply_deflation=apply_deflation,
            synergies=synergies, ctx=syn_ctx,
        )
        cashflow_matrix[k] = cfd["cashflow"]
        revenue_total = cfd["revenue_yrs"].sum()
        synergy_total = cfd["synergy_rev_yrs"].sum()
        replacement_cost = (sizing.compute.cost_usd + sizing.comm.cost_usd) \
                           * o.asset_loss_pct
        tco_realized = (costs.deterministic_capex + costs.opex_yr_usd * mission_yrs
                        + replacement_cost + o.extra_cost_usd)
        profit = revenue_total + synergy_total - tco_realized

        trial_rows.append({
            "trial": o.trial, "launch_failed": False,
            "downtime_h":      o.total_downtime_h,
            "asset_loss_pct":  o.asset_loss_pct,
            "revenue":         revenue_total,
            "synergy_revenue": synergy_total,
            "tco":             tco_realized,
            "profit":          profit,
            "npv":             cfd["npv"],
            "irr":             cfd["irr"],
            "payback_yrs":     cfd["payback_yrs"],
            "tco_per_revenue": (tco_realized / (revenue_total + synergy_total))
                               if (revenue_total + synergy_total) > 0
                               else float("inf"),
        })

    df_mc = pd.DataFrame(trial_rows)

    bench = terrestrial_lcoe(it_kw, target_tps, model_n, db, years=mission_yrs)
    orbital_total_tokens = (target_tps * 60 * 60 * 24 * 365 * mission_yrs
                            * E["utilization_ss"])
    orbital_p50_tco = df_mc["tco"].quantile(0.50)
    orbital_cost_per_m_token = ((orbital_p50_tco
                                 / (orbital_total_tokens / 1_000_000))
                                if orbital_total_tokens > 0 else float("inf"))

    return MCResult(
        df_mc=df_mc, cashflow_matrix=cashflow_matrix, outcomes=outcomes,
        horizon_yrs=horizon_yrs, revenue_yr_max=revenue_yr_max, it_kw=it_kw,
        syn_ctx=syn_ctx, bench=bench,
        orbital_p50_tco=orbital_p50_tco,
        orbital_cost_per_m_token=orbital_cost_per_m_token,
    )
