"""Case 1 path-wise (Potters–Bouchaud–Šestović 2001 / Schweizer LRM) at the ladder's settings.

Exploratory (LOG.md). theory.md §3.0. Joint least squares in (theta, psi) on the P-paths, backward
from the payoff (`regress_now.RegressNowVariance`). Compared with the exact discrete-time LRM on a
grid (truth) and, for mu = r, with Black–Scholes.

GBM sigma = 0.20, r = 0.05, S0 = K = 100, T = 1; mu in {0.05, 0.10}; n in {12, 52};
15000 train paths, 20000 fresh out-of-sample paths, 10 seeds. Usage: python ... <out_csv>
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm, lrm_price_gbm_grid, bs_call_delta
from anchored_hedging.regress_now import Basis2015, HingeBasis, MonomialDesign, RegressNowVariance, hedged_pnl
from anchored_hedging.evaluation import local_residuals, moment_tstats

S0, K, R, SIG, T = 100.0, 100.0, 0.05, 0.20, 1.0
N, N_OOS, SEEDS = 15000, 20000, range(10)
call = lambda s: np.maximum(s - K, 0.0)
BASES = [HingeBasis(16), HingeBasis(32), Basis2015(4, "2015 (4 mono)"), Basis2015(19, "2015 (19 mono)"), MonomialDesign(4)]
OUT = sys.argv[1]

rows, t0 = [], time.time()
for n in (12, 52):
    dt = T / n
    for mu in (0.05, 0.10):
        tp, th0 = lrm_price_gbm_grid(S0, call, mu, SIG, R, T, n)
        # grid wide enough for every simulated state (a centred grid clamps late-date states and
        # inflates the truth's own residual; first run of this script had that defect)
        grids = [lrm_price_gbm_grid(S0, call, mu, SIG, R, T - j * dt, n - j, return_grid=True, n_grid=8001,
                                    s_bounds=(20.0, 500.0))[2] for j in range(n)]
        t_val = lambda j, s: np.interp(s, grids[j][0], grids[j][1]) if j > 0 else np.full(np.size(s), tp)
        t_hed = lambda j, s: np.interp(s, grids[j][0], grids[j][2]) if j > 0 else np.full(np.size(s), th0)
        for seed in SEEDS:
            tr = simulate_gbm(S0, mu, SIG, T, n, N, seed=seed)
            te = simulate_gbm(S0, mu, SIG, T, n, N_OOS, seed=seed + 5000)
            e_truth = local_residuals(te, R, dt, t_val, t_hed, call)
            lv_truth = float(np.sum(np.exp(-2 * R * dt * np.arange(n)) * e_truth.var(axis=1)))
            pnl_truth = hedged_pnl(te, R, dt, tp, t_hed, call)
            pnl_bs = hedged_pnl(te, R, dt, tp, lambda j, s: bs_call_delta(s, K, R, SIG, T - j * dt), call)
            for b in BASES:
                m = RegressNowVariance(R, dt, call, b, K).fit(tr)
                pnl = hedged_pnl(te, R, dt, m.price, m.hedge, call)
                # truth-target local residual: model value and hedge, true continuation value
                e = local_residuals(te, R, dt, m.value, m.hedge, call, next_value_fn=t_val)
                lv = float(np.sum(np.exp(-2 * R * dt * np.arange(n)) * e.var(axis=1)))
                e_self = local_residuals(te, R, dt, m.value, m.hedge, call)
                tm, to = moment_tstats(e_self, te, R, dt)
                jm = n // 2
                sgrid = np.linspace(80, 125, 46)
                rows.append(dict(n=n, mu=mu, seed=seed, basis=b.name, truth_price=tp, truth_h0=th0,
                                 price=m.price, price_err_pct=100 * (m.price / tp - 1), hedge0=m.hedge0,
                                 hedge0_err=m.hedge0 - th0,
                                 hedge_mid_rmse=float(np.sqrt(np.mean((m.hedge(jm, sgrid) - t_hed(jm, sgrid)) ** 2))),
                                 truth_target_ratio=lv / lv_truth, t_mean=tm, t_orth=to,
                                 oos_mean=pnl.mean(), oos_std=pnl.std(), truth_oos_std=pnl_truth.std(),
                                 bs_oos_std=pnl_bs.std()))
            pd.DataFrame(rows).to_csv(OUT, index=False)
            print(f"n={n} mu={mu} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", flush=True)
