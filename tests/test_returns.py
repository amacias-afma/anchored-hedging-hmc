"""Golden and recovery tests for the one-step return model (theory §3.1)."""

import numpy as np
import pytest

from anchored_hedging import (
    EmpiricalInnovation,
    LocationScaleReturnModel,
    NormalInnovation,
    simulate_gbm,
)


def test_normal_mgf_quadrature_matches_closed_form():
    """Gauss–Hermite rule reproduces E[exp(uZ)] = exp(u^2/2) to 1e-10."""
    innov = NormalInnovation(n_nodes=64)
    u = np.linspace(-1.0, 1.0, 21)
    quad = np.exp(u[:, None] * innov.nodes) @ innov.weights
    np.testing.assert_allclose(quad, innov.mgf(u), rtol=1e-10)


def test_empirical_quantile_compression_keeps_weights_normalised():
    z = np.random.default_rng(0).standard_normal(50_000)
    innov = EmpiricalInnovation(z, n_nodes=1000)
    assert innov.nodes.size == 1000
    assert innov.weights.sum() == pytest.approx(1.0, abs=1e-12)
    assert np.all(np.diff(innov.nodes) >= 0)


def test_conditional_power_moment_formula():
    """E[S'^p | S] = S^p exp(p m dt) M_Z(p s dt), checked against Monte Carlo."""
    rng = np.random.default_rng(1)
    s, m, sig, dt = 100.0, 0.08, 0.25, 1 / 12
    z = rng.standard_normal(2_000_000)
    s_next = s * np.exp((m + sig / np.sqrt(dt) * z) * dt)
    innov = NormalInnovation()
    for p in (1, 2, 3):
        formula = s**p * np.exp(p * m * dt) * innov.mgf(p * sig / np.sqrt(dt) * dt)
        mc = np.mean(s_next**p)
        assert mc == pytest.approx(formula, rel=2e-3)


def test_fit_recovers_gbm_location_and_scale():
    """On GBM, m = mu - sigma^2/2 and s = sigma / sqrt(dt), within sampling error."""
    mu, sigma, dt, n = 0.10, 0.20, 1 / 25, 200_000
    paths = simulate_gbm(100.0, mu, sigma, dt, 1, n, seed=2)
    model = LocationScaleReturnModel.fit(paths[0] * np.ones(n), paths[1], dt)
    se_m = sigma / np.sqrt(dt) / np.sqrt(n)
    assert model.m(100.0)[0] == pytest.approx(mu - 0.5 * sigma**2, abs=4 * se_m)
    assert model.s(100.0)[0] == pytest.approx(sigma / np.sqrt(dt), rel=0.01)
    assert np.mean(model.z) == pytest.approx(0.0, abs=1e-10)


def test_quantile_compression_preserves_mean_and_variance():
    """Without moment matching, 50 mid-point quantiles have variance about 0.97."""
    z = np.random.default_rng(3).standard_normal(20_000)
    innov = EmpiricalInnovation(z, n_nodes=50)
    assert innov.nodes @ innov.weights == pytest.approx(z.mean(), abs=1e-12)
    assert (innov.nodes**2) @ innov.weights - (innov.nodes @ innov.weights) ** 2 == pytest.approx(z.var(), rel=1e-10)
