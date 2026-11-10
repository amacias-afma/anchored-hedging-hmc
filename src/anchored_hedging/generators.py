"""Generators beyond GBM, and the exact discrete LRM for i.i.d. log-returns.

Merton jump-diffusion (V4): per step
    ln(S_{t+dt}/S_t) = (mu - sigma^2/2 - lam kappa) dt + sigma sqrt(dt) Z + sum_{i<=N} J_i,
    N ~ Poisson(lam dt), J_i ~ N(mu_J, sigma_J^2), kappa = exp(mu_J + sigma_J^2/2) - 1,
so that E[S_{t+dt}/S_t] = exp(mu dt).

Student-t log-returns are deliberately not provided: E[exp(c T_nu)] is infinite for every c > 0,
so E[S_{t+dt}] and Var(S_{t+dt}) do not exist and neither the minimum-variance hedge nor the
expected shortfall of a stock-hedged P&L is defined. (The 2015 Example 4.1 uses unscaled
Student-t log-returns; its results are finite only because the sample is finite.)

Symmetric NIG log-returns (exploratory, research/f1-nig-exploratory.md) are the finite-moment
alternative: per step X = m dt + sqrt(V) Z, V ~ IG(mean delta dt / alpha, shape (delta dt)^2),
so Var X = delta dt / alpha and excess kurtosis 3 / (alpha delta dt); E[exp(X)] is finite for
alpha > 1 and m is set so that E[S_{t+dt}/S_t] = exp(mu dt).
"""

from __future__ import annotations

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.stats import norm, poisson


def merton_kappa(mu_j, sig_j):
    return np.exp(mu_j + 0.5 * sig_j**2) - 1.0


def simulate_merton(s0, mu, sigma, lam, mu_j, sig_j, maturity, n_steps, n_paths, seed):
    rng = np.random.default_rng(seed)
    dt = maturity / n_steps
    drift = (mu - 0.5 * sigma**2 - lam * merton_kappa(mu_j, sig_j)) * dt
    z = rng.standard_normal((n_steps, n_paths))
    nj = rng.poisson(lam * dt, size=(n_steps, n_paths))
    jumps = mu_j * nj + sig_j * np.sqrt(nj) * rng.standard_normal((n_steps, n_paths))
    inc = drift + sigma * np.sqrt(dt) * z + jumps
    return s0 * np.exp(np.vstack([np.zeros(n_paths), np.cumsum(inc, axis=0)]))


def nig_params(sigma, excess_kurtosis, dt):
    """(alpha, delta) of a symmetric NIG step with variance sigma^2 dt and the given excess kurtosis."""
    alpha = np.sqrt(3.0 / (excess_kurtosis * sigma**2 * dt))
    return alpha, sigma**2 * alpha


def simulate_nig(s0, mu, sigma, excess_kurtosis, maturity, n_steps, n_paths, seed):
    """Symmetric NIG log-returns with annual variance sigma^2 and per-step excess kurtosis fixed."""
    rng = np.random.default_rng(seed)
    dt = maturity / n_steps
    alpha, delta = nig_params(sigma, excess_kurtosis, dt)
    if alpha <= 1.0:
        raise ValueError("NIG alpha <= 1: E[exp(X)] infinite")
    m = mu - delta * (alpha - np.sqrt(alpha**2 - 1.0))
    v = rng.wald(delta * dt / alpha, (delta * dt) ** 2, size=(n_steps, n_paths))
    inc = m * dt + np.sqrt(v) * rng.standard_normal((n_steps, n_paths))
    return s0 * np.exp(np.vstack([np.zeros(n_paths), np.cumsum(inc, axis=0)]))


def merton_logret_nodes(mu, sigma, lam, mu_j, sig_j, dt, n_per=800, n_max=8):
    """Quadrature of the one-step log-return: Poisson mixture of normals, equal-probability
    quantile nodes inside each component (moment-matched), mixture weights outside."""
    drift = (mu - 0.5 * sigma**2 - lam * merton_kappa(mu_j, sig_j)) * dt
    probs = (np.arange(n_per) + 0.5) / n_per
    q = norm.ppf(probs)
    q = (q - q.mean()) / q.std()
    nodes, weights = [], []
    pk = poisson.pmf(np.arange(n_max + 1), lam * dt)
    pk = pk / pk.sum()
    for k in range(n_max + 1):
        m = drift + k * mu_j
        sd = np.sqrt(sigma**2 * dt + k * sig_j**2)
        nodes.append(m + sd * q)
        weights.append(np.full(n_per, pk[k] / n_per))
    return np.concatenate(nodes), np.concatenate(weights)


def gbm_logret_nodes(mu, sigma, dt, n_per=2000):
    return merton_logret_nodes(mu, sigma, 0.0, 0.0, 0.0, dt, n_per=n_per, n_max=0)


def lrm_iid_grid(s0, payoff, ret_nodes, ret_weights, r, maturity, n_steps, n_grid=6001,
                 s_bounds=None, width=8.0, return_grid=False):
    """Exact discrete-time minimum-variance recursion for i.i.d. log-returns given by a quadrature.

    Same recursion as ``reference.lrm_price_gbm_grid``; the one-step law is any quadrature
    (``ret_nodes``, ``ret_weights``) of ln(S_{t+dt}/S_t).
    """
    dt = maturity / n_steps
    w = np.asarray(ret_weights, float) / np.sum(ret_weights)
    x_n = np.asarray(ret_nodes, float)
    sd = np.sqrt(np.sum(w * (x_n - np.sum(w * x_n)) ** 2) / dt)
    spread = width * sd * np.sqrt(maturity)
    drift = abs(np.sum(w * x_n)) / dt * maturity
    lo, hi = np.log(s0) - spread - drift, np.log(s0) + spread + drift
    if s_bounds is not None:
        lo, hi = min(lo, np.log(s_bounds[0]) - spread), max(hi, np.log(s_bounds[1]) + spread)
    x = np.linspace(lo, hi, n_grid)
    s = np.exp(x)
    disc = np.exp(-r * dt)
    c = payoff(s)
    phi = np.zeros_like(s)
    for j in range(n_steps):
        spline = None if j == 0 else CubicSpline(x, c)
        e_c, e_cs, e_s, e_s2 = (np.zeros(s.size) for _ in range(4))
        for lo_i in range(0, s.size, 400):
            sl = slice(lo_i, lo_i + 400)
            s_next = s[sl, None] * np.exp(x_n[None, :])
            c_next = payoff(s_next) if j == 0 else spline(np.log(s_next))
            e_c[sl], e_cs[sl] = c_next @ w, (c_next * s_next) @ w
            e_s[sl], e_s2[sl] = s_next @ w, (s_next**2) @ w
        phi = (e_cs - e_c * e_s) / (e_s2 - e_s**2)
        c = disc * (e_c - phi * e_s) + phi * s
    x0 = np.log(s0)
    out = (float(np.interp(x0, x, c)), float(np.interp(x0, x, phi)))
    return out + ((s, c, phi),) if return_grid else out
