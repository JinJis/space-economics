"""
Preset scenario suite.

Beyond the V9 baselines, we include scenarios that exercise the new
synergy factors so the dashboard can visualize their effect.
"""

from __future__ import annotations
import math
from typing import Dict, List

from backend.space_dc.simulator import simulate


# Each scenario tuple:
#  (name, target_tps, target_tbps, model, orbit, launcher, cooling_mode,
#   enabled_synergies, include_refuel_port)
SCENARIOS = [
    ("LEO 500 / Falcon9\nLlama-70B 100k TPS",
     100_000, 20, "Llama-3-70B_FP8", "LEO_500km", "falcon9", "active",
     None, False),
    ("SSO 700 / Falcon9\nLlama-70B 100k TPS",
     100_000, 20, "Llama-3-70B_FP8", "SSO_700km", "falcon9", "active",
     None, False),
    ("SSO 700 / Starship\nGPT-4 50k TPS + D2C+EO+Sov",
     50_000,  50, "GPT-4-Class_INT4", "SSO_700km", "starship", "active",
     ["DirectToCellSynergy", "EarthObservationSynergy",
      "DefenseSovereignSynergy"], False),
    ("VLEO 350 / Starship\nMistral-L 80k TPS + Hosted+Servicing",
     80_000,  30, "Mistral-Large_INT8", "VLEO_350km", "starship", "active",
     ["HostedPayloadSynergy", "InSpaceServicingSynergy"], True),
    ("MEO 2000 / FalconHeavy\nGPT-4 30k TPS (passive cool, QKD+Climate+SBSP)",
     30_000,  40, "GPT-4-Class_INT4", "MEO_2000km", "falcon_heavy", "passive",
     ["QKDSecureCommsSynergy", "ClimateInferenceSynergy",
      "SpaceBasedSolarPowerSynergy"], False),
]


def run_all_scenarios(mc_trials: int = 1000) -> List[Dict]:
    results = []
    for s in SCENARIOS:
        (name, tps, tbps, model, orbit, launcher, cool, syn, refuel) = s
        r = simulate(
            scenario_name=name, target_tps=tps, target_tbps=tbps,
            model_n=model, orbit_n=orbit, launcher_n=launcher,
            cooling_mode=cool, mc_trials=mc_trials,
            enabled_synergies=syn, include_refuel_port=refuel)
        results.append(r)
        sm = r["summary"]
        irr_p50 = sm["IRR_P50"]
        irr_str = f"{irr_p50*100:.1f}%" if not math.isnan(irr_p50) else "n/a"
        print(f"[ok] {name.splitlines()[0]:<48s}  "
              f"GPUs={sm['Total_GPUs']:6d}  "
              f"WetMass={sm['Mass_Total_Wet_kg']:8.0f} kg  "
              f"NPV(mean)=${sm['NPV_Mean_$M']:8.1f}M  "
              f"P(NPV>0)={sm['P_NPV_Positive']:.1%}  "
              f"IRR(p50)={irr_str}")
    return results
