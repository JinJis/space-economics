"""Physical constants used across subsystem sizing."""

PHYSICS = {
    "sigma":            5.670374419e-8,   # Stefan-Boltzmann (W/m^2/K^4)
    "g0":               9.80665,          # Earth surface gravity (m/s^2)
    "T_space":          4.0,              # Effective deep-space temp (K)
    "T_zero_C":         273.15,
    "drag_coeff":       2.2,              # Free-molecular Cd for satellites
    "solar_const":      1361.0,           # W/m^2 at 1 AU
    "earth_radius_km":  6378.0,
    "mu_earth":         3.986e14,         # GM_earth (m^3/s^2)
    "c_light":          299_792_458.0,    # m/s
}
