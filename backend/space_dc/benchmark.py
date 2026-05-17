"""Terrestrial LCOE reference for $/M-token comparison."""

from __future__ import annotations
import math


def terrestrial_lcoe(it_kw: float, target_tps: float, model_n: str,
                     db, years: int = 5) -> dict:
    """Reference $/M-token for a comparable terrestrial AI data center."""
    M = db["llm_models"][model_n]
    G = db["it_components"]["gpu_b200"]
    bytes_per_tok = M["params_b"] * M["bytes_per_param"]
    bw_bound  = (target_tps * bytes_per_tok * 1e9) / (G["mem_bw_tbps"] * 1e12)
    flop_bound= (target_tps * M["flops_per_token"]) / (G["tflops_fp8"]*1e12*G["mfu"])
    n_gpu = max(math.ceil(bw_bound), math.ceil(flop_bound))

    gpu_capex = n_gpu * G["price"]
    facility_capex_per_mw = 8_000_000
    pue = 1.25
    facility_kw = it_kw * pue
    facility_capex = (facility_kw / 1000) * facility_capex_per_mw

    capex_total = gpu_capex + facility_capex
    annual_om = capex_total * 0.04
    energy_per_yr_kwh = facility_kw * 8760 * 0.85
    power_cost_yr = energy_per_yr_kwh * 0.10       # $/kWh
    opex_yr = annual_om + power_cost_yr

    base_price = M["price_per_1m_tokens"]
    tokens_per_yr = target_tps * 60 * 60 * 24 * 365 * 0.85
    rev_yr = tokens_per_yr / 1_000_000 * base_price

    tco_5yr = capex_total + opex_yr * years
    rev_5yr = rev_yr * years

    total_tokens_5yr = tokens_per_yr * years
    cost_per_m_token = (tco_5yr / (total_tokens_5yr / 1_000_000)
                        if total_tokens_5yr > 0 else float("inf"))
    return {
        "n_gpu": n_gpu, "capex_$M": capex_total / 1e6,
        "opex_yr_$M": opex_yr / 1e6, "tco_5yr_$M": tco_5yr / 1e6,
        "rev_5yr_$M": rev_5yr / 1e6, "cost_per_m_token": cost_per_m_token,
        "facility_kw": facility_kw, "pue": pue,
    }
