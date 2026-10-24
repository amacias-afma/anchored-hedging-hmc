"""Gates for the minimum-variance recursion (theory §4.1, §7, §10).

These are gates with known truth, not results:
* call–put parity holds to round-off (the recursion is linear in the payoff);
* with mu = r under GBM the price recovers Black–Scholes.
"""

import numpy as np
import pytest

from anchored_hedging import VarianceHMC, bs_call_delta, bs_call_price, simulate_gbm

S0, K, R, SIGMA, T = 100.0, 100.0, 0.05, 0.20, 1.0


def call(s):
    return np.maximum(s - K, 0.0)


def put(s):
    return np.maximum(K - s, 0.0)


@pytest.mark.parametrize("mu", [R, 0.15])
def test_call_put_parity_exact(mu):
    """C - P = S0 - K e^{-rT} to round-off, for any drift.

    Holds because the forward is replicated with phi = 1 at every step and the recursion is
    linear in the payoff. It therefore does NOT validate prices when mu != r: any drift bias is
    identical for the call and the put and cancels.
    """
    n_steps = 10
    paths = simulate_gbm(S0, mu, SIGMA, T, n_steps, 5_000, seed=3)
    kw = dict(r=R, dt=T / n_steps, basis_degree=3, innovation="normal")
    c = VarianceHMC(payoff=call, **kw).fit(paths)
    p = VarianceHMC(payoff=put, **kw).fit(paths)
    assert c.price - p.price == pytest.approx(S0 - K * np.exp(-R * T), abs=1e-8)
    assert c.hedge0 - p.hedge0 == pytest.approx(1.0, abs=1e-10)


def test_basis_degree_guard():
    with pytest.raises(ValueError):
        VarianceHMC(r=R, dt=0.1, payoff=call, basis_degree=0)


@pytest.mark.parametrize("innovation", ["normal", "empirical"])
def test_gate_v1_mu_equals_r_recovers_black_scholes(innovation):
    """Gate V1: GBM with mu = r. Price within 1 % and delta within 0.02 of Black–Scholes."""
    n_steps = 25
    paths = simulate_gbm(S0, R, SIGMA, T, n_steps, 20_000, seed=4)
    hmc = VarianceHMC(
        r=R, dt=T / n_steps, payoff=call, basis_degree=4, innovation=innovation
    ).fit(paths)
    bs = bs_call_price(S0, K, R, SIGMA, T)
    assert hmc.price == pytest.approx(bs, rel=0.01)
    assert hmc.hedge0 == pytest.approx(bs_call_delta(S0, K, R, SIGMA, T), abs=0.02)


def test_out_of_sample_evaluation_matches_in_sample_on_nodes():
    """value/hedge evaluated off the fit reproduce the stored node values at the same states."""
    n_steps = 5
    paths = simulate_gbm(S0, R, SIGMA, T, n_steps, 2_000, seed=5)
    hmc = VarianceHMC(r=R, dt=T / n_steps, payoff=call, innovation="normal").fit(paths)
    np.testing.assert_allclose(hmc.value(2, paths[2]), hmc.node_values[2], rtol=1e-12)
    np.testing.assert_allclose(hmc.hedge(2, paths[2]), hmc.node_hedges[2], rtol=1e-12)
