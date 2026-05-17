"""
Per-trial multi-year cashflow builder.

Layered on top of the V9 cashflow logic, this version also folds in:
  * synergy revenue per year (from enabled SynergyFactors)
  * synergy opex (e.g. servicing visit amortization)
  * ITC tax credit on solar capex (economics.solar_itc_pct)
  * mission-life extension when in-space servicing is enabled
"""

from __future__ import annotations
import numpy as np
from typing import Dict, List

from backend.space_dc.finance import (
    npv, irr, payback_period,
    utilization_ramp, llm_price_at_year,
    depreciation_macrs7, debt_service_schedule, sla_revenue_factor,
)
from backend.space_dc.tech_curves import TECH_CURVES


def build_cashflow(capex: float, opex_yr: float, revenue_max_yr: float,
                   mission_yrs: int, start_year: int, model_n: str,
                   anomaly, db: Dict,
                   it_kw: float, latency_factor: float,
                   carbon_kw: float = 0.0,
                   apply_deflation: bool = True,
                   synergies: List = None,
                   ctx: Dict = None) -> Dict:
    """Build full per-year cashflow trajectory and return NPV/IRR/payback."""
    E = db["economics"]
    base_price = db["llm_models"][model_n]["price_per_1m_tokens"]
    synergies = synergies or []
    ctx = ctx or {}

    # In-space-servicing can extend mission life
    extra_yrs = int(round(ctx.get("life_extension_yrs", 0.0)))
    horizon_yrs = mission_yrs + extra_yrs

    # ---- Capital structure -----------------------------------------------
    debt_principal = capex * E["debt_pct"]
    equity = capex - debt_principal
    debt_pmt = debt_service_schedule(debt_principal, E["debt_rate"],
                                     E["debt_term_yrs"], horizon_yrs)

    # ---- Depreciation schedule ------------------------------------------
    depr = depreciation_macrs7(capex, horizon_yrs)

    # ---- ITC credit on solar capex (one-shot at t=0) --------------------
    itc_credit = ctx.get("solar_capex_for_itc", 0.0) * E.get("solar_itc_pct", 0.0)

    # ---- SLA factor (uniform; conservative) -----------------------------
    sla_factor = sla_revenue_factor(anomaly.total_downtime_h, horizon_yrs,
                                    E["sla_uptime_target"],
                                    E["sla_penalty_per_pp"])

    # ---- Build per-year cashflows ---------------------------------------
    cf = np.zeros(horizon_yrs + 1)
    revenue_yrs = np.zeros(horizon_yrs + 1)
    synergy_rev_yrs = np.zeros(horizon_yrs + 1)
    opex_yrs = np.zeros(horizon_yrs + 1)

    cf[0] = -equity + itc_credit          # equity outlay net of ITC

    for t in range(1, horizon_yrs + 1):
        cal_year = start_year + t - 1
        u = utilization_ramp(t - 1, E["ramp_yrs"],
                             E["utilization_y1"], E["utilization_ss"])
        if apply_deflation:
            price = llm_price_at_year(base_price, cal_year,
                                      TECH_CURVES["llm_price_deflation_yr"])
        else:
            price = base_price
        # Core LLM revenue
        rev = (revenue_max_yr * (price / base_price) * u
               * (1 - anomaly.asset_loss_pct)
               * anomaly.revenue_multiplier
               * sla_factor
               * latency_factor
               * E["orbital_price_premium"])
        revenue_yrs[t] = rev

        # Synergy revenue layered on top (also subject to asset loss + SLA)
        s_rev = sum(s.revenue_yr(ctx, cal_year) for s in synergies)
        s_rev *= ((1 - anomaly.asset_loss_pct) * sla_factor
                  * anomaly.revenue_multiplier)
        synergy_rev_yrs[t] = s_rev

        # Opex: ground ops, downlink, ground station, AI ops uplift,
        # synergy opex, minus carbon credit.
        ai_ops = opex_yr * E.get("ai_ops_uplift_pct", 0.0)
        synergy_opex = sum(s.opex_delta_yr(ctx) for s in synergies)
        opex = (opex_yr + ai_ops + E["ground_station_yr"] + synergy_opex
                - carbon_kw * it_kw)
        opex_yrs[t] = opex

        # EBIT, tax shield from depreciation
        ebit = (rev + s_rev) - opex - depr[t]
        tax = ebit * E["tax_rate"]
        nopat = ebit - tax
        operating_cf = nopat + depr[t] - debt_pmt[t]
        # Anomaly extra cost (geopolitical, cyber, light-pollution) hits mid-mission
        if t == max(1, horizon_yrs // 3):
            operating_cf -= anomaly.extra_cost_usd
        cf[t] = operating_cf

    # Deorbit reserve in final year
    cf[-1] -= capex * E["deorbit_reserve_pct"]

    npv_val = npv(cf, E["wacc"])
    irr_val = irr(cf)
    payback_val = payback_period(cf)

    return {
        "cashflow": cf, "revenue_yrs": revenue_yrs,
        "synergy_rev_yrs": synergy_rev_yrs, "opex_yrs": opex_yrs,
        "depr": depr, "debt_pmt": debt_pmt, "sla_factor": sla_factor,
        "npv": npv_val, "irr": irr_val, "payback_yrs": payback_val,
        "equity": equity, "debt": debt_principal,
        "itc_credit": itc_credit, "horizon_yrs": horizon_yrs,
    }
