"""Industry-synergy factor classes (cross-industry partnerships)."""

from backend.space_dc.synergies.base                    import SynergyFactor
from backend.space_dc.synergies.direct_to_cell          import DirectToCellSynergy
from backend.space_dc.synergies.earth_observation       import EarthObservationSynergy
from backend.space_dc.synergies.defense_sovereign       import DefenseSovereignSynergy
from backend.space_dc.synergies.hosted_payload          import HostedPayloadSynergy
from backend.space_dc.synergies.in_space_servicing      import InSpaceServicingSynergy
from backend.space_dc.synergies.qkd_secure_comms        import QKDSecureCommsSynergy
from backend.space_dc.synergies.climate_inference       import ClimateInferenceSynergy
from backend.space_dc.synergies.space_based_solar_power import SpaceBasedSolarPowerSynergy


def all_synergies(db, enabled_names=None, scale=1.0):
    """Build the full roster of synergy factors.

    `enabled_names`:
      - None        -> none enabled (V9-compatible baseline)
      - 'all'       -> all enabled
      - iterable    -> only those class names enabled
    """
    classes = [
        DirectToCellSynergy, EarthObservationSynergy, DefenseSovereignSynergy,
        HostedPayloadSynergy, InSpaceServicingSynergy, QKDSecureCommsSynergy,
        ClimateInferenceSynergy, SpaceBasedSolarPowerSynergy,
    ]
    if enabled_names is None:
        enabled_set = set()
    elif enabled_names == "all":
        enabled_set = {C.__name__ for C in classes}
    else:
        enabled_set = set(enabled_names)
    factors = []
    for C in classes:
        on = C.__name__ in enabled_set
        factors.append(C(db, scale=scale, enabled=on))
    return factors


__all__ = [
    "SynergyFactor", "all_synergies",
    "DirectToCellSynergy", "EarthObservationSynergy",
    "DefenseSovereignSynergy", "HostedPayloadSynergy",
    "InSpaceServicingSynergy", "QKDSecureCommsSynergy",
    "ClimateInferenceSynergy", "SpaceBasedSolarPowerSynergy",
]
