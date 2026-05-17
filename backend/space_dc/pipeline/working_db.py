"""Stage 1: assemble the per-call working DB and synergy roster.

`simulate()` never mutates the package-level DB.  We start from the
shared `DB`, layer tech-curve projections for the launch year on top,
then stack any user-supplied overrides on top of that.  Synergies are
instantiated against the resulting working DB.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional

from backend.space_dc.db import DB
from backend.space_dc.tech_curves import apply_tech_year, merge_db_overrides
from backend.space_dc.synergies import all_synergies


def prep_working_db(start_year: int,
                    apply_tech_curves: bool,
                    db_overrides: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Return a per-call deep-ish copy of `DB` with curves + overrides applied."""
    if apply_tech_curves:
        curves = apply_tech_year(start_year)
        db = merge_db_overrides(curves)
    else:
        db = {k: dict(v) if isinstance(v, dict) else v for k, v in DB.items()}

    if db_overrides:
        db = merge_db_overrides(db_overrides, base_db=db)
    return db


def build_synergy_roster(db: Dict[str, Any],
                         enabled_synergies: Optional[List[str]],
                         synergy_scale: float,
                         extra_synergies: Optional[List]) -> List:
    """Instantiate built-in synergies + append user-supplied ones."""
    synergies = all_synergies(db, enabled_names=enabled_synergies,
                              scale=synergy_scale)
    if extra_synergies:
        synergies.extend(extra_synergies)
    return synergies
