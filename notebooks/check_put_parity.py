"""Put vs call under put-call parity — TRAINING paths only (V4 Merton, seed 0), no validation/test.
Prediction written before running (talk/rio2026 decisions doc, 2026-11-10): for variance, pure ES and the
anchor, hedge_put(t, s) = hedge_call(t, s) - 1 and the in-sample local ES / variance are identical, both sides.
Writes notebooks/put_parity_check.csv."""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root / "src"))
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC, es_sorted
from anchored_hedging.regress_now import HingeBasis
from anchored_hedging.evaluation import local_residuals

S0, K, R, MU, T, ALPHA, n = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 12
dt = T / n
tr = simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, 15000, 0)
pay = {"call": lambda s: np.maximum(s - K, 0.0), "put": lambda s: np.maximum(K - s, 0.0)}
basis, rows = HingeBasis(16), []
grid = np.linspace(70, 140, 71)
for side in ("seller", "buyer"):
    eps = 1.0 if side == "seller" else -1.0
    for case, g in (("var", 0.0), ("es", 0.0), ("anchor", 0.2)):
        m = {k: PathwiseHMC(R, dt, f, basis, K, case=case, side=side, alpha=ALPHA, gamma=g).fit(tr) for k, f in pay.items()}
        dh = max(np.abs(m["put"].hedge(j, grid) - (m["call"].hedge(j, grid) - 1.0)).max() for j in range(1, n))
        dh0 = abs(m["put"].hedge0 - (m["call"].hedge0 - 1.0))
        dprice = m["put"].price - (m["call"].price - S0 + K * np.exp(-R * T))
        st = {}
        for k in pay:
            e = local_residuals(tr, R, dt, m[k].value, m[k].hedge, pay[k])
            st[k] = (np.mean([es_sorted(-eps * e[j], ALPHA) for j in range(1, n)]), e[1:].var(axis=1).mean())
        rows.append(dict(side=side, case=case, gamma=g, max_abs_hedge_gap=dh, hedge0_gap=dh0, parity_price_gap=dprice,
                         local_es_call=st["call"][0], local_es_put=st["put"][0],
                         local_var_call=st["call"][1], local_var_put=st["put"][1]))
o = pd.DataFrame(rows); o.to_csv(root / "notebooks/put_parity_check.csv", index=False)
pd.set_option("display.width", 220); print(o.to_string(index=False))
