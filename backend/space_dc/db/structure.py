"""Primary / secondary structure and deployable mechanisms."""

STRUCTURE = {
    "alli_primary":    {"mass_pct_dry": 0.12, "cost_kg":   200},
    "cfrp_secondary":  {"mass_pct_dry": 0.05, "cost_kg":   600},
    "ti_brackets":     {"mass_pct_dry": 0.02, "cost_kg":   350},
    "fasteners_misc":  {"mass_pct_dry": 0.015,"cost_kg":   200},
    "mechanism_deploy":{"unit_kg": 25, "unit_cost": 250_000},
    # Deployable booms for solar / radiator wings (kg per m^2 deployed)
    "deployable_boom": {"kg_per_m2_deployed": 0.18, "cost_kg": 1_500,
                        "deploy_fail_p": 0.01},
}
