"""CRUD for user-defined custom factors / risks / synergies."""

from __future__ import annotations
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException

from backend import store
from backend.schemas import CustomFactorCreate, FormulaValidate
from backend.custom_runtime import validate_formula, CONTEXT_VARS

router = APIRouter()


@router.get("/api/custom_factors")
def list_custom_factors() -> List[Dict[str, Any]]:
    return store.list_custom_factors()


@router.post("/api/custom_factors")
def create_custom_factor(req: CustomFactorCreate) -> Dict[str, Any]:
    if req.kind not in ("factor", "risk", "synergy"):
        raise HTTPException(status_code=400,
                            detail="kind must be factor|risk|synergy")
    spec_dict = req.spec.model_dump(exclude_none=True)
    return store.save_custom_factor(req.name, req.kind, spec_dict)


@router.delete("/api/custom_factors/{factor_id}")
def delete_custom_factor(factor_id: int) -> Dict[str, Any]:
    ok = store.delete_custom_factor(factor_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Custom factor not found")
    return {"deleted": factor_id}


@router.post("/api/custom_factors/validate")
def validate(req: FormulaValidate) -> Dict[str, Any]:
    keys = req.context_keys or list(CONTEXT_VARS.keys())
    return validate_formula(req.formula, keys)


@router.get("/api/custom_factors/context")
def context_help() -> Dict[str, Any]:
    return {"context_vars": CONTEXT_VARS}
