"""
Convert a simulator result into Plotly figure JSON for the frontend.

Each function returns a Plotly figure dict (data + layout) the frontend
can pass directly to Plotly.newPlot.
"""

from __future__ import annotations
from dataclasses import asdict
import math
from typing import Any, Dict, List

import numpy as np
import pandas as pd


def _safe_float(x):
    if isinstance(x, (np.floating, np.integer)):
        x = float(x)
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    return x


def headline_metrics(summary: Dict[str, Any]) -> List[Dict[str, Any]]:
    cards = []
    pct = lambda v: f"{v*100:.0f}%" if v is not None and not (isinstance(v, float) and math.isnan(v)) else "n/a"
    irr = summary.get("IRR_P50")
    cards.append({"label": "NPV (mean)",
                  "value": f"${summary['NPV_Mean_$M']:.0f}M",
                  "tone": "good" if summary['NPV_Mean_$M'] > 0 else "bad"})
    cards.append({"label": "P(NPV > 0)",
                  "value": pct(summary["P_NPV_Positive"]),
                  "tone": "good" if summary["P_NPV_Positive"] >= 0.5
                          else "warn" if summary["P_NPV_Positive"] >= 0.25
                          else "bad"})
    cards.append({"label": "IRR (P50)",
                  "value": pct(irr) if not (isinstance(irr, float)
                                            and math.isnan(irr)) else "n/a"})
    cards.append({"label": "Capex",
                  "value": f"${summary['Capex_$M']:.0f}M"})
    cards.append({"label": "TCO P50",
                  "value": f"${summary['TCO_P50_$M']:.0f}M"})
    cards.append({"label": "Total GPUs",
                  "value": f"{summary['Total_GPUs']}"})
    cards.append({"label": "Wet Mass",
                  "value": f"{summary['Mass_Total_Wet_kg']:.0f} kg"})
    cards.append({"label": "PUE",
                  "value": f"{summary['PUE']:.3f}"})
    cards.append({"label": "Sys availability",
                  "value": f"{summary['Sys_Availability']*100:.2f}%"})
    cards.append({"label": "$/M-tok orbital",
                  "value": (f"${summary['Orbital_$_per_Mtok_P50']:.2f}"
                            if summary['Orbital_$_per_Mtok_P50'] != float('inf')
                            else "∞")})
    cards.append({"label": "$/M-tok terrestrial",
                  "value": f"${summary['Terrestrial_$_per_Mtok']:.2f}"})
    cards.append({"label": "Synergy rev (P50)",
                  "value": f"${summary['Synergy_Rev_P50_$M']:.0f}M"})
    return cards


def fig_mass_cascade(summary: Dict[str, Any]) -> Dict:
    cols = [
        ("Compute",     "Mass_Compute_kg",   "#2c3e50"),
        ("Cooling",     "Mass_Cooling_kg",   "#16a085"),
        ("Power",       "Mass_Power_kg",     "#f39c12"),
        ("Shielding",   "Mass_Shielding_kg", "#8e44ad"),
        ("Comm",        "Mass_Comm_kg",      "#3498db"),
        ("ADCS+Avi",    "Mass_ADCS_Avi_kg",  "#7f8c8d"),
        ("Structure",   "Mass_Structure_kg", "#34495e"),
        ("Propulsion",  "Mass_Propulsion_kg","#c0392b"),
        ("ThermalCyc",  "Mass_ThermalCyc_kg","#27ae60"),
        ("AtomicOx",    "Mass_AtomicOx_kg",  "#9b59b6"),
        ("Deployables", "Mass_Deploy_kg",    "#e67e22"),
        ("Custom",      "Mass_CustomExtras_kg","#1abc9c"),
    ]
    data = [{
        "type": "bar", "orientation": "h",
        "name": label, "x": [_safe_float(summary[col]) or 0],
        "y": [summary["Scenario"].split("\n")[0]],
        "marker": {"color": color}}
        for label, col, color in cols]
    return {
        "data": data,
        "layout": {
            "barmode": "stack",
            "title": "Mass Cascade by Subsystem (kg)",
            "height": 240, "margin": {"t": 40, "b": 30, "l": 80, "r": 10},
            "xaxis": {"title": "Mass (kg)"},
        },
    }


def fig_npv_distribution(mc_df: pd.DataFrame) -> Dict:
    npv_m = (mc_df["npv"] / 1e6).tolist()
    return {
        "data": [{
            "type": "histogram", "x": npv_m, "nbinsx": 35,
            "marker": {"color": "#3498db"},
            "name": "NPV ($M)",
        }],
        "layout": {
            "title": "NPV Distribution (Monte Carlo, $M)",
            "xaxis": {"title": "NPV ($M)"},
            "yaxis": {"title": "Trials"},
            "shapes": [{
                "type": "line", "x0": 0, "x1": 0,
                "yref": "paper", "y0": 0, "y1": 1,
                "line": {"color": "black", "dash": "dash"},
            }],
            "height": 320, "margin": {"t": 40, "b": 50, "l": 60, "r": 10},
        },
    }


def fig_cashflow_trajectory(cm: np.ndarray) -> Dict:
    if cm is None or cm.size == 0:
        return {"data": [], "layout": {"title": "Cumulative cashflow"}}
    median = np.median(cm, axis=0) / 1e6
    p10    = np.quantile(cm, 0.10, axis=0) / 1e6
    p90    = np.quantile(cm, 0.90, axis=0) / 1e6
    cum_med = np.cumsum(median)
    cum_p10 = np.cumsum(p10)
    cum_p90 = np.cumsum(p90)
    x = list(range(len(cum_med)))
    return {
        "data": [
            {"type": "scatter", "mode": "lines", "x": x, "y": cum_p90.tolist(),
             "line": {"color": "rgba(39,174,96,0.0)"},
             "showlegend": False, "name": "P90"},
            {"type": "scatter", "mode": "lines", "x": x, "y": cum_p10.tolist(),
             "line": {"color": "rgba(39,174,96,0.0)"},
             "fill": "tonexty",
             "fillcolor": "rgba(39,174,96,0.2)",
             "name": "P10–P90 band"},
            {"type": "scatter", "mode": "lines+markers",
             "x": x, "y": cum_med.tolist(),
             "line": {"color": "#27ae60", "width": 3},
             "name": "P50"},
        ],
        "layout": {
            "title": "Cumulative Cashflow ($M)",
            "xaxis": {"title": "Year"},
            "yaxis": {"title": "Cumulative ($M)"},
            "shapes": [{
                "type": "line", "x0": x[0], "x1": x[-1],
                "y0": 0, "y1": 0,
                "line": {"color": "black", "dash": "dash"},
            }],
            "height": 320, "margin": {"t": 40, "b": 50, "l": 60, "r": 10},
        },
    }


def fig_synergy_revenue_mix(synergy_breakdown: List[Dict]) -> Dict:
    enabled = [s for s in synergy_breakdown if s["enabled"]]
    if not enabled:
        return {
            "data": [], "layout": {
                "title": "Synergy revenue mix (no synergies enabled)",
                "height": 280,
            }}
    return {
        "data": [{
            "type": "bar",
            "x": [s["name"] for s in enabled],
            "y": [s["rev_$M_total"] for s in enabled],
            "marker": {"color": "#27ae60"},
        }],
        "layout": {
            "title": "Industry Synergy Revenue (lifetime, $M)",
            "yaxis": {"title": "$M"},
            "height": 280, "margin": {"t": 40, "b": 60, "l": 60, "r": 10},
        },
    }


def fig_anomaly_downtime(outcomes_df: pd.DataFrame) -> Dict:
    cols = [
        ("MMOD",  "mmod_downtime_h"),
        ("SPE",   "spe_downtime_h"),
        ("Comm",  "comm_outage_h"),
        ("SEU",   "seu_recompute_h"),
        ("Cyber", "cyber_outage_h"),
        ("Geo",   "geo_stall_months"),
        ("Spec",  "spectrum_outage_h"),
    ]
    means = []
    labels = []
    for label, col in cols:
        if col in outcomes_df.columns:
            v = outcomes_df[col].mean()
            if col == "geo_stall_months":
                v *= 30 * 24
            means.append(_safe_float(v) or 0)
            labels.append(label)
    return {
        "data": [{
            "type": "bar", "x": labels, "y": means,
            "marker": {"color": "#c0392b"},
        }],
        "layout": {
            "title": "Mean Downtime by Anomaly Class (hours)",
            "yaxis": {"title": "Hours"},
            "height": 280, "margin": {"t": 40, "b": 50, "l": 60, "r": 10},
        },
    }


def fig_unit_economics(summary: Dict) -> Dict:
    orb = summary.get("Orbital_$_per_Mtok_P50", 0)
    terr = summary.get("Terrestrial_$_per_Mtok", 0)
    if orb == float("inf"):
        orb = max(terr * 50, 1000)
    return {
        "data": [{
            "type": "bar",
            "x": ["Terrestrial", "Orbital P50"],
            "y": [terr, orb],
            "marker": {"color": ["#c0392b", "#3498db"]},
        }],
        "layout": {
            "title": "$/M-token: Orbital vs Terrestrial",
            "yaxis": {"title": "$ per million output tokens",
                      "type": "log"},
            "height": 280, "margin": {"t": 40, "b": 60, "l": 60, "r": 10},
        },
    }


def fig_power_chain(summary: Dict) -> Dict:
    return {
        "data": [{
            "type": "bar", "name": "IT", "x": ["IT"],
            "y": [_safe_float(summary["Power_IT_kW"])],
            "marker": {"color": "#2c3e50"}},
            {"type": "bar", "name": "Comm", "x": ["Comm"],
             "y": [_safe_float(summary["Power_Comm_kW"])],
             "marker": {"color": "#3498db"}},
            {"type": "bar", "name": "Compressor", "x": ["Compressor"],
             "y": [_safe_float(summary["Power_Compressor_kW"])],
             "marker": {"color": "#16a085"}},
            {"type": "bar", "name": "Solar EOL req", "x": ["Solar EOL req"],
             "y": [_safe_float(summary["Power_Solar_EOL_kW"])],
             "marker": {"color": "#e74c3c"}}],
        "layout": {
            "title": "Power Chain (kW)",
            "yaxis": {"title": "kW"},
            "showlegend": False,
            "height": 280, "margin": {"t": 40, "b": 50, "l": 60, "r": 10},
        },
    }


def chart_bundle(result: Dict) -> Dict:
    """Build the full chart payload returned by /api/simulate."""
    summary = result["summary"]
    mc = result["mc"]
    outcomes_df = pd.DataFrame([asdict(o) for o in result["outcomes"]])
    return {
        "headline": headline_metrics(summary),
        "charts": {
            "mass_cascade":     fig_mass_cascade(summary),
            "npv_distribution": fig_npv_distribution(mc),
            "cashflow":         fig_cashflow_trajectory(result["cashflow_matrix"]),
            "synergy_mix":      fig_synergy_revenue_mix(result["synergy_breakdown"]),
            "anomaly_downtime": fig_anomaly_downtime(outcomes_df),
            "unit_economics":   fig_unit_economics(summary),
            "power_chain":      fig_power_chain(summary),
        },
    }
