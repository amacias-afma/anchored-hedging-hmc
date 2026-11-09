"""Summarise notebooks/scratch_greeks_*.csv: median [IQR] over seeds per generator, side, case.
Black-Scholes reference (GBM, sigma = 0.20) for delta, gamma, theta, vega. Exploratory; LOG.md.
Writes notebooks/greeks_summary.csv and prints a markdown table."""
import glob, pathlib
import numpy as np, pandas as pd
from scipy.stats import norm
root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "notebooks/scratch_greeks_V*.csv")))])
cols = ["price", "delta0", "phi_atm", "dCdS_atm", "gamma_otm", "gamma_atm", "gamma_itm", "gamma_late", "theta_atm", "vega"]
g = d.groupby(["generator", "side", "case"])[cols]
med, q25, q75 = g.median(), g.quantile(0.25), g.quantile(0.75)
out = med.add_suffix("_med").join(q25.add_suffix("_q25")).join(q75.add_suffix("_q75")).reset_index()
out.to_csv(root / "notebooks/greeks_summary.csv", index=False)

def bs(s, k, r, sig, tau):
    d1 = (np.log(s / k) + (r + 0.5 * sig**2) * tau) / (sig * np.sqrt(tau)); d2 = d1 - sig * np.sqrt(tau)
    return dict(delta=norm.cdf(d1), gamma=norm.pdf(d1) / (s * sig * np.sqrt(tau)),
                theta=-s * norm.pdf(d1) * sig / (2 * np.sqrt(tau)) - r * k * np.exp(-r * tau) * norm.cdf(d2),
                vega=s * norm.pdf(d1) * np.sqrt(tau))
b0, bm, bl = bs(100, 100, .05, .2, 1.0), bs(100, 100, .05, .2, 0.5), bs(100, 100, .05, .2, 1 / 12)
print(f"BS ref GBM: delta0 {b0['delta']:.4f} | mid delta {bm['delta']:.4f} gamma {bm['gamma']:.4f} theta(t) {-bm['theta']:.3f}"
      f" (dC/dt = -theta_tau) | late gamma {bl['gamma']:.4f} | vega0 {b0['vega']:.2f}")
for (gen, side), x in out.groupby(["generator", "side"]):
    print(f"\n{gen} {side}")
    x = x.set_index("case").loc[["variance", "ES", "anchor"]]
    for c in cols:
        print(f"  {c:11s} " + " | ".join(f"{k}: {x.loc[k, c + '_med']:.4f} [{x.loc[k, c + '_q25']:.4f}, {x.loc[k, c + '_q75']:.4f}]"
                                          for k in x.index))
