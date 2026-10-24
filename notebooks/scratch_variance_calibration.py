"""Variance-model calibration: 2015 regress-now bases vs regress-later, against the exact discrete LRM.

Exploratory (LOG.md). GBM sigma=0.2, r=0.05, S0=K=100, T=1, n=25, N=15000 train paths;
out-of-sample hedged P&L on 20000 fresh paths per seed.
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import (VarianceHMC, HingeFactory, simulate_gbm, lrm_price_gbm_grid,
                              martingale_nodes, bs_call_delta)
from anchored_hedging.regress_now import Basis2015, HingeBasis, MonomialDesign, RegressNowVariance, hedged_pnl

S0, K, R, SIG, T, n, N, N_OOS = 100.0, 100.0, 0.05, 0.20, 1.0, 25, 15000, 20000
dt = T / n
call = lambda s: np.maximum(s - K, 0.0)
SHARPES = [0.0, 1.0, 1.5, 2.0, 2.5]
SEEDS = range(10)
NOW = [Basis2015(19, "2015 (19 mono)"), Basis2015(4, "2015 (4 mono)"), MonomialDesign(4), HingeBasis(16), HingeBasis(32)]

out = sys.argv[1]
rows = []
t0 = time.time()
for sh in SHARPES:
    mu = R + sh * SIG
    truth_price, truth_h0 = lrm_price_gbm_grid(S0, call, mu, SIG, R, T, n)
    grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, n - j, return_grid=True)[2] for j in range(n)]
    truth_hedge = lambda j, s: np.interp(s, grids[j][0], grids[j][2])
    j_mid = n // 2
    for seed in SEEDS:
        tr = simulate_gbm(S0, mu, SIG, T, n, N, seed=seed)
        te = simulate_gbm(S0, mu, SIG, T, n, N_OOS, seed=seed + 5000)
        ref = hedged_pnl(te, R, dt, truth_price, truth_hedge, call)
        bs = hedged_pnl(te, R, dt, truth_price, lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt), call)
        models = {}
        for b in NOW:
            models[f"now | {b.name}"] = RegressNowVariance(R, dt, call, b, K).fit(tr)
        for kind, nodes in (("P-nodes", None), ("mart-nodes", martingale_nodes(tr, R, dt, N, seed=seed + 1000))):
            models[f"later | hinge16 {kind}"] = VarianceHMC(R, dt, call, innovation="normal",
                                                          basis_factory=HingeFactory(16)).fit(tr, nodes=nodes)
        for name, h in models.items():
            pnl = hedged_pnl(te, R, dt, h.price, h.hedge, call)
            rows.append(dict(sharpe=sh, seed=seed, model=name,
                             price_err=100 * (h.price / truth_price - 1), hedge0_err=h.hedge0 - truth_h0,
                             hedge_mid_rmse=float(np.sqrt(np.mean((h.hedge(j_mid, tr[j_mid]) - truth_hedge(j_mid, tr[j_mid])) ** 2))),
                             oos_std_ratio=pnl.std() / ref.std(), oos_mean=pnl.mean(),
                             truth_oos_std=ref.std(), bs_oos_std=bs.std()))
        pd.DataFrame(rows).to_csv(out, index=False)
    print(f"done sharpe {sh}  {time.time() - t0:.0f}s", flush=True)
df = pd.DataFrame(rows)
for col in ("price_err", "hedge0_err", "hedge_mid_rmse", "oos_std_ratio", "oos_mean"):
    print(f"\n== median {col}"); print(df.groupby(["model", "sharpe"])[col].median().unstack().round(4))
print("\n== truth OOS std / BS-delta OOS std by Sharpe")
print(df.groupby("sharpe")[["truth_oos_std", "bs_oos_std"]].median().round(4))
print("FINISHED")
