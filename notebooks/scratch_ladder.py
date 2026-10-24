"""Exploratory ladder for cases 1–3 (variance, ES, anchored ES). Not registered; see LOG.md.

Usage: python notebooks/scratch_ladder.py <generator> <out_dir>
generator in {V1, V2, V4}:
  V1  GBM, weekly rebalancing (n = 52)            -- gate: methods should barely separate
  V2  GBM, monthly rebalancing (n = 12)           -- discrete-hedging asymmetry
  V4  Merton jumps, monthly (n = 12)              -- heavy tails
Common: S0 = K = 100, T = 1, r = 0.05, mu = 0.10, total vol about 0.20, European call.
Train 15000 P-paths (law), 4000 mixed nodes (half P, half martingale), 400 equally weighted
innovation nodes, alpha = 0.975, 10 seeds; out of sample on 20000 fresh paths per seed.
Anchor grid c in {0.25, 0.5, 1, 2, 3}; c = 0 is ES, c = inf is variance. Both sides.
"""
import sys, time, pathlib, json
import numpy as np, pandas as pd
from scipy.stats import skew, kurtosis
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import TailHMC, simulate_gbm, mixed_nodes, es_equal_weights, side_pnl, bs_call_delta
from anchored_hedging.generators import simulate_merton, merton_logret_nodes, gbm_logret_nodes, lrm_iid_grid
from anchored_hedging.evaluation import local_residuals

GEN = sys.argv[1]
OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
S0, K, R, T, MU = 100.0, 100.0, 0.05, 1.0, 0.10
ALPHA, N_TRAIN, N_NODES, N_QUAD, N_OOS, SEEDS = 0.975, 15000, 4000, 400, 20000, range(10)
C_GRID = [0.25, 0.5, 1.0, 2.0, 3.0]
import os
if os.environ.get("SMOKE"):
    N_TRAIN, N_NODES, N_QUAD, N_OOS, SEEDS = 3000, 800, 100, 2000, range(1)
call = lambda s: np.maximum(s - K, 0.0)

if GEN in ("V1", "V2"):
    n, sig = (52 if GEN == "V1" else 12), 0.20
    sim = lambda N, seed: simulate_gbm(S0, MU, sig, T, n, N, seed=seed)
    ret_nodes = gbm_logret_nodes(MU, sig, T / n)
    params = dict(model="GBM", sigma=sig)
elif GEN == "V4":
    n, sig, lam, mj, sj = 12, 0.15, 1.0, -0.08, 0.12
    sim = lambda N, seed: simulate_merton(S0, MU, sig, lam, mj, sj, T, n, N, seed)
    ret_nodes = merton_logret_nodes(MU, sig, lam, mj, sj, T / n)
    params = dict(model="Merton", sigma=sig, lam=lam, mu_j=mj, sigma_j=sj)
else:
    raise SystemExit(GEN)
dt = T / n
json.dump(dict(generator=GEN, n_steps=n, mu=MU, r=R, alpha=ALPHA, n_train=N_TRAIN, n_nodes=N_NODES,
               n_quad=N_QUAD, n_oos=N_OOS, seeds=list(SEEDS), c_grid=C_GRID, **params),
          open(OUT / f"{GEN}_meta.json", "w"), indent=1)

truth_price, truth_h0 = lrm_iid_grid(S0, call, *ret_nodes, R, T, n)
S_PROFILE = np.linspace(70, 150, 81)
j_mid = n // 2
rows, prof, diag = [], [], []
done_seeds = set()
if (OUT / f"{GEN}_runs.csv").exists():  # resume: keep finished seeds
    prev = pd.read_csv(OUT / f"{GEN}_runs.csv")
    counts = prev.groupby("seed").size()
    done_seeds = set(counts[counts == counts.max()].index) if len(counts) else set()
    rows = prev[prev.seed.isin(done_seeds)].to_dict("records")
    prof = pd.read_csv(OUT / f"{GEN}_delta_profile.csv").query("seed in @done_seeds").to_dict("records")
    diag = pd.read_csv(OUT / f"{GEN}_diag.csv").query("seed in @done_seeds").to_dict("records")
    print(f"{GEN} resuming; finished seeds {sorted(done_seeds)}", flush=True)
t0 = time.time()
for seed in SEEDS:
    if seed in done_seeds:
        continue
    tr = sim(N_TRAIN, seed)
    te = sim(N_OOS, seed + 5000)
    nodes = mixed_nodes(tr, R, dt, N_NODES, seed=seed + 1000)
    cases = [("var", "var")] + [("es", "es")] + [(f"anchor c={c}", ("anchor", c)) for c in C_GRID]
    for side in ("seller", "buyer"):
        for label, case in cases:
            if case == "var" and side == "buyer":
                m = fitted_var_seller
                m_side = TailHMC(R, dt, call, case="var", side="buyer")
                m_side.__dict__.update({k: v for k, v in m.__dict__.items() if k not in ("side", "eps")})
                m = m_side
            else:
                m = TailHMC(R, dt, call, case=case, side=side, alpha=ALPHA, n_quad=N_QUAD).fit(tr, nodes)
                if case == "var":
                    fitted_var_seller = m
            pnl = side_pnl(te, R, dt, m, call)
            loss = -pnl
            rows.append(dict(generator=GEN, seed=seed, side=side, case=label,
                             c=(np.inf if case == "var" else 0.0 if case == "es" else case[1]),
                             price=m.price, hedge0=m.hedge0, oos_mean=pnl.mean(), oos_std=pnl.std(),
                             oos_es=float(es_equal_weights(loss[None, :], ALPHA)[0]),
                             oos_var95=float(np.quantile(loss, 0.95)), oos_skew_pnl=float(skew(pnl)),
                             truth_var_price=truth_price, truth_var_h0=truth_h0))
            prof.append(dict(generator=GEN, seed=seed, side=side, case=label,
                             **{f"s{s:.0f}": float(v) for s, v in zip(S_PROFILE, m.hedge(j_mid, S_PROFILE))}))
            for j, d in enumerate(m.diag):
                diag.append(dict(generator=GEN, seed=seed, side=side, case=label, date=j, **d))
            if case == "var" and side == "seller":
                e = local_residuals(te, R, dt, m.value, m.hedge, call)
                z = (e - e.mean(1, keepdims=True)) / e.std(1, keepdims=True)
                rows[-1].update(local_err_skew=float(np.mean(skew(-z, axis=1))),
                                local_err_exkurt=float(np.mean(kurtosis(z, axis=1))))
    pd.DataFrame(rows).to_csv(OUT / f"{GEN}_runs.csv", index=False)
    pd.DataFrame(prof).to_csv(OUT / f"{GEN}_delta_profile.csv", index=False)
    pd.DataFrame(diag).to_csv(OUT / f"{GEN}_diag.csv", index=False)
    print(f"{GEN} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", GEN, flush=True)
