"""
Time-indexed technology projections + curve interpolation helpers.

Anchors are deliberately optimistic-but-plausible roadmaps drawn from
public guidance (SpaceX Starship, NVIDIA roadmap, NREL solar, DOE battery,
silicon photonics demos).  Tornado the assumption to test robustness.
"""

from typing import Dict

from backend.space_dc.db import DB
from backend.space_dc.physics import PHYSICS

TECH_CURVES: Dict[str, Dict] = {
    # Effective $/kg to LEO for full-stack rideshare equivalent (Starship-class)
    "launch_cost_kg": {
        2024: 1500, 2026: 200, 2028: 100, 2030: 60, 2032: 35, 2035: 20,
    },
    # GPU compute density (FP8 TFLOPS per watt) -- doubling ~every 2 yrs
    "gpu_tflops_per_w": {
        2024: 6.0, 2026: 9.0, 2028: 16.0, 2030: 28.0, 2032: 50.0, 2035: 100.0,
    },
    # GPU $/TFLOPS (cost decline per Wright's law, ~15% per doubling)
    "gpu_usd_per_tflops": {
        2024: 6.0, 2026: 4.4, 2028: 3.2, 2030: 2.3, 2032: 1.7, 2035: 1.0,
    },
    # Solar specific power (W/kg, BoL @ 1AU)
    "solar_w_per_kg": {
        2024: 152, 2026: 175, 2028: 220, 2030: 280, 2032: 340, 2035: 420,
    },
    # Battery specific energy (Wh/kg, cell level)
    "battery_wh_per_kg": {
        2024: 260, 2026: 320, 2028: 400, 2030: 480, 2032: 560, 2035: 650,
    },
    # Optical ISL $/Tbps (silicon photonics scaling)
    "optical_usd_per_tbps": {
        2024: 600_000, 2026: 500_000, 2028: 380_000,
        2030: 280_000, 2032: 200_000, 2035: 120_000,
    },
    # LLM blended retail token price multiplier vs. 2026 baseline.
    "llm_price_multiplier": {
        2024: 3.0, 2026: 1.0, 2028: 0.42, 2030: 0.18, 2032: 0.075, 2035: 0.020,
    },
    # Annual deflation rate for tail-extrapolation: P(t+1) = P(t) * (1 - rate)
    "llm_price_deflation_yr": 0.35,
    # Wright's law learning rate (volume-driven cost reduction per doubling)
    "wright_learning_pct": 0.15,
    # Direct-to-cell subscriber growth (B units, global) -- AST + Starlink + Apple etc.
    "d2c_subscribers_b": {
        2026: 0.05, 2028: 0.30, 2030: 0.80, 2032: 1.50, 2035: 2.50,
    },
    # Earth-observation imagery volume (PB/day across major commercial fleets)
    "eo_imagery_pb_day": {
        2026: 0.5, 2028: 1.5, 2030: 3.5, 2032: 7.0, 2035: 15.0,
    },
}


def interp_tech(curve_name: str, year: float) -> float:
    """Linear interpolation between technology-curve anchor years."""
    curve = TECH_CURVES[curve_name]
    if not isinstance(curve, dict):
        return float(curve)
    years_sorted = sorted(curve.keys())
    if year <= years_sorted[0]:
        return curve[years_sorted[0]]
    if year >= years_sorted[-1]:
        return curve[years_sorted[-1]]
    for i in range(len(years_sorted) - 1):
        y0, y1 = years_sorted[i], years_sorted[i + 1]
        if y0 <= year <= y1:
            v0, v1 = curve[y0], curve[y1]
            return v0 + (v1 - v0) * (year - y0) / (y1 - y0)
    return curve[years_sorted[-1]]


def apply_tech_year(start_year: int) -> Dict:
    """Build a per-component override dict reflecting `start_year` tech state.

    Returns a dict that callers splice into the working DB before sizing
    a scenario.  Does NOT mutate the global DB."""
    overrides: Dict[str, Dict] = {}

    # ---- Launchers --------------------------------------------------------
    base_cost = TECH_CURVES["launch_cost_kg"][2026]
    cur_cost = interp_tech("launch_cost_kg", start_year)
    starship_factor = cur_cost / base_cost
    overrides["launchers"] = {}
    for name, spec in DB["launchers"].items():
        if name == "starship":
            new_cost = cur_cost
        else:
            new_cost = spec["cost_kg"] * (0.5 + 0.5 * starship_factor)
        overrides["launchers"][name] = {**spec, "cost_kg": new_cost}

    # ---- GPU compute ------------------------------------------------------
    base_tflops = 9000.0
    base_tdp = 1000.0
    tflops_w_2026 = TECH_CURVES["gpu_tflops_per_w"][2026]
    tflops_w_now = interp_tech("gpu_tflops_per_w", start_year)
    eff_factor = tflops_w_now / tflops_w_2026
    usd_per_tflops_now = interp_tech("gpu_usd_per_tflops", start_year)
    new_tflops = base_tflops * eff_factor
    new_price = new_tflops * usd_per_tflops_now
    overrides["it_components"] = {
        "gpu_b200": {**DB["it_components"]["gpu_b200"],
                     "tflops_fp8": new_tflops,
                     "tdp_w": base_tdp,
                     "price": new_price,
                     "mem_bw_tbps": DB["it_components"]["gpu_b200"]["mem_bw_tbps"]
                                    * (eff_factor ** 0.5)}
    }

    # ---- Solar + battery --------------------------------------------------
    sol_w_kg_now = interp_tech("solar_w_per_kg", start_year)
    pc = DB["power_chain"]["solar_gaas_3j"]
    base_w_per_m2 = PHYSICS["solar_const"] * pc["efficiency"]
    new_kg_m2 = base_w_per_m2 / sol_w_kg_now
    overrides["power_chain"] = {
        "solar_gaas_3j": {**pc, "kg_per_m2": new_kg_m2,
                          "w_per_kg_bol": sol_w_kg_now},
        "battery_li":    {**DB["power_chain"]["battery_li"],
                          "wh_per_kg": interp_tech("battery_wh_per_kg",
                                                   start_year)},
    }

    # ---- Optical ISL ------------------------------------------------------
    opt = DB["comm"]["optical_isl"]
    overrides["comm"] = {
        "optical_isl": {**opt,
                        "cost_per_tbps":
                        interp_tech("optical_usd_per_tbps", start_year)},
        "rf_xband_bkup": DB["comm"]["rf_xband_bkup"],
    }

    return overrides


def merge_db_overrides(overrides: Dict, base_db: Dict | None = None) -> Dict:
    """Return a new DB dict with overrides applied (deep merge, 2 levels)."""
    base = base_db if base_db is not None else DB
    new_db = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    for section, sec_over in overrides.items():
        if section not in new_db:
            new_db[section] = sec_over
            continue
        for key, val in sec_over.items():
            new_db[section][key] = val
    return new_db
