"""Latency-tier price premium factor."""


def latency_premium_factor(orbit_alt_km: float,
                           gateway_visibility_pct: float) -> float:
    """Inference is largely latency-tolerant, so orbital RTT of 10-50ms is
    rarely a deal-breaker.  But there's a *negative* premium if visibility
    gaps force store-and-forward (queuing latency adds 5-30s)."""
    base_premium = 1.0
    if gateway_visibility_pct < 0.50:
        base_premium *= 0.80
    elif gateway_visibility_pct < 0.70:
        base_premium *= 0.92
    return base_premium
