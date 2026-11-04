"""Select gamma_hat per (generator, side) on validation paths by the rule registered in H1.

gamma_hat = argmax over G \\ {0} of median_seeds[R_ES - R_V].  Usage: python ... <val_csv>... <out_csv>
"""
import sys
import numpy as np, pandas as pd

def ratios(d):
    out = []
    for (gen, side, seed), x in d.groupby(["generator", "side", "seed"]):
        x = x.set_index("gamma")
        es_var, es_0 = x.loc[np.inf, "local_es_mean"], x.loc[0.0, "local_es_mean"]
        v_var, v_0 = x.loc[np.inf, "local_var_mean"], x.loc[0.0, "local_var_mean"]
        for g, r in x.iterrows():
            out.append(dict(generator=gen, side=side, seed=seed, gamma=g,
                            R_ES=(es_var - r.local_es_mean) / (es_var - es_0),
                            R_V=(r.local_var_mean - v_var) / (v_0 - v_var)))
    return pd.DataFrame(out)

if __name__ == "__main__":
    d = pd.concat([pd.read_csv(f) for f in sys.argv[1:-1]])
    r = ratios(d)
    r["score"] = r.R_ES - r.R_V
    med = r[(r.gamma > 0) & np.isfinite(r.gamma)].groupby(["generator", "side", "gamma"]).score.median().reset_index()
    sel = med.loc[med.groupby(["generator", "side"]).score.idxmax()]
    sel.rename(columns={"gamma": "gamma_hat", "score": "val_median_score"}).to_csv(sys.argv[-1], index=False)
    print(sel)
