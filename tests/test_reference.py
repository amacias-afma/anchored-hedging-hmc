"""Gates for the exact discrete-time reference solver."""

import numpy as np
import pytest

from anchored_hedging import bs_call_delta, bs_call_price, lrm_price_gbm_grid

S0, K, R, SIGMA, T = 100.0, 100.0, 0.05, 0.20, 1.0


def call(s):
    return np.maximum(s - K, 0.0)


def test_mu_equals_r_matches_black_scholes():
    """With mu = r the discrete MMM is risk-neutral: Black–Scholes up to grid error."""
    price, hedge = lrm_price_gbm_grid(S0, call, R, SIGMA, R, T, n_steps=25)
    assert price == pytest.approx(bs_call_price(S0, K, R, SIGMA, T), rel=5e-4)
    assert hedge == pytest.approx(bs_call_delta(S0, K, R, SIGMA, T), abs=5e-3)


def test_mu_not_r_converges_to_black_scholes_first_order():
    """With mu != r the gap to Black–Scholes is O(dt): quadrupling n cuts it about four times."""
    bs = bs_call_price(S0, K, R, SIGMA, T)
    gaps = [lrm_price_gbm_grid(S0, call, 0.40, SIGMA, R, T, n)[0] - bs for n in (25, 100)]
    assert abs(gaps[0]) > 0.1  # not Black–Scholes at finite n
    assert gaps[0] / gaps[1] == pytest.approx(4.0, rel=0.15)
