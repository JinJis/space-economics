"""
Quantum key distribution (QKD) secure-comms tier.

The orbital DC also acts as a QKD trust node.  Finance / sovereign /
telecom-CA customers pay per key-session for ETSI-grade key delivery.
"""

from __future__ import annotations

from backend.space_dc.synergies.base import SynergyFactor


class QKDSecureCommsSynergy(SynergyFactor):
    name = "QKDSecureComms"
    db_key = "qkd_secure_comms"

    def capex_delta(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["qkd_capex_usd"] * self.scale

    def mass_delta_kg(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["qkd_kg"] * self.scale

    def power_delta_kw(self, ctx) -> float:
        if not self.enabled: return 0.0
        return self.params["qkd_kw"] * self.scale

    def revenue_yr(self, ctx, year) -> float:
        if not self.enabled: return 0.0
        return (self.params["key_sessions_yr"]
                * self.params["rev_per_session_usd"] * self.scale)
