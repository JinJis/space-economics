"""
Monte Carlo anomaly engine.

Iterates over the configured RiskFactor pipeline `n_trials` times and
produces a list of `AnomalyOutcome` dataclasses.  The engine is
agnostic to which risks are in the pipeline — adding a new risk class is
just a matter of importing it in `risks/__init__.py`.

The output dataclass `AnomalyOutcome` is intentionally permissive: it
carries every named field that any risk factor emits (defaulting to
sensible zeros), so the dashboard can read familiar names like
`mmod_downtime_h`, `cyber_outage_h`, etc.
"""

from __future__ import annotations
import numpy as np
from dataclasses import dataclass, field, asdict
from typing import Dict, List

from backend.space_dc.risks import default_risk_pipeline


@dataclass
class AnomalyOutcome:
    trial: int = 0

    # ---- Headline aggregate fields the cashflow engine reads ------------
    total_downtime_h:       float = 0.0
    asset_loss_pct:         float = 0.0
    extra_cost_usd:         float = 0.0
    revenue_multiplier:     float = 1.0
    launch_failed:          bool  = False

    # ---- Per-risk detail (kept for dashboard compatibility) -------------
    mmod_strikes:           int   = 0
    mmod_value_loss_pct:    float = 0.0
    mmod_downtime_h:        float = 0.0
    seu_uncorrected:        int   = 0
    seu_recompute_h:        float = 0.0
    spe_events:             int   = 0
    spe_downtime_h:         float = 0.0
    spe_extra_tid_krad:     float = 0.0
    bat_shocks:             int   = 0
    bat_soh_loss_pct:       float = 0.0
    comm_outages:           int   = 0
    comm_outage_h:          float = 0.0
    gpu_attrition_pct:      float = 0.0
    geo_events:             int   = 0
    geo_stall_months:       float = 0.0
    geo_compliance_cost:    float = 0.0
    kessler_event:          bool  = False
    kessler_extra_loss_pct: float = 0.0
    cyber_events:           int   = 0
    cyber_outage_h:         float = 0.0
    cyber_remediation_cost: float = 0.0
    cyber_rev_dent_pct:     float = 0.0
    supply_events:          int   = 0
    supply_delay_months:    float = 0.0
    supply_cost_premium:    float = 0.0
    obsolescence_haircut:   float = 0.0
    token_crash_factor:     float = 1.0
    light_pollution_events: int   = 0
    light_pollution_retrofit_cost: float = 0.0
    spectrum_events:        int   = 0
    spectrum_outage_h:      float = 0.0
    spectrum_throttle_pct:  float = 0.0

    # ---- Catch-all for custom-risk emitted fields -----------------------
    extra_fields:          Dict  = field(default_factory=dict)


def monte_carlo(spec: Dict, db: Dict, trials: int = 1000,
                seed: int = 42, extra_risks: List = None
                ) -> List[AnomalyOutcome]:
    """Run `trials` realizations using the default risk pipeline.

    `spec` carries: mission_yrs, deployed_area_m2, total_gpus,
    total_ram_gb, orbit_n, launcher_n, capex_proxy_usd,
    obsolescence_mitigation_pct (optional, set by synergies).

    `extra_risks` -- optional iterable of additional RiskFactor instances
    appended to the default pipeline (used for user-defined custom risks).
    """
    rng = np.random.default_rng(seed)
    pipeline = default_risk_pipeline(db)
    if extra_risks:
        pipeline.extend(extra_risks)

    outcomes: List[AnomalyOutcome] = []
    for i in range(trials):
        ctx = dict(spec)         # local mutable context per trial
        out = AnomalyOutcome(trial=i)

        launch_failed_short_circuit = False
        for risk in pipeline:
            ro = risk.sample(rng, ctx)

            # Splice named fields onto the outcome dataclass; unknown
            # field names land in extra_fields so custom risks aren't lost.
            for k, v in ro.fields.items():
                if hasattr(out, k) and k != "extra_fields":
                    setattr(out, k, v)
                else:
                    out.extra_fields[k] = v

            # Aggregate
            out.total_downtime_h += ro.downtime_h
            out.asset_loss_pct = min(1.0, out.asset_loss_pct + ro.asset_loss_pct)
            out.extra_cost_usd += ro.extra_cost_usd
            out.revenue_multiplier *= ro.revenue_mult

            # Special-case launch failure: zero out everything else
            if ro.fields.get("launch_failed", False):
                launch_failed_short_circuit = True
                break

        if launch_failed_short_circuit:
            out.launch_failed = True
            out.asset_loss_pct = 1.0
            out.revenue_multiplier = 0.0
            out.total_downtime_h = ctx["mission_yrs"] * 8760
        outcomes.append(out)

    return outcomes


def outcomes_to_dataframe(outcomes: List[AnomalyOutcome]):
    import pandas as pd
    return pd.DataFrame([asdict(o) for o in outcomes])
