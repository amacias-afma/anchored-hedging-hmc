"""Out-of-sample local variance of the variance model vs the exact LRM lower bound (exploratory).

GBM sigma=0.2, r=0.05, S0=K=100, T=1, n=25; train N=15000, test N=20000 fresh paths per seed.
(1) truth-target local variance ratio (continuation = exact LRM value): >= 1, = 1 iff calibrated.
(2) moment conditions without truth (continuation = model's own value): RMS bin t-stats, <= ~1 iff calibrated.
(3) self-consistent local variance ratio: shown only to document that it is NOT a calibration metric.
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import (VarianceHMC, HingeFactory, simulate_gbm, lrm_price_gbm_grid, martingale_nodes,
                              bs_call_price, bs_call_delta)
from anchored_hedging.regress_now import Basis2015, HingeBasis, RegressNowVariance, hedged_pnl
from anchored_hedging.evaluation import local_residuals, local_variance_summary, moment_tstats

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
            e_self = local_residuals(te, R, dt, vf, hf, call)
            e_tt = local_residuals(te, R, dt, vf, hf, call, next_value_fn=tv)
            v_self, _ = local_variance_summary(e_self, R, dt)
            v_tt, _ = local_variance_summary(e_tt, R, dt)
            tm, to = moment_tstats(e_self, te, R, dt)
            rows.append(dict(sharpe=sh, seed=seed, model=name, truth_target_ratio=v_tt / v_ref,
                             t_mean=tm, t_orth=to, self_consistent_ratio=v_self / v_ref))
        pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
    print(f"done sharpe {sh} {time.time() - t0:.0f}s", flush=True)
df = pd.DataFrame(rows)
for col in ("truth_target_ratio", "t_mean", "t_orth", "self_consistent_ratio"):
    print(f"\n== median {col}"); print(df.groupby(["model", "sharpe"])[col].median().unstack().round(4))
print("FINISHED")
