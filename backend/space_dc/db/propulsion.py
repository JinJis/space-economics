"""Hall-effect electric propulsion + propellant tank parameters."""

PROPULSION = {
    "hall_thruster":   {"isp_s": 1500, "dry_mass_kg": 18, "cost": 2_200_000,
                        "qty": 4, "mtbf_h": 30_000},
    "propellant_tank": {"kg_per_kg_prop": 0.15, "cost_kg": 5_000},
    "xenon_cost_kg":   1200,
    # Refueling-port adapter (Astroscale / Orbit Fab compatible) -- enables
    # in-space servicing synergy.  Adds dry mass; pays back via mission life
    # extension or tech-refresh modular swap.
    "refuel_port":     {"kg": 14, "cost": 1_200_000, "mtbf_h": 800_000},
}
