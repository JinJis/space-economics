"""POST /api/simulate -- run engine and return Plotly chart payload."""

from __future__ import annotations
import math
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from backend.space_dc.db import DB
from backend.space_dc.simulator import simulate as run_sim

from backend import store
from backend.schemas import SimulateRequest
from backend.charting import chart_bundle
from backend.custom_runtime import build_custom_runtime

router = APIRouter()


def _json_safe(obj: Any) -> Any:
    """Strip NaN/inf for JSON.  Used on summary dicts."""
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj


@router.post("/api/simulate")
def simulate_endpoint(req: SimulateRequest) -> Dict[str, Any]:
    # Pull custom factor specs by id
    specs = []
    if req.custom_factor_ids:
        all_factors = store.list_custom_factors()
        wanted = set(req.custom_factor_ids)
        specs = [s for s in all_factors if s["id"] in wanted]
    runtime = build_custom_runtime(DB, specs)

    try:
        result = run_sim(
            scenario_name=req.scenario_name,
            target_tps=req.target_tps,
            target_tbps=req.target_tbps,
            model_n=req.model_n,
            orbit_n=req.orbit_n,
            launcher_n=req.launcher_n,
            mission_yrs=req.mission_yrs,
            redundancy=req.redundancy,
            cooling_mode=req.cooling_mode,
            mc_trials=req.mc_trials,
            seed=req.seed,
            start_year=req.start_year,
            apply_tech_curves=req.apply_tech_curves,
            apply_deflation=req.apply_deflation,
            n_satellites=req.n_satellites,
            enabled_synergies=req.enabled_synergies or None,
            synergy_scale=req.synergy_scale,
            include_refuel_port=req.include_refuel_port,
            db_overrides=req.db_overrides or None,
            extra_factors=runtime["factors"],
            extra_risks=runtime["risks"],
            extra_synergies=runtime["synergies"],
        )
    except KeyError as e:
        raise HTTPException(status_code=400,
                            detail=f"Unknown enum value: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Engine error: {e!r}")

    summary = _json_safe(result["summary"])
    bundle = chart_bundle(result)
    return {
        "summary": summary,
        "headline": bundle["headline"],
        "charts":   bundle["charts"],
        "synergy_breakdown": _json_safe(result["synergy_breakdown"]),
    }
