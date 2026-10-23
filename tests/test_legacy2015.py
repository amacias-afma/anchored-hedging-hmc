"""Tests for the port of the 2015 MATLAB code (legacy2015.py)."""

import numpy as np
import pytest

from anchored_hedging import bs_call_delta, bs_call_price
from anchored_hedging import legacy2015 as L


def test_bls_helpers_match_reference():
    s = np.array([80.0, 100.0, 130.0])
    np.testing.assert_allclose(L.bls_price(s, 100, 0.05, 0.5, 0.2), bs_call_price(s, 100, 0.05, 0.2, 0.5))
    np.testing.assert_allclose(L.bls_delta(s, 100, 0.05, 0.5, 0.2), bs_call_delta(s, 100, 0.05, 0.2, 0.5))
    h = 1e-6
    vega_fd = (L.bls_price(s, 100, 0.05, 0.5, 0.2 + h) - L.bls_price(s, 100, 0.05, 0.5, 0.2 - h)) / (2 * h)
    np.testing.assert_allclose(L.bls_vega(s, 100, 0.05, 0.5, 0.2), vega_fd, rtol=1e-6)
    vanna_fd = (L.bls_delta(s, 100, 0.05, 0.5, 0.2 + h) - L.bls_delta(s, 100, 0.05, 0.5, 0.2 - h)) / (2 * h)
    np.testing.assert_allclose(L.bls_delta_dv(s, 100, 0.05, 0.5, 0.2), vanna_fd, rtol=1e-6)


def _one_step(seed=0, ns=3000):
    rng = np.random.default_rng(seed)
    x1 = 100 * np.exp(0.05 * 0.5 + 0.2 * np.sqrt(0.5) * rng.standard_normal(ns))
    dx = x1 * np.exp(-0.04 * 0.5) - 100
    c2 = np.maximum(x1 - 110, 0) * np.exp(-0.04 * 0.5)
    return dx, c2


def test_option_variance_one_step_is_cov_over_var():
    dx, c2 = _one_step()
    _, p = L.option_variance(np.ones((dx.size, 1)), dx[:, None], c2, truncate=False)
    cv = np.cov(dx, c2)
    assert p[1] == pytest.approx(cv[0, 1] / cv[0, 0], rel=1e-10)
    assert p[0] == pytest.approx(c2.mean() - p[1] * dx.mean(), rel=1e-10)


def test_option_exsh_matches_one_step_pricecvar():
    """Same LP written two ways (optionexsh with free bounds vs pricecvar)."""
    dx, c2 = _one_step(1, 1500)
    _, p, _ = L.option_exsh(np.ones((dx.size, 1)), dx[:, None], c2, 0.9, lb_zero=False, truncate=False)
    rng = np.random.default_rng(1)  # rebuild x1 for pricecvar
    x1 = 100 * np.exp(0.05 * 0.5 + 0.2 * np.sqrt(0.5) * rng.standard_normal(1500))
    c, d = L.price_cvar(100.0, 110.0, 0.04, 0.5, x1, 0.9)
    assert p[0] == pytest.approx(c, abs=1e-6)
    assert p[1] == pytest.approx(d, abs=1e-6)


def test_option_vares_limits():
    """gama = 1 gives the ES LP; gama = 0 (free bounds) returns the anchor p = pa."""
    dx, c2 = _one_step(2, 1500)
    m1, m2 = np.ones((dx.size, 1)), dx[:, None]
    _, pe, fe = L.option_exsh(m1, m2, c2, 0.95, lb_zero=False, truncate=False)
    _, pv, fv = L.option_vares(m1, m2, c2, 0.95, np.zeros(2), 1.0, lb_zero=False, truncate=False)
    assert fv == pytest.approx(fe, rel=1e-8)
    _, pa = L.option_variance(m1, m2, c2, truncate=False)
    _, p0, _ = L.option_vares(m1, m2, c2, 0.95, pa, 0.0, lb_zero=False, truncate=False, u_norm="thin")
    np.testing.assert_allclose(p0[:2], pa, atol=1e-6)


def test_price_variance_flags_matlab_denominator():
    rng = np.random.default_rng(3)
    x = 100 * np.exp(0.2 * np.sqrt(0.5) * rng.standard_normal(20_000))
    _, d_matlab = L.price_variance(100.0, 100.0, 0.0, 0.5, x)
    _, d_ok = L.price_variance_corrected(100.0, 100.0, 0.0, 0.5, x)
    assert 0.4 < d_ok < 0.7          # a sensible at-the-money hedge
    assert abs(d_matlab - d_ok) > 0.1  # the MATLAB formula is not the minimum-variance hedge


def test_example1_runs_small():
    out = L.example1(seed=0, ns=600, n_mono=4, u_norm="thin")
    assert set(out["stats"]) == {"var", "es", "ves", "bs"}
    # in-sample: the variance model has the lowest dW variance among the three fitted models
    v = {m: out["stats"][m]["var"] for m in ("var", "es", "ves")}
    assert v["var"] <= min(v["es"], v["ves"]) + 1e-9
