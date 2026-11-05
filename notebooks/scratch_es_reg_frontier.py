"""Steelman benchmark: regularised pure ES (case "es_reg", total-variation penalty on the hedge slope),
same grid, generators, basis and metrics as scratch_anchor_frontier.py. hypotheses.md amendment A1.

Same generators, basis (hinge16, basis rule of validation-classical.md) and metrics as
scratch_pathwise_es.py. gamma = 0 is case 2; gamma = inf is case 1 (variance fit).

Usage: python notebooks/scratch_anchor_frontier.py <out_csv> <generators> <seeds a:b> <eval_offset>
  eval_offset 5000 = validation paths, 9000 = TEST (only under the registered H1).
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC, es_sorted
from anchored_hedging.regress_now import HingeBasis, hedged_pnl
from anchored_hedging.evaluation import local_residuals, moment_tstats

OUT, GEN_ARG, SEED_ARG, OFFSET = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
basis = HingeBasis(16)
S0, K, R, MU, T, ALPHA = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975
N, N_EVAL = 15000, 20000
SGRID = np.linspace(80, 125, 46)
# inf first (variance reference), then 0 (pure ES), then the anchored grid
GAMMAS = [np.inf, 0.0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0]  # lambda grid for es_reg (A1)
call = lambda s: np.maximum(s - K, 0.0)
GENS = {
    "V2": (12, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 12, m, seed=seed)),
    "V4": (12, lambda m, seed: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, 12, m, seed)),
    "V1": (52, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 52, m, seed=seed)),
}
a, b = map(int, SEED_ARG.split(":"))
rows, t0 = [], time.time()
for gen in GEN_ARG.split(","):
    n, sim = GENS[gen]
    dt = T / n
    for seed in range(a, b):
        tr, ev = sim(N, seed), sim(N_EVAL, seed + OFFSET)
        for side in ("seller", "buyer"):
            eps = 1.0 if side == "seller" else -1.0
            hvar = hes = None
            for g in GAMMAS:
                if np.isinf(g):
                    m = PathwiseHMC(R, dt, call, basis, K, case="var").fit(tr)
                elif g == 0.0:
                    m = PathwiseHMC(R, dt, call, basis, K, case="es", side=side, alpha=ALPHA).fit(tr)
                else:
                    m = PathwiseHMC(R, dt, call, basis, K, case="es_reg", side=side, alpha=ALPHA, gamma=g).fit(tr)
                e = local_residuals(ev, R, dt, m.value, m.hedge, call)
                les = np.array([es_sorted(-eps * e[j], ALPHA) for j in range(1, n)])
                lvar = e[1:].var(axis=1)
                pnl = eps * hedged_pnl(ev, R, dt, m.price, m.hedge, call)
                tm, _ = moment_tstats(e, ev, R, dt)
                jm = n // 2
                slope = float((m.hedge(jm, 110.0)[0] - m.hedge(jm, 90.0)[0]) / 20.0)  # mid-life Gamma proxy
                hm = m.hedge(jm, SGRID)
                if np.isinf(g):
                    hvar = hm
                if g == 0.0:
                    hes = hm
                rows.append(dict(generator=gen, n=n, seed=seed, side=side, gamma=g, eval_offset=OFFSET,
                                 price=m.price, hedge0=m.hedge0, t_mean=tm,
                                 local_es_mean=float(les.mean()), local_var_mean=float(lvar.mean()),
                                 term_std=float(pnl.std()), term_es=es_sorted(-pnl, ALPHA),
                                 term_mean=float(pnl.mean()),
                                 mid_slope=slope,
                                 mid_gap_to_var=float(np.sqrt(np.mean((hm - hvar) ** 2))),
                                 mid_gap_to_es=(float(np.sqrt(np.mean((hm - hes) ** 2))) if g != np.inf
                                                else np.nan),  # inf runs before 0
                                 insample_gap_l2=float(np.mean([d["gap_l2"] for d in m.diag[1:]]))))
            pd.DataFrame(rows).to_csv(OUT, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", flush=True)
