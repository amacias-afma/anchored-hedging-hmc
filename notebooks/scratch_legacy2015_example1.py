"""Replicate section 4.1 of the 2015 draft with the Python port (exploratory; see LOG.md).

Paper table (single MATLAB run, in-sample, t = 0.5 -> T):
  normal : Var 16.13/7.26/11.64  ES 18.30/7.42/10.91  VES 16.30/7.34/11.15  BS 16.43/7.38/12.37
  t(df=5): Var 31.05/9.61/16.52  ES 33.41/9.76/15.82  VES 31.65/9.83/16.09  BS 34.19/9.82/18.05
  (variance / VaR95 / CVaR95 of dW)
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import legacy2015 as L

VARIANTS = {
    "faithful": dict(),  # MATLAB as written
    "raw": dict(american=False, truncate=False, clip_delta=False, lb_zero=False),  # no post-processing, no sign bound
}
rows = []
for variant, kw in VARIANTS.items():
  for dist in ("normal", "t"):
    for seed in range(10):
        t0 = time.time()
        try:
            out = L.example1(seed=seed, dist=dist, **kw)
        except RuntimeError as err:  # record and continue; counted in the log
            print(variant, dist, seed, "FAILED", err, flush=True)
            continue
        for m, st in out["stats"].items():
            rows.append(dict(variant=variant, dist=dist, seed=seed, model=m, **st,
                             price0=out["price0"].get(m, np.nan), delta0=out["delta0"].get(m, np.nan)))
        print(variant, dist, seed, f"{time.time() - t0:.1f}s", flush=True)
df = pd.DataFrame(rows)
df.to_csv(sys.argv[1] if len(sys.argv) > 1 else "legacy2015_example1.csv", index=False)
g = df.groupby(["variant", "dist", "model"])[["var", "VaR95", "CVaR95", "mean", "price0", "delta0"]]
print(g.median().round(3)); print("IQR"); print((g.quantile(.75) - g.quantile(.25)).round(3))
