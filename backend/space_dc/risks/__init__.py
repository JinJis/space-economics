"""Monte Carlo risk factor classes."""

from backend.space_dc.risks.base             import RiskFactor, RiskOutcome
from backend.space_dc.risks.launch_failure   import LaunchFailureRisk
from backend.space_dc.risks.kessler          import KesslerCascadeRisk
from backend.space_dc.risks.mmod             import MMODRisk
from backend.space_dc.risks.seu              import SEURisk
from backend.space_dc.risks.spe              import SPERisk
from backend.space_dc.risks.battery_shock    import BatteryShockRisk
from backend.space_dc.risks.comm_outage      import CommOutageRisk
from backend.space_dc.risks.gpu_attrition    import GPUAttritionRisk
from backend.space_dc.risks.geopolitical     import GeopoliticalRisk
from backend.space_dc.risks.cyber            import CyberAttackRisk
from backend.space_dc.risks.supply_chain     import SupplyChainRisk
from backend.space_dc.risks.tech_obsolescence import TechObsolescenceRisk
from backend.space_dc.risks.token_crash      import TokenPriceCrashRisk
from backend.space_dc.risks.light_pollution  import LightPollutionRegRisk
from backend.space_dc.risks.spectrum         import SpectrumInterferenceRisk


def default_risk_pipeline(db):
    """Standard ordered roster of risk factors.

    Order matters because some risks share state via the `ctx` dict
    (e.g. KesslerCascade pre-amplifies MMOD flux; in-space-servicing
    synergy pre-sets the obsolescence mitigation).
    """
    return [
        LaunchFailureRisk(db),
        KesslerCascadeRisk(db),       # writes ctx['kessler_*']
        MMODRisk(db),                 # reads ctx['kessler_flux_mult']
        SEURisk(db),
        SPERisk(db),
        BatteryShockRisk(db),
        CommOutageRisk(db),
        GPUAttritionRisk(db),
        GeopoliticalRisk(db),
        CyberAttackRisk(db),
        SupplyChainRisk(db),
        TechObsolescenceRisk(db),     # reads ctx['obsolescence_mitigation_pct']
        TokenPriceCrashRisk(db),
        LightPollutionRegRisk(db),
        SpectrumInterferenceRisk(db),
    ]


__all__ = [
    "RiskFactor", "RiskOutcome", "default_risk_pipeline",
    "LaunchFailureRisk", "KesslerCascadeRisk", "MMODRisk", "SEURisk",
    "SPERisk", "BatteryShockRisk", "CommOutageRisk", "GPUAttritionRisk",
    "GeopoliticalRisk", "CyberAttackRisk", "SupplyChainRisk",
    "TechObsolescenceRisk", "TokenPriceCrashRisk",
    "LightPollutionRegRisk", "SpectrumInterferenceRisk",
]
