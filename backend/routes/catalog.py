"""GET /api/catalog -- snapshot of the engineering DB for the UI."""

from __future__ import annotations
import math
from typing import Any, Dict

from fastapi import APIRouter

from backend.space_dc.db import DB
from backend.space_dc.synergies import all_synergies
from backend.custom_runtime import CONTEXT_VARS

router = APIRouter()


def _clean(obj: Any) -> Any:
    """JSON-safe deep copy: tuples -> lists, NaN/inf -> None."""
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


@router.get("/api/catalog")
def get_catalog() -> Dict[str, Any]:
    syns = all_synergies(DB, enabled_names="all")
    return {
        "models":     list(DB["llm_models"].keys()),
        "orbits":     list(DB["orbits"].keys()),
        "launchers":  list(DB["launchers"].keys()),
        "cooling_modes": ["active", "passive"],
        "synergies": [
            {"class_name": type(s).__name__, "name": s.name,
             "params":    _clean(s.params)}
            for s in syns
        ],
        "db":         _clean(DB),
        "context_vars": CONTEXT_VARS,
    }
