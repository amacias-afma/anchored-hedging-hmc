"""Tests for the alternative bases and the quadrature route of the recursion."""

import numpy as np
import pytest

from anchored_hedging import (
    HingeFactory,
    LogPolyFactory,
    MonomialFactory,
    VarianceHMC,
    simulate_gbm,
)

S0, K, R, SIGMA, T = 100.0, 100.0, 0.05, 0.20, 1.0


def call(s):
    return np.maximum(s - K, 0.0)


def put(s):
    return np.maximum(K - s, 0.0)


@pytest.mark.parametrize("factory", [HingeFactory(12), HingeFactory(12, convex=True), LogPolyFactory(3),
                                     MonomialFactory(3)])
def test_fitted_basis_reproduces_affine_function(factory):
    s = np.linspace(60, 160, 500)
    f = factory.fit(s, 3.0 + 0.5 * s)
    v = np.array([[50.0, 100.0], [150.0, 200.0]])
    assert f(v).shape == v.shape
    if not isinstance(factory, LogPolyFactory):  # affine functions are in the span
        np.testing.assert_allclose(f(v), 3.0 + 0.5 * v, atol=1e-8)


def test_hinge_extrapolates_linearly():
    s = np.random.default_rng(0).lognormal(np.log(100), 0.2, 5000)
    f = HingeFactory(16).fit(s, call(s))
    far = np.array([400.0, 500.0])
    slope = (f(far)[1] - f(far)[0]) / 100.0
    assert slope == pytest.approx(1.0, abs=0.05)


def test_convex_hinge_is_convex():
    rng = np.random.default_rng(1)
    s = rng.lognormal(np.log(100), 0.2, 5000)
    noisy = call(s) + rng.normal(0, 2.0, s.size)
    f = HingeFactory(16, convex=True).fit(s, noisy)
    grid = np.linspace(s.min(), s.max(), 400)
    assert np.all(np.diff(f(grid), 2) >= -1e-9)


def test_quadrature_route_matches_mgf_for_monomials():
    paths = simulate_gbm(S0, 0.25, SIGMA, T, 10, 4000, seed=11)
    kw = dict(r=R, dt=T / 10, payoff=call, innovation="normal")
    mgf = VarianceHMC(basis_degree=3, **kw).fit(paths).price
    quad = VarianceHMC(basis_factory=MonomialFactory(3), **kw).fit(paths).price
    assert quad == pytest.approx(mgf, abs=1e-9)


def test_parity_exact_with_hinge_basis():
    paths = simulate_gbm(S0, 0.30, SIGMA, T, 10, 4000, seed=12)
    kw = dict(r=R, dt=T / 10, innovation="normal", basis_factory=HingeFactory(12))
    c = VarianceHMC(payoff=call, **kw).fit(paths).price
    p = VarianceHMC(payoff=put, **kw).fit(paths).price
    assert c - p == pytest.approx(S0 - K * np.exp(-R * T), abs=1e-8)


def test_mixed_nodes_shape_and_start():
    from anchored_hedging import mixed_nodes
    paths = simulate_gbm(S0, 0.3, SIGMA, T, 5, 1000, seed=13)
    nodes = mixed_nodes(paths, R, T / 5, 800, seed=1)
    assert nodes.shape == (6, 800)
    np.testing.assert_allclose(nodes[0], S0)
