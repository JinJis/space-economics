"""MMOD + TID shielding stack sizing."""

from __future__ import annotations
import math

from backend.space_dc.factors.base import Factor, SubsystemReport


class ShieldingFactor(Factor):
    name = "Shielding"

    def compute(self, solar_area_m2: float, rad_area_m2: float,
                total_gpus: int, orbit_n: str, mission_yrs: int,
                **_) -> SubsystemReport:
        S  = self.db["shielding"]
        O  = self.db["orbits"][orbit_n]

        deployed = solar_area_m2 + rad_area_m2
        ram_area = deployed * 0.25
        bus_area = max(20.0, total_gpus * 0.05)

        mli_mass = bus_area * S["mli_blanket"]["kg_per_m2"]
        mli_cost = bus_area * S["mli_blanket"]["cost_m2"]

        whipple_area = ram_area + bus_area * 0.4
        whip_mass = whipple_area * S["whipple_stuffed"]["kg_per_m2"]
        whip_cost = whipple_area * S["whipple_stuffed"]["cost_m2"]

        target_dose_krad = self.db["it_components"]["gpu_b200"]["tid_lifetime_krad"]
        raw_dose = O["tid_krad_yr"] * mission_yrs
        if raw_dose > target_dose_krad:
            atten = S["polyethylene"]["tid_attenuation"]
            layers = math.ceil(math.log(target_dose_krad / raw_dose)
                               / math.log(atten))
        else:
            layers = 0
        poly_area = bus_area * 0.6
        poly_mass = layers * poly_area * S["polyethylene"]["kg_per_m2"]
        poly_cost = layers * poly_area * S["polyethylene"]["cost_m2"]

        ta_mass = total_gpus * S["tantalum_spot"]["kg_per_gpu"]
        ta_cost = ta_mass * S["tantalum_spot"]["cost_kg"]

        mass = mli_mass + whip_mass + poly_mass + ta_mass
        cost = mli_cost + whip_cost + poly_cost + ta_cost
        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "mli": {"area": bus_area, "mass": mli_mass, "cost": mli_cost},
            "whipple": {"area": whipple_area, "mass": whip_mass,
                        "cost": whip_cost},
            "polyethylene": {"layers": layers, "area": poly_area,
                             "mass": poly_mass, "cost": poly_cost},
            "tantalum": {"mass": ta_mass, "cost": ta_cost},
            "raw_tid_krad": raw_dose, "target_tid_krad": target_dose_krad,
        })
