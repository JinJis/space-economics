"""Power Usage Effectiveness for an orbital DC."""

def compute_pue(it_kw: float, cooling_kw: float, comm_kw: float,
                avionics_kw: float) -> float:
    """For an orbital DC, 'facility overhead' includes compressor, comm
    transceivers, avionics, and power-chain conversion losses (already
    netted in our power chain so we exclude here)."""
    if it_kw <= 0:
        return float("inf")
    return (it_kw + cooling_kw + comm_kw + avionics_kw) / it_kw
