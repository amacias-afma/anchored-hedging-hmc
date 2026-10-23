"""Python port of the 2015 MATLAB code (Macías & Zubelli, draft POFMJZ20150423).

Source: ``amacias-afma/option_pricing_hmc``, ``article/Examples/``. Ported for replication
(charter §3 rung 3 and §7 items 7–10); not the method of this paper.

Faithfulness. Defaults reproduce the MATLAB behaviour, including choices that the 2015 text does
not state. Each one is a keyword argument so it can be switched off:

* ``lb_zero=True`` — ES and Var-ES LPs bound every basis coefficient at >= 0
  (``LB=zeros(nv,1)``). The variance QP declares the same bound but never passes it to
  ``quadprog``, so the variance problem is unconstrained.
* ``truncate=True`` — returned values are ``max(M1 x, 0)``.
* ``u_norm="full"`` — ``norm(U, 1)`` of the *full* left singular matrix (Ns x Ns), as in
  ``svd(MM)``. Its value depends on the arbitrary basis LAPACK picks for the null space, so it is
  not reproducible across libraries; ``"thin"`` uses the well-defined thin factor.
* ``american=True`` in the Example-1 driver — the value is ``max(intrinsic, continuation)`` at
  every date, as in ``ExemploDifS.m``, although the text describes a European call.

Solvers: Gurobi is replaced by HiGHS (``scipy.optimize.linprog``) with an equivalent positive column scaling of the LPs (the
2015 basis reaches 1e15 on heavy-tailed scenarios); MATLAB ``quadprog`` by the KKT
system solved in least squares (minimum-norm solution when the basis is collinear — fitted
values are unique, coefficients need not be).

MATLAB file -> Python function:
    blsprice/blsdelta/blsvega/blsdeltadv .. bls_price, bls_delta, bls_vega, bls_delta_dv
    Bases/baseC.m, Bases/baseD.m .......... base_c, base_d (n_mono=19)
    Example01/baseC.m, baseD.m ............ base_c, base_d (n_mono=4; one asset only)
    optionvariance.m ...................... option_variance
    optionexsh.m .......................... option_exsh
    optionvares.m ......................... option_vares
    pricevariance.m, pricecvar.m, mcprice.m  price_variance, price_cvar, mc_price
    Example01/opcao.m ..................... opcao (one asset)
    Bases/ExemploDifS.m ................... example1 (paper section 4.1)
Not ported: plotting and export scripts, exploratory ExemploBase*.m, Example01/ExampleAO.m
(needs ``S.mat``, not in the repository), optionW.m (unused; its call passes arguments in the
wrong order).
"""

from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.optimize import linprog
from scipy.stats import norm, t as student_t

# --------------------------------------------------------------------------- Black–Scholes


def _d1(s, k, r, tau, vol):
    s = np.asarray(s, float)
    return (np.log(s / k) + (r + 0.5 * vol**2) * tau) / (vol * np.sqrt(tau))


def bls_price(s, k, r, tau, vol):
    """Call price (blsprice.m, first output)."""
    d1 = _d1(s, k, r, tau, vol)
    d2 = d1 - vol * np.sqrt(tau)
    return norm.cdf(d1) * s - norm.cdf(d2) * k * np.exp(-r * tau)


def bls_delta(s, k, r, tau, vol):
    return norm.cdf(_d1(s, k, r, tau, vol))


def bls_vega(s, k, r, tau, vol):
    return np.asarray(s, float) * norm.pdf(_d1(s, k, r, tau, vol)) * np.sqrt(tau)


def bls_delta_dv(s, k, r, tau, vol):
    """d(delta)/d(vol) (blsdeltadv.m) = phi(d1) (sqrt(tau) - d1/vol) = -phi(d1) d2 / vol."""
    d1 = _d1(s, k, r, tau, vol)
    return norm.pdf(d1) * (np.sqrt(tau) - d1 / vol)


# --------------------------------------------------------------------------- bases


def _weighted_monomials(x, k, n_mono):
    q = np.asarray(x, float) / k
    return np.column_stack([np.exp(-q) * q**i for i in range(1, n_mono + 1)])


def base_c(x, k, r, tau, vol, n_mono=19):
    """Value basis: BS price, BS vega, exp(-x/K)(x/K)^i, i = 1..n_mono.

    The BS terms use ``tau`` = one time step (as called in the drivers), so they are a smoothed
    call and a bump centred at the strike, not the option's own BS price.
    """
    return np.column_stack(
        [bls_price(x, k, r, tau, vol), bls_vega(x, k, r, tau, vol), _weighted_monomials(x, k, n_mono)]
    )


def base_d(x, k, r, tau, vol, n_mono=19):
    """Hedge basis: BS delta, d delta / d vol, exp(-x/K)(x/K)^i, i = 1..n_mono."""
    return np.column_stack(
        [bls_delta(x, k, r, tau, vol), bls_delta_dv(x, k, r, tau, vol), _weighted_monomials(x, k, n_mono)]
    )


# --------------------------------------------------------------------------- solvers


def option_variance(m1, m2, c2, truncate=True):
    """optionvariance.m: min p' Cov(h) p - 2 p' Cov(h, C2)  s.t.  mean(h) p = mean(C2).

    ``h = [m1, m2]``; ``m2`` already multiplied by the discounted increment. MATLAB passes
    ``quadprog(H, f, [], [], Aeq, beq)`` with H = Cov(h), f = Cov(h, -C2) — no bounds.
    """
    m1, m2 = np.atleast_2d(m1.T).T, np.atleast_2d(m2.T).T
    d = _col_scale(np.column_stack([m1, m2]))  # same QP in p_s = d * p; conditioning only
    aux = np.column_stack([np.column_stack([m1, m2]) / d, -np.asarray(c2, float)])
    cov = np.cov(aux, rowvar=False)
    h, f = cov[:-1, :-1], cov[:-1, -1]
    e = aux.mean(axis=0)
    a_eq, b_eq = e[:-1], -e[-1]
    nv = h.shape[0]
    kkt = np.block([[h, a_eq[:, None]], [a_eq[None, :], np.zeros((1, 1))]])
    rhs = np.concatenate([-f, [b_eq]])
    x = np.linalg.lstsq(kkt, rhs, rcond=None)[0][:nv] / d
    q = m1 @ x[: m1.shape[1]]
    return (np.maximum(q, 0) if truncate else q), x


def _col_scale(mm):
    """Positive column scales. Solving in p_s = d * p is the same LP (sign bounds preserved);
    needed because the 2015 basis reaches 1e13-1e15 on heavy-tailed scenarios, which HiGHS
    rejects as a model error."""
    d = np.abs(mm).max(axis=0)
    d[d == 0] = 1.0
    return d


def _solve_lp(c, a_ub, b_ub, a_eq, b_eq, bounds):
    """HiGHS; on an internal failure retry with dual simplex, then interior point. Free and
    nearly collinear coefficients (condition ~1e18) make the LP highly degenerate."""
    msgs = []
    for method in ("highs", "highs-ds", "highs-ipm"):
        res = linprog(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=bounds, method=method)
        if res.status == 0:
            return res.x, res.fun
        msgs.append(f"{method}: {res.message}")
    raise RuntimeError("LP failed: " + " | ".join(msgs))


def option_exsh(m1, m2, c2, beta0, lb_zero=True, truncate=True):
    """optionexsh.m: Rockafellar–Uryasev CVaR LP of the loss -dW, mean constraint.

    Variables [p (nv), v, u (Ns)].
    """
    m1, m2 = np.atleast_2d(m1.T).T, np.atleast_2d(m2.T).T
    c2 = np.asarray(c2, float)
    ns, nc = m1.shape
    nv = nc + m2.shape[1]
    c = np.concatenate([np.zeros(nv), [1.0], np.full(ns, 1.0 / (ns * (1 - beta0)))])
    mm = np.column_stack([m1, m2])
    d = _col_scale(mm)
    mms = mm / d
    a_ub = sparse.hstack(
        [sparse.csr_matrix(-mms), -sparse.csr_matrix(np.ones((ns, 1))), -sparse.identity(ns)]
    ).tocsr()
    a_eq = np.concatenate([mms.mean(0), [0.0], np.zeros(ns)])[None, :]
    lb_p = 0.0 if lb_zero else None
    bounds = [(lb_p, None)] * nv + [(None, None)] + [(0.0, None)] * ns
    x, fun = _solve_lp(c, a_ub, -c2, a_eq, [c2.mean()], bounds)
    x[:nv] /= d
    q = m1 @ x[:nc]
    return (np.maximum(q, 0) if truncate else q), x, fun


def option_vares(m1, m2, c2, beta0, pa, gama, lb_zero=True, truncate=True, u_norm="full", tol=1e-5):
    """optionvares.m: gama * CVaR + (1 - gama) * ||U||_1 / Ns * ||W'(p - pa)||_1, as an LP.

    W = V S from the SVD of h = [m1, m2]; rows with singular value < tol are dropped.
    Variables [p (nv), v, u (Ns), mu (nv), eta (nv)].
    """
    m1, m2 = np.atleast_2d(m1.T).T, np.atleast_2d(m2.T).T
    c2 = np.asarray(c2, float)
    ns, nc = m1.shape
    nv = nc + m2.shape[1]
    mm = np.column_stack([m1, m2])
    if u_norm == "full":
        u_mat, sv, vt = np.linalg.svd(mm, full_matrices=True)
    elif u_norm == "thin":
        u_mat, sv, vt = np.linalg.svd(mm, full_matrices=False)
    else:
        raise ValueError("u_norm must be 'full' or 'thin'")
    n_u = np.abs(u_mat).sum(axis=0).max()  # MATLAB norm(U, 1): max column sum
    del u_mat
    w = vt.T * sv  # V S
    keep = sv >= tol
    wt = w.T.copy()
    wt[~keep] = 0.0
    wpa = wt @ pa

    d = _col_scale(mm)
    mms, wts = mm / d, wt / d  # same LP in p_s = d * p
    z_n = sparse.csr_matrix((ns, nv))
    a1 = sparse.hstack(
        [sparse.csr_matrix(-mms), -sparse.csr_matrix(np.ones((ns, 1))), -sparse.identity(ns), z_n, z_n]
    )
    z_vx = sparse.csr_matrix((nv, 1 + ns))
    eye_nv = sparse.identity(nv)
    a2 = sparse.hstack([sparse.csr_matrix(wts), z_vx, -eye_nv, sparse.csr_matrix((nv, nv))])
    a3 = sparse.hstack([sparse.csr_matrix(-wts), z_vx, sparse.csr_matrix((nv, nv)), -eye_nv])
    a_ub = sparse.vstack([a1, a2, a3]).tocsr()
    b_ub = np.concatenate([-c2, wpa, -wpa])
    c = np.concatenate(
        [
            np.zeros(nv),
            gama * np.concatenate([[1.0], np.full(ns, 1.0 / (ns * (1 - beta0)))]),
            np.full(2 * nv, (1 - gama) * n_u / ns),
        ]
    )
    a_eq = np.concatenate([mms.mean(0), [0.0], np.zeros(ns + 2 * nv)])[None, :]
    lb_p = 0.0 if lb_zero else None
    bounds = [(lb_p, None)] * nv + [(None, None)] + [(0.0, None)] * (ns + 2 * nv)
    x, fun = _solve_lp(c, a_ub, b_ub, a_eq, [c2.mean()], bounds)
    x[:nv] /= d
    q = m1 @ x[:nc]
    return (np.maximum(q, 0) if truncate else q), x, fun


# --------------------------------------------------------------------------- one-step pricers


def price_variance(x0, k, r, tau, x):
    """pricevariance.m (one step).

    Note: the MATLAB code takes S(1,2)/S(1,1) = Cov(C, dX)/Var(C), not Cov/Var(dX); ported as
    written and flagged. ``price_variance_corrected`` gives the minimum-variance hedge.
    """
    ct = np.maximum(x - k, 0) * np.exp(-r * tau)
    dx = x * np.exp(-r * tau) - x0
    s = np.cov(ct, dx)
    pdelta = s[0, 1] / s[0, 0]
    return ct.mean() - pdelta * dx.mean(), pdelta


def price_variance_corrected(x0, k, r, tau, x):
    ct = np.maximum(x - k, 0) * np.exp(-r * tau)
    dx = x * np.exp(-r * tau) - x0
    s = np.cov(ct, dx)
    pdelta = s[0, 1] / s[1, 1]
    return ct.mean() - pdelta * dx.mean(), pdelta


def price_cvar(x0, k, r, tau, x, beta0):
    """pricecvar.m (one step): variables [C, delta, v, u]; free C and delta."""
    ns = len(x)
    ct = np.maximum(x - k, 0) * np.exp(-r * tau)
    dx = x * np.exp(-r * tau) - x0
    c = np.concatenate([[0.0, 0.0, 1.0], np.full(ns, 1.0 / (ns * (1 - beta0)))])
    a_ub = sparse.hstack(
        [sparse.csr_matrix(np.column_stack([-np.ones(ns), -dx, -np.ones(ns)])), -sparse.identity(ns)]
    ).tocsr()
    a_eq = np.concatenate([[1.0, dx.mean(), 0.0], np.zeros(ns)])[None, :]
    bounds = [(None, None)] * 3 + [(0.0, None)] * ns
    sol, _ = _solve_lp(c, a_ub, -ct, a_eq, [ct.mean()], bounds)
    return sol[0], sol[1]


def mc_price(x0, k, r, tau, x):
    """mcprice.m: trims 0.5 % of log returns in each tail, then variance and CVaR(0.5) prices."""
    ns = len(x)
    ret = np.log(x / x0)
    srt = np.sort(ret)
    nmin = int(np.floor(ns * 0.01 / 2 + 0.5))
    rmin, rmax = srt[nmin - 1], srt[ns - nmin]
    xin = x[(ret > rmin) & (ret < rmax)]
    return price_variance(x0, k, r, tau, xin), price_cvar(x0, k, r, tau, xin, 0.5)


# --------------------------------------------------------------------------- drivers


def opcao(vp, strike, x, r, dt, ns_sub, md, n_mono=4, gama=0.7, beta0=0.95, **solver_kw):
    """Example01/opcao.m, one asset. American HMC backward recursion.

    vp: (Ns, T) underlying values for exercise; strike: (T,) exercise prices; x: (Ns, T) hedge
    asset. md in {"va", "es", "ve"}; ES and Var-ES are fitted on the first ``ns_sub`` scenarios
    and evaluated on all. Returns C (value incl. exercise), Q (continuation), D (hedge).
    """
    ns, nt = vp.shape
    c = np.zeros((ns, nt))
    q = np.zeros((ns, nt))
    d = np.zeros((ns, nt))
    c[:, -1] = q[:, -1] = np.maximum(vp[:, -1] - strike[-1], 0)
    rate = np.exp(-r * dt)
    k = strike[-1]
    for t in range(nt - 2, -1, -1):
        xt, xT = x[:, t], x[:, t + 1]
        dx = xT * rate - xt
        sig = np.std(np.log(xT / xt), ddof=1) / np.sqrt(dt)
        bc = base_c(xt, k, r, dt, sig, n_mono)
        bd = base_d(xt, k, r, dt, sig, n_mono)
        nc, nd = bc.shape[1], bd.shape[1]
        m1, m2 = bc, bd * dx[:, None]
        ct = c[:, t + 1] * rate
        if md == "va":
            q[:, t], p = option_variance(m1, m2, ct)
        elif md == "es":
            _, p, _ = option_exsh(m1[:ns_sub], m2[:ns_sub], ct[:ns_sub], beta0, **solver_kw)
            q[:, t] = m1 @ p[:nc]
        elif md == "ve":
            _, pa = option_variance(m1, m2, ct)
            _, p, _ = option_vares(m1[:ns_sub], m2[:ns_sub], ct[:ns_sub], beta0, pa, gama, **solver_kw)
            q[:, t] = m1 @ p[:nc]
        else:
            raise ValueError(md)
        c[:, t] = np.maximum(vp[:, t] - strike[t], q[:, t])
        d[:, t] = bd @ p[nc : nc + nd]
    return c, q, d


def example1(
    seed: int,
    ns: int = 7000,
    dist: str = "t",
    df: int = 5,
    s0: float = 100.0,
    k: float = 110.0,
    r: float = 0.04,
    vol: float = 0.2,
    mu: float = 0.05,
    n_dates: int = 3,
    beta0: float = 0.95,
    gama: float = 0.8,
    n_mono: int = 19,
    american: bool = True,
    scale_t: bool = False,
    lb_zero: bool = True,
    u_norm: str = "full",
    truncate: bool = True,
    clip_delta: bool = True,
):
    """Bases/ExemploDifS.m — paper section 4.1 (one-year call, S0=100, K=110, dates 0, 0.5, 1).

    dist="t": log-returns mu dt + vol sqrt(dt) T_df, **unscaled** as in MATLAB
    (``random('T', gd, ...)``), so the effective volatility is vol * sqrt(df / (df - 2)) — 0.258
    for df = 5. ``scale_t=True`` rescales to unit variance. dist="normal": Gaussian.

    Returns the statistics of dW over [t=0.5, T] for the Var, ES, Var-ES and BS hedges (table of
    section 4.1), plus prices and hedges at t = 0 and at t = 0.5.
    """
    rng = np.random.default_rng(seed)
    clip = (lambda v: np.maximum(v, 0)) if clip_delta else (lambda v: v)
    dt = 1.0 / (n_dates - 1)
    x = np.zeros((ns, n_dates))
    x[:, 0] = s0
    for j in range(1, n_dates):
        if dist == "t":
            z = student_t.rvs(df, size=ns, random_state=rng)
            if scale_t:
                z = z / np.sqrt(df / (df - 2))
        elif dist == "normal":
            z = rng.standard_normal(ns)
        else:
            raise ValueError(dist)
        x[:, j] = x[:, j - 1] * np.exp(mu * dt + vol * np.sqrt(dt) * z)

    payoff = np.maximum(x[:, -1] - k, 0)
    names = ("var", "es", "ves")
    cval = {m: np.zeros((ns, n_dates)) for m in names}
    dval = {m: np.zeros((ns, n_dates)) for m in names}
    for m in names:
        cval[m][:, -1] = payoff
    intrinsic = np.maximum(x - k, 0) if american else np.full_like(x, -np.inf)
    sig = None
    for t in range(n_dates - 2, -1, -1):
        dx = x[:, t + 1] * np.exp(-r * dt) - x[:, t]
        sig = np.std(np.log(x[:, t + 1] / x[:, t]), ddof=1) / np.sqrt(dt)
        if t > 0:
            bc = base_c(x[:, t], k, r, dt, sig, n_mono)
            bd = base_d(x[:, t], k, r, dt, sig, n_mono)
        else:  # all scenarios at S0: constant and dX only
            bc, bd = np.ones((ns, 1)), np.ones((ns, 1))
        nc, nd = bc.shape[1], bd.shape[1]
        m1, m2 = bc, bd * dx[:, None]

        # variance
        c2 = cval["var"][:, t + 1] * np.exp(-r * dt)
        if t > 0:
            qv, p = option_variance(m1, m2, c2, truncate=truncate)
            cval["var"][:, t] = np.maximum(intrinsic[:, t], qv)
            dval["var"][:, t] = clip(bd @ p[nc : nc + nd])
        else:
            cv = np.cov(dx, c2)
            d0 = cv[0, 1] / cv[0, 0]
            cval["var"][:, t] = c2.mean() - d0 * dx.mean()
            dval["var"][:, t] = clip(d0)

        # expected shortfall
        c2 = cval["es"][:, t + 1] * np.exp(-r * dt)
        qe, p, _ = option_exsh(m1, m2, c2, beta0, lb_zero=lb_zero, truncate=truncate)
        cval["es"][:, t] = np.maximum(intrinsic[:, t], qe) if t > 0 else qe
        dval["es"][:, t] = clip(bd @ p[nc : nc + nd]) if t > 0 else clip(p[1])

        # variance + expected shortfall (anchored)
        c2 = cval["ves"][:, t + 1] * np.exp(-r * dt)
        _, pa = option_variance(m1, m2, c2)
        qa, p, _ = option_vares(m1, m2, c2, beta0, pa, gama, lb_zero=lb_zero, u_norm=u_norm, truncate=truncate)
        cval["ves"][:, t] = np.maximum(intrinsic[:, t], qa) if t > 0 else qa
        dval["ves"][:, t] = clip(bd @ p[nc : nc + nd]) if t > 0 else clip(p[1])

    # statistics of dW over the last step, from t = 0.5 (MATLAB to = 2)
    to = 1
    tau = (n_dates - 1 - to) * dt
    x0, xf = x[:, to], x[:, -1] * np.exp(-r * dt)
    dxs = xf - x0
    cf = payoff * np.exp(-r * dt)
    stats = {}
    hedges = {m: (cval[m][:, to], dval[m][:, to]) for m in names}
    hedges["bs"] = (bls_price(x0, k, r, tau, sig), bls_delta(x0, k, r, tau, sig))
    nvar = int(np.floor(0.05 * ns + 0.5))
    for m, (c0, d0) in hedges.items():
        dw = -cf + c0 + d0 * dxs
        s = np.sort(dw)
        stats[m] = dict(var=dw.var(ddof=1), VaR95=-s[nvar - 1], CVaR95=-s[:nvar].mean(), mean=dw.mean())
    return dict(
        stats=stats,
        price0={m: float(cval[m][0, 0]) for m in names},
        delta0={m: float(dval[m][0, 0]) for m in names},
        s_mid=x[:, to],
        value_mid={m: cval[m][:, to] for m in names},
        hedge_mid={m: dval[m][:, to] for m in names},
        sig=sig,
    )
