"""V0 gates for cases 2 and 3 (tail.py)."""

import numpy as np
import pytest

from anchored_hedging import TailHMC, VarianceHMC, HingeFactory, es_equal_weights, mixed_nodes, simulate_gbm
from anchored_hedging.tail import _golden

S0, K, R, SIG, T, N = 100.0, 100.0, 0.05, 0.20, 1.0, 6


def call(s):
    return np.maximum(s - K, 0.0)


def put(s):
    return np.maximum(K - s, 0.0)


def test_es_equal_weights_matches_brute_force():
    rng = np.random.default_rng(0)
    x = rng.standard_normal((5, 400))
    es = es_equal_weights(x, 0.975)
    brute = np.sort(x, axis=1)[:, -10:].mean(axis=1)
    np.testing.assert_allclose(es, brute, rtol=1e-12)
    es2 = es_equal_weights(x, 0.97)  # k = 12 exactly
    np.testing.assert_allclose(es2, np.sort(x, axis=1)[:, -12:].mean(axis=1), rtol=1e-12)


def test_golden_finds_minimum_of_convex_piecewise_linear():
    f = lambda p: np.abs(p - 0.3) + 0.1 * np.abs(p + 1.0)
    p = _golden(f, np.array([-2.0]), np.array([2.0]))
    assert p[0] == pytest.approx(0.3, abs=1e-6)


def _fit(case, side="seller", mu=0.25, seed=1):
    paths = simulate_gbm(S0, mu, SIG, T, N, 6000, seed=seed)
    nodes = mixed_nodes(paths, R, T / N, 1500, seed=seed + 7)
    return TailHMC(R, T / N, call, case=case, side=side, n_quad=200).fit(paths, nodes)


def test_var_case_matches_variance_hmc():
    paths = simulate_gbm(S0, 0.25, SIG, T, N, 6000, seed=1)
    nodes = mixed_nodes(paths, R, T / N, 1500, seed=8)
    t = TailHMC(R, T / N, call, case="var", n_quad=200).fit(paths, nodes)
    v = VarianceHMC(R, T / N, call, innovation="empirical", n_quad=200, basis_factory=HingeFactory(16)).fit(paths, nodes=nodes)
    assert t.price == pytest.approx(v.price, rel=2e-3)
    assert t.hedge0 == pytest.approx(v.hedge0, abs=2e-3)


def test_large_anchor_is_exact_penalty():
    """c far above c* returns the variance hedge exactly (same price)."""
    v, a = _fit("var"), _fit(("anchor", 50.0))
    assert a.price == pytest.approx(v.price, abs=1e-8)
    assert a.hedge0 == pytest.approx(v.hedge0, abs=1e-8)


def test_variance_is_side_symmetric_es_is_not():
    vs, vb = _fit("var", "seller"), _fit("var", "buyer")
    assert vs.price == pytest.approx(vb.price, abs=1e-10)
    es_s, es_b = _fit("es", "seller"), _fit("es", "buyer")
    assert abs(es_s.price - es_b.price) > 1e-3


def test_anchor_between_es_and_variance_given_the_same_continuation():
    """Node by node, with a common continuation C_{t+dt}, phi_anchor lies between phi_es and phi_var."""
    m = _fit("var")
    j = 2
    s = m.models[j].s_ref * np.linspace(0.8, 1.3, 40)
    out = {}
    for case in ("var", "es", ("anchor", 1.0)):
        m.case = case
        out[str(case)] = m._solve(j, s)[1]
    lo = np.minimum(out["var"], out["es"]) - 1e-6
    hi = np.maximum(out["var"], out["es"]) + 1e-6
    a = out[str(("anchor", 1.0))]
    assert np.all((a >= lo) & (a <= hi))
