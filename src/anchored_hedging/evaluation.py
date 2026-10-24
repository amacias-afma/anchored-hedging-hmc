"""Out-of-sample evaluation of a fitted (value, hedge) pair on fresh paths.

Local residual at date j (seller, discounted to t_j):

    e_j = C_j(S_j) + phi_j(S_j) (e^{-r dt} S_{j+1} - S_j) - e^{-r dt} C_{j+1}(S_{j+1}),   C_n = payoff.

The minimum-variance (LRM) pair makes E[e_j | S_j] = 0 and minimises Var(e_j | S_j) for every j,
so for any other pair Var(e_j) = E[Var(e_j|S_j)] + Var(E[e_j|S_j]) is at least the LRM value:
the true LRM gives a *lower bound* on the out-of-sample local variance, attained only by a
calibrated model. The terminal P&L variance is not such a bound when mu != r (the global
mean-variance hedge can beat LRM on it), so it is reported but not used to calibrate case 1.
"""

from __future__ import annotations

import numpy as np


def local_residuals(paths, r, dt, value_fn, hedge_fn, payoff):
    """Array (n, N) of discounted-to-t_j local residuals e_j on the given paths."""
    paths = np.asarray(paths, float)
    n = paths.shape[0] - 1
    disc = np.exp(-r * dt)
    out = np.empty((n, paths.shape[1]))
    c_next = payoff(paths[-1])
    for j in range(n - 1, -1, -1):
        s, s1 = paths[j], paths[j + 1]
        c_now = value_fn(j, s)
        out[j] = c_now + hedge_fn(j, s) * (s1 * disc - s) - disc * c_next
        c_next = c_now
    return out


def local_variance_summary(e, r, dt):
    """Sum over dates of discount^2-weighted local variances, and the largest |mean| of e_j."""
    n = e.shape[0]
    w = np.exp(-2 * r * dt * np.arange(n))
    return float(np.sum(w * e.var(axis=1))), float(np.max(np.abs(e.mean(axis=1))))
