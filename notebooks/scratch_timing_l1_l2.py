"""Timing only: L1 anchor (LP, HiGHS via scipy) against exact L2 anchor (QP, Clarabel), full recursion.

    python notebooks/scratch_timing_l1_l2.py

Training paths only; nothing is scored (no validation, no test). 12 monthly dates, hinge16 basis,
alpha = 0.975. gamma: L1 0.2, L2 1.0 (the values selected under Merton in the F1 rivals run).
Wall-clock seconds per full backward recursion, run one at a time on a 2-core machine.
Writes notebooks/timing_l1_l2.csv.
"""
import time, pathlib
import numpy as np, pandas as pd
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC
from anchored_hedging.regress_now import HingeBasis

S0, K, R, MU, T, ALPHA, n = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 12
GEN = {"V2": lambda m, sd: simulate_gbm(S0, MU, 0.20, T, n, m, seed=sd),
       "V4": lambda m, sd: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, m, sd)}
call = lambda s: np.maximum(s - K, 0.0)
basis, dt = HingeBasis(16), T / n
CASES = [("es", 0.0), ("anchor", 0.2), ("anchor_l2", 1.0)]
RUNS = [("V4", N, sd) for N in (5000, 15000, 30000) for sd in (0, 1)] + [("V2", 15000, 0)]
rows = []
out = pathlib.Path(__file__).parent / "timing_l1_l2.csv"
for gen, N, sd in RUNS:
    tr = GEN[gen](N, sd)
    for side in ("seller", "buyer"):
        for case, g in CASES:
            t0 = time.perf_counter()
            PathwiseHMC(R, dt, call, basis, K, case=case, side=side, alpha=ALPHA, gamma=g).fit(tr)
            rows.append(dict(generator=gen, N=N, seed=sd, side=side, case=case, gamma=g,
                             seconds=time.perf_counter() - t0))
            print(rows[-1], flush=True)
            pd.DataFrame(rows).to_csv(out, index=False)
