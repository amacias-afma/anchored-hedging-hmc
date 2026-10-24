"""The exact LRM pair is the lower bound of the out-of-sample local variance."""

import numpy as np

from anchored_hedging import bs_call_delta, bs_call_price, lrm_price_gbm_grid, simulate_gbm
from anchored_hedging.evaluation import local_residuals, local_variance_summary, moment_tstats

S0, K, R, SIG, T, N = 100.0, 100.0, 0.05, 0.20, 1.0, 10


def call(s):
    return np.maximum(s - K, 0.0)


def test_truth_beats_black_scholes_on_local_variance_when_mu_ne_r():
    mu, dt = 0.45, T / N
    te = simulate_gbm(S0, mu, SIG, T, N, 40000, seed=9)
    grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, N - j, return_grid=True, n_grid=8001,
                                s_bounds=(te[j].min(), te[j].max()))[2] for j in range(N)]
    e_true = local_residuals(te, R, dt, lambda j, s: np.interp(s, grids[j][0], grids[j][1]),
                             lambda j, s: np.interp(s, grids[j][0], grids[j][2]), call)
    e_bs = local_residuals(te, R, dt, lambda j, s: bs_call_price(s, K, R, SIG, T - j * dt),
                           lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt), call)
    v_true, m_true = local_variance_summary(e_true, R, dt)
    v_bs, m_bs = local_variance_summary(e_bs, R, dt)
    assert m_true < 0.02          # conditional mean zero, so unconditional mean ~ 0
    assert m_bs > 3 * m_true      # BS price is not the P-mean of the next value when mu != r
    assert v_true < v_bs


def test_moment_conditions_separate_truth_from_black_scholes():
    mu, dt = 0.45, T / N
    te = simulate_gbm(S0, mu, SIG, T, N, 40000, seed=10)
    grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, N - j, return_grid=True, n_grid=8001,
                                s_bounds=(te[j].min(), te[j].max()))[2] for j in range(N)]
    tv = lambda j, s: np.interp(s, grids[j][0], grids[j][1])
    th = lambda j, s: np.interp(s, grids[j][0], grids[j][2])
    t_true = moment_tstats(local_residuals(te, R, dt, tv, th, call), te, R, dt)
    bv = lambda j, s: bs_call_price(s, K, R, SIG, T - j * dt)
    bh = lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt)
    t_bs = moment_tstats(local_residuals(te, R, dt, bv, bh, call), te, R, dt)
    assert max(t_true) < 2.0
    assert t_bs[0] > 3 * t_true[0]


def test_truth_target_lower_bound_against_black_scholes():
    """Against the true continuation, the exact LRM pair beats any other pair date by date."""
    mu, dt = 0.45, T / N
    te = simulate_gbm(S0, mu, SIG, T, N, 20000, seed=11)
    grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, N - j, return_grid=True, n_grid=8001,
                                s_bounds=(te[j].min(), te[j].max()))[2] for j in range(N)]
    tv = lambda j, s: np.interp(s, grids[j][0], grids[j][1])
    th = lambda j, s: np.interp(s, grids[j][0], grids[j][2])
    bv = lambda j, s: bs_call_price(s, K, R, SIG, T - j * dt)
    bh = lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt)
    e_true = local_residuals(te, R, dt, tv, th, call)
    e_bs = local_residuals(te, R, dt, bv, bh, call, next_value_fn=tv)
    assert np.all(e_bs.var(axis=1) >= e_true.var(axis=1) * (1 - 1e-3))
