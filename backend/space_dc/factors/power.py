"""Solar / battery / power-conditioning chain sizing."""

from __future__ import annotations

from backend.space_dc.factors.base import Factor, SubsystemReport
from backend.space_dc.physics import PHYSICS


class PowerFactor(Factor):
    name = "Power"

    def compute(self, it_power_w: float, comm_power_w: float,
                compressor_power_w: float, orbit_n: str,
                mission_yrs: int, **_) -> SubsystemReport:
        O  = self.db["orbits"][orbit_n]
        PC = self.db["power_chain"]

        sys_load = it_power_w + comm_power_w + compressor_power_w

        eff_chain = (PC["pmad_overhead"]["eff"] * PC["dcdc_high_v"]["eff"] *
                     PC["mppt"]["eff"])
        bus_in_w  = sys_load / PC["pmad_overhead"]["eff"]
        dcdc_in_w = bus_in_w / PC["dcdc_high_v"]["eff"]
        mppt_in_w = dcdc_in_w / PC["mppt"]["eff"]

        if O["eclipse_min"] > 0:
            bat_wh = (sys_load * (O["eclipse_min"] / 60)) \
                     / PC["battery_li"]["dod_limit"]
            sun_min = O["period_min"] - O["eclipse_min"]
            charge_w = bat_wh / (sun_min / 60)
            solar_raw_w = mppt_in_w + charge_w
        else:
            bat_wh = sys_load * 0.20 / PC["battery_li"]["dod_limit"]
            solar_raw_w = mppt_in_w * 1.10

        solar_eol = solar_raw_w / ((1 - PC["solar_gaas_3j"]["deg_yr"]) ** mission_yrs)
        solar_area = solar_eol / (PHYSICS["solar_const"]
                                  * PC["solar_gaas_3j"]["efficiency"])
        solar_mass = solar_area * PC["solar_gaas_3j"]["kg_per_m2"]
        solar_cost = solar_area * PC["solar_gaas_3j"]["cost_m2"]

        bat_pack_kg = (bat_wh / PC["battery_li"]["wh_per_kg"]) * \
                      (1 + PC["battery_li"]["bms_overhead_pct"])
        bat_cost    = (bat_wh / 1000) * PC["battery_li"]["cost_kwh"]

        p_peak_kw = solar_eol / 1000
        mppt_mass = p_peak_kw * PC["mppt"]["kg_per_kw"]
        mppt_cost = p_peak_kw * PC["mppt"]["cost_kw"]
        dcdc_mass = (sys_load / 1000) * PC["dcdc_high_v"]["kg_per_kw"]
        dcdc_cost = (sys_load / 1000) * PC["dcdc_high_v"]["cost_kw"]
        harn_mass = (sys_load / 1000) * PC["harness_al"]["kg_per_kw_15m"]
        harn_cost = harn_mass * PC["harness_al"]["cost_kg"]

        mass = solar_mass + bat_pack_kg + mppt_mass + dcdc_mass + harn_mass
        cost = solar_cost + bat_cost    + mppt_cost + dcdc_cost + harn_cost
        return SubsystemReport(self.name, mass, 0.0, cost, detail={
            "solar_area_m2": solar_area, "solar_mass_kg": solar_mass,
            "solar_cost":    solar_cost, "battery_wh":   bat_wh,
            "battery_mass_kg": bat_pack_kg, "battery_cost": bat_cost,
            "mppt": {"kg": mppt_mass, "cost": mppt_cost},
            "dcdc": {"kg": dcdc_mass, "cost": dcdc_cost},
            "harness": {"kg": harn_mass, "cost": harn_cost},
            "eff_chain": eff_chain, "solar_raw_eol_w": solar_eol,
            "solar_w_per_kg": (solar_eol / solar_mass) if solar_mass > 0 else 0,
        })
