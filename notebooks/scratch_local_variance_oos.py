"""Out-of-sample local variance of the variance model vs the exact LRM lower bound (exploratory).

GBM sigma=0.2, r=0.05, S0=K=100, T=1, n=25; train N=15000, test N=20000 fresh paths per seed.
Ratio = sum_j disc^2 Var(e_j) (model) / same for the exact LRM. Must be >= 1; = 1 iff calibrated.
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import (VarianceHMC, HingeFactory, simulate_gbm, lrm_price_gbm_grid, martingale_nodes,
                              bs_call_price, bs_call_delta)
from anchored_hedging.regress_now import Basis2015, HingeBasis, RegressNowVariance, hedged_pnl
from anchored_hedging.evaluation import local_residuals, local_variance_summary

S0, K, R, SIG, T, n, N, N_OOS = 100.0, 100.0, 0.05, 0.20, 1.0, 25, 15000, 20000
dt = T / n
call = lambda s: np.maximum(s - K, 0.0)
rows, t0 = [], time.time()
for sh in (0.0, 1.0, 1.5, 2.0, 2.5):
    mu = R + sh * SIG
    for seed in range(5):
        tr = simulate_gbm(S0, mu, SIG, T, n, N, seed=seed)
        te = simulate_gbm(S0, mu, SIG, T, n, N_OOS, seed=seed + 5000)
        if seed == 0:
            grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, n - j, return_grid=True, n_grid=8001,
                                        s_bounds=(te[j].min() * 0.8, te[j].max() * 1.25))[2] for j in range(n)]
        tv = lambda j, s: np.interp(s, grids[j][0], grids[j][1])
        th = lambda j, s: np.interp(s, grids[j][0], grids[j][2])
        e_ref = local_residuals(te, R, dt, tv, th, call)
        v_ref, _ = local_variance_summary(e_ref, R, dt)
        cand = {
            "later | hinge16 mart-nodes": VarianceHMC(R, dt, call, innovation="normal", basis_factory=HingeFactory(16)).fit(
                tr, nodes=martingale_nodes(tr, R, dt, N, seed=seed + 1000)),
            "later | hinge16 P-nodes": VarianceHMC(R, dt, call, innovation="normal", basis_factory=HingeFactory(16)).fit(tr),
            "now | hinge32": RegressNowVariance(R, dt, call, HingeBasis(32), K).fit(tr),
            "now | 2015 (4 mono)": RegressNowVariance(R, dt, call, Basis2015(4), K).fit(tr),
        }
        pairs = {name: (h.value, h.hedge) for name, h in cand.items()}
        pairs["Black-Scholes"] = (lambda j, s: bs_call_price(s, K, R, SIG, T - j * dt),
                                  lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt))
        pairs["exact LRM"] = (tv, th)
        for name, (vf, hf) in pairs.items():
            e = local_residuals(te, R, dt, vf, hf, call)
            v, m = local_variance_summary(e, R, dt)
            rows.append(dict(sharpe=sh, seed=seed, model=name, local_var_ratio=v / v_ref, max_abs_local_mean=m))
        pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
    print(f"done sharpe {sh} {time.time() - t0:.0f}s", flush=True)
df = pd.DataFrame(rows)
print(df.groupby(["model", "sharpe"]).local_var_ratio.median().unstack().round(4))
print(df.groupby(["model", "sharpe"]).max_abs_local_mean.median().unstack().round(4))
print("FINISHED")
