"""GET/PUT /api/db_overrides -- persist user's DB parameter overrides."""

from __future__ import annotations
from typing import Any, Dict

from fastapi import APIRouter

from backend import store
from backend.schemas import DBOverridesUpdate

router = APIRouter()


@router.get("/api/db_overrides")
def get_overrides() -> Dict[str, Any]:
    return {"overrides": store.get_overrides()}


@router.put("/api/db_overrides")
def set_overrides(req: DBOverridesUpdate) -> Dict[str, Any]:
    return {"overrides": store.set_overrides(req.overrides)}
