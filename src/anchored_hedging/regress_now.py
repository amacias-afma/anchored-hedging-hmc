"""Case 1 in the 2015 / Potters–Bouchaud–Šestović form: regress-now on the paths.

At each date, with h = [F(S_t), G(S_t) dX], dX = e^{-r dt} S_{t+dt} - S_t and Y = e^{-r dt} C_{t+dt}
evaluated on the same path, solve

    min  Var(h p - Y)   s.t.  mean(h p - Y) = 0

(``legacy2015.option_variance``: sample covariances only, no conditional expectations).
C_t = F gamma and phi_t = G psi on the paths; Y at the previous date is C_t on the path.

Bases are *designs*: ``design_c(s, ctx)`` and ``design_phi(s, ctx)`` return matrices; ``ctx``
holds what the date's fit fixed (knots, sigma, strike) so the fitted functions can be evaluated on
fresh paths for out-of-sample hedging.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import legacy2015 as L


# ----------------------------------------------------------------------------- designs


@dataclass
class Basis2015:
    """2015 basis: C = [BS price, BS vega, exp(-s/K)(s/K)^i]; phi = [BS delta, vanna, same monomials]."""

    n_mono: int = 19
    name: str = "2015"

    def context(self, s, s_next, strike, r, dt):
        sig = np.std(np.log(s_next / s), ddof=1) / np.sqrt(dt)
        return dict(k=strike, r=r, dt=dt, sig=sig)

    def design_c(self, s, ctx):
        return L.base_c(s, ctx["k"], ctx["r"], ctx["dt"], ctx["sig"], self.n_mono)

    def design_phi(self, s, ctx):
        return L.base_d(s, ctx["k"], ctx["r"], ctx["dt"], ctx["sig"], self.n_mono)


@dataclass
class HingeBasis:
    """C = [1, s, (s - k_j)^+]; phi = [1, s, (s - k_j)^+]; knots at equal-mass quantiles of S_t."""

    n_knots: int = 16
    name: str = field(default="")

    def __post_init__(self):
        self.name = self.name or f"hinge{self.n_knots}"

    def context(self, s, s_next, strike, r, dt):
        probs = (np.arange(self.n_knots) + 0.5) / self.n_knots
        return dict(knots=np.unique(np.quantile(s, probs)))

    @staticmethod
    def _d(s, knots):
        s = np.asarray(s, float)
        return np.column_stack([np.ones_like(s), s, np.maximum(s[:, None] - knots[None, :], 0.0)])

    def design_c(self, s, ctx):
        return self._d(s, ctx["knots"])

    def design_phi(self, s, ctx):
        return self._d(s, ctx["knots"])


@dataclass
class MonomialDesign:
    """Normalised monomials (s / s_ref)^i, i = 0..degree, for both C and phi."""

    degree: int = 4
    name: str = field(default="")

    def __post_init__(self):
        self.name = self.name or f"mono{self.degree}"

    def context(self, s, s_next, strike, r, dt):
        return dict(ref=float(np.median(s)))

    def _d(self, s, ctx):
        return np.vander(np.asarray(s, float) / ctx["ref"], self.degree + 1, increasing=True)

    design_c = _d
    design_phi = _d


# ----------------------------------------------------------------------------- recursion


class RegressNowVariance:
    """Backward recursion; ``basis`` is one of the designs above."""

    def __init__(self, r, dt, payoff, basis, strike):
        self.r, self.dt, self.payoff, self.basis, self.strike = r, dt, payoff, basis, strike

    def fit(self, paths):
        paths = np.asarray(paths, float)
        n = paths.shape[0] - 1
        disc = np.exp(-self.r * self.dt)
        self.ctx = [None] * n
        self.coef = [None] * n
        self.n_c = [None] * n
        y_next = self.payoff(paths[-1])
        for j in range(n - 1, -1, -1):
            s, s1 = paths[j], paths[j + 1]
            dx = s1 * disc - s
            y = y_next * disc
            if j == 0 or np.ptp(s) < 1e-12:  # one state: constant value, constant hedge
                fc, fp, ctx = np.ones((s.size, 1)), np.ones((s.size, 1)), None
            else:
                ctx = self.basis.context(s, s1, self.strike, self.r, self.dt)
                fc, fp = self.basis.design_c(s, ctx), self.basis.design_phi(s, ctx)
            _, p = L.option_variance(fc, fp * dx[:, None], y, truncate=False)
            self.ctx[j], self.coef[j], self.n_c[j] = ctx, p, fc.shape[1]
            y_next = fc @ p[: fc.shape[1]]
        self.price = float(y_next.mean())
        self.hedge0 = float(self.coef[0][self.n_c[0]])
        return self

    def hedge(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        if self.ctx[j] is None:
            return np.full(s.size, self.coef[j][self.n_c[j]])
        return self.basis.design_phi(s, self.ctx[j]) @ self.coef[j][self.n_c[j] :]

    def value(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        if self.ctx[j] is None:
            return np.full(s.size, self.coef[j][0])
        return self.basis.design_c(s, self.ctx[j]) @ self.coef[j][: self.n_c[j]]


def hedged_pnl(paths, r, dt, price, hedge_fn, payoff):
    """Discounted terminal P&L of the seller: price + sum phi_t dX~_t - e^{-rT} payoff.

    ``hedge_fn(j, s)`` gives phi at date j. Self-financing with discounted increments.
    """
    n = paths.shape[0] - 1
    disc = np.exp(-r * dt * np.arange(n + 1))
    pnl = np.full(paths.shape[1], price, float)
    for j in range(n):
        pnl += hedge_fn(j, paths[j]) * (paths[j + 1] * disc[j + 1] - paths[j] * disc[j])
    return pnl - payoff(paths[-1]) * disc[-1]
