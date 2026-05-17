"""Flight computer / FDIR / data handling avionics."""

AVIONICS = {
    "flight_computer": {"kg": 4.0, "w_avg": 35, "cost": 280_000, "qty": 2,
                        "rad_hardened": True, "mtbf_h": 500_000},
    "fdir_module":     {"kg": 1.2, "w_avg": 12, "cost": 90_000,  "qty": 2,
                        "mtbf_h": 600_000},
    "data_handling":   {"kg": 3.5, "w_avg": 28, "cost": 120_000, "qty": 1,
                        "mtbf_h": 400_000},
    "cdh_harness":     {"kg": 8.0, "w_avg": 0,  "cost": 25_000,  "qty": 1,
                        "mtbf_h": 5_000_000},
}
