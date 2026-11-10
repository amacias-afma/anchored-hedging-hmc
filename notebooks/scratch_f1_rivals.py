"""F1 rivals (deck review 2026-11-09): linear blend and exact L2 anchor vs the W anchor. research/f1-rivals-exploratory.md.

Rule fixed in research/f1-rivals-exploratory.md before this run. Each fit is evaluated on TWO validation sets:
A (offset 5000, selection) and B (offset 6000, scoring). Test set not touched.

Same generators, basis (hinge16), alpha, N and metrics as scratch_reg_compare.py. Per seed and side:
variance hedge and pure ES once, then
  anchor     ES + g ||W'(q - q*)||_1   (registered; H1 grid)
  mix        psi* + w (psi_ES - psi*)  per date (gamma column = w)
  anchor_l2  ES + g ||W'(q - q*)||_2^2 (QP, Clarabel)
Seeds: training s, validation A s+5000, validation B s+6000 (test s+9000 is never generated here).
Usage: python notebooks/scratch_f1_rivals.py <out_csv> <generators> <seeds a:b> [cases, e.g. anchor,mix]
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton, simulate_nig
from anchored_hedging.pathwise import PathwiseHMC, es_sorted
from anchored_hedging.regress_now import HingeBasis, hedged_pnl
from anchored_hedging.evaluation import local_residuals

OUT, GEN_ARG, SEED_ARG = sys.argv[1], sys.argv[2], sys.argv[3]
OFFSETS = (5000, 6000)
basis = HingeBasis(16)
S0, K, R, MU, T, ALPHA = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975
N, N_EVAL = 15000, 20000
# grids fixed in research/f1-rivals-exploratory.md before the run
GRIDS = {
    "anchor": [0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1.0],
    "mix": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    "anchor_l2": [0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0],
}
call = lambda s: np.maximum(s - K, 0.0)
GENS = {
    "V2": (12, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 12, m, seed=seed)),
    "V4": (12, lambda m, seed: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, 12, m, seed)),
    # NIG addendum (research/f1-nig-exploratory.md): GBM's vol, half Merton's monthly excess kurtosis
    "VN": (12, lambda m, seed: simulate_nig(S0, MU, 0.20, 3.891, T, 12, m, seed)),
}
a, b = map(int, SEED_ARG.split(":"))
if len(sys.argv) > 4:
    GRIDS = {c: GRIDS[c] for c in sys.argv[4].split(",")}
rows, t0 = [], time.time()


def record(gen, n, seed, side, eps, case, g, m, evs, dt):
  for off, ev in evs.items():
      e = local_residuals(ev, R, dt, m.value, m.hedge, call)
      les = np.array([es_sorted(-eps * e[j], ALPHA) for j in range(1, n)])
      pnl = eps * hedged_pnl(ev, R, dt, m.price, m.hedge, call)
      rows.append(dict(generator=gen, seed=seed, side=side, case=case, gamma=g, eval_offset=off,
                       price=m.price, hedge0=m.hedge0, local_es_mean=float(les.mean()),
                       local_var_mean=float(e[1:].var(axis=1).mean()), term_std=float(pnl.std()),
                       term_es=es_sorted(-pnl, ALPHA)))


for gen in GEN_ARG.split(","):
    n, sim = GENS[gen]
    dt = T / n
    for seed in range(a, b):
        tr, ev = sim(N, seed), {o: sim(N_EVAL, seed + o) for o in OFFSETS}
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
