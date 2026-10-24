"""Gates for the regress-now (2015 / PBS form) variance recursion."""

import numpy as np
import pytest

from anchored_hedging import bs_call_price, simulate_gbm
from anchored_hedging.regress_now import Basis2015, HingeBasis, MonomialDesign, RegressNowVariance, hedged_pnl

S0, K, R, SIGMA, T, N = 100.0, 100.0, 0.05, 0.20, 1.0, 10


def call(s):
    return np.maximum(s - K, 0.0)


def put(s):
    return np.maximum(K - s, 0.0)


@pytest.mark.parametrize("basis", [HingeBasis(12), MonomialDesign(3)])
def test_parity_exact_when_basis_spans_affine(basis):
    paths = simulate_gbm(S0, 0.25, SIGMA, T, N, 4000, seed=1)
    c = RegressNowVariance(R, T / N, call, basis, K).fit(paths)
    p = RegressNowVariance(R, T / N, put, basis, K).fit(paths)
    assert c.price - p.price == pytest.approx(S0 - K * np.exp(-R * T), abs=1e-8)
    assert c.hedge0 - p.hedge0 == pytest.approx(1.0, abs=1e-8)


@pytest.mark.parametrize("basis", [HingeBasis(16), Basis2015(4)])
def test_mu_equals_r_near_black_scholes(basis):
    paths = simulate_gbm(S0, R, SIGMA, T, N, 15000, seed=2)
    h = RegressNowVariance(R, T / N, call, basis, K).fit(paths)
    assert h.price == pytest.approx(bs_call_price(S0, K, R, SIGMA, T), rel=0.02)


def test_hedged_pnl_mean_is_zero_in_sample():
    """The mean constraint makes the in-sample discounted P&L have mean zero step by step."""
    paths = simulate_gbm(S0, 0.15, SIGMA, T, N, 5000, seed=3)
    h = RegressNowVariance(R, T / N, call, HingeBasis(12), K).fit(paths)
    pnl = hedged_pnl(paths, R, T / N, h.price, h.hedge, call)
    assert abs(pnl.mean()) < 0.05
