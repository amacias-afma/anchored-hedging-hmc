"""PROBE (exploratory, not registered; research/execution-cost-anchor-proposal.md, "Probe" section):
execution noise in the anchor metric, ONE hedging date (month 6 -> 7 of 12), call, hinge16.

Model: over the period the hedge is rebalanced by ~ phi'(S_t) dS and traded at price S(1 + c z), z ~ N(0,1)
independent. Net local loss = eps * (y - K theta - (x + n) psi), n_i = c S_i z_i dS_i b'(S_i). Hence the
execution-adjusted moment matrix Sigma~ = Sigma + kappa D, kappa = c^2, D = E[S^2 dS^2 b'(S) b'(S)'].

Hedges (all fitted on training market scenarios; z enters only where stated):
  var_c   : argmin psi' Sigma~ psi - 2 psi' m        (cost-aware variance hedge, analytic; the desk)
  es      : pure ES LP on market scenarios           (cost-blind)
  es_c    : pure ES LP on scenarios with one draw of z (cost-aware ES)
  anchor  : ES LP on market scenarios + gamma || W~' (psi - psi_var_c) ||_1, W~ W~' = Sigma~  (chapter analogue)
  mix     : var_c + w (es - var_c)                    (cost-blind blend)
  mix_c   : var_c + w (es_c - var_c)                  (cost-aware blend, the steelman)
Evaluation on fresh paths with fresh z: set A (offset 5000) selects gamma / w by R_ES - R_V, set B (6000) scores.
Next-date value y from the registered variance HMC fitted on the same training paths.
Usage: python notebooks/probe_execution_cost.py <out_csv> <generator V2|V4> <seeds a:b>
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC, es_lp, es_sorted
from anchored_hedging.regress_now import HingeBasis

S0, K, R, MU, T, ALPHA, N, NE, n, J = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 15000, 20000, 12, 6
dt = T / n; disc = np.exp(-R * dt)
GEN = {"V2": lambda m, sd: simulate_gbm(S0, MU, 0.20, T, n, m, seed=sd),
       "V4": lambda m, sd: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, m, sd)}
call = lambda s: np.maximum(s - K, 0.0)
CS = (0.0, 0.02, 0.04, 0.08)                       # relative std of the execution price, fixed before running
GAMMAS = (0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1.0)     # H1 grid
WS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)


def date_data(model, paths, c, rng):
    s, s1 = paths[J], paths[J + 1]
    ctx = model.ctx[J]; b = model.basis
    k_mat, b_mat = b.design_c(s, ctx), b.design_phi(s, ctx)
    h = 1e-4 * s
    db = (b.design_phi(s + h, ctx) - b.design_phi(s - h, ctx)) / (2 * h)[:, None]
    dx = s1 * disc - s
    y = disc * model.value(J + 1, s1)
    g = (s * dx)[:, None] * db                       # n = c z g
    z = rng.standard_normal(s.size)
    return k_mat, b_mat * dx[:, None], y, g, z


if __name__ == "__main__":
    out, gen, sa = sys.argv[1], sys.argv[2], sys.argv[3]
    a, b_ = map(int, sa.split(":")); rows, t0 = [], time.time()
    for seed in range(a, b_):
        tr = GEN[gen](N, seed)
        base = PathwiseHMC(R, dt, call, HingeBasis(16), K, case="var", side="seller", alpha=ALPHA, gamma=0.0).fit(tr)
        ev = {off: GEN[gen](NE, seed + off) for off in (5000, 6000)}
        rng = np.random.default_rng(seed + 777)
        k, x, y, g, z = date_data(base, tr, 0.0, rng)
        u, sv, _ = np.linalg.svd(k, full_matrices=False); qk = u[:, sv > sv[0] * 1e-10]
        proj = lambda m_: m_ - qk @ (qk.T @ m_)
        yt, xt = proj(y), proj(x)
        sig, mom, dmat = xt.T @ xt / N, xt.T @ yt / N, g.T @ g / N
        evd = {off: date_data(base, p, 0.0, np.random.default_rng(seed + off + 777)) for off, p in ev.items()}
        for side in ("seller", "buyer"):
            eps = 1.0 if side == "seller" else -1.0
            psi_es = es_lp(yt, xt, eps, ALPHA)[0]
            for c in CS:
                sigt = sig + c * c * dmat
                psi_v = np.linalg.lstsq(sigt, mom, rcond=None)[0]
                psi_esc = psi_es if c == 0 else es_lp(yt, xt + c * z[:, None] * g, eps, ALPHA)[0]
                lam, v = np.linalg.eigh(sigt); wt = (v * np.sqrt(np.clip(lam, 0, None))).T
                fits = [("var_c", 0.0, psi_v), ("es", 0.0, psi_es), ("es_c", 0.0, psi_esc)]
                fits += [("anchor", gm, es_lp(yt, xt, eps, ALPHA, (gm, wt, psi_v))[0]) for gm in GAMMAS]
                fits += [("mix", w, psi_v + w * (psi_es - psi_v)) for w in WS]
                fits += [("mix_c", w, psi_v + w * (psi_esc - psi_v)) for w in WS]
                for case, par, psi in fits:
                    theta = np.linalg.lstsq(k, y - x @ psi, rcond=None)[0]
                    for off, (ke, xe, ye, ge, ze) in evd.items():
                        loss = eps * (ye - ke @ theta - (xe + c * ze[:, None] * ge) @ psi)
                        rows.append(dict(generator=gen, seed=seed, side=side, c=c, case=case, par=par, eval_offset=off,
                                         net_es=es_sorted(loss, ALPHA), net_var=float(np.var(loss)),
                                         turnover_rms=float(np.sqrt(np.mean((ge @ psi) ** 2)))))
            pd.DataFrame(rows).to_csv(out, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
    print("FINISHED", flush=True)
