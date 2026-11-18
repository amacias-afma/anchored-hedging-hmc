"""EXPLORATORY (not registered): stability of the hedge across training samples, anchor vs blend, c = 0.
Design and rule: research/stability-exploratory.md, committed before any run. Validation paths only.
Usage: python notebooks/scratch_stability.py <out_prefix> <generator V2|V4> <seed> [smoke]
Writes <out_prefix>_metrics.csv (capital etc. on validation A) and <out_prefix>_hedge.csv (phi on the fixed grid)."""
import sys, time, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch_exec_cost_full import GEN, N, NE, n, S0, fit, evaluate, designs

GAMMAS = (0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1.0)
WS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
QS = np.arange(0.05, 0.951, 0.05)

if __name__ == "__main__":
    out, gen, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    smoke = len(sys.argv) > 4
    gammas, ws = ((0.1,), (0.5,)) if smoke else (GAMMAS, WS)
    ref = GEN[gen](100000, 424242)
    grid = [np.array([S0])] + [np.quantile(ref[j], QS) for j in range(1, n)]
    tr, ztr = GEN[gen](N, seed), np.zeros((n, N))
    pe, ze = GEN[gen](NE, seed + 5000), np.zeros((n, NE))
    t0 = time.time(); met, hed = [], []
    for side in ("seller", "buyer"):
        eps = 1.0 if side == "seller" else -1.0
        specs = [("var", 0.0, "var_c"), ("es", 0.0, "es")] + [("anchor", g, "anchor") for g in gammas] + [("mix", w, "mix") for w in ws]
        for case, par, kind in specs:
            model = fit(tr, ztr, kind, par, 0.0, eps)
            met.append(dict(generator=gen, seed=seed, side=side, case=case, par=par, eval_offset=5000,
                            **evaluate(model, pe, ze, 0.0, eps)))
            ctxs, _, psis = model
            for j in range(n):
                phi = designs(j, grid[j], ctxs[j])[1] @ psis[j]
                hed += [dict(generator=gen, seed=seed, side=side, case=case, par=par, date=j, g=i, s=float(grid[j][i]), phi=float(p))
                        for i, p in enumerate(phi)]
        print(f"{gen} seed {seed} {side} done {time.time() - t0:.0f}s", flush=True)
    pd.DataFrame(hed).to_csv(out + "_hedge.csv", index=False, float_format="%.8g")
    pd.DataFrame(met).to_csv(out + "_metrics.csv", index=False)
    print("FINISHED", flush=True)
