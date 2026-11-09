"""Path-wise HMC for the three cases (theory.md §3.0, decided 2026-11-03).

At each date, backward from the payoff, on the same P-paths:

* data: y = e^{-r dt} C_{t+dt} on the paths (fitted function of the previous step; payoff at T),
  dS~ = e^{-r dt} S_{t+dt} - S_t, value basis K(S_t) (contains the constant), hedge basis B(S_t),
  X = diag(dS~) B, h = [K, X], q = (theta, psi);
* price condition by projection, K'J = 0, which gives theta(psi) = (K'K)^{-1} K'(y - X psi) and
  the projected loss  L(psi) = eps * M_K (y - X psi),  eps = +1 seller, -1 buyer;
* case "var":    psi = least squares of M_K y on M_K X  (= Potters–Bouchaud–Šestović joint LS);
* case "es":     psi = argmin ES_alpha(L(psi))  (Rockafellar–Uryasev LP);
* case "anchor": psi = argmin ES_alpha(L(psi)) + gamma * || W'(q(psi) - q*) ||_1, with
  q* the variance optimum on the same data and W = V Lambda^{1/2}, (1/N) h'h = V Lambda V';
* case "es_reg": psi = argmin ES_alpha(L(psi)) + gamma * sum_j rms(X_j) |psi_j| over the hinge
  (kink) coefficients j >= 2 — a total-variation penalty on the hedge's slope that uses no
  variance information (steelman benchmark, hypotheses.md amendment A1). gamma is dimensionless.

Same bases in all cases (the basis objects of ``regress_now``). The value function at the date is
C_t = K theta(psi); its fitted values on the paths are the next step's y.
"""

from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.optimize import linprog


def _lp(c, a_ub, b_ub, bounds):
    msgs = []
    for method in ("highs", "highs-ds", "highs-ipm"):
        res = linprog(c, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method=method)
        if res.status == 0:
            return res.x, res.fun
        msgs.append(f"{method}: {res.message}")
    raise RuntimeError("LP failed: " + " | ".join(msgs))


def es_lp(yt, xt, eps, alpha, anchor=None):
    """min_psi ES_alpha(eps (yt - xt psi)) [+ gamma ||G (psi - psi0)||_1] as one LP.

    ``anchor`` = (gamma, G, psi0) or (gamma, G, psi0, c) or None; with c the penalty is
    gamma ||G psi + c||_1 (psi0 ignored). Columns of ``xt`` are scaled for conditioning (same LP).
    Returns (psi, objective value).
    """
    n, q = xt.shape
    d = np.abs(xt).max(axis=0)
    d[d == 0] = 1.0
    xs = xt / d  # psi_s = d * psi
    w_u = 1.0 / ((1.0 - alpha) * n)
    # loss_k - v - u_k <= 0  with loss_k = eps*yt_k - eps*xs_k psi_s
    a1 = sparse.hstack([sparse.csr_matrix(-eps * xs), -sparse.csr_matrix(np.ones((n, 1))), -sparse.identity(n)])
    b1 = -eps * yt
    c = np.concatenate([np.zeros(q), [1.0], np.full(n, w_u)])
    bounds = [(None, None)] * (q + 1) + [(0.0, None)] * n
    if anchor is None:
        x, fun = _lp(c, a1.tocsr(), b1, bounds)
        return x[:q] / d, fun
    gamma, g, psi0 = anchor[:3]
    rhs = -anchor[3] if len(anchor) > 3 else g @ psi0  # G psi - eta <= rhs ; -G psi - eta <= -rhs
    gs = g / d  # G psi = gs psi_s
    m = gs.shape[0]
    z = sparse.csr_matrix((m, 1 + n))
    eye = sparse.identity(m)
    a2 = sparse.hstack([sparse.csr_matrix(gs), z, -eye])   #  G psi - eta <= G psi0
    a3 = sparse.hstack([sparse.csr_matrix(-gs), z, -eye])  # -G psi - eta <= -G psi0
    a1e = sparse.hstack([a1, sparse.csr_matrix((n, m))])
    a_ub = sparse.vstack([a1e, a2, a3]).tocsr()
    b_ub = np.concatenate([b1, rhs, -rhs])
    c = np.concatenate([c, np.full(m, gamma)])
    bounds = bounds + [(0.0, None)] * m
    x, fun = _lp(c, a_ub, b_ub, bounds)
    return x[:q] / d, fun


def es_qp(yt, xt, eps, alpha, gamma, psi0):
    """min_psi ES_alpha(eps (yt - xt psi)) + gamma (1/N) ||xt (psi - psi0)||_2^2 as one QP (Clarabel).

    With xt the projected regressors, (1/N)||xt (psi - psi*)||^2 = ||W'(q(psi) - q*)||_2^2, the exact
    excess local variance over the variance hedge (anchor frame, step 1). Exploratory rival (F1).
    Returns (psi, objective value without the constant gamma psi0'Q psi0).
    """
    import clarabel
    n, q = xt.shape
    d = np.abs(xt).max(axis=0)
    d[d == 0] = 1.0
    xs = xt / d
    w_u = 1.0 / ((1.0 - alpha) * n)
    qm = xs.T @ xs / n
    p0 = psi0 * d
    nv = q + 1 + n
    c = np.concatenate([-2.0 * gamma * (qm @ p0), [1.0], np.full(n, w_u)])
    pmat = sparse.block_diag([sparse.csc_matrix(np.triu(2.0 * gamma * qm)), sparse.csc_matrix((1 + n, 1 + n))]).tocsc()
    a1 = sparse.hstack([sparse.csr_matrix(-eps * xs), -sparse.csr_matrix(np.ones((n, 1))), -sparse.identity(n)])
    a2 = sparse.hstack([sparse.csr_matrix((n, q + 1)), -sparse.identity(n)])          # -u <= 0
    amat = sparse.vstack([a1, a2]).tocsc()
    bvec = np.concatenate([-eps * yt, np.zeros(n)])
    st = clarabel.DefaultSettings()
    st.verbose = False
    sol = clarabel.DefaultSolver(pmat, c, amat, bvec, [clarabel.NonnegativeConeT(2 * n)], st).solve()
    if str(sol.status) not in ("Solved", "AlmostSolved"):
        raise RuntimeError(f"QP failed: {sol.status}")
    x = np.array(sol.x)
    return x[:q] / d, sol.obj_val


def es_sorted(loss, alpha):
    """ES_alpha of an equally weighted sample, with the fractional last atom (exact RU value)."""
    loss = np.sort(np.asarray(loss, float))[::-1]
    n = loss.size
    m = (1.0 - alpha) * n
    k = int(np.floor(m))
    tail = loss[:k].sum() + (m - k) * (loss[k] if k < n else 0.0)
    return tail / m


class PathwiseHMC:
    """Backward recursion for case "var", "es" or "anchor" on P-paths."""

    def __init__(self, r, dt, payoff, basis, strike, case="var", side="seller", alpha=0.975, gamma=0.0):
        if case not in ("var", "es", "anchor", "es_reg", "anchor_raw", "anchor_fn", "es_wnorm", "mix", "anchor_l2"):
            raise ValueError(case)
        self.r, self.dt, self.payoff, self.basis, self.strike = r, dt, payoff, basis, strike
        self.case, self.side, self.alpha, self.gamma = case, side, alpha, gamma
        self.eps = 1.0 if side == "seller" else -1.0

    # ------------------------------------------------------------------ one date
    def solve_date(self, k_mat, b_mat, dx, y, s_now=None):
        """Return theta, psi and diagnostics for one date (exposed for tests)."""
        x = b_mat * dx[:, None]
        u, sv, _ = np.linalg.svd(k_mat, full_matrices=False)  # rank-revealing (2015 basis ~1e18)
        qk = u[:, sv > sv[0] * 1e-10]
        proj = lambda a: a - qk @ (qk.T @ a)
        yt, xt = proj(y), proj(x)
        psi_var = np.linalg.lstsq(xt, yt, rcond=None)[0]
        info = {}
        if self.case == "var":
            psi = psi_var
        elif self.case == "mix":  # F1 rival: per-date linear blend, gamma = weight w on the ES hedge
            psi_es, fun = es_lp(yt, xt, self.eps, self.alpha)
            psi = psi_var + self.gamma * (psi_es - psi_var)
        elif self.case == "anchor_l2":  # F1 rival: exact L2 anchor (weighted sum ES + gamma * excess var)
            if self.gamma > 0:
                psi, fun = es_qp(yt, xt, self.eps, self.alpha, self.gamma, psi_var)
            else:
                psi, fun = es_lp(yt, xt, self.eps, self.alpha)
            info["lp_objective"] = fun
        else:
            anchor = None
            if self.case in ("anchor", "anchor_raw", "es_wnorm") and self.gamma > 0:
                # q(psi) = q0 + D psi, D = [-(K'K)^{-1} K' X ; I], q0 = [(K'K)^{-1} K' y ; 0]
                h = np.column_stack([k_mat, x])
                dmat = np.vstack([-np.linalg.lstsq(k_mat, x, rcond=None)[0], np.eye(x.shape[1])])
                if self.case == "anchor_raw":  # ||q - q*||_1, raw coefficients (exploratory)
                    anchor = (self.gamma, dmat, psi_var)
                else:
                    lam, v = np.linalg.eigh(h.T @ h / h.shape[0])
                    w = v * np.sqrt(np.clip(lam, 0.0, None))
                    if self.case == "anchor":  # W'(q - q*) = W' D (psi - psi*)
                        anchor = (self.gamma, w.T @ dmat, psi_var)
                    else:  # es_wnorm: ||W' q(psi)||_1, no variance optimum (exploratory)
                        q0 = np.concatenate([np.linalg.lstsq(k_mat, y, rcond=None)[0], np.zeros(x.shape[1])])
                        anchor = (self.gamma, w.T @ dmat, psi_var, w.T @ q0)
            elif self.case == "anchor_fn" and self.gamma > 0:
                # function-space anchor on a quantile grid of S_t (exploratory):
                # (1/M) sum_m rms(dS~) |phi(s_m) - phi*(s_m)|, s_m = M = 50 quantiles of S_t,
                # a cheap stand-in for (1/N) sum_k |dS~_k (phi(S_k) - phi*(S_k))|
                srt = np.argsort(s_now) if s_now is not None else np.arange(x.shape[0])
                idx = srt[np.linspace(0, srt.size - 1, 50).round().astype(int)]
                g = np.sqrt(np.mean(dx**2)) * b_mat[idx] / idx.size
                anchor = (self.gamma, g, psi_var)
            elif self.case == "es_reg" and self.gamma > 0 and x.shape[1] > 2:
                kinks = np.arange(2, x.shape[1])
                g = np.zeros((kinks.size, x.shape[1]))
                g[np.arange(kinks.size), kinks] = np.sqrt(np.mean(x[:, kinks] ** 2, axis=0))
                anchor = (self.gamma, g, np.zeros(x.shape[1]))
            psi, fun = es_lp(yt, xt, self.eps, self.alpha, anchor)
            info["lp_objective"] = fun
        theta = np.linalg.lstsq(k_mat, y - x @ psi, rcond=None)[0]
        loss = self.eps * (yt - xt @ psi)
        info.update(es=es_sorted(loss, self.alpha), var=float(np.mean(loss**2)),
                    gap_l2=float(np.sqrt(np.mean((xt @ (psi - psi_var)) ** 2))))
        return theta, psi, psi_var, info

    # ------------------------------------------------------------------ recursion
    def fit(self, paths):
        paths = np.asarray(paths, float)
        n = paths.shape[0] - 1
        disc = np.exp(-self.r * self.dt)
        self.n_steps = n
        self.ctx, self.theta, self.psi, self.diag = [None] * n, [None] * n, [None] * n, [None] * n
        y_next = self.payoff(paths[-1])
        for j in range(n - 1, -1, -1):
            s, s1 = paths[j], paths[j + 1]
            dx, y = s1 * disc - s, y_next * disc
            if j == 0 or np.ptp(s) < 1e-12:
                ctx, k_mat, b_mat = None, np.ones((s.size, 1)), np.ones((s.size, 1))
            else:
                ctx = self.basis.context(s, s1, self.strike, self.r, self.dt)
                k_mat, b_mat = self.basis.design_c(s, ctx), self.basis.design_phi(s, ctx)
            theta, psi, psi_var, info = self.solve_date(k_mat, b_mat, dx, y, s)
            self.ctx[j], self.theta[j], self.psi[j], self.diag[j] = ctx, theta, psi, info
            y_next = k_mat @ theta
        self.price = float(self.theta[0][0])
        self.hedge0 = float(self.psi[0][0])
        return self

    def hedge(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        if self.ctx[j] is None:
            return np.full(s.size, self.psi[j][0])
        return self.basis.design_phi(s, self.ctx[j]) @ self.psi[j]

    def value(self, j, s):
        s = np.atleast_1d(np.asarray(s, float))
        if self.ctx[j] is None:
            return np.full(s.size, self.theta[j][0])
        return self.basis.design_c(s, self.ctx[j]) @ self.theta[j]
