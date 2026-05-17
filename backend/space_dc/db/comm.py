"""Inter-satellite optical link + RF backup parameters."""

COMM = {
    "optical_isl":   {"w_per_tbps": 100, "kg_per_tbps": 15,
                      "cost_per_tbps": 500_000, "mtbf_h": 200_000},
    "rf_xband_bkup": {"w": 80, "kg": 6, "cost": 180_000,
                      "mtbf_h": 350_000},
    # Optional QKD trust-node payload (entanglement-source + tx telescope)
    "qkd_payload":   {"w": 220, "kg": 35, "cost": 6_500_000,
                      "mtbf_h": 180_000, "key_rate_kbps": 1.0},
}
