"""One-step conditional law of the return, location–scale form (theory §3.1).

Each node has a single successor, so the conditional law of the next return is estimated as a
function of the state:

    alpha = ln(S_{t+dt} / S_t) / dt = m(S_t) + s(S_t) * Z,

with ``m`` and ``s`` low-order polynomials in ``x = ln(S_t / S_ref)`` and ``Z`` an innovation
whose law is common to all nodes of the date ("simplified PIT"). The standardised residuals
``z = (alpha - m) / s`` are the sample from which the law of ``Z`` is taken; their PIT is the
diagnostic that the common-law assumption holds.

Everything downstream needs only two things from ``Z``: its moment-generating function
``M_Z(u) = E[exp(u Z)]`` (variance case, polynomial basis) and a quadrature rule (terminal step,
and expected shortfall later).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.polynomial.hermite_e import hermegauss


class Innovation:
    """Law of the standardised innovation Z, represented by a quadrature rule."""

    nodes: np.ndarray
    weights: np.ndarray

    def mgf(self, u):
        """E[exp(u Z)], vectorised over ``u``."""
        u = np.asarray(u, dtype=float)
        return np.exp(u[..., None] * self.nodes) @ self.weights


@dataclass
class NormalInnovation(Innovation):
    """Z ~ N(0, 1). Exact MGF; Gauss–Hermite (probabilists') quadrature."""

    n_nodes: int = 64

    def __post_init__(self):
        x, w = hermegauss(self.n_nodes)
        self.nodes = x
        self.weights = w / w.sum()

    def mgf(self, u):
        u = np.asarray(u, dtype=float)
        return np.exp(0.5 * u**2)


class EmpiricalInnovation(Innovation):
    """Empirical law of the pooled standardised residuals.

    With ``n_nodes`` set, the sample is compressed to equally weighted empirical quantiles at
    ``(j + 0.5) / n_nodes``, rescaled to the mean and variance of the full sample.

    Caution: for heavy-tailed Z the population MGF does not exist for u > 0; the empirical one is
    finite but dominated by the largest residuals. Keep the basis degree low in that regime.
    """

    def __init__(self, z: np.ndarray, n_nodes: int | None = None):
        z = np.sort(np.asarray(z, dtype=float).ravel())
        if n_nodes is not None and n_nodes < z.size:
            mean, sd = z.mean(), z.std()
            probs = (np.arange(n_nodes) + 0.5) / n_nodes
            q = np.quantile(z, probs)
            # mid-point quantiles thin the tails (variance 0.97 at 50 nodes); match the first
            # two moments of the full sample so the compressed law is not under-dispersed
            z = mean + (q - q.mean()) * (sd / q.std())
        self.nodes = z
        self.weights = np.full(z.size, 1.0 / z.size)


def _poly_design(x: np.ndarray, degree: int) -> np.ndarray:
    return np.vander(x, degree + 1, increasing=True)


@dataclass
class LocationScaleReturnModel:
    """Fitted ``alpha = m(S) + s(S) Z`` at one date.

    Attributes
    ----------
    s_ref:   reference level, ``x = ln(S / s_ref)``.
    m_coef:  polynomial coefficients of ``m`` in ``x`` (increasing order).
    s2_coef: polynomial coefficients of ``s^2`` in ``x`` (increasing order).
    s2_floor: lower bound applied to ``s^2``.
    z:       standardised residuals of the fitting sample.
    """

    s_ref: float
    m_coef: np.ndarray
    s2_coef: np.ndarray
    s2_floor: float
    z: np.ndarray

    @classmethod
    def fit(
        cls,
        s_now: np.ndarray,
        s_next: np.ndarray,
        dt: float,
        m_degree: int = 0,
        s_degree: int = 0,
    ) -> "LocationScaleReturnModel":
        """Fit from the cross-section of (S_t, S_{t+dt}) pairs, one successor per node.

        ``m`` by least squares of ``alpha`` on ``x``; ``s^2`` by least squares of the squared
        residuals on ``x``, floored at 1 % of their mean. When the cross-section is degenerate
        (e.g. t = 0, all paths at S_0) both degrees drop to 0.
        """
        s_now = np.asarray(s_now, dtype=float)
        s_next = np.asarray(s_next, dtype=float)
        alpha = np.log(s_next / s_now) / dt
        s_ref = float(np.median(s_now))
        x = np.log(s_now / s_ref)
        if np.ptp(x) < 1e-12:
            m_degree = s_degree = 0
        m_coef, *_ = np.linalg.lstsq(_poly_design(x, m_degree), alpha, rcond=None)
        resid = alpha - _poly_design(x, m_degree) @ m_coef
        s2_coef, *_ = np.linalg.lstsq(_poly_design(x, s_degree), resid**2, rcond=None)
        s2_floor = 0.01 * float(np.mean(resid**2))
        model = cls(s_ref, m_coef, s2_coef, s2_floor, np.empty(0))
        model.z = resid / model.s(s_now)
        return model

    def _x(self, s):
        return np.log(np.asarray(s, dtype=float) / self.s_ref)

    def m(self, s):
        x = self._x(s)
        return _poly_design(np.atleast_1d(x), len(self.m_coef) - 1) @ self.m_coef

    def s(self, s):
        x = self._x(s)
        s2 = _poly_design(np.atleast_1d(x), len(self.s2_coef) - 1) @ self.s2_coef
        return np.sqrt(np.maximum(s2, self.s2_floor))

    def innovation(self, n_nodes: int | None = 1000) -> EmpiricalInnovation:
        """Empirical law of the fitted standardised residuals."""
        return EmpiricalInnovation(self.z, n_nodes=n_nodes)


def martingale_nodes(
    paths: np.ndarray,
    r: float,
    dt: float,
    n_nodes: int,
    seed: int,
    m_degree: int = 0,
    s_degree: int = 0,
) -> np.ndarray:
    """Node paths generated from the *estimated* one-step law with a martingale drift.

    At each date the scale s(S) and the innovations Z are those estimated from the P-paths; the
    location is replaced by the one that makes the discounted price a martingale,
    m~(S) = r - ln M_Z(s(S) dt) / dt. Nothing about the true generator is used. The nodes cover
    the region weighted by a martingale measure instead of the region visited under P.
    """
    paths = np.asarray(paths, dtype=float)
    n = paths.shape[0] - 1
    rng = np.random.default_rng(seed)
    out = np.empty((n + 1, n_nodes))
    out[0] = paths[0, 0]
    for j in range(n):
        model = LocationScaleReturnModel.fit(paths[j], paths[j + 1], dt, m_degree, s_degree)
        innov = model.innovation(None)
        z = rng.choice(model.z, size=n_nodes, replace=True)
        u = model.s(out[j]) * dt
        if np.ptp(u) == 0:
            m_tilde = r * dt - np.log(innov.mgf(u[0]))
        else:
            m_tilde = r * dt - np.log(np.concatenate([innov.mgf(c) for c in np.array_split(u, max(1, u.size // 500))]))
        out[j + 1] = out[j] * np.exp(m_tilde + u * z)
    return out


def mixed_nodes(paths: np.ndarray, r: float, dt: float, n_nodes: int, seed: int, **kw) -> np.ndarray:
    """Half P-paths, half martingale nodes (same total count).

    P-nodes cover where the hedge is used (and where a P-measure backtest looks); martingale nodes
    cover where the minimal martingale measure weights the price. Chosen on V1 (LOG 2026-10-23).
    """
    paths = np.asarray(paths, dtype=float)
    half = n_nodes // 2
    rng = np.random.default_rng(seed)
    pick = rng.choice(paths.shape[1], size=half, replace=paths.shape[1] < half)
    mart = martingale_nodes(paths, r, dt, n_nodes - half, seed=seed + 1, **kw)
    return np.concatenate([paths[:, pick], mart], axis=1)
