"""Orbit-shell environment parameters.

`mmod_flux`           = expected >0.1mm impacts per m^2 per year.
`tid_krad_yr`         = total ionizing dose per year behind 4mm-Al equivalent.
`cam_per_yr`          = collision avoidance maneuvers / year.
`latency_ms_to_user`  = single-hop RTT to ground gateway + user (avg).
`gateway_visibility_pct` = fraction of orbit with line-of-sight to a
                       gateway in a realistic 6-station global network.
`atox_flux_atoms_cm2_s` = atomic-oxygen flux (significant only in VLEO/LEO).
`thermal_cycles_yr`   = number of full eclipse-driven thermal cycles / year.
"""

ORBITS = {
    "VLEO_350km": {
        "alt_km": 350,  "period_min": 91.5, "eclipse_min": 36,
        "air_density": 1.0e-11, "orbital_vel": 7700,
        "mmod_flux": 8e-4, "tid_krad_yr": 0.3,  "cam_per_yr": 3.5,
        "launch_penalty": 1.0,  "latency_ms_to_user": 12,
        "gateway_visibility_pct": 0.55,
        "atox_flux_atoms_cm2_s": 1.2e14,
        "thermal_cycles_yr": 5740,
    },
    "LEO_500km": {
        "alt_km": 500,  "period_min": 94.6, "eclipse_min": 35,
        "air_density": 1.0e-12, "orbital_vel": 7610,
        "mmod_flux": 5e-4, "tid_krad_yr": 0.6,  "cam_per_yr": 2.5,
        "launch_penalty": 1.0,  "latency_ms_to_user": 16,
        "gateway_visibility_pct": 0.65,
        "atox_flux_atoms_cm2_s": 4.0e13,
        "thermal_cycles_yr": 5560,
    },
    "SSO_700km": {
        "alt_km": 700,  "period_min": 98.8, "eclipse_min": 0,   # dawn-dusk
        "air_density": 5.0e-14, "orbital_vel": 7504,
        "mmod_flux": 3e-4, "tid_krad_yr": 1.5,  "cam_per_yr": 2.0,
        "launch_penalty": 1.20, "latency_ms_to_user": 22,
        "gateway_visibility_pct": 0.72,
        "atox_flux_atoms_cm2_s": 5.0e12,
        "thermal_cycles_yr": 200,   # mostly sun-synchronous, few eclipses
    },
    "MEO_2000km": {
        "alt_km": 2000, "period_min": 127,  "eclipse_min": 25,
        "air_density": 0.0,     "orbital_vel": 6900,
        "mmod_flux": 1.2e-4, "tid_krad_yr": 18.0, "cam_per_yr": 0.2,
        "launch_penalty": 1.45, "latency_ms_to_user": 45,
        "gateway_visibility_pct": 0.95,
        "atox_flux_atoms_cm2_s": 0.0,
        "thermal_cycles_yr": 4140,
    },
}
