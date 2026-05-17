"""Launcher cost / capacity / failure-probability anchors (2026 spot)."""

LAUNCHERS = {
    "falcon9":      {"cost_kg": 2900, "max_payload_kg": 17400, "fail_p": 0.005},
    "falcon_heavy": {"cost_kg": 1900, "max_payload_kg": 50500, "fail_p": 0.010},
    "starship":     {"cost_kg":  200, "max_payload_kg":150000, "fail_p": 0.050},
    "new_glenn":    {"cost_kg": 1500, "max_payload_kg": 45000, "fail_p": 0.030},
}
