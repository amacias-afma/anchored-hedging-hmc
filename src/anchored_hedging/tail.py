"""Cases 1–3 per node, regress-later: variance, expected shortfall, ES anchored to the variance hedge.

At each date and node S, with successors S'_k = S exp((m(S) + s(S) z_k) dt) on M equally weighted
innovation nodes z_k (estimated law, ``returns.py``) and continuation C'_k = C_{t+dt}(S'_k):

    seller residual  dW_k(phi) = C + phi dS_k - e^{-r dt} C'_k,      dS_k = e^{-r dt} S'_k - S
    price condition  mean_k dW_k = 0   =>   C = e^{-r dt} mean C' - phi mean dS
    loss             L_k(phi) = eps * (-dW_k) = eps * (a_k - phi b_k),
                     a_k = e^{-r dt}(C'_k - mean C'),  b_k = dS_k - mean dS,
                     eps = +1 seller, -1 buyer.

Hedge by case:
    "var"       phi = Cov(C', S') / Var(S')                  (side-symmetric)
    "es"        phi = argmin ES_alpha(L(phi))                (conditional ES at the node)
    ("anchor", c)  phi = argmin ES_alpha(L(phi)) + c * sd(dS) * |phi - phi_var|

The anchor weight is written as gamma = c * sd(dS | S): c is dimensionless, so one grid serves all
dates, step sizes and generators. ES_alpha(L) is convex and piecewise linear in phi, the anchor is
convex, so a vectorised golden-section search on a bracket around phi_var finds the minimiser.
c = 0 is the ES case; for c >= c*(S) = dist(0, dES/dphi at phi_var) / sd(dS) the penalty is exact
and phi = phi_var (V0 tests). Equal weights make ES the mean of the worst (1 - alpha) M losses,
with a fractional last term.

C_t and phi_t are fitted on the nodes with the hinge basis, so they can be evaluated on fresh
paths (``value``, ``hedge``).
"""

from __future__ import annotations

import numpy as np

from .bases import HingeFactory
from .returns import EmpiricalInnovation, LocationScaleReturnModel

_GOLD = (np.sqrt(5.0) - 1.0) / 2.0


def es_equal_weights(loss: np.ndarray, alpha: float) -> np.ndarray:
    """Row-wise expected shortfall at level alpha of equally weighted scenarios (N, M) -> (N,)."""
    m = loss.shape[1]
    k = (1.0 - alpha) * m
    kf = int(np.floor(k + 1e-12))
    frac = k - kf
    part = np.partition(loss, m - kf - 1, axis=1)
    top = part[:, m - kf :].sum(axis=1) if kf > 0 else 0.0
    nxt = part[:, m - kf - 1]
    return (top + frac * nxt) / k


def _golden(f, lo, hi, iters=36):
    """Vectorised golden-section minimisation of a convex f on [lo, hi]; one f-evaluation per
    iteration. Width shrinks by 0.618 per step (36 steps: 3e-8 of the bracket)."""
    a, b = np.array(lo, float), np.array(hi, float)
    c = b - _GOLD * (b - a)
    d = a + _GOLD * (b - a)
    fc, fd = f(c), f(d)
    for _ in range(iters):
        left = fc <= fd  # minimum in [a, d]
        a_n = np.where(left, a, c)
        b_n = np.where(left, d, b)
        p_new = np.where(left, b_n - _GOLD * (b_n - a_n), a_n + _GOLD * (b_n - a_n))
        f_new = f(p_new)
        c_n = np.where(left, p_new, d)
        d_n = np.where(left, c, p_new)
        fc_n = np.where(left, f_new, fd)
        fd_n = np.where(left, fc, f_new)
        a, b, c, d, fc, fd = a_n, b_n, c_n, d_n, fc_n, fd_n
    return 0.5 * (a + b)


class TailHMC:
    """Backward recursion for one case and one side.

    case: "var", "es", or ("anchor", c). side: "seller" or "buyer". alpha: ES level.
    n_quad: equally weighted innovation nodes (empirical Z, moment-matched). basis: value/hedge fit.
    """

    def __init__(self, r, dt, payoff, case="var", side="seller", alpha=0.975, n_quad=400,
                 basis=None, m_degree=0, s_degree=0, bracket=2.0):
        if side not in ("seller", "buyer"):
            raise ValueError(side)
        self.r, self.dt, self.payoff = r, dt, payoff
        self.case, self.side, self.alpha, self.n_quad = case, side, alpha, n_quad
        self.basis = basis or HingeFactory(16)
        self.m_degree, self.s_degree, self.bracket = m_degree, s_degree, bracket
        self.eps = 1.0 if side == "seller" else -1.0

    # ------------------------------------------------------------------ per-node solve
    def _solve(self, j, s):
        model, z = self.models[j], self.znodes[j]
        a_ = model.m(s) * self.dt
        u = model.s(s) * self.dt
        s_next = s[:, None] * np.exp(a_[:, None] + u[:, None] * z[None, :])
        nxt = self.payoff if j + 1 == self.n_steps else self.c_fn[j + 1]
        c_next = nxt(s_next)
        disc = np.exp(-self.r * self.dt)
        ds = disc * s_next - s[:, None]
        mc, mds = c_next.mean(1), ds.mean(1)
        a = disc * (c_next - mc[:, None])
        b = ds - mds[:, None]
        var_b = (b * b).mean(1)
        phi_var = (a * b).mean(1) / var_b
        sd_ds = np.sqrt(var_b)
        info = {}
        if self.case == "var":
            phi = phi_var
        else:
            c_w = 0.0 if self.case == "es" else float(self.case[1])
            eps = self.eps

            def obj(p):
                val = es_equal_weights(eps * (a - p[:, None] * b), self.alpha)
                return val + c_w * sd_ds * np.abs(p - phi_var) if c_w > 0 else val

            phi = _golden(obj, phi_var - self.bracket, phi_var + self.bracket)
            if c_w > 0:
                phi = np.where(obj(phi_var) <= obj(phi) + 1e-12, phi_var, phi)  # snap to the kink
            # exact-penalty threshold c* at phi_var (one-sided slopes of ES)
            h = 1e-4
            es0 = es_equal_weights(eps * (a - phi_var[:, None] * b), self.alpha)
            left = (es0 - es_equal_weights(eps * (a - (phi_var - h)[:, None] * b), self.alpha)) / h
            right = (es_equal_weights(eps * (a - (phi_var + h)[:, None] * b), self.alpha) - es0) / h
            gstar = np.where((left <= 0) & (right >= 0), 0.0, np.minimum(np.abs(left), np.abs(right)))
            info["c_star"] = gstar / sd_ds
        c_now = disc * mc - phi * mds
        loss = self.eps * (a - phi[:, None] * b)
        info["local_es"] = es_equal_weights(loss, self.alpha)
        info["local_var"] = (loss * loss).mean(1)
        return c_now, phi, phi_var, info

    # ------------------------------------------------------------------ fit
    def fit(self, paths, nodes):
        paths, nodes = np.asarray(paths, float), np.asarray(nodes, float)
        n = paths.shape[0] - 1
        self.n_steps = n
        self.models, self.znodes = [None] * n, [None] * n
        self.c_fn, self.phi_fn = [None] * (n + 1), [None] * n
        self.diag = [None] * n
        for j in range(n - 1, -1, -1):
            model = LocationScaleReturnModel.fit(paths[j], paths[j + 1], self.dt, self.m_degree, self.s_degree)
            self.models[j] = model
            self.znodes[j] = EmpiricalInnovation(model.z, n_nodes=self.n_quad).nodes
            s = nodes[j] if j > 0 else nodes[0, :1]
            c_now, phi, phi_var, info = self._solve(j, s)
            self.diag[j] = dict(phi_minus_phivar=float(np.median(np.abs(phi - phi_var))),
                                c_star_median=float(np.median(info["c_star"])) if "c_star" in info else np.nan,
                                local_es=float(np.mean(info["local_es"])), local_var=float(np.mean(info["local_var"])))
            if j > 0:
                self.c_fn[j] = self.basis.fit(s, c_now)
                self.phi_fn[j] = self.basis.fit(s, phi)
            else:
                self.price, self.hedge0 = float(c_now[0]), float(phi[0])
        return self

    def hedge(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        return np.full(s.size, self.hedge0) if j == 0 else self.phi_fn[j](s)

    def value(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        return np.full(s.size, self.price) if j == 0 else self.c_fn[j](s)


def side_pnl(paths, r, dt, model, payoff):
    """Out-of-sample discounted terminal P&L of the model's own side.

    Seller: price + sum phi dS~ - payoff; buyer: the negative of that with the buyer's price and
    hedge (the buyer pays the price and is short phi units).
    """
    n = paths.shape[0] - 1
    disc = np.exp(-r * dt * np.arange(n + 1))
    pnl = np.full(paths.shape[1], model.price, float)
    for j in range(n):
        pnl += model.hedge(j, paths[j]) * (paths[j + 1] * disc[j + 1] - paths[j] * disc[j])
    pnl -= payoff(paths[-1]) * disc[-1]
    return pnl if model.side == "seller" else -pnl
