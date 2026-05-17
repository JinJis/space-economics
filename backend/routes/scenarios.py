"""CRUD for saved scenarios."""

from __future__ import annotations
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException

from backend import store
from backend.schemas import ScenarioCreate

router = APIRouter()


@router.get("/api/scenarios")
def list_scenarios() -> List[Dict[str, Any]]:
    return store.list_scenarios()


@router.post("/api/scenarios")
def create_scenario(req: ScenarioCreate) -> Dict[str, Any]:
    return store.save_scenario(req.name, req.config)


@router.get("/api/scenarios/{scenario_id}")
def get_scenario(scenario_id: int) -> Dict[str, Any]:
    s = store.get_scenario(scenario_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return s


@router.delete("/api/scenarios/{scenario_id}")
def delete_scenario(scenario_id: int) -> Dict[str, Any]:
    ok = store.delete_scenario(scenario_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return {"deleted": scenario_id}
