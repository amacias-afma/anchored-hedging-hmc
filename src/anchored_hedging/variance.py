"""Case 1 — minimum-variance hedge, per-node explicit solution (theory §4.1, §3.1).

At each date t and each node S, with one-step successor S' and C' = C_{t+dt}(S'):

    phi_t(S) = Cov(C', S' | S) / Var(S' | S)
    C_t(S)   = e^{-r dt} ( E[C' | S] - phi_t(S) E[S' | S] ) + phi_t(S) S

These follow from E[J | S] = 0 and min Var(J | S) with J = eps [ (e^{-r dt} C' - C) - phi (e^{-r dt} S' - S) ].
Variance is symmetric in eps, so the long and short sides give the same hedge and price; eps
does not appear here (it matters for expected shortfall).

The four conditional moments are explicit, without simulating successors:

* Before maturity, C' = sum_i gamma_i (S'/s_ref)^i and, under the location–scale model
  S' = S exp((m(S) + s(S) Z) dt),

      E[(S'/s_ref)^p | S] = (S/s_ref)^p exp(p m(S) dt) M_Z(p s(S) dt).

* At the last step C' is the payoff (not polynomial) and the moments are computed with the
  quadrature rule of Z. With a non-monomial ``basis_factory`` (``bases.py``) every step uses the
  quadrature rule.

This fit-next-date-then-integrate-exactly scheme is "regress-later" (Glasserman & Yu); it is an
implementation choice here, not a contribution.

After the per-node values C_t(S^l) are computed on the nodes, C_t is projected on the basis so
that it can be evaluated at off-path points in the next backward step. That projection is the
only place a basis approximation enters.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

from .basis import MonomialBasis
from .returns import Innovation, LocationScaleReturnModel, NormalInnovation

_CHUNK = 2000


class VarianceHMC:
    """Backward recursion for the minimum-variance price and hedge.

    Parameters
    ----------
    r:            risk-free rate (continuous compounding).
    dt:           time step.
    payoff:       vectorised terminal payoff, ``payoff(S_T)``.
    basis_degree: degree of the monomial basis for C_t.
    m_degree, s_degree: polynomial degrees of m(S) and s^2(S) in ln(S/s_ref).
    innovation:   "empirical" (pooled standardised residuals) or "normal".
    n_quad:       number of quadrature nodes for the empirical law of Z.
    """

    def __init__(
        self,
        r: float,
        dt: float,
        payoff: Callable[[np.ndarray], np.ndarray],
        basis_degree: int = 3,
        m_degree: int = 0,
        s_degree: int = 0,
        innovation: str = "empirical",
        n_quad: int = 1000,
        basis_factory=None,
    ):
        if basis_factory is None and basis_degree < 1:
            raise ValueError("basis_degree must be >= 1 (Var(S'|S) needs the second power)")
        if innovation not in ("empirical", "normal"):
            raise ValueError("innovation must be 'empirical' or 'normal'")
        self.r = r
        self.dt = dt
        self.payoff = payoff
        self.basis_degree = basis_degree
        self.m_degree = m_degree
        self.s_degree = s_degree
        self.innovation_kind = innovation
        self.n_quad = n_quad
        self.basis_factory = basis_factory  # None: monomials with the MGF closed form

    # ------------------------------------------------------------------ fitting

    def fit(self, paths: np.ndarray, nodes: np.ndarray | None = None) -> "VarianceHMC":
        """Run the backward recursion.

        ``paths`` (n_steps + 1, n_paths) are the P-scenarios: they estimate the one-step return
        law at each date. ``nodes`` (n_steps + 1, n_nodes), optional, are the states at which
        C_t is computed and the basis is fitted; by default the paths themselves. Regress-later
        only needs the law, so the nodes are free to cover the region the price depends on.
        """
        paths = np.asarray(paths, dtype=float)
        nodes = paths if nodes is None else np.asarray(nodes, dtype=float)
        n = paths.shape[0] - 1
        self.n_steps = n
        self.models: list[LocationScaleReturnModel | None] = [None] * n
        self.innovations: list[Innovation | None] = [None] * n
        self.bases: list[MonomialBasis | None] = [None] * (n + 1)
        self.node_values: list[np.ndarray | None] = [None] * n
        self.node_hedges: list[np.ndarray | None] = [None] * n
        self.basis_rmse = np.full(n + 1, np.nan)

        for j in range(n - 1, -1, -1):
            model = LocationScaleReturnModel.fit(
                paths[j], paths[j + 1], self.dt, self.m_degree, self.s_degree
            )
            self.models[j] = model
            self.innovations[j] = (
                NormalInnovation()
                if self.innovation_kind == "normal"
                else model.innovation(self.n_quad)
            )
            c_nodes, phi_nodes = self._solve(j, nodes[j])
            self.node_values[j] = c_nodes
            self.node_hedges[j] = phi_nodes
            if j > 0:
                basis = (
                    MonomialBasis.fit(nodes[j], c_nodes, self.basis_degree)
                    if self.basis_factory is None
                    else self.basis_factory.fit(nodes[j], c_nodes)
                )
                self.bases[j] = basis
                self.basis_rmse[j] = float(np.sqrt(np.mean((basis(nodes[j]) - c_nodes) ** 2)))

        self.nodes = nodes
        self.price = float(np.mean(self.node_values[0]))
        self.hedge0 = float(np.mean(self.node_hedges[0]))
        return self

    # ------------------------------------------------------------ evaluation

    def value(self, j: int, s) -> np.ndarray:
        """C_{t_j}(s) at arbitrary states (out-of-sample evaluation)."""
        return self._solve(j, np.atleast_1d(np.asarray(s, dtype=float)))[0]

    def hedge(self, j: int, s) -> np.ndarray:
        """phi_{t_j}(s) at arbitrary states (out-of-sample evaluation)."""
        return self._solve(j, np.atleast_1d(np.asarray(s, dtype=float)))[1]

    # ------------------------------------------------------------ internals

    def _solve(self, j: int, s: np.ndarray):
        e_c, e_cs, e_s, var_s = self._conditional_moments(j, s)
        phi = (e_cs - e_c * e_s) / var_s
        c = np.exp(-self.r * self.dt) * (e_c - phi * e_s) + phi * s
        return c, phi

    def _conditional_moments(self, j: int, s: np.ndarray):
        """E[C'|S], E[C' S'|S], E[S'|S], Var(S'|S) for successors of date j."""
        model, innov = self.models[j], self.innovations[j]
        a = model.m(s) * self.dt
        u = model.s(s) * self.dt
        if j + 1 == self.n_steps:
            return self._moments_quadrature(s, a, u, innov, self.payoff)
        if self.basis_factory is not None:
            return self._moments_quadrature(s, a, u, innov, self.bases[j + 1])
        return self._moments_mgf(s, a, u, innov, self.bases[j + 1])

    def _moments_quadrature(self, s, a, u, innov: Innovation, value_next):
        out = [np.empty(s.size) for _ in range(4)]
        for lo in range(0, s.size, _CHUNK):
            sl = slice(lo, lo + _CHUNK)
            s_next = s[sl, None] * np.exp(a[sl, None] + u[sl, None] * innov.nodes)
            c_next = value_next(s_next)
            w = innov.weights
            e_s = s_next @ w
            out[0][sl] = c_next @ w
            out[1][sl] = (c_next * s_next) @ w
            out[2][sl] = e_s
            out[3][sl] = (s_next**2) @ w - e_s**2
        return tuple(out)

    def _moments_mgf(self, s, a, u, innov: Innovation, basis: MonomialBasis):
        d = basis.degree
        p = np.arange(d + 2)  # powers 0..d+1
        q = s / basis.s_ref
        if np.ptp(u) == 0:  # constant scale: one MGF evaluation per power
            mgf = np.broadcast_to(innov.mgf(p * u[0]), (s.size, p.size))
        else:
            mgf = np.empty((s.size, p.size))
            for lo in range(0, s.size, _CHUNK):
                sl = slice(lo, lo + _CHUNK)
                mgf[sl] = innov.mgf(u[sl, None] * p)
        eq = q[:, None] ** p * np.exp(a[:, None] * p) * mgf  # E[(S'/s_ref)^p | S]
        g = basis.gamma
        e_c = eq[:, : d + 1] @ g
        e_cs = basis.s_ref * (eq[:, 1 : d + 2] @ g)
        e_s = basis.s_ref * eq[:, 1]
        var_s = basis.s_ref**2 * (eq[:, 2] - eq[:, 1] ** 2)
        return e_c, e_cs, e_s, var_s
