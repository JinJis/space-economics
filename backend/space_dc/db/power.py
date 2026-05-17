"""Electrical power subsystem (EPS) parameters."""

POWER_CHAIN = {
    "solar_gaas_3j": {"efficiency": 0.32, "kg_per_m2": 2.8,
                      "cost_m2": 65_000, "deg_yr": 0.025,
                      # Derived: 1361 * 0.32 / 2.8 = 156 W/kg BoL
                      "w_per_kg_bol": 156.0},
    "mppt":          {"eff": 0.97, "kg_per_kw": 0.4, "cost_kw": 2_000,
                      "mtbf_h": 400_000},
    "dcdc_high_v":   {"eff": 0.96, "kg_per_kw": 0.8, "cost_kw": 1_500,
                      "mtbf_h": 350_000},
    "pmad_overhead": {"eff": 0.93, "mtbf_h": 600_000},
    "battery_li":    {"wh_per_kg": 260, "bms_overhead_pct": 0.18,
                      "dod_limit": 0.45, "cost_kwh": 3_500,
                      "cycles_to_80pct": 4_000, "cycles_to_50pct": 8_000,
                      "mtbf_h": 250_000},
    "harness_al":    {"kg_per_kw_15m": 5.5, "cost_kg": 120},
}
