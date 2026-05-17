"""End-to-end orchestration: simulate() chains the seven pipeline stages.

Each stage lives in `backend.space_dc.pipeline.*` and owns one concern:

    1. working_db          per-call DB (curves + overrides) + synergy roster
    2. sizing              every engineering Factor + extra-factor reports
    3. structure           mass roll-up, structure, propulsion, drag
    4. reliability_ops     RBD availability, PUE, latency, gateway
    5. static_costs        deterministic capex / opex / NRE / synergy capex
    6. mc                  Monte Carlo + per-trial cashflow + benchmark
    7. summary             headline summary dict (public engine surface)

simulate() preserves the public API: the return shape is unchanged.
"""

from __future__ import annotations
from typing import Dict, List, Optional

from backend.space_dc.pipeline.working_db import (
    prep_working_db, build_synergy_roster,
)
from backend.space_dc.pipeline.sizing import size_subsystems
from backend.space_dc.pipeline.structure import assemble_bus
from backend.space_dc.pipeline.reliability_ops import compute_reliability_and_ops
from backend.space_dc.pipeline.static_costs import compute_static_costs
from backend.space_dc.pipeline.mc import run_mc_and_cashflow
from backend.space_dc.pipeline.summary import build_summary


def simulate(scenario_name: str, target_tps: float, target_tbps: float,
             model_n: str, orbit_n: str, launcher_n: str,
             mission_yrs: int = 5, redundancy: float = 0.20,
             cooling_mode: str = "active", mc_trials: int = 1000,
             seed: int = 42, start_year: int = 2026,
             apply_tech_curves: bool = True,
             apply_deflation: bool = True,
             n_satellites: int = 1,
             enabled_synergies: Optional[List[str]] = None,
             synergy_scale: float = 1.0,
             include_refuel_port: bool = False,
             extra_factors: Optional[List] = None,
             extra_risks: Optional[List] = None,
             extra_synergies: Optional[List] = None,
             db_overrides: Optional[Dict] = None,
             ) -> Dict:
    """Run the full sizing + reliability + Monte Carlo + cashflow pipeline.

    Parameters
    ----------
    enabled_synergies
        Class names of SynergyFactor subclasses to enable
        (e.g. ['DirectToCellSynergy', 'EarthObservationSynergy']).
        None disables all synergies.
    synergy_scale
        Uniform scale (0..1) applied to every enabled synergy.
    include_refuel_port
        Add the propulsion-refuel adapter (matters when
        InSpaceServicingSynergy is enabled).
    """
    db = prep_working_db(start_year=start_year,
                         apply_tech_curves=apply_tech_curves,
                         db_overrides=db_overrides)
    synergies = build_synergy_roster(db, enabled_synergies, synergy_scale,
                                     extra_synergies)

    sizing = size_subsystems(
        db, target_tps=target_tps, target_tbps=target_tbps,
        model_n=model_n, orbit_n=orbit_n,
        mission_yrs=mission_yrs, redundancy=redundancy,
        cooling_mode=cooling_mode, n_satellites=n_satellites,
        start_year=start_year, synergies=synergies,
        extra_factors=extra_factors,
    )
    bus = assemble_bus(sizing, db, orbit_n, mission_yrs, synergies,
                       include_refuel_port)
    rbd_ops = compute_reliability_and_ops(sizing, db, orbit_n,
                                          target_tbps, n_satellites)
    costs = compute_static_costs(sizing, bus, db, orbit_n, launcher_n,
                                 target_tbps, mission_yrs, synergies)
    mc = run_mc_and_cashflow(
        sizing, bus, costs, db,
        model_n=model_n, orbit_n=orbit_n, launcher_n=launcher_n,
        target_tps=target_tps, target_tbps=target_tbps,
        mission_yrs=mission_yrs, mc_trials=mc_trials, seed=seed,
        start_year=start_year, apply_deflation=apply_deflation,
        latency_factor=rbd_ops.latency_factor,
        synergies=synergies, extra_risks=extra_risks,
    )

    synergy_breakdown = [s.describe(mc.syn_ctx, mission_yrs)
                         for s in synergies if s.enabled]

    summary = build_summary(
        scenario_name=scenario_name,
        target_tps=target_tps, target_tbps=target_tbps,
        model_n=model_n, orbit_n=orbit_n, launcher_n=launcher_n,
        mission_yrs=mission_yrs, start_year=start_year,
        cooling_mode=cooling_mode,
        sizing=sizing, bus=bus, rbd_ops=rbd_ops, costs=costs, mc=mc,
        synergies=synergies,
    )

    return {
        "summary":           summary,
        "mc":                mc.df_mc,
        "outcomes":          mc.outcomes,
        "cashflow_matrix":   mc.cashflow_matrix,
        "rbd":               rbd_ops.rbd_detail,
        "gateway":           rbd_ops.gateway,
        "bench":             mc.bench,
        "synergy_breakdown": synergy_breakdown,
        "subsystems": {
            "compute":         sizing.compute,
            "comm":            sizing.comm,
            "cooling":         sizing.cooling,
            "power":           sizing.power,
            "shielding":       sizing.shielding,
            "adcs_avi":        sizing.aac,
            "structure":       bus.structure,
            "propulsion":      bus.propulsion,
            "thermal_cycling": sizing.thcyc,
            "atomic_oxygen":   sizing.atox,
            "deployables":     sizing.deploy,
            "extras":          [r for r in sizing.extra_reports if r],
        },
    }
