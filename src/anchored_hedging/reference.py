"""Exact discrete-time minimum-variance (local-risk-minimising) price under GBM.

Reference solver for the gates: no basis, no sampling. The backward recursion of
``variance.py`` is run on a fine grid in log S, with the true one-step law (Gauss–Hermite) and a
cubic spline for C_{t+dt}.

Why this, and not Black–Scholes, is the truth at finite n: in discrete time the market is
incomplete and the minimal martingale measure is not the risk-neutral measure, so with mu != r
the discrete LRM price differs from Black–Scholes. The difference vanishes as dt -> 0 (first
order in dt). With mu = r the two coincide up to discretisation of the grid.
"""

from __future__ import annotations

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.interpolate import CubicSpline


def lrm_price_gbm_grid(
    s0: float,
    payoff,
    mu: float,
    sigma: float,
    r: float,
    maturity: float,
    n_steps: int,
    n_grid: int = 4001,
    n_quad: int = 80,
    width: float = 8.0,
    return_grid: bool = False,
    s_bounds: tuple[float, float] | None = None,
    n_quad_payoff: int = 4001,
):
    """Return (price, hedge) at t = 0 of the exact discrete-time minimum-variance recursion.

    With ``return_grid=True`` also return ``(s_grid, value, hedge)`` on the whole grid at t = 0,
    i.e. the value and hedge functions with ``n_steps`` steps to maturity. ``s_bounds`` widens
    the grid to cover given states (needed when evaluating late dates on drifted paths; by
    default the grid is centred on ``s0`` and sized by the remaining maturity). The step that
    integrates the (kinked) payoff uses a trapezoidal rule with ``n_quad_payoff`` points on
    [-10, 10] instead of Gauss–Hermite, whose error at the kink is small but systematic.
    """
    dt = maturity / n_steps
    z, w = hermegauss(n_quad)
    w = w / w.sum()
    spread = width * sigma * np.sqrt(maturity)
    drift = abs(mu - 0.5 * sigma**2) * maturity
    lo, hi = np.log(s0) - spread - drift, np.log(s0) + spread + drift
    if s_bounds is not None:
        lo, hi = min(lo, np.log(s_bounds[0]) - spread), max(hi, np.log(s_bounds[1]) + spread)
    x = np.linspace(lo, hi, n_grid)
    s = np.exp(x)
    a = (mu - 0.5 * sigma**2) * dt
    u = sigma * np.sqrt(dt)
    c = payoff(s)
    phi = np.full_like(s, np.nan)
    zt = np.linspace(-10.0, 10.0, n_quad_payoff)
    wt = np.exp(-0.5 * zt**2)
    wt[[0, -1]] *= 0.5
    wt /= wt.sum()
    for j in range(n_steps):
        if j == 0:
            zz, ww = zt, wt
            e_c, e_cs, e_s, e_s2 = (np.zeros(s.size) for _ in range(4))
            for lo in range(0, s.size, 500):
                sl = slice(lo, lo + 500)
                s_next = s[sl, None] * np.exp(a + u * zz)
                c_next = payoff(s_next)
                e_c[sl], e_cs[sl] = c_next @ ww, (c_next * s_next) @ ww
                e_s[sl], e_s2[sl] = s_next @ ww, (s_next**2) @ ww
            var_s = e_s2 - e_s**2
        else:
            s_next = s[:, None] * np.exp(a + u * z)
            c_next = CubicSpline(x, c)(np.log(s_next))
            e_c, e_cs = c_next @ w, (c_next * s_next) @ w
            e_s = s_next @ w
            var_s = (s_next**2) @ w - e_s**2
        phi = (e_cs - e_c * e_s) / var_s
        c = np.exp(-r * dt) * (e_c - phi * e_s) + phi * s
    x0 = np.log(s0)
    out = (float(np.interp(x0, x, c)), float(np.interp(x0, x, phi)))
    if return_grid:
        return out + ((s, c, phi),)
    return out
