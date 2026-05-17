"""Stochastic anomaly / chaotic-event parameters used by the risk classes."""

ANOMALIES = {
    "mmod": {
        "severity_pmf": [0.85, 0.12, 0.025, 0.005],
        "severity_loss":[0.0,  0.02, 0.15,  1.00],
        "severity_down":[0.0,  4.0,  72.0,  -1],
    },
    "seu": {
        "rate_per_gbit_day":      1.2e-3,
        "ecc_correction_pct":     0.999,
        "uncorrected_recompute_s": 30,
    },
    "spe": {
        "events_per_yr":     0.18,
        "outage_hours_mean": 36,
        "tid_extra_krad":    1.5,
    },
    "battery_shock": {
        "events_per_yr":  0.4,
        "soh_loss_pct":   0.015,
    },
    "comm_outage": {
        "events_per_yr":     12,
        "outage_hours_mean": 1.5,
    },
    "gpu_random_failure": {
        "annual_attrition_pct": 0.012,
    },
    # Geopolitical / export-control freeze (ITAR violation, GPU ban, spectrum
    # revocation) -- forces partial-year revenue stall + compliance cost.
    "geopolitical": {
        "events_per_yr":          0.05,
        "stall_months_mean":      4.0,
        "compliance_cost_usd":    25_000_000,
    },
    # Kessler-style discrete jump in MMOD flux affecting the orbit shell.
    "kessler_cascade": {
        "events_per_yr":          0.005,
        "flux_multiplier":        4.0,
        "cam_multiplier":         3.0,
    },
    # Cyber attack on payload / ground control: downtime + SLA breach.
    "cyber_attack": {
        "events_per_yr":          0.15,
        "outage_hours_mean":      48,
        "remediation_cost_usd":   3_000_000,
        "reputation_revenue_pct": 0.02,
    },
    # Supply chain disruption (rad-hard FPGA shortage etc.) -- delays
    # spares / second-launch deployment, not first launch.
    "supply_chain": {
        "events_per_yr":          0.20,
        "delay_months_mean":      3.0,
        "cost_premium_pct":       0.15,
    },
    # GPU generational obsolescence: a competitor's terrestrial generation
    # arrives at 2x perf/W, eroding price premium.
    "tech_obsolescence": {
        "events_per_yr":          0.45,
        "price_haircut_pct_mean": 0.30,
        "price_haircut_pct_std":  0.15,
    },
    # Token-price crash (open-weight model release floods market).
    "token_price_crash": {
        "events_per_yr":          0.20,
        "crash_factor_mean":      0.40,
        "crash_factor_std":       0.15,
    },
    # NEW: light-pollution / astronomy regulatory action -- forces dark-coat
    # retrofit (mass / capex penalty) or partial fleet decommission.
    "light_pollution_reg": {
        "events_per_yr":          0.03,
        "dark_coat_retrofit_pct": 0.15,    # 15% of capex retrofitted
    },
    # NEW: spectrum interference / ITU coordination dispute -- temporary
    # downlink throttle to avoid harmful interference.
    "spectrum_interference": {
        "events_per_yr":          0.10,
        "throttle_pct_mean":      0.25,    # 25% bandwidth cut while open
        "outage_hours_mean":      72,
    },
}
