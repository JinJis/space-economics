"""Two-phase cooling loop + radiator parameters."""

COOLING_LOOP = {
    "fluid_ammonia":   {"kg_per_kw_heat": 0.8,  "cost_kg": 80,    "tox_pct": 0.05},
    "compressor":      {"w_in_per_kw_heat": 60, "kg_per_kw_heat": 1.2,
                        "cost_kw_heat": 8_000,  "mtbf_yr": 8,
                        "mtbf_h": 70_000},
    "evaporator_cold": {"kg_per_kw_heat": 0.4,  "cost_kg": 1_500},
    "condenser":       {"kg_per_kw_heat": 0.6,  "cost_kg": 1_200},
    "accumulator":     {"kg_per_kw_heat": 0.15, "cost_kg":   800},
    "valves_sensors":  {"kg_per_kw_heat": 0.20, "cost_kg":   600,
                        "mtbf_h": 200_000},
    "tubing_titanium": {"kg_per_kw_heat": 0.55, "cost_kg":   400},
    "T_radiator_K_active":  393.15,
    "T_radiator_K_passive": 348.15,
    # Peak factor: GPU bursts (e.g. prefill) push 1.3x average heat
    "peak_factor":          1.30,
    # Cooling redundancy: 2 active loops, only 1 needed
    "redundancy_n_of_k":    (2, 1),
}

RADIATOR = {
    "emissivity": 0.88, "kg_per_m2": 3.2, "cost_kg": 12_000,
    "mmod_shield_pct": 0.18,
}
