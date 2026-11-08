"""Illustration for the slide "The question" (not a result; no validation or test paths used).

Merton V4, buyer side, hinge16, alpha = 0.975, as in H1. Fits the variance hedge and the pure-ES
hedge on training paths (seed 0) and evaluates the one-period hedging error at mid-life on a
separate illustration set (seed 7000; validation uses seed + 5000 and test seed + 9000).
Writes data/illustration_problem.csv (one row per path: loss of each hedge).

    python3 make_illustration.py
"""
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src"))
from anchored_hedging.evaluation import local_residuals  # noqa: E402
from anchored_hedging.generators import simulate_merton  # noqa: E402
from anchored_hedging.pathwise import PathwiseHMC  # noqa: E402
from anchored_hedging.regress_now import HingeBasis  # noqa: E402

S0, K, R, MU, T, N_DATES, ALPHA = 100.0, 100.0, 0.05, 0.10, 1.0, 12, 0.975
call = lambda s: np.maximum(s - K, 0.0)
sim = lambda m, seed: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, N_DATES, m, seed)
dt = T / N_DATES
tr, ill = sim(15000, 0), sim(20000, 7000)
mv = PathwiseHMC(R, dt, call, HingeBasis(16), K, case="var").fit(tr)
me = PathwiseHMC(R, dt, call, HingeBasis(16), K, case="es", side="buyer", alpha=ALPHA).fit(tr)
jm = N_DATES // 2
eps = -1.0  # buyer
lv = -eps * local_residuals(ill, R, dt, mv.value, mv.hedge, call)[jm]
le = -eps * local_residuals(ill, R, dt, me.value, me.hedge, call)[jm]
out = HERE / "data"
out.mkdir(exist_ok=True)
pd.DataFrame({"loss_variance_hedge": lv, "loss_es_hedge": le}).to_csv(out / "illustration_problem.csv", index=False)
print("wrote", out / "illustration_problem.csv")
