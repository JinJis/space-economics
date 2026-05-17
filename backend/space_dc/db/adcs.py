"""Attitude determination & control hardware."""

ADCS = {
    "reaction_wheel":  {"kg": 8.5, "w_avg": 25, "cost": 95_000, "qty": 4,
                        "mtbf_h": 100_000},
    "star_tracker":    {"kg": 1.8, "w_avg": 6,  "cost": 75_000, "qty": 2,
                        "mtbf_h": 250_000},
    "imu_radhard":     {"kg": 1.4, "w_avg": 8,  "cost": 60_000, "qty": 2,
                        "mtbf_h": 350_000},
    "magnetorquer":    {"kg": 2.5, "w_avg": 5,  "cost": 25_000, "qty": 3,
                        "mtbf_h": 500_000},
    "gps_receiver":    {"kg": 0.6, "w_avg": 4,  "cost": 35_000, "qty": 2,
                        "mtbf_h": 400_000},
}
