"""Multi-year tech-curve trajectory: same scenario across launch years."""

from __future__ import annotations
import pandas as pd
from typing import Dict, List

from backend.space_dc.simulator import simulate


def tech_trajectory(base_kwargs: Dict, years: List[int],
                    mc_trials: int = 200) -> pd.DataFrame:
    """Re-run scenario at successive launch years to show how
    technology improvement compounds."""
    rows = []
    for y in years:
        kw = {**base_kwargs, "start_year": y, "apply_tech_curves": True,
              "mc_trials": mc_trials}
        r = simulate(**kw)
        rows.append({
            "year": y,
            "Total_GPUs": r["summary"]["Total_GPUs"],
            "Mass_Wet_kg": r["summary"]["Mass_Total_Wet_kg"],
            "Capex_$M": r["summary"]["Capex_$M"],
            "TCO_P50_$M": r["summary"]["TCO_P50_$M"],
            "Revenue_P50_$M": r["summary"]["Revenue_P50_$M"],
            "Synergy_Rev_P50_$M": r["summary"]["Synergy_Rev_P50_$M"],
            "NPV_Mean_$M": r["summary"]["NPV_Mean_$M"],
            "NPV_P10_$M": r["summary"]["NPV_P10_$M"],
            "IRR_Mean": r["summary"]["IRR_Mean"],
            "P_NPV_Positive": r["summary"]["P_NPV_Positive"],
            "Orbital_$_per_Mtok": r["summary"]["Orbital_$_per_Mtok_P50"],
            "Terrestrial_$_per_Mtok": r["summary"]["Terrestrial_$_per_Mtok"],
        })
    return pd.DataFrame(rows)
