"""Common base types for all engineering subsystem factors."""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict


@dataclass
class SubsystemReport:
    """Mass / power / cost result returned by every Factor.compute()."""
    name:    str
    mass_kg: float = 0.0
    power_w: float = 0.0
    cost_usd:float = 0.0
    detail:  Dict  = field(default_factory=dict)


class Factor(ABC):
    """A factor contributes mass, power, and cost to the orbital DC.

    Concrete factors override .compute(), reading what they need from the
    `db` dict (which already has any tech-curve overrides merged in)."""

    name: str = "Factor"

    def __init__(self, db: Dict):
        self.db = db

    @abstractmethod
    def compute(self, **kwargs) -> SubsystemReport: ...
