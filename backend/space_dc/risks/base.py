"""
Common base class + outcome dataclass for Monte-Carlo risk factors.

Each concrete RiskFactor.sample(rng, ctx) returns a RiskOutcome that the
monte_carlo engine merges into a per-trial summary.  Risk factors can
read a shared `ctx` dict that carries:
    mission_yrs, deployed_area_m2, total_gpus, total_ram_gb,
    orbit_n, launcher_n, kessler_active, kessler_flux_mult
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class RiskOutcome:
    name: str
    downtime_h:        float = 0.0
    asset_loss_pct:    float = 0.0   # 0..1, additive (cap at 1.0 by aggregator)
    extra_cost_usd:    float = 0.0
    revenue_mult:      float = 1.0   # multiplicative on revenue
    fields:            Dict  = field(default_factory=dict)  # named outputs


class RiskFactor(ABC):
    name: str = "Risk"

    def __init__(self, db: Dict):
        self.db = db

    @abstractmethod
    def sample(self, rng, ctx: Dict) -> RiskOutcome: ...
