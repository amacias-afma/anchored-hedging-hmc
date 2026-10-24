"""Mixed evaluation nodes for the variance model: P-paths + martingale nodes (exploratory; LOG.md).

GBM sigma=0.2, r=0.05, S0=K=100, T=1, n=25; train N=15000, test 20000 fresh paths; 5 seeds.
Variants: martingale only (current choice), P only, half+half (same node count), union (2N nodes).
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import VarianceHMC, HingeFactory, simulate_gbm, lrm_price_gbm_grid, martingale_nodes
from anchored_hedging.evaluation import local_residuals, local_variance_summary, moment_tstats

S0, K, R, SIG, T, n, N, N_OOS = 100.0, 100.0, 0.05, 0.20, 1.0, 25, 15000, 20000
dt = T / n
call = lambda s: np.maximum(s - K, 0.0)
rows, t0 = [], time.time()
for sh in (0.0, 1.5, 2.0, 2.5):
    mu = R + sh * SIG
    truth_price, truth_h0 = lrm_price_gbm_grid(S0, call, mu, SIG, R, T, n)
    for seed in range(5):
        tr = simulate_gbm(S0, mu, SIG, T, n, N, seed=seed)
        te = simulate_gbm(S0, mu, SIG, T, n, N_OOS, seed=seed + 5000)
        if seed == 0:
            grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, n - j, return_grid=True, n_grid=8001,
                                        s_bounds=(te[j].min() * 0.8, te[j].max() * 1.25))[2] for j in range(n)]
        tv = lambda j, s: np.interp(s, grids[j][0], grids[j][1])
        th = lambda j, s: np.interp(s, grids[j][0], grids[j][2])
        v_ref, _ = local_variance_summary(local_residuals(te, R, dt, tv, th, call), R, dt)
        mart = martingale_nodes(tr, R, dt, N, seed=seed + 1000)
        variants = {
            "martingale (N)": mart,
            "P (N)": tr,
            "half P + half mart (N)": np.concatenate([tr[:, : N // 2], mart[:, : N // 2]], axis=1),
            "union P + mart (2N)": np.concatenate([tr, mart], axis=1),
        }
        for name, nodes in variants.items():
            h = VarianceHMC(R, dt, call, innovation="normal", basis_factory=HingeFactory(16)).fit(tr, nodes=nodes)
            e_tt = local_residuals(te, R, dt, h.value, h.hedge, call, next_value_fn=tv)
            e_self = local_residuals(te, R, dt, h.value, h.hedge, call)
            v_tt, _ = local_variance_summary(e_tt, R, dt)
            tm, to = moment_tstats(e_self, te, R, dt)
            rows.append(dict(sharpe=sh, seed=seed, nodes=name, price_err=100 * (h.price / truth_price - 1),
                             hedge0_err=h.hedge0 - truth_h0, truth_target_ratio=v_tt / v_ref, t_mean=tm, t_orth=to))
        pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
    print(f"done sharpe {sh} {time.time() - t0:.0f}s", flush=True)
df = pd.DataFrame(rows)
for col in ("price_err", "hedge0_err", "truth_target_ratio", "t_mean", "t_orth"):
    print(f"\n== median {col}"); print(df.groupby(["nodes", "sharpe"])[col].median().unstack().round(4))
print("FINISHED")
