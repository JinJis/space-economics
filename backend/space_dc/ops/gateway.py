"""Ground gateway throughput bottleneck check."""


def gateway_throughput_check(target_tbps: float, gateway_visibility_pct: float,
                             n_satellites: int, gateway_count: int,
                             gateway_link_tbps: float = 2.0) -> dict:
    """Even with optical ISLs in space, traffic ultimately falls through a
    finite ground gateway network."""
    avg_concurrent_links = gateway_visibility_pct * n_satellites
    aggregate_capacity = gateway_count * gateway_link_tbps
    utilization = ((target_tbps * avg_concurrent_links) / aggregate_capacity
                   if aggregate_capacity > 0 else float("inf"))
    return {
        "avg_concurrent_links": avg_concurrent_links,
        "aggregate_ground_tbps": aggregate_capacity,
        "ground_utilization": utilization,
        "bottleneck": utilization > 0.85,
    }
