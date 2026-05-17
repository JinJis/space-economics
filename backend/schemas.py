"""Pydantic request/response schemas."""

from __future__ import annotations
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ---- Simulate -----------------------------------------------------------
class SimulateRequest(BaseModel):
    scenario_name: str = "Web scenario"
    target_tps: float = 100_000
    target_tbps: float = 20.0
    model_n: str = "Llama-3-70B_FP8"
    orbit_n: str = "LEO_500km"
    launcher_n: str = "falcon9"
    cooling_mode: str = "active"
    mission_yrs: int = 5
    redundancy: float = 0.20
    mc_trials: int = 400
    seed: int = 42
    start_year: int = 2026
    apply_tech_curves: bool = True
    apply_deflation: bool = True
    n_satellites: int = 1
    enabled_synergies: List[str] = Field(default_factory=list)
    synergy_scale: float = 1.0
    include_refuel_port: bool = False
    db_overrides: Dict[str, Any] = Field(default_factory=dict)
    custom_factor_ids: List[int] = Field(default_factory=list)


# ---- Scenarios ---------------------------------------------------------
class ScenarioCreate(BaseModel):
    name: str
    config: Dict[str, Any]


# ---- Custom factors ----------------------------------------------------
class CustomFactorSpec(BaseModel):
    """Generic spec capturing a custom factor / risk / synergy.

    Formulas evaluated server-side via asteval against a context dict
    (see backend/custom_runtime.py for available variables).

    All formula fields are optional strings; missing => contributes nothing.
    Numeric literals are valid (e.g. mass_kg_formula = "12.5").
    """
    # Common --------------------------------------------------------------
    mass_kg_formula:  Optional[str] = None
    cost_usd_formula: Optional[str] = None
    power_w_formula:  Optional[str] = None

    # Risk-only -----------------------------------------------------------
    events_per_yr_formula:        Optional[str] = None
    downtime_hours_per_event_formula: Optional[str] = None
    asset_loss_per_event_formula: Optional[str] = None
    extra_cost_per_event_formula: Optional[str] = None
    revenue_mult_per_event_formula: Optional[str] = None

    # Synergy-only --------------------------------------------------------
    capex_delta_formula:    Optional[str] = None
    opex_delta_yr_formula:  Optional[str] = None
    revenue_yr_formula:     Optional[str] = None


class CustomFactorCreate(BaseModel):
    name: str
    kind: str           # 'factor' | 'risk' | 'synergy'
    spec: CustomFactorSpec


# ---- DB overrides ------------------------------------------------------
class DBOverridesUpdate(BaseModel):
    overrides: Dict[str, Any]


# ---- Validate-formula helper ------------------------------------------
class FormulaValidate(BaseModel):
    formula: str
    context_keys: List[str] = Field(default_factory=list)
