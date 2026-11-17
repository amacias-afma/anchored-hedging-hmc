"""EXPLORATORY (not registered): execution noise in the anchor metric, FULL backward recursion (12 monthly dates).
Design and rule: research/execution-cost-full-exploratory.md, committed before any run. Validation paths only.

Cost model (exact turnover, not the gamma approximation of the one-date probe): the rebalancing at date j+1,
a_{j+1} - phi_j(S_j), with a_{j+1} = phi_{j+1}(S_{j+1}) (and 1{S_T > K} at maturity, physical delivery), is traded
at S_{j+1}(1 + c z), z ~ N(0,1) independent. In the backward recursion phi_{j+1} is already known, so the noise is
affine in psi_j:  local loss_j = eps * [ (y - K theta - X psi) + z u (a - B psi) ],  u = c e^{-r dt} S_{j+1}.
Execution-adjusted second moments: Sigma~ = Sigma + E[u^2 B'B]  (kappa = c^2).

Cases (each is its own recursion):
  var_c  : least squares on the stacked system [M_K X; uB] psi = [M_K y; u a]   (cost-aware variance hedge, the desk)
  es     : ES LP on market scenarios (cost-blind pure ES)
  es_c   : ES LP on scenarios with the training draw of z (cost-aware pure ES)
  anchor : ES LP on market scenarios + gamma || W~'(q - q*_c) ||_1, W~ from (1/N) h'h + blockdiag(0, E[u^2 B'B]);
           at c = 0 this is exactly the registered anchor
  mix    : psi*_c + w (psi_es - psi*_c), per date    (cost-blind blend)
  mix_c  : psi*_c + w (psi_es_c - psi*_c), per date  (cost-aware blend, the steelman)
Usage: python notebooks/scratch_exec_cost_full.py <out_csv> <generator V2|V4> <seed> [smoke]
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import es_lp, es_sorted
from anchored_hedging.regress_now import HingeBasis

S0, K, R, MU, T, ALPHA, N, NE, n = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 15000, 20000, 12
dt = T / n; disc = np.exp(-R * dt)
GEN = {"V2": lambda m, sd: simulate_gbm(S0, MU, 0.20, T, n, m, seed=sd),
       "V4": lambda m, sd: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, m, sd)}
call = lambda s: np.maximum(s - K, 0.0)
CS = (0.0, 0.02, 0.04, 0.08)
GAMMAS = (0.03, 0.1, 0.3, 1.0)
WS = (0.2, 0.4, 0.6, 0.8)
BASIS = HingeBasis(16)


def designs(j, s, ctx):
    if j == 0:
        o = np.ones((s.size, 1)); return o, o
    return BASIS.design_c(s, ctx), BASIS.design_phi(s, ctx)


def fit(paths, z, case, par, c, eps):
    ctxs, thetas, psis = [None] * n, [None] * n, [None] * n
    y_next, a_next = call(paths[-1]), (paths[-1] > K).astype(float)
    for j in range(n - 1, -1, -1):
        s, s1 = paths[j], paths[j + 1]
        ctx = None if j == 0 else BASIS.context(s, s1, K, R, dt)
        k, b = designs(j, s, ctx)
        dx, y = s1 * disc - s, y_next * disc
        x = b * dx[:, None]
        u_, sv, _ = np.linalg.svd(k, full_matrices=False); qk = u_[:, sv > sv[0] * 1e-10]
        proj = lambda m_: m_ - qk @ (qk.T @ m_)
        yt, xt = proj(y), proj(x)
        u = c * disc * s1
        bn, an = u[:, None] * b, u * a_next
        psi_v = np.linalg.lstsq(np.vstack([xt, bn]), np.concatenate([yt, an]), rcond=None)[0]
        if case == "var_c":
            psi = psi_v
        elif case in ("es", "mix"):
            psi = es_lp(yt, xt, eps, ALPHA)[0]
        elif case in ("es_c", "mix_c"):
            psi = es_lp(yt + z[j] * an, xt + z[j][:, None] * bn, eps, ALPHA)[0]
        elif case == "anchor":
            h = np.column_stack([k, x]); nk = k.shape[1]
            dmat = np.vstack([-np.linalg.lstsq(k, x, rcond=None)[0], np.eye(x.shape[1])])
            hm = h.T @ h / h.shape[0]
            hm[nk:, nk:] += bn.T @ bn / bn.shape[0]
            lam, v = np.linalg.eigh(hm)
            w = v * np.sqrt(np.clip(lam, 0.0, None))
            psi = es_lp(yt, xt, eps, ALPHA, (par, w.T @ dmat, psi_v))[0]
        if case in ("mix", "mix_c"):
            psi = psi_v + par * (psi - psi_v)
        theta = np.linalg.lstsq(k, y - x @ psi, rcond=None)[0]
        ctxs[j], thetas[j], psis[j] = ctx, theta, psi
        y_next, a_next = k @ theta, b @ psi
    return ctxs, thetas, psis


def evaluate(model, paths, z, c, eps):
    ctxs, thetas, psis = model
    m = paths.shape[1]
    val, phi = [None] * (n + 1), [None] * (n + 1)
    for j in range(n):
        k, b = designs(j, paths[j], ctxs[j])
        val[j], phi[j] = k @ thetas[j], b @ psis[j]
    val[n], phi[n] = call(paths[-1]), (paths[-1] > K).astype(float)
    term, les, lvar, turn = np.zeros(m), [], [], []
    for j in range(n):
        s, s1 = paths[j], paths[j + 1]
        loc = eps * (disc * val[j + 1] - val[j] - phi[j] * (s1 * disc - s) + z[j] * c * disc * s1 * (phi[j + 1] - phi[j]))
        term += disc**j * loc
        turn.append(np.mean((phi[j + 1] - phi[j]) ** 2))
        if j >= 1:
            les.append(es_sorted(loc, ALPHA)); lvar.append(float(np.var(loc)))
    return dict(local_es_mean=float(np.mean(les)), local_var_mean=float(np.mean(lvar)), term_es=es_sorted(term, ALPHA),
                term_std=float(np.std(term)), price=float(thetas[0][0]), hedge0=float(psis[0][0]),
                turnover_rms=float(np.sqrt(np.mean(turn))))


if __name__ == "__main__":
    out, gen, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    smoke = len(sys.argv) > 4
    cs, gammas, ws = ((0.02,), (0.1,), (0.4,)) if smoke else (CS, GAMMAS, WS)
    t0 = time.time(); rows = []
    tr = GEN[gen](N, seed); ztr = np.random.default_rng(seed + 777).standard_normal((n, N))
    ev = {off: (GEN[gen](NE, seed + off), np.random.default_rng(seed + off + 777).standard_normal((n, NE))) for off in (5000, 6000)}
    for side in ("seller", "buyer"):
        eps = 1.0 if side == "seller" else -1.0
        blind = fit(tr, ztr, "es", 0.0, 0.0, eps)                 # cost-blind pure ES: one recursion, evaluated at every c
        for c in cs:
            specs = [("var_c", 0.0)] + ([("es_c", 0.0)] if c > 0 else []) + [("anchor", g) for g in gammas] + [("mix", w) for w in ws]
            if c > 0:
                specs += [("mix_c", w) for w in ws]
            fits = [("es", 0.0, blind)] + [(cs_, p, fit(tr, ztr, cs_, p, c, eps)) for cs_, p in specs]
            for case, par, model in fits:
                for off, (pe, ze) in ev.items():
                    rows.append(dict(generator=gen, seed=seed, side=side, c=c, case=case, par=par, eval_offset=off,
                                     **evaluate(model, pe, ze, c, eps)))
            print(f"{gen} seed {seed} {side} c={c} done {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print("FINISHED", flush=True)
