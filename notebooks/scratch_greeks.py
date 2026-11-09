"""Greeks of the three hedges (variance, pure ES, anchored at gamma_hat). Exploratory; LOG.md.

Training paths only (seed s, the same training sets as the H1 test run): greeks are properties of the
fitted functions, so no validation or test path is used and no test evaluation is spent.

Per generator (V2 GBM, V4 Merton; n = 12), side, case and seed 0-9:
  delta0      hedge at t = 0 (shares)
  phi_atm     hedge at mid-life (t = 6/12), S = 100
  dCdS_atm    slope of the fitted value C_t at mid-life, S = 100 (equals phi in Black-Scholes)
  gamma_*     d phi / dS at mid-life, averaged over S in [80,90] (otm), [95,105] (atm), [110,120] (itm)
  gamma_late  d phi / dS at t = 11/12, S in [95,105]
  theta_atm   (C_{t+1}(100) - C_t(100)) / dt at mid-life
  vega        (price(sigma+h) - price(sigma-h)) / (2h), h = 0.01, common random numbers; sigma is the
              diffusion volatility (0.20 GBM, 0.15 Merton)
Usage: python notebooks/scratch_greeks.py <out_csv> <generators> <seeds a:b>
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC
from anchored_hedging.regress_now import HingeBasis

OUT, GEN_ARG, SEED_ARG = sys.argv[1], sys.argv[2], sys.argv[3]
S0, K, R, MU, T, N, ALPHA, H = 100.0, 100.0, 0.05, 0.10, 1.0, 15000, 0.975, 0.01
call = lambda s: np.maximum(s - K, 0.0)
SIG = {"V2": 0.20, "V4": 0.15}
SIM = {"V2": lambda sig, seed: simulate_gbm(S0, MU, sig, T, 12, N, seed=seed),
       "V4": lambda sig, seed: simulate_merton(S0, MU, sig, 1.0, -0.08, 0.12, T, 12, N, seed)}
ghat = pd.read_csv(root / "results/h1_gamma_hat.csv")
basis = HingeBasis(16)
dt, jm, jl = T / 12, 6, 11


def fit(paths, case, side, gamma):
    if case == "variance":
        return PathwiseHMC(R, dt, call, basis, K, case="var").fit(paths)
    if case == "ES":
        return PathwiseHMC(R, dt, call, basis, K, case="es", side=side, alpha=ALPHA).fit(paths)
    return PathwiseHMC(R, dt, call, basis, K, case="anchor", side=side, alpha=ALPHA, gamma=gamma).fit(paths)


def slope(m, j, lo, hi):
    s = np.linspace(lo, hi, 41)
    return float(np.mean(np.gradient(m.hedge(j, s), s)))


a, b = map(int, SEED_ARG.split(":"))
rows, t0 = [], time.time()
for gen in GEN_ARG.split(","):
    sig = SIG[gen]
    for seed in range(a, b):
        base, up, dn = SIM[gen](sig, seed), SIM[gen](sig + H, seed), SIM[gen](sig - H, seed)
        for side in ("seller", "buyer"):
            g = ghat[(ghat.generator == gen) & (ghat.side == side)].gamma_hat.iloc[0]
            for case in ("variance", "ES", "anchor"):
                m = fit(base, case, side, g)
                pu, pd_ = fit(up, case, side, g).price, fit(dn, case, side, g).price
                c_mid = lambda s: m.value(jm, s)
                rows.append(dict(
                    generator=gen, side=side, case=case, seed=seed, gamma=g if case == "anchor" else np.nan,
                    price=m.price, delta0=m.hedge0, phi_atm=float(m.hedge(jm, 100.0)[0]),
                    dCdS_atm=float((c_mid(100.5)[0] - c_mid(99.5)[0]) / 1.0),
                    gamma_otm=slope(m, jm, 80, 90), gamma_atm=slope(m, jm, 95, 105), gamma_itm=slope(m, jm, 110, 120),
                    gamma_late=slope(m, jl, 95, 105),
                    theta_atm=float((m.value(jm + 1, 100.0)[0] - m.value(jm, 100.0)[0]) / dt),
                    vega=(pu - pd_) / (2 * H)))
            pd.DataFrame(rows).to_csv(OUT, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
print("FINISHED", flush=True)
