"""Case 2 path-wise validation (research/validation-classical.md, B2-B5). Exploratory; LOG.md.

ES with projection price condition and Rockafellar–Uryasev CVaR, against case 1 on the same paths,
same basis. Validation paths only (seed + 5000); the test set (seed + 9000) is not touched.

Usage: python notebooks/scratch_pathwise_es.py <basis> <out_csv> [generators, e.g. V2,V4]
  basis in {hinge16, hinge32, 2015-4, 2015-19, mono4}
Generators: V2 GBM n=12, V4 Merton n=12, V1 GBM n=52 (for B4). mu = 0.10, r = 0.05, alpha = 0.975.
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC, es_sorted
from anchored_hedging.regress_now import Basis2015, HingeBasis, MonomialDesign, hedged_pnl
from anchored_hedging.evaluation import local_residuals, moment_tstats

BASES = {"hinge16": HingeBasis(16), "hinge32": HingeBasis(32), "2015-4": Basis2015(4, "2015 (4 mono)"),
         "2015-19": Basis2015(19, "2015 (19 mono)"), "mono4": MonomialDesign(4)}
basis = BASES[sys.argv[1]]
OUT = sys.argv[2]
S0, K, R, MU, T, ALPHA = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975
N, N_VAL, SEEDS = 15000, 20000, range(10)
call = lambda s: np.maximum(s - K, 0.0)
GENS = {
    "V2": (12, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 12, m, seed=seed)),
    "V4": (12, lambda m, seed: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, 12, m, seed)),
    "V1": (52, lambda m, seed: simulate_gbm(S0, MU, 0.20, T, 52, m, seed=seed)),
}
SGRID = np.linspace(80, 125, 46)
if len(sys.argv) > 3:  # optional subset of generators, comma separated
    GENS = {g: GENS[g] for g in sys.argv[3].split(",")}

rows, t0 = [], time.time()
for gen, (n, sim) in GENS.items():
    dt = T / n
    for seed in SEEDS:
        tr, va = sim(N, seed), sim(N_VAL, seed + 5000)
        mv = PathwiseHMC(R, dt, call, basis, K, case="var").fit(tr)
        e_var = local_residuals(va, R, dt, mv.value, mv.hedge, call)  # seller dW per date
        pnl_var = hedged_pnl(va, R, dt, mv.price, mv.hedge, call)
        for side in ("seller", "buyer"):
            eps = 1.0 if side == "seller" else -1.0
            me = PathwiseHMC(R, dt, call, basis, K, case="es", side=side, alpha=ALPHA).fit(tr)
            e_es = local_residuals(va, R, dt, me.value, me.hedge, call)
            tm, to = moment_tstats(e_es, va, R, dt)
            # local loss = -eps * dW ; cross-sectional ES per date (date 0 is a single state: skip)
            les = np.array([es_sorted(-eps * e_es[j], ALPHA) for j in range(1, n)])
            lvr = np.array([es_sorted(-eps * e_var[j], ALPHA) for j in range(1, n)])
            pnl_es = hedged_pnl(va, R, dt, me.price, me.hedge, call)
            jm = n // 2
            rows.append(dict(
                generator=gen, n=n, seed=seed, side=side, basis=sys.argv[1],
                price_var=mv.price, price_es=me.price, hedge0_var=mv.hedge0, hedge0_es=me.hedge0,
                local_es_ratio_mean=float(np.mean(les / lvr)), local_es_lower_share=float(np.mean(les < lvr)),
                local_var_ratio_mean=float(np.mean(e_es[1:].var(axis=1) / e_var[1:].var(axis=1))),
                t_mean_es=tm, t_orth_es=to,
                hedge_mid_gap_rms=float(np.sqrt(np.mean((me.hedge(jm, SGRID) - mv.hedge(jm, SGRID)) ** 2))),
                term_std_var=float(pnl_var.std()), term_std_es=float((eps * pnl_es).std()),
                term_es_var=es_sorted(-eps * pnl_var, ALPHA), term_es_es=es_sorted(-eps * pnl_es, ALPHA),
                insample_es_mean=float(np.mean([d["es"] for d in me.diag[1:]]))))
        pd.DataFrame(rows).to_csv(OUT, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", flush=True)
