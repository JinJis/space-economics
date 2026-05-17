"""Stage 2: subsystem sizing.

Runs every engineering Factor (compute, comm, cooling, power, shielding,
ADCS+avionics, thermal cycling, atomic oxygen, deployables) against the
working DB, plus any user-supplied extra factors.

Synergy power/mass deltas that ADD load (D2C, EO, climate inference,
sovereign, QKD) feed back into cooling + power sizing here.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from backend.space_dc.factors import (
    ComputeFactor, CommFactor, CoolingFactor, PowerFactor, ShieldingFactor,
    StructureFactor, ADCSAvionicsFactor, PropulsionFactor,
    ThermalCyclingFactor, AtomicOxygenFactor, DeployablesFactor,
)


@dataclass
class SizingResult:
    compute:   Any   # SubsystemReport
    comm:      Any
    cooling:   Any
    power:     Any
    shielding: Any
    aac:       Any
    thcyc:     Any
    atox:      Any
    deploy:    Any
    extra_reports:           List
    extra_compute_power_w:   float
    extra_compute_mass_kg:   float
    extra_subsys_mass_kg:    float
    extra_subsys_power_w:    float
    extra_subsys_cost_usd:   float
    solar_area_m2:           float
    rad_area_m2:             float


def size_subsystems(db: Dict[str, Any],
                    target_tps: float, target_tbps: float,
                    model_n: str, orbit_n: str,
                    mission_yrs: int, redundancy: float,
                    cooling_mode: str,
                    n_satellites: int,
                    start_year: int,
                    synergies: List,
                    extra_factors: Optional[List]) -> SizingResult:
    f_compute = ComputeFactor(db)
    f_comm    = CommFactor(db)
    f_cool    = CoolingFactor(db)
    f_power   = PowerFactor(db)
    f_shield  = ShieldingFactor(db)
    f_adcs    = ADCSAvionicsFactor(db)
    f_thcyc   = ThermalCyclingFactor(db)
    f_atox    = AtomicOxygenFactor(db)
    f_deploy  = DeployablesFactor(db)

    compute = f_compute.compute(target_tps=target_tps, model_n=model_n,
                                redundancy=redundancy)
    comm    = f_comm.compute(target_tbps=target_tbps)

    # Synergies that ADD compute load (D2C / EO / climate / sovereign / QKD)
    extra_kw = sum(s.power_delta_kw({}) for s in synergies)
    extra_compute_power_w = extra_kw * 1000
    extra_compute_mass_kg = sum(s.mass_delta_kg({}) for s in synergies
                                if s.mass_delta_kg({}) > 0)

    q_heat_w = compute.power_w + comm.power_w + extra_compute_power_w
    cooling  = f_cool.compute(q_heat_w=q_heat_w, mode=cooling_mode)

    power = f_power.compute(it_power_w=compute.power_w + extra_compute_power_w,
                            comm_power_w=comm.power_w,
                            compressor_power_w=cooling.power_w,
                            orbit_n=orbit_n, mission_yrs=mission_yrs)
    solar_area_m2 = power.detail["solar_area_m2"]
    rad_area_m2   = cooling.detail["radiator"]["area_m2"]

    shielding = f_shield.compute(solar_area_m2=solar_area_m2,
                                 rad_area_m2=rad_area_m2,
                                 total_gpus=compute.detail["total_gpus"],
                                 orbit_n=orbit_n, mission_yrs=mission_yrs)
    aac = f_adcs.compute()

    thcyc = f_thcyc.compute(orbit_n=orbit_n, mission_yrs=mission_yrs,
                            compute_mass_kg=compute.mass_kg)
    atox  = f_atox.compute(orbit_n=orbit_n, mission_yrs=mission_yrs,
                           solar_area_m2=solar_area_m2,
                           rad_area_m2=rad_area_m2)
    deploy = f_deploy.compute(solar_area_m2=solar_area_m2,
                              rad_area_m2=rad_area_m2)

    # User-supplied extra subsystem factors evaluated in a known context.
    extra_reports: List = []
    extra_factor_ctx = {
        "target_tps": target_tps, "target_tbps": target_tbps,
        "mission_yrs": mission_yrs, "start_year": start_year,
        "n_satellites": n_satellites,
        "compute_mass_kg": compute.mass_kg,
        "compute_power_w": compute.power_w,
        "total_gpus":      compute.detail["total_gpus"],
        "solar_area_m2":   solar_area_m2,
        "rad_area_m2":     rad_area_m2,
        "deployed_area_m2": solar_area_m2 + rad_area_m2,
        "altitude_km":     db["orbits"][orbit_n].get("alt_km", 0),
        "thermal_cycles":  thcyc.detail["cycles_total"],
    }
    for ef in (extra_factors or []):
        try:
            extra_reports.append(ef.compute(**extra_factor_ctx))
        except Exception:
            extra_reports.append(None)

    extra_subsys_mass_kg  = sum(r.mass_kg  for r in extra_reports if r)
    extra_subsys_power_w  = sum(r.power_w  for r in extra_reports if r)
    extra_subsys_cost_usd = sum(r.cost_usd for r in extra_reports if r)

    return SizingResult(
        compute=compute, comm=comm, cooling=cooling, power=power,
        shielding=shielding, aac=aac, thcyc=thcyc, atox=atox, deploy=deploy,
        extra_reports=extra_reports,
        extra_compute_power_w=extra_compute_power_w,
        extra_compute_mass_kg=extra_compute_mass_kg,
        extra_subsys_mass_kg=extra_subsys_mass_kg,
        extra_subsys_power_w=extra_subsys_power_w,
        extra_subsys_cost_usd=extra_subsys_cost_usd,
        solar_area_m2=solar_area_m2,
        rad_area_m2=rad_area_m2,
    )
