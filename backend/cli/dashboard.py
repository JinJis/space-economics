"""
16-panel matplotlib dashboard.

Panels 1-12 mirror the legacy V9 dashboard.  Panels 13-16 are new:

    13. Synergy revenue mix per scenario (stacked bar)
    14. Industry-tier $/M-token vs base orbital and terrestrial
    15. Hosted-payload economics: capex / mass savings
    16. Servicing-extended-mission NPV uplift
"""

from __future__ import annotations
from dataclasses import asdict
from typing import Dict, List, Optional, Tuple

import math
import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")           # headless safe
import matplotlib.pyplot as plt

from backend.space_dc.tech_curves import TECH_CURVES, interp_tech


def plot_dashboard(results: List[Dict],
                   tornado_df: Optional[pd.DataFrame] = None,
                   trajectory_df: Optional[pd.DataFrame] = None,
                   breakeven: Optional[Tuple[np.ndarray, Dict]] = None,
                   save_path: Optional[str] = None) -> None:
    """16-panel professional dashboard."""
    plt.style.use("seaborn-v0_8-whitegrid")
    fig = plt.figure(figsize=(28, 30))
    summaries = pd.DataFrame([r["summary"] for r in results])
    scenarios = summaries["Scenario"].tolist()
    n = len(scenarios)
    title_font = {"weight": "bold", "size": 12}
    short_names = [s.split("\n")[0] for s in scenarios]
    palette = ["#2c3e50", "#16a085", "#f39c12", "#8e44ad", "#3498db",
               "#7f8c8d", "#34495e", "#c0392b", "#27ae60", "#9b59b6", "#e67e22"]

    # ---- Panel 1: Mass cascade ------------------------------------------
    ax1 = plt.subplot(6, 3, 1)
    mass_cols = ["Mass_Compute_kg", "Mass_Cooling_kg", "Mass_Power_kg",
                 "Mass_Shielding_kg", "Mass_Comm_kg", "Mass_ADCS_Avi_kg",
                 "Mass_Structure_kg", "Mass_Propulsion_kg",
                 "Mass_ThermalCyc_kg", "Mass_AtomicOx_kg", "Mass_Deploy_kg"]
    summaries.set_index("Scenario")[mass_cols].plot(
        kind="barh", stacked=True, ax=ax1, color=palette, edgecolor="white")
    ax1.set_title("1. Wet Mass Cascade by Subsystem", fontdict=title_font)
    ax1.set_xlabel("Mass (kg)")
    ax1.legend(["Compute", "Cooling", "Power", "Shielding", "Comm",
                "ADCS+Avi", "Structure", "Propellant+Tank",
                "ThermalCyc", "AtomicOx", "Deployables"],
               loc="lower right", fontsize=7, ncol=2)

    # ---- Panel 2: Power chain -------------------------------------------
    ax2 = plt.subplot(6, 3, 2)
    pow_cols = ["Power_IT_kW", "Power_Comm_kW", "Power_Compressor_kW"]
    summaries.set_index("Scenario")[pow_cols].plot(
        kind="bar", stacked=True, ax=ax2,
        color=["#2c3e50", "#3498db", "#16a085"], edgecolor="white")
    ax2.plot(range(n), summaries["Power_Solar_EOL_kW"],
             color="#e74c3c", marker="D", markersize=8, lw=2,
             label="Required Solar EOL (kW)")
    ax2.set_title("2. Power Chain: Load vs Required Solar EOL",
                  fontdict=title_font)
    ax2.set_ylabel("Power (kW)")
    ax2.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
    ax2.legend(["IT", "Comm", "Compressor", "Solar EOL"],
               loc="upper left", fontsize=7)

    # ---- Panel 3: Profit MC distribution --------------------------------
    ax3 = plt.subplot(6, 3, 3)
    box_data = [r["mc"]["profit"] / 1e6 for r in results]
    bp = ax3.boxplot(box_data, labels=short_names,
                     showmeans=True, patch_artist=True, widths=0.55)
    for patch, c in zip(bp["boxes"], palette[:n]):
        patch.set_facecolor(c); patch.set_alpha(0.7)
    ax3.axhline(0, color="black", lw=1.5, ls="--")
    ax3.set_title("3. Mission Profit Distribution (MC, $M)",
                  fontdict=title_font)
    ax3.set_ylabel("Profit ($M)")
    plt.setp(ax3.get_xticklabels(), rotation=15, ha="right", fontsize=8)
    for i, r in enumerate(results, start=1):
        ax3.text(i, ax3.get_ylim()[1] * 0.92,
                 f"P(profit)={r['summary']['P_Profitable']:.0%}",
                 ha="center", fontsize=8, weight="bold")

    # ---- Panel 4: Anomaly heatmap ---------------------------------------
    ax4 = plt.subplot(6, 3, 4)
    rows = []
    for r in results:
        df_o = pd.DataFrame([asdict(o) for o in r["outcomes"]])
        rows.append({
            "Scenario": r["summary"]["Scenario"],
            "MMOD":  df_o["mmod_downtime_h"].mean(),
            "SPE":   df_o["spe_downtime_h"].mean(),
            "Comm":  df_o["comm_outage_h"].mean(),
            "SEU":   df_o["seu_recompute_h"].mean(),
            "Cyber": df_o["cyber_outage_h"].mean(),
            "Geo":   df_o["geo_stall_months"].mean() * 30 * 24,
            "Spec":  df_o["spectrum_outage_h"].mean(),
            "LaunchFail": (df_o["launch_failed"].mean()
                           * r["summary"]["MissionYrs"] * 8760),
        })
    heat = pd.DataFrame(rows).set_index("Scenario")
    im = ax4.imshow(heat.values, aspect="auto", cmap="OrRd")
    ax4.set_xticks(range(len(heat.columns)))
    ax4.set_xticklabels(heat.columns, fontsize=8)
    ax4.set_yticks(range(len(heat)))
    ax4.set_yticklabels(short_names, fontsize=7)
    ax4.set_title("4. Mean Downtime by Anomaly Class (hours)",
                  fontdict=title_font)
    for i in range(heat.shape[0]):
        for j in range(heat.shape[1]):
            v = heat.values[i, j]
            ax4.text(j, i, f"{v:.0f}", ha="center", va="center",
                     color="white" if v > heat.values.max() * 0.5 else "black",
                     fontsize=7)
    plt.colorbar(im, ax=ax4, fraction=0.04, pad=0.04)

    # ---- Panel 5: TCO vs Revenue P50/P90 --------------------------------
    ax5 = plt.subplot(6, 3, 5)
    x = np.arange(n); w = 0.27
    ax5.bar(x - w, summaries["TCO_P50_$M"],     w, label="TCO P50",
            color="#34495e")
    ax5.bar(x,     summaries["TCO_P90_$M"],     w, label="TCO P90",
            color="#c0392b")
    ax5.bar(x + w, summaries["Revenue_P50_$M"], w, label="Revenue P50",
            color="#27ae60")
    ax5.set_xticks(x)
    ax5.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
    ax5.set_ylabel("$M (mission)")
    ax5.set_title("5. TCO P50/P90 vs LLM Revenue P50", fontdict=title_font)
    ax5.legend(fontsize=8)

    # ---- Panel 6: Unit economics ----------------------------------------
    ax6 = plt.subplot(6, 3, 6)
    tco_per = summaries["TCO_per_$1_Rev_P50"].clip(upper=10)
    bar_colors = ["#27ae60" if v < 1.0 else "#f39c12" if v < 3.0 else "#c0392b"
                  for v in tco_per]
    bars = ax6.bar(short_names, tco_per, color=bar_colors, edgecolor="black")
    ax6.axhline(1.0, color="black", ls="--", lw=2, label="Break-even")
    ax6.set_ylabel("TCO per $1 Revenue (USD)")
    ax6.set_title("6. Unit Economics: $TCO per $1 Revenue (P50)",
                  fontdict=title_font)
    plt.setp(ax6.get_xticklabels(), rotation=15, ha="right", fontsize=8)
    for b, v in zip(bars, summaries["TCO_per_$1_Rev_P50"]):
        label = f"${v:.2f}" if v < 100 else "∞"
        ax6.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05, label,
                 ha="center", weight="bold", fontsize=8)
    ax6.legend(loc="upper right", fontsize=8)

    # ---- Panel 7: NPV distribution + IRR --------------------------------
    ax7 = plt.subplot(6, 3, 7)
    npv_data = [r["mc"]["npv"] / 1e6 for r in results]
    bp = ax7.boxplot(npv_data, labels=short_names, patch_artist=True,
                     showmeans=True, widths=0.55)
    for patch, c in zip(bp["boxes"], palette[:n]):
        patch.set_facecolor(c); patch.set_alpha(0.7)
    ax7.axhline(0, color="black", lw=1.5, ls="--")
    ax7.set_title("7. NPV Distribution @ WACC=12% ($M, MC)",
                  fontdict=title_font)
    ax7.set_ylabel("NPV ($M)")
    plt.setp(ax7.get_xticklabels(), rotation=15, ha="right", fontsize=8)
    for i, r in enumerate(results, start=1):
        irr_str = (f"IRR={r['summary']['IRR_P50']*100:.0f}%"
                   if not math.isnan(r['summary']['IRR_P50'])
                   else "IRR=n/a")
        ax7.text(i, ax7.get_ylim()[1] * 0.92, irr_str,
                 ha="center", fontsize=8, weight="bold")

    # ---- Panel 8: Tornado sensitivity -----------------------------------
    ax8 = plt.subplot(6, 3, 8)
    if tornado_df is not None and not tornado_df.empty:
        axes_unique = tornado_df["axis"].unique()
        labels, lows, highs = [], [], []
        for a in axes_unique:
            sub = tornado_df[tornado_df["axis"] == a]
            lo = sub[sub["direction"] == "low"]["delta_vs_base"]
            hi = sub[sub["direction"] == "high"]["delta_vs_base"]
            if lo.empty or hi.empty:
                continue
            labels.append(a.replace("_", " ").split(".")[-1])
            lows.append(lo.iloc[0])
            highs.append(hi.iloc[0])
        order = np.argsort([abs(l) + abs(h)
                            for l, h in zip(lows, highs)])[::-1]
        labels = [labels[i] for i in order]
        lows = [lows[i] for i in order]
        highs = [highs[i] for i in order]
        y = np.arange(len(labels))
        ax8.barh(y, lows, color="#c0392b", label="-20%", alpha=0.85)
        ax8.barh(y, highs, color="#27ae60", label="+20%", alpha=0.85)
        ax8.set_yticks(y); ax8.set_yticklabels(labels, fontsize=7)
        ax8.axvline(0, color="black", lw=1.5)
        ax8.set_xlabel("Δ NPV mean ($M)")
        ax8.set_title("8. Tornado: ±20% sensitivity on NPV",
                      fontdict=title_font)
        ax8.legend(fontsize=8, loc="lower right")
    else:
        ax8.text(0.5, 0.5, "Tornado data not provided",
                 ha="center", va="center", transform=ax8.transAxes)
        ax8.set_title("8. Tornado: ±20% sensitivity on NPV",
                      fontdict=title_font)

    # ---- Panel 9: Tech learning curves ----------------------------------
    ax9 = plt.subplot(6, 3, 9)
    yrs = np.arange(2024, 2036)
    for cname, lbl, color in [
        ("launch_cost_kg",       "Launch $/kg",          "#c0392b"),
        ("gpu_tflops_per_w",     "GPU TFLOPS/W",         "#3498db"),
        ("solar_w_per_kg",       "Solar W/kg",           "#f39c12"),
        ("battery_wh_per_kg",    "Battery Wh/kg",        "#9b59b6"),
        ("optical_usd_per_tbps", "Optical $/Tbps",       "#16a085"),
        ("d2c_subscribers_b",    "D2C subs (B)",         "#27ae60"),
        ("eo_imagery_pb_day",    "EO PB/day",            "#e67e22"),
    ]:
        vals = np.array([interp_tech(cname, y) for y in yrs])
        norm = vals / vals[2]   # 2026 = 1.0
        ax9.plot(yrs, norm, marker="o", label=lbl, color=color, lw=2)
    llm = np.array([interp_tech("llm_price_multiplier", y) for y in yrs])
    ax9.plot(yrs, llm, marker="s", lw=2, color="#2c3e50",
             label="LLM token-price index")
    ax9.set_yscale("log")
    ax9.axhline(1.0, color="black", lw=0.7, ls=":")
    ax9.axvline(2026, color="black", lw=0.7, ls=":")
    ax9.set_title("9. Tech & Industry Curves (log, normalized to 2026)",
                  fontdict=title_font)
    ax9.set_ylabel("× 2026 baseline")
    ax9.legend(fontsize=6, loc="lower left", ncol=2)

    # ---- Panel 10: Break-even surface -----------------------------------
    ax10 = plt.subplot(6, 3, 10)
    if breakeven is not None:
        Z, meta = breakeven
        ax_x = meta["axis_x"]; ax_y = meta["axis_y"]
        im = ax10.imshow(Z, origin="lower", aspect="auto",
                         extent=[ax_x[2][0], ax_x[2][-1],
                                 ax_y[2][0], ax_y[2][-1]],
                         cmap="RdYlGn", vmin=0, vmax=1)
        try:
            cs = ax10.contour(ax_x[2], ax_y[2], Z, levels=[0.25, 0.5, 0.75],
                              colors="black", linewidths=1)
            ax10.clabel(cs, inline=True, fontsize=7)
        except Exception:
            pass
        ax10.set_xlabel(f"{ax_x[0]}.{ax_x[1]}")
        ax10.set_ylabel(f"{ax_y[0]}.{ax_y[1]}")
        ax10.set_title("10. Break-even Surface: P(NPV > 0)",
                       fontdict=title_font)
        plt.colorbar(im, ax=ax10, fraction=0.04, pad=0.04)
    else:
        ax10.text(0.5, 0.5, "Break-even data not provided",
                  ha="center", va="center", transform=ax10.transAxes)
        ax10.set_title("10. Break-even Surface", fontdict=title_font)

    # ---- Panel 11: Multi-year cashflow trajectory -----------------------
    ax11 = plt.subplot(6, 3, 11)
    for r, sn in zip(results, short_names):
        cm = r.get("cashflow_matrix")
        if cm is None or cm.size == 0:
            continue
        med = np.median(cm, axis=0) / 1e6
        cum = np.cumsum(med)
        x = np.arange(len(cum))
        ax11.plot(x, cum, marker="o", lw=2, label=sn)
    ax11.axhline(0, color="black", lw=1.2, ls="--")
    ax11.set_title("11. Cumulative Cashflow Trajectory (P50, $M)",
                   fontdict=title_font)
    ax11.set_xlabel("Year")
    ax11.set_ylabel("Cumulative cashflow ($M)")
    ax11.legend(fontsize=7, loc="lower right")

    # ---- Panel 12: Tech trajectory cost / M-token -----------------------
    ax12 = plt.subplot(6, 3, 12)
    if trajectory_df is not None and not trajectory_df.empty:
        ax12.plot(trajectory_df["year"], trajectory_df["Orbital_$_per_Mtok"],
                  marker="o", lw=2, color="#3498db",
                  label="Orbital $/M-tok (P50)")
        ax12.plot(trajectory_df["year"],
                  trajectory_df["Terrestrial_$_per_Mtok"],
                  marker="s", lw=2, color="#c0392b",
                  label="Terrestrial $/M-tok (benchmark)")
        ax12.set_yscale("log")
        ax12.set_xlabel("Launch year")
        ax12.set_ylabel("$ per million output tokens (log)")
        ax12.set_title("12. Orbital vs Terrestrial Cost / M-token",
                       fontdict=title_font)
        ax12.legend(fontsize=8)
    else:
        ax12.text(0.5, 0.5, "Trajectory data not provided",
                  ha="center", va="center", transform=ax12.transAxes)
        ax12.set_title("12. Cost / M-token Trajectory", fontdict=title_font)

    # ---- Panel 13: Synergy revenue mix (NEW) ----------------------------
    ax13 = plt.subplot(6, 3, 13)
    syn_rows = []
    syn_names_set = set()
    for r in results:
        d = {sb["name"]: sb["rev_$M_total"] for sb in r["synergy_breakdown"]}
        syn_names_set.update(d.keys())
        syn_rows.append({**{"Scenario": r["summary"]["Scenario"]}, **d})
    syn_df = pd.DataFrame(syn_rows).fillna(0)
    syn_names = sorted(syn_names_set)
    if syn_names:
        syn_df.set_index("Scenario")[syn_names].plot(
            kind="bar", stacked=True, ax=ax13,
            color=palette[:len(syn_names)], edgecolor="white")
        ax13.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
        ax13.set_ylabel("Lifetime synergy revenue ($M)")
        ax13.set_title("13. Industry Synergy Revenue Mix",
                       fontdict=title_font)
        ax13.legend(fontsize=7, loc="upper left", ncol=2)
    else:
        ax13.text(0.5, 0.5, "No synergies enabled in scenario suite",
                  ha="center", va="center", transform=ax13.transAxes)
        ax13.set_title("13. Industry Synergy Revenue Mix",
                       fontdict=title_font)

    # ---- Panel 14: Industry-tier $/M-token vs base + terrestrial --------
    ax14 = plt.subplot(6, 3, 14)
    bars_x = np.arange(n); w = 0.27
    orb = summaries["Orbital_$_per_Mtok_P50"].clip(upper=200)
    terr = summaries["Terrestrial_$_per_Mtok"].clip(upper=200)
    # Effective $/M-tok with synergy revenue counted as a cost-offset
    syn_offset = (summaries["Synergy_Rev_P50_$M"]
                  / summaries["Revenue_Max_$M"].clip(lower=1)
                  * summaries["Orbital_$_per_Mtok_P50"]).fillna(0)
    eff = (summaries["Orbital_$_per_Mtok_P50"] - syn_offset).clip(lower=0,
                                                                   upper=200)
    ax14.bar(bars_x - w, terr, w, label="Terrestrial", color="#c0392b")
    ax14.bar(bars_x,     orb,  w, label="Orbital base", color="#3498db")
    ax14.bar(bars_x + w, eff,  w, label="Orbital w/ synergy", color="#27ae60")
    ax14.set_yscale("log")
    ax14.set_xticks(bars_x)
    ax14.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
    ax14.set_ylabel("$/M-tok (log, clipped)")
    ax14.set_title("14. $/M-token: Terrestrial vs Orbital ± Synergy",
                   fontdict=title_font)
    ax14.legend(fontsize=8)

    # ---- Panel 15: Hosted-payload + servicing economics (NEW) -----------
    ax15 = plt.subplot(6, 3, 15)
    rows = []
    for r in results:
        sb = {s["name"]: s for s in r["synergy_breakdown"]}
        rows.append({
            "Scenario": r["summary"]["Scenario"],
            "Bus mass savings (kg)": r["summary"].get("Mass_BusSavings_kg", 0),
            "Synergy capex ($M)": r["summary"].get("Synergy_Capex_$M", 0),
            "Hosted payload": "HostedPayload" in sb,
            "In-space servicing": "InSpaceServicing" in sb,
        })
    rows_df = pd.DataFrame(rows).set_index("Scenario")
    rows_df[["Bus mass savings (kg)", "Synergy capex ($M)"]].plot(
        kind="bar", ax=ax15,
        color=["#16a085", "#e67e22"], edgecolor="white")
    ax15.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
    ax15.set_title("15. Hosted-Payload Bus Savings & Synergy Capex",
                   fontdict=title_font)
    ax15.set_ylabel("kg / $M")
    ax15.legend(fontsize=7)

    # ---- Panel 16: Engineering risk derate (NEW) ------------------------
    ax16 = plt.subplot(6, 3, 16)
    bars_x = np.arange(n); w = 0.32
    thcyc_ratio = summaries["ThermalCyc_Ratio"].clip(upper=4)
    atox = summaries["AtomicOx_Above_Thresh"].astype(int)
    avail = (1.0 - summaries["Sys_Availability"]) * 100
    ax16.bar(bars_x - w, thcyc_ratio, w,
             label="Thermal-cycle / budget ratio", color="#9b59b6")
    ax16.bar(bars_x,     atox, w,
             label="Atomic-O above threshold (0/1)", color="#16a085")
    ax16.bar(bars_x + w, avail, w,
             label="Unavail. (% × 100)", color="#c0392b")
    ax16.set_xticks(bars_x)
    ax16.set_xticklabels(short_names, rotation=15, ha="right", fontsize=8)
    ax16.set_title("16. New Engineering Factor Pressure",
                   fontdict=title_font)
    ax16.legend(fontsize=7, loc="upper left")

    # ---- Panel 17: Trajectory revenue split (extra) ----------------------
    ax17 = plt.subplot(6, 3, 17)
    if trajectory_df is not None and not trajectory_df.empty:
        ax17.plot(trajectory_df["year"], trajectory_df["Revenue_P50_$M"],
                  marker="o", lw=2, color="#3498db", label="LLM Revenue P50")
        ax17.plot(trajectory_df["year"], trajectory_df["Synergy_Rev_P50_$M"],
                  marker="s", lw=2, color="#27ae60", label="Synergy Revenue P50")
        ax17.set_xlabel("Launch year")
        ax17.set_ylabel("$M (mission)")
        ax17.set_title("17. Revenue Composition Trajectory",
                       fontdict=title_font)
        ax17.legend(fontsize=8)
    else:
        ax17.text(0.5, 0.5, "Trajectory data not provided",
                  ha="center", va="center", transform=ax17.transAxes)
        ax17.set_title("17. Revenue Composition Trajectory",
                       fontdict=title_font)

    # ---- Panel 18: P(NPV>0) summary --------------------------------------
    ax18 = plt.subplot(6, 3, 18)
    p_npv = summaries["P_NPV_Positive"] * 100
    bar_colors = ["#27ae60" if v >= 50 else "#f39c12" if v >= 25 else "#c0392b"
                  for v in p_npv]
    bars = ax18.bar(short_names, p_npv, color=bar_colors, edgecolor="black")
    for b, v in zip(bars, p_npv):
        ax18.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5,
                  f"{v:.0f}%", ha="center", weight="bold", fontsize=8)
    ax18.axhline(50, color="black", ls="--", lw=1)
    ax18.set_ylabel("P(NPV>0) (%)")
    ax18.set_ylim(0, 110)
    ax18.set_title("18. Probability NPV > 0 by Scenario",
                   fontdict=title_font)
    plt.setp(ax18.get_xticklabels(), rotation=15, ha="right", fontsize=8)

    plt.suptitle("Space Data Center — Modular Simulator with Industry Synergies",
                 fontsize=20, weight="bold", y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.985])
    if save_path:
        plt.savefig(save_path, dpi=120, bbox_inches="tight")
        print(f"[saved] {save_path}")
