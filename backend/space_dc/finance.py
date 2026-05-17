"""NPV, IRR, payback, MACRS depreciation, debt service utilities."""

from __future__ import annotations
import numpy as np

try:
    from scipy.optimize import brentq
    _HAS_SCIPY = True
except Exception:
    _HAS_SCIPY = False


def npv(cashflows: np.ndarray, discount_rate: float) -> float:
    """Standard NPV; cashflows[0] is t=0."""
    t = np.arange(len(cashflows))
    return float(np.sum(np.asarray(cashflows) / (1 + discount_rate) ** t))


def irr(cashflows: np.ndarray) -> float:
    """Internal rate of return.  Returns NaN if no real solution in [-0.99, 5]."""
    cf = np.asarray(cashflows, dtype=float)
    if (cf > 0).sum() == 0 or (cf < 0).sum() == 0:
        return float("nan")
    f = lambda r: npv(cf, r)
    if _HAS_SCIPY:
        try:
            return float(brentq(f, -0.99, 5.0, maxiter=200, xtol=1e-6))
        except Exception:
            return float("nan")
    lo, hi = -0.99, 5.0
    f_lo, f_hi = f(lo), f(hi)
    if f_lo * f_hi > 0:
        return float("nan")
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = f(mid)
        if abs(f_mid) < 1e-3:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def payback_period(cashflows: np.ndarray) -> float:
    """First year cumulative cashflow turns positive (linear interp)."""
    cum = np.cumsum(cashflows)
    if cum[-1] < 0:
        return float("inf")
    for t in range(1, len(cum)):
        if cum[t] >= 0:
            prev = cum[t - 1]
            return ((t - 1) + (-prev) / (cum[t] - prev)
                    if cum[t] != prev else t)
    return 0.0


def utilization_ramp(year_idx: int, ramp_yrs: int,
                     u0: float, u_ss: float) -> float:
    if ramp_yrs <= 0:
        return u_ss
    if year_idx >= ramp_yrs:
        return u_ss
    return u0 + (u_ss - u0) * (year_idx / ramp_yrs)


def llm_price_at_year(base_price_2026: float, year: int,
                      deflation_rate: float = 0.35) -> float:
    """Token price decays at `deflation_rate` per year from 2026 baseline."""
    yrs_from_2026 = year - 2026
    if yrs_from_2026 <= 0:
        return base_price_2026 * (1 + deflation_rate) ** (-yrs_from_2026)
    return base_price_2026 * (1 - deflation_rate) ** yrs_from_2026


def depreciation_macrs7(capex: float, mission_yrs: int) -> np.ndarray:
    """MACRS 7-year property declining-balance schedule, capped at mission_yrs."""
    macrs7 = [0.1429, 0.2449, 0.1749, 0.1249, 0.0893, 0.0892, 0.0893, 0.0446]
    sched = np.zeros(mission_yrs + 1)
    for i, frac in enumerate(macrs7):
        if i + 1 < len(sched):
            sched[i + 1] = capex * frac
    used = sched.sum()
    if used < capex and len(sched) > 1:
        sched[-1] += (capex - used)
    return sched


def debt_service_schedule(principal: float, rate: float, term_yrs: int,
                          horizon_yrs: int) -> np.ndarray:
    """Constant-payment amortizing loan; returns annual payment vector
    truncated/zero-padded to horizon_yrs+1 (index 0 = drawdown event)."""
    if principal <= 0 or term_yrs <= 0:
        return np.zeros(horizon_yrs + 1)
    if rate == 0:
        pmt = principal / term_yrs
    else:
        pmt = principal * rate / (1 - (1 + rate) ** -term_yrs)
    sched = np.zeros(horizon_yrs + 1)
    for t in range(1, min(term_yrs, horizon_yrs) + 1):
        sched[t] = pmt
    return sched


def sla_revenue_factor(downtime_h_total: float, mission_yrs: int,
                       target_uptime: float, penalty_per_pp: float) -> float:
    """Reduce revenue by SLA penalty if uptime falls below contract."""
    actual_uptime = max(0.0, 1.0 - downtime_h_total / (mission_yrs * 8760))
    pp_below = max(0.0, target_uptime - actual_uptime) * 100
    penalty = min(0.50, pp_below * penalty_per_pp)
    return 1.0 - penalty
