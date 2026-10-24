"""Exploratory diagnostic: where along S the ES and anchored hedges deviate from the variance hedge.

Explains the non-monotone price along the anchor path on V2 (seller): node-wise thresholds c*
differ by moneyness, so the anchor removes some deviations before others.
Usage: python notebooks/scratch_anchor_moneyness.py <V2|V4> <out_csv>
"""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import TailHMC, mixed_nodes, simulate_gbm
from anchored_hedging.generators import simulate_merton

GEN, OUT = sys.argv[1], sys.argv[2]
n, dt, R = 12, 1 / 12, 0.05
call = lambda s: np.maximum(s - 100.0, 0.0)
rows = []
for seed in (0, 1, 2):
    if GEN == "V2":
        p = simulate_gbm(100.0, 0.10, 0.20, 1.0, n, 15000, seed=seed)
    else:
        p = simulate_merton(100.0, 0.10, 0.15, 1.0, -0.08, 0.12, 1.0, n, 15000, seed)
    nd = mixed_nodes(p, R, dt, 4000, seed=seed + 1000)
    for side in ("seller", "buyer"):
        for label, case in (("es", "es"), ("anchor c=0.25", ("anchor", 0.25)), ("anchor c=0.5", ("anchor", 0.5)),
                            ("anchor c=1.0", ("anchor", 1.0))):
            m = TailHMC(R, dt, call, case=case, side=side, n_quad=400).fit(p, nd)
            for j in range(1, n):
                _, phi, pv, info = m._solve(j, nd[j])
                g, s = phi - pv, nd[j]
                for zone, mask in (("ITM (S>K)", s > 100), ("OTM (S<=K)", s <= 100)):
                    rows.append(dict(generator=GEN, seed=seed, side=side, case=label, date=j, zone=zone,
                                     mean_gap=float(g[mask].mean()), share_up=float(np.mean(g[mask] > 1e-6)),
                                     share_down=float(np.mean(g[mask] < -1e-6)),
                                     c_star_median=float(np.median(info["c_star"][mask])), price=m.price))
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(GEN, "seed", seed, "done", flush=True)
