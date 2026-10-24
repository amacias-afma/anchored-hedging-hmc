"""Merton generator and the i.i.d. grid truth."""

import numpy as np
import pytest

from anchored_hedging import bs_call_price, lrm_price_gbm_grid
from anchored_hedging.generators import (gbm_logret_nodes, lrm_iid_grid, merton_logret_nodes,
                                         simulate_merton)

S0, K, R, T = 100.0, 100.0, 0.05, 1.0


def call(s):
    return np.maximum(s - K, 0.0)


def test_merton_mean_growth():
    p = simulate_merton(S0, 0.10, 0.15, 1.0, -0.08, 0.12, T, 12, 400_000, seed=0)
    assert p[-1].mean() / S0 == pytest.approx(np.exp(0.10), rel=3e-3)


def test_merton_nodes_moments():
    x, w = merton_logret_nodes(0.10, 0.15, 1.0, -0.08, 0.12, 1 / 12)
    assert w.sum() == pytest.approx(1.0)
    assert np.sum(w * np.exp(x)) == pytest.approx(np.exp(0.10 / 12), rel=1e-6)


def test_iid_grid_matches_gbm_grid():
    x, w = gbm_logret_nodes(0.25, 0.2, T / 12)
    a = lrm_iid_grid(S0, call, x, w, R, T, 12)[0]
    b = lrm_price_gbm_grid(S0, call, 0.25, 0.2, R, T, 12)[0]
    assert a == pytest.approx(b, rel=2e-4)


def test_iid_grid_mu_equals_r_is_black_scholes():
    x, w = gbm_logret_nodes(R, 0.2, T / 12)
    assert lrm_iid_grid(S0, call, x, w, R, T, 12)[0] == pytest.approx(bs_call_price(S0, K, R, 0.2, T), rel=2e-4)
