"""Exploratory comparison of regularisers of the ES program (Lead request, 2026-11-09). LOG.md.

VALIDATION paths only (eval offset 5000); the test set is not touched and no test evaluation is spent.
Same generators, basis (hinge16), alpha, metrics as scratch_anchor_frontier.py. Per seed and side:
variance hedge and pure ES once, then each regulariser over its own grid:
  anchor      ES + g ||W'(q - q*)||_1           (the registered anchor)
  es_reg      ES + g sum_j rms(X_j)|psi_j|       (TV on the hedge slope; H1b rival)
  anchor_raw  ES + g ||q - q*||_1                (raw coefficients, no W)
  anchor_fn   ES + g mean_m rms(dS)|phi - phi*|  (function space, 50 quantiles of S_t)
  es_wnorm    ES + g ||W' q||_1                  (W-norm of q, no variance optimum)
Usage: python notebooks/scratch_reg_compare.py <out_csv> <generators> <seeds a:b> [case=g1,g2]
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC, es_sorted
from anchored_hedging.regress_now import HingeBasis, hedged_pnl
from anchored_hedging.evaluation import local_residuals

OUT, GEN_ARG, SEED_ARG = sys.argv[1], sys.argv[2], sys.argv[3]
OFFSET = 5000
basis = HingeBasis(16)
S0, K, R, MU, T, ALPHA = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975
N, N_EVAL = 15000, 20000
# grids: one in-sample probe per regulariser on V4 seed 0 training paths, buyer (LOG 2026-11-09)
GRIDS = {
    "anchor": [0.01, 0.03, 0.1, 0.3, 1.0],
    "es_reg": [0.001, 0.003, 0.01, 0.03, 0.1],
    "anchor_raw": [0.01, 0.03, 0.1, 0.3, 1.0],
    "anchor_fn": [0.03, 0.1, 0.3, 1.0, 3.0],
    "es_wnorm": [0.003, 0.01, 0.03, 0.1, 0.3],
}
if len(sys.argv) > 4:  # optional grid override "case=g1,g2" (post-hoc extensions, LOG 2026-11-09)
    c, gs = sys.argv[4].split("=")
    GRIDS = {c: [float(v) for v in gs.split(",")]}
call = lambda s: np.maximum(s - K, 0.0)
GENS = {
    "V2": (12, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 12, m, seed=seed)),
    "V4": (12, lambda m, seed: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, 12, m, seed)),
}
a, b = map(int, SEED_ARG.split(":"))
rows, t0 = [], time.time()


def record(gen, n, seed, side, eps, case, g, m, ev, dt):
    e = local_residuals(ev, R, dt, m.value, m.hedge, call)
    les = np.array([es_sorted(-eps * e[j], ALPHA) for j in range(1, n)])
    pnl = eps * hedged_pnl(ev, R, dt, m.price, m.hedge, call)
    rows.append(dict(generator=gen, seed=seed, side=side, case=case, gamma=g, eval_offset=OFFSET,
                     price=m.price, hedge0=m.hedge0, local_es_mean=float(les.mean()),
                     local_var_mean=float(e[1:].var(axis=1).mean()), term_std=float(pnl.std()),
                     term_es=es_sorted(-pnl, ALPHA)))


for gen in GEN_ARG.split(","):
    n, sim = GENS[gen]
    dt = T / n
    for seed in range(a, b):
        tr, ev = sim(N, seed), sim(N_EVAL, seed + OFFSET)
        mv = PathwiseHMC(R, dt, call, basis, K, case="var").fit(tr)
        for side in ("seller", "buyer"):
            eps = 1.0 if side == "seller" else -1.0
            record(gen, n, seed, side, eps, "variance", np.inf, mv, ev, dt)
            me = PathwiseHMC(R, dt, call, basis, K, case="es", side=side, alpha=ALPHA).fit(tr)
            record(gen, n, seed, side, eps, "pure_es", 0.0, me, ev, dt)
            for case, grid in GRIDS.items():
                for g in grid:
                    m = PathwiseHMC(R, dt, call, basis, K, case=case, side=side, alpha=ALPHA, gamma=g).fit(tr)
                    record(gen, n, seed, side, eps, case, g, m, ev, dt)
            pd.DataFrame(rows).to_csv(OUT, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", flush=True)
