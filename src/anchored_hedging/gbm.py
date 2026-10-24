"""Geometric Brownian motion under the physical measure, and Black–Scholes references.

The Black–Scholes formulas are the known truth for the V1/V2 gates: under GBM the
locally-risk-minimising (minimal martingale measure) price is the Black–Scholes price for any
physical drift ``mu``.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import norm


def simulate_gbm(
    s0: float,
    mu: float,
    sigma: float,
    maturity: float,
    n_steps: int,
    n_paths: int,
    seed: int,
) -> np.ndarray:
    """Simulate GBM paths under P.

    Returns an array of shape ``(n_steps + 1, n_paths)``; row ``j`` is the cross-section at
    date ``t_j = j * maturity / n_steps``. Exact log-normal increments, no discretisation bias.
    """
    rng = np.random.default_rng(seed)
    dt = maturity / n_steps
    z = rng.standard_normal((n_steps, n_paths))
    log_increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    log_paths = np.vstack([np.zeros(n_paths), np.cumsum(log_increments, axis=0)])
    return s0 * np.exp(log_paths)


def _d1_d2(s, k, r, sigma, tau):
    s = np.asarray(s, dtype=float)
    d1 = (np.log(s / k) + (r + 0.5 * sigma**2) * tau) / (sigma * np.sqrt(tau))
    return d1, d1 - sigma * np.sqrt(tau)


def bs_call_price(s, k: float, r: float, sigma: float, tau: float):
    """Black–Scholes price of a European call with time to maturity ``tau``."""
    if tau <= 0:
        return np.maximum(np.asarray(s, dtype=float) - k, 0.0)
    d1, d2 = _d1_d2(s, k, r, sigma, tau)
    return s * norm.cdf(d1) - k * np.exp(-r * tau) * norm.cdf(d2)


def bs_call_delta(s, k: float, r: float, sigma: float, tau: float):
    """Black–Scholes delta of a European call with time to maturity ``tau``."""
    if tau <= 0:
        return (np.asarray(s, dtype=float) > k).astype(float)
    d1, _ = _d1_d2(s, k, r, sigma, tau)
    return norm.cdf(d1)
