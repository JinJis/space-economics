"""Tornado sensitivity + 2-D break-even surface."""

from __future__ import annotations
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple

from backend.space_dc.db import DB
from backend.space_dc.simulator import simulate


def tornado_sensitivity(base_kwargs: Dict, axes: List[Tuple[str, str]],
                        delta_pct: float = 0.20,
                        metric: str = "NPV_Mean_$M") -> pd.DataFrame:
    """One-at-a-time ±delta_pct sweep on `axes`.

    Each axis is (db_section, dotted_key_path).
    """
    base = simulate(**base_kwargs)
    base_metric = base["summary"][metric]
    rows = []
    for section, key_path in axes:
        keys = key_path.split(".")
        ref_section = DB[section]
        ref_obj = ref_section
        for k in keys[:-1]:
            ref_obj = ref_obj[k]
        leaf_key = keys[-1]
        orig = ref_obj[leaf_key]
        try:
            for sign, label in [(+1, "high"), (-1, "low")]:
                ref_obj[leaf_key] = orig * (1 + sign * delta_pct)
                r = simulate(**base_kwargs)
                rows.append({
                    "axis": f"{section}.{key_path}",
                    "direction": label,
                    "perturbed_value": ref_obj[leaf_key],
                    "metric_value": r["summary"][metric],
                    "delta_vs_base": r["summary"][metric] - base_metric,
                })
        finally:
            ref_obj[leaf_key] = orig
    df = pd.DataFrame(rows)
    df["abs_delta"] = df["delta_vs_base"].abs()
    return df.sort_values("abs_delta", ascending=False)


def break_even_surface(base_kwargs: Dict,
                       axis_x: Tuple[str, str, np.ndarray],
                       axis_y: Tuple[str, str, np.ndarray],
                       metric: str = "P_NPV_Positive",
                       mc_trials: int = 200
                       ) -> Tuple[np.ndarray, Dict]:
    """Sweep two DB parameters to map the break-even surface."""
    sec_x, key_x, grid_x = axis_x
    sec_y, key_y, grid_y = axis_y
    Z = np.zeros((len(grid_y), len(grid_x)))

    def set_leaf(section, key_path, value):
        keys = key_path.split(".")
        obj = DB[section]
        for k in keys[:-1]:
            obj = obj[k]
        obj[keys[-1]] = value

    def get_leaf(section, key_path):
        keys = key_path.split(".")
        obj = DB[section]
        for k in keys[:-1]:
            obj = obj[k]
        return obj[keys[-1]]

    orig_x = get_leaf(sec_x, key_x)
    orig_y = get_leaf(sec_y, key_y)
    kw_template = {k: v for k, v in base_kwargs.items() if k != "mc_trials"}
    kw_template["mc_trials"] = mc_trials
    kw_template["apply_tech_curves"] = False
    try:
        for j, vy in enumerate(grid_y):
            set_leaf(sec_y, key_y, vy)
            for i, vx in enumerate(grid_x):
                set_leaf(sec_x, key_x, vx)
                r = simulate(**kw_template)
                Z[j, i] = r["summary"][metric]
    finally:
        set_leaf(sec_x, key_x, orig_x)
        set_leaf(sec_y, key_y, orig_y)
    return Z, {"axis_x": axis_x, "axis_y": axis_y}
