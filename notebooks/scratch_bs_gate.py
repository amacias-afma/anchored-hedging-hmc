"""Black-Scholes gate for the variance model (exploratory; LOG.md).

GBM sigma=0.2, r=0.05, S0=K=100, T=1. mu = r: the price must equal Black-Scholes at any n and the
hedge must track the BS delta. mu != r: the price must converge to Black-Scholes as n grows. Out of
sample, the hedged P&L std must fall like n^{-1/2}.
"""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm, bs_call_price, bs_call_delta, lrm_price_gbm_grid
from anchored_hedging.regress_now import Basis2015, HingeBasis, RegressNowVariance, hedged_pnl

S0, K, R, SIG, T, N, N_OOS = 100.0, 100.0, 0.05, 0.20, 1.0, 15000, 20000
call = lambda s: np.maximum(s - K, 0.0)
BS = bs_call_price(S0, K, R, SIG, T)
rows = []
for mu in (R, R + 1.5 * SIG):
    for n in (10, 25, 50, 100):
        dt = T / n
        grid = lrm_price_gbm_grid(S0, call, mu, SIG, R, T, n)[0]
        for seed in range(5):
            tr = simulate_gbm(S0, mu, SIG, T, n, N, seed=seed)
            te = simulate_gbm(S0, mu, SIG, T, n, N_OOS, seed=seed + 5000)
            bsd = lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt)
            pnl_bs = hedged_pnl(te, R, dt, BS, bsd, call)
            for b in (HingeBasis(16), Basis2015(4, "2015 (4 mono)")):
                h = RegressNowVariance(R, dt, call, b, K).fit(tr)
                j = n // 2
                pnl = hedged_pnl(te, R, dt, h.price, h.hedge, call)
                rows.append(dict(mu=mu, n=n, basis=b.name, seed=seed,
                                 price_vs_bs=100 * (h.price / BS - 1), grid_vs_bs=100 * (grid / BS - 1),
                                 hedge_mid_vs_bsdelta=float(np.sqrt(np.mean((h.hedge(j, tr[j]) - bsd(j, tr[j])) ** 2))),
                                 oos_mean=pnl.mean(), oos_std=pnl.std(), bsdelta_oos_std=pnl_bs.std()))
        print("done mu", mu, "n", n, flush=True)
df = pd.DataFrame(rows); df.to_csv(sys.argv[1], index=False)
print(df.groupby(["mu", "basis", "n"])[["price_vs_bs", "grid_vs_bs", "hedge_mid_vs_bsdelta", "oos_mean", "oos_std", "bsdelta_oos_std"]].median().round(4))
print("FINISHED")
