"""MMOD / TID shielding stack parameters."""

SHIELDING = {
    "mli_blanket":     {"layers": 20, "kg_per_m2": 0.9, "cost_m2": 1_500},
    "whipple_stuffed": {"kg_per_m2": 4.0, "cost_m2": 5_000,
                        "mmod_stop_pct": 0.97},
    "polyethylene":    {"kg_per_m2": 5.0, "cost_m2": 800,
                        "tid_attenuation": 0.55, "thickness_cm": 5.0},
    "tantalum_spot":   {"kg_per_gpu": 0.35, "cost_kg": 900,
                        "tid_attenuation": 0.40},
    # Vantablack-class anti-reflective coating to satisfy astronomy regs.
    # Mass / cost adder per m^2 of sun-facing surface.
    "dark_coating":    {"kg_per_m2": 0.05, "cost_m2": 600,
                        "albedo_reduction_pct": 0.92},
}
