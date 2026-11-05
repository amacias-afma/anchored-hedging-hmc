"""Evaluate H1b (hypotheses.md amendment A1) exactly as registered.

D = S_anchor(gamma_hat) - S_reg(lambda_hat) per seed, S = R_ES - R_V against the same ES(0), ES(inf),
V(0), V(inf). Reads results/h1_test_*.csv, results/h1b_test_*.csv, results/h1_gamma_hat.csv,
results/h1b_lambda_hat.csv. Writes results/h1b_evaluation.csv and updates results/disclosure_counts.csv.
"""
import glob, pathlib, sys
import numpy as np, pandas as pd
from scipy.stats import binomtest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from select_gamma_hat import ratios

root = pathlib.Path(__file__).resolve().parents[1]
load = lambda pat: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / pat)))])
a = load("results/h1_test_V[24]_s*.csv")
g = load("results/h1b_test_V*_s*.csv")
assert (a.eval_offset == 9000).all() and (g.eval_offset == 9000).all()
ra, rg = ratios(a), ratios(g)
for x in (ra, rg):
    x["S"] = x.R_ES - x.R_V
gh = pd.read_csv(root / "results/h1_gamma_hat.csv")
lh = pd.read_csv(root / "results/h1b_lambda_hat.csv")
# reproducibility: lambda = 0 and inf in the es_reg run must equal H1's cases
for col in ("local_es_mean", "local_var_mean"):
    m = a[a.gamma.isin([0.0, np.inf])].merge(g[g.gamma.isin([0.0, np.inf])], on=["generator", "side", "seed", "gamma"])
    assert np.allclose(m[col + "_x"], m[col + "_y"], rtol=1e-6), col
rows = []
for gen, side, g_hat in gh[["generator", "side", "gamma_hat"]].itertuples(index=False):
    l_hat = lh[(lh.generator == gen) & (lh.side == side)].gamma_hat.iloc[0]
    sa = ra[(ra.generator == gen) & (ra.side == side) & (ra.gamma == g_hat)].set_index("seed")
    sg = rg[(rg.generator == gen) & (rg.side == side) & (rg.gamma == l_hat)].set_index("seed")
    dd = (sa.S - sg.S).dropna()
    wins = int((dd > 0).sum())
    p = binomtest(wins, len(dd), 0.5, alternative="greater").pvalue
    reg_meets_h1 = bool(sg.R_ES.median() >= 0.5 and sg.R_V.median() <= 0.5)
    rows.append(dict(generator=gen, side=side, gamma_hat=g_hat, lambda_hat=l_hat, n_seeds=len(dd),
                     S_anchor_median=sa.S.median(), S_reg_median=sg.S.median(), D_median=dd.median(),
                     D_q25=dd.quantile(0.25), D_q75=dd.quantile(0.75),
                     R_ES_reg_median=sg.R_ES.median(), R_V_reg_median=sg.R_V.median(),
                     seeds_D_positive=wins, sign_test_p=p, reg_meets_H1_conditions=reg_meets_h1,
                     verdict="H1b holds" if (wins >= 9 and p < 0.05) else "H1b falsified"))
out = pd.DataFrame(rows)
out.to_csv(root / "results/h1b_evaluation.csv", index=False)
n_new = g[(g.gamma > 0) & np.isfinite(g.gamma)].groupby(["generator", "side", "gamma"]).ngroups
dc = pd.read_csv(root / "results/disclosure_counts.csv")
dc = dc[dc.scope == "H1"]
total = int(dc.specifications_evaluated_on_test.iloc[0]) + n_new
dc = pd.concat([dc, pd.DataFrame([dict(scope="H1+H1b", specifications_evaluated_on_test=total, test_set_evaluations=2)])])
dc.to_csv(root / "results/disclosure_counts.csv", index=False)
print(out.to_string()); print("specs total", total)
