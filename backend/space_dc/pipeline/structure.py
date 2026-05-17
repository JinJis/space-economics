"""Stage 3: structural mass roll-up + propulsion sizing.

Sums every subsystem mass into a payload dry mass, applies bus-saving
synergy deltas (hosted-payload / SBSP), then sizes structure and
propulsion against drag at the target orbit.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List

from backend.space_dc.factors import StructureFactor, PropulsionFactor
from backend.space_dc.physics import PHYSICS
from backend.space_dc.pipeline.sizing import SizingResult


@dataclass
class BusResult:
    structure:           Any
    propulsion:          Any
    payload_dry_kg:      float
    total_wet_kg:        float
    drag_force_n:        float
    bus_mass_savings_kg: float


def assemble_bus(sizing: SizingResult,
                 db: Dict[str, Any],
                 orbit_n: str,
                 mission_yrs: int,
                 synergies: List,
                 include_refuel_port: bool) -> BusResult:
    f_struct = StructureFactor(db)
    f_prop   = PropulsionFactor(db)

    payload_pre_struct = (
        sizing.compute.mass_kg + sizing.comm.mass_kg + sizing.cooling.mass_kg
        + sizing.power.mass_kg + sizing.shielding.mass_kg + sizing.aac.mass_kg
        + sizing.thcyc.mass_kg + sizing.atox.mass_kg + sizing.deploy.mass_kg
        + sizing.extra_compute_mass_kg + sizing.extra_subsys_mass_kg
    )
    structure = f_struct.compute(payload_dry_mass_kg=payload_pre_struct)
    payload_dry = payload_pre_struct + structure.mass_kg

    # Hosted-payload + SBSP synergies SAVE bus mass (negative deltas).
    proxy_ctx = {
        "bus_dry_mass_proxy_kg": payload_dry,
        "solar_mass_proxy_kg":   sizing.power.detail["solar_mass_kg"],
    }
    bus_mass_savings_kg = -sum(
        s.mass_delta_kg(proxy_ctx) for s in synergies
        if s.mass_delta_kg(proxy_ctx) < 0
    )
    payload_dry = max(0.0, payload_dry - bus_mass_savings_kg)

    O = db["orbits"][orbit_n]
    drag_area = (sizing.solar_area_m2 + sizing.rad_area_m2) * 0.25
    drag_force_n = (0.5 * O["air_density"] * (O["orbital_vel"] ** 2)
                    * PHYSICS["drag_coeff"] * drag_area)
    propulsion = f_prop.compute(total_dry_mass_kg=payload_dry,
                                drag_force_n=drag_force_n,
                                mission_yrs=mission_yrs,
                                include_refuel_port=include_refuel_port)
    total_wet_kg = payload_dry + propulsion.mass_kg

    return BusResult(
        structure=structure, propulsion=propulsion,
        payload_dry_kg=payload_dry, total_wet_kg=total_wet_kg,
        drag_force_n=drag_force_n,
        bus_mass_savings_kg=bus_mass_savings_kg,
    )
