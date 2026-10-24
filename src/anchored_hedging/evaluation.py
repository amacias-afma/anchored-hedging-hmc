"""Out-of-sample evaluation of a fitted (value, hedge) pair on fresh paths.

Local residual at date j (seller, discounted to t_j), against a continuation value ``C^next``:

    e_j = C_j(S_j) + phi_j(S_j) (e^{-r dt} S_{j+1} - S_j) - e^{-r dt} C^next_{j+1}(S_{j+1}).

Two uses, and the difference matters:

* **Self-consistent** (``C^next`` = the model's own C_{j+1}): what a desk would compute. The sum of
  local variances is *not* bounded below by the exact LRM — a model with a flatter continuation
  value can have smaller residuals for that reason alone (seen with biased fits at high Sharpe).
  Not a calibration metric.
* **Against the truth** (``C^next`` = exact LRM C_{j+1}, synthetic rungs only): for every date the
  exact LRM pair minimises Var(e_j), since Var(e_j) = E[Var(e_j|S_j)] + Var(E[e_j|S_j]) and both
  terms are minimised by it. The ratio to the exact LRM is >= 1 and equals 1 only if calibrated.

Without a truth (historical data), the backtest is the pair of LRM moment conditions,
E[e_j | S_j] = 0 and E[e_j dS~_j | S_j] = 0, tested out of sample within quantile bins of S_j
(``moment_tstats``): under a calibrated model the bin t-statistics are noise (RMS <= about 1).
"""

from __future__ import annotations

import numpy as np


def local_residuals(paths, r, dt, value_fn, hedge_fn, payoff, next_value_fn=None):
    """Array (n, N) of local residuals e_j. ``next_value_fn(j+1, s)`` defaults to ``value_fn``
    (self-consistent); at the last date the continuation is the payoff."""
    paths = np.asarray(paths, float)
    n = paths.shape[0] - 1
    disc = np.exp(-r * dt)
    nxt = value_fn if next_value_fn is None else next_value_fn
    out = np.empty((n, paths.shape[1]))
    for j in range(n):
        s, s1 = paths[j], paths[j + 1]
        c_next = payoff(s1) if j + 1 == n else nxt(j + 1, s1)
        out[j] = value_fn(j, s) + hedge_fn(j, s) * (s1 * disc - s) - disc * c_next
    return out


def local_variance_summary(e, r, dt):
    """Sum over dates of discount^2-weighted local variances, and the largest |mean| of e_j."""
    n = e.shape[0]
    w = np.exp(-2 * r * dt * np.arange(n))
    return float(np.sum(w * e.var(axis=1))), float(np.max(np.abs(e.mean(axis=1))))


def moment_tstats(e, paths, r, dt, n_bins=10, skip_first=True):
    """RMS over (date, S-bin) of the t-statistics of mean(e_j) and mean(e_j dS~_j).

    Bins are quantiles of S_j on the test paths; date 0 (a single state) is skipped by default.
    Each bin mean is scaled by the *date-level* standard deviation / sqrt(bin size): deep in- or
    out-of-the-money the true residual is nearly deterministic, and a within-bin scale would turn
    1e-6 numerical offsets into huge t-values. The date-level scale is conservative (RMS <= about 1
    under calibration) and still detects biases of order sd / sqrt(bin size).
    Returns (rms_t_mean, rms_t_orth).
    """
    n = e.shape[0]
    disc = np.exp(-r * dt)
    t1, t2 = [], []
    for j in range(1 if skip_first else 0, n):
        s, ds = paths[j], paths[j + 1] * disc - paths[j]
        edges = np.quantile(s, np.linspace(0, 1, n_bins + 1))
        idx = np.clip(np.searchsorted(edges, s, side="right") - 1, 0, n_bins - 1)
        x_all = (e[j], e[j] * ds)
        sd_all = [x.std(ddof=1) for x in x_all]
        for b in range(n_bins):
            m = idx == b
            if m.sum() < 30:
                continue
            for x, sd, acc in zip(x_all, sd_all, (t1, t2)):
                acc.append(x[m].mean() / (sd / np.sqrt(m.sum())) if sd > 0 else 0.0)
    return float(np.sqrt(np.mean(np.square(t1)))), float(np.sqrt(np.mean(np.square(t2))))
