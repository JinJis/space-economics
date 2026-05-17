"""Stage 7: collapse the engine outputs into the headline summary dict.

The summary dict is the public surface of `simulate()` consumed by the
CLI dashboard, the FastAPI charting layer, and saved scenario records.
Keys here are part of that contract -- be careful renaming them.
"""

from __future__ import annotations
from typing import Any, Dict, List

import numpy as np

from backend.space_dc.pipeline.sizing import SizingResult
from backend.space_dc.pipeline.structure import BusResult
from backend.space_dc.pipeline.reliability_ops import RbdOpsResult
from backend.space_dc.pipeline.static_costs import CostsResult
from backend.space_dc.pipeline.mc import MCResult


def build_summary(scenario_name: str,
                  target_tps: float, target_tbps: float,
                  model_n: str, orbit_n: str, launcher_n: str,
                  mission_yrs: int, start_year: int, cooling_mode: str,
                  sizing: SizingResult, bus: BusResult,
                  rbd_ops: RbdOpsResult, costs: CostsResult, mc: MCResult,
                  synergies: List) -> Dict[str, Any]:
    df_mc = mc.df_mc
    finite = df_mc[df_mc["tco_per_revenue"] != float("inf")]
    finite_irr = df_mc[df_mc["irr"].notna() & np.isfinite(df_mc["irr"])]

    return {
        "Scenario": scenario_name, "Target_TPS": target_tps,
        "Target_Tbps": target_tbps, "Model": model_n, "Orbit": orbit_n,
        "Launcher": launcher_n, "MissionYrs": mission_yrs,
        "StartYear": start_year, "CoolingMode": cooling_mode,

        "Total_GPUs":          sizing.compute.detail["total_gpus"],
        "Nodes":               sizing.compute.detail["nodes"],

        "Mass_Compute_kg":     sizing.compute.mass_kg,
        "Mass_Comm_kg":        sizing.comm.mass_kg,
        "Mass_Cooling_kg":     sizing.cooling.mass_kg,
        "Mass_Power_kg":       sizing.power.mass_kg,
        "Mass_Shielding_kg":   sizing.shielding.mass_kg,
        "Mass_ADCS_Avi_kg":    sizing.aac.mass_kg,
        "Mass_Structure_kg":   bus.structure.mass_kg,
        "Mass_Propulsion_kg":  bus.propulsion.mass_kg,
        "Mass_ThermalCyc_kg":  sizing.thcyc.mass_kg,
        "Mass_AtomicOx_kg":    sizing.atox.mass_kg,
        "Mass_Deploy_kg":      sizing.deploy.mass_kg,
        "Mass_BusSavings_kg":  -bus.bus_mass_savings_kg,
        "Mass_CustomExtras_kg": sizing.extra_subsys_mass_kg,
        "Mass_Total_Wet_kg":   bus.total_wet_kg,

        "Power_IT_kW":         (sizing.compute.power_w
                                + sizing.extra_compute_power_w) / 1000,
        "Power_Comm_kW":       sizing.comm.power_w / 1000,
        "Power_Compressor_kW": sizing.cooling.power_w / 1000,
        "Power_Solar_EOL_kW":  sizing.power.detail["solar_raw_eol_w"] / 1000,
        "Solar_Area_m2":       sizing.power.detail["solar_area_m2"],
        "Radiator_Area_m2":    sizing.cooling.detail["radiator"]["area_m2"],
        "Drag_Force_mN":       bus.drag_force_n * 1000,
        "Propellant_kg":       bus.propulsion.detail["propellant_kg"],

        "PUE":                rbd_ops.pue,
        "Sys_Availability":   rbd_ops.a_sys,
        "Latency_Factor":     rbd_ops.latency_factor,
        "Ground_Util":        rbd_ops.gateway["ground_utilization"],

        "ThermalCyc_Ratio":      sizing.thcyc.detail["usage_ratio"],
        "AtomicOx_Above_Thresh": sizing.atox.detail["above_threshold"],

        "Cost_HW_$M":        costs.hw_cost_usd / 1e6,
        "Cost_Launch_$M":    costs.launch_cost_usd / 1e6,
        "Cost_Insurance_$M": costs.insurance_cost_usd / 1e6,
        "Cost_Ops_$M":       costs.opex_total_usd / 1e6,
        "Cost_NRE_$M":       costs.nre_cost_usd / 1e6,
        "Synergy_Capex_$M":  costs.synergy_capex_usd / 1e6,
        "Capex_$M":          costs.deterministic_capex / 1e6,

        "Revenue_Max_$M":    mc.revenue_yr_max * mission_yrs / 1e6,
        "Synergy_Rev_P50_$M":(df_mc["synergy_revenue"].quantile(0.50)
                              if "synergy_revenue" in df_mc else 0) / 1e6,
        "TCO_P50_$M":        df_mc["tco"].quantile(0.50) / 1e6,
        "TCO_P90_$M":        df_mc["tco"].quantile(0.90) / 1e6,
        "Revenue_P50_$M":    df_mc["revenue"].quantile(0.50) / 1e6,
        "Revenue_P10_$M":    df_mc["revenue"].quantile(0.10) / 1e6,
        "Profit_Mean_$M":    df_mc["profit"].mean() / 1e6,
        "Profit_P10_$M":     df_mc["profit"].quantile(0.10) / 1e6,
        "NPV_Mean_$M":       df_mc["npv"].mean() / 1e6,
        "NPV_P50_$M":        df_mc["npv"].quantile(0.50) / 1e6,
        "NPV_P10_$M":        df_mc["npv"].quantile(0.10) / 1e6,
        "IRR_Mean":          (finite_irr["irr"].mean() if not finite_irr.empty
                              else float("nan")),
        "IRR_P50":           (finite_irr["irr"].quantile(0.50)
                              if not finite_irr.empty else float("nan")),
        "Payback_Mean_yrs":  df_mc[df_mc["payback_yrs"]
                                   != float("inf")]["payback_yrs"].mean(),
        "P_Profitable":      (df_mc["profit"] > 0).mean(),
        "P_NPV_Positive":    (df_mc["npv"] > 0).mean(),
        "P_Total_Loss":      (df_mc["launch_failed"].mean()
                              + ((df_mc["asset_loss_pct"] > 0.5)
                                 & ~df_mc["launch_failed"]).mean()),
        "TCO_per_$1_Rev_P50": (finite["tco_per_revenue"].quantile(0.50)
                               if not finite.empty else float("inf")),
        "Anomaly_Downtime_Mean_h": df_mc["downtime_h"].mean(),
        "Avg_Asset_Loss_pct":      df_mc["asset_loss_pct"].mean() * 100,

        "Terrestrial_TCO_$M":      mc.bench["tco_5yr_$M"],
        "Terrestrial_$_per_Mtok":  mc.bench["cost_per_m_token"],
        "Orbital_$_per_Mtok_P50":  mc.orbital_cost_per_m_token,

        "Synergies_Enabled":  ", ".join(s.name for s in synergies
                                        if s.enabled) or "(none)",
    }
