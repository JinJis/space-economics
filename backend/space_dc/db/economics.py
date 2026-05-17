"""Top-level financial / regulatory / SLA parameters."""

ECONOMICS = {
    "nre_cost_fixed":     150_000_000,
    "insurance_pct":      0.085,
    "ground_ops_yr":      2_500_000,
    "downlink_tbps_yr":   1_500_000,
    "carbon_credit_kw":   180,
    "discount_rate":      0.10,
    "wacc":               0.12,            # blended cost of capital
    "tax_rate":           0.21,            # US corporate
    "depreciation_yrs":   7,               # MACRS 7-yr property approx
    "debt_pct":           0.40,
    "debt_rate":          0.07,
    "debt_term_yrs":      10,
    "sla_uptime_target":  0.995,
    "sla_penalty_per_pp": 0.05,            # 5% rev per 1pp below SLA
    "deorbit_reserve_pct":0.04,            # capex set-aside for EoL
    "ramp_yrs":           2,               # utilization ramp duration
    "utilization_y1":     0.30,
    "utilization_ss":     0.80,
    "regulatory_filing":  3_500_000,       # ITU + FCC + spectrum coord
    "ground_station_setup":15_000_000,     # 6-station global net (amortized)
    "ground_station_yr":  4_500_000,       # ops + bandwidth fees
    # Premium for orbital "green" / sovereign / latency tier (multiplier
    # applied to retail token price; conservative).
    "orbital_price_premium":  1.05,
    # AI-ops uplift: periodic model retraining + uplinked weight diffs add
    # ~3% annual opex above the bare ground_ops figure.
    "ai_ops_uplift_pct":      0.03,
    # Section 48 ITC-equivalent credit on solar capex (orbital qualifies as
    # ITC-eligible energy property in some jurisdictions; conservative 10%).
    "solar_itc_pct":          0.10,
}
