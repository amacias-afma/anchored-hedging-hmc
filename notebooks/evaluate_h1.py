"""Evaluate H1, S1, S2 exactly as registered in research/hypotheses.md (2026-11-03).

Reads results/h1_test_*.csv (eval offset 9000) and results/h1_gamma_hat.csv (frozen on validation).
Writes results/h1_evaluation.csv (verdict per cell), results/h1_s2_control.csv, results/h1_frontier.csv
(descriptive: median and IQR per gamma) and results/disclosure_counts.csv.
"""
import glob, pathlib, sys
import numpy as np, pandas as pd
from scipy.stats import binomtest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from select_gamma_hat import ratios

root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(root / "results/h1_test_V*_s*.csv")))])
assert (d.eval_offset == 9000).all()
hat = pd.read_csv(root / "results/h1_gamma_hat.csv")
r = ratios(d).merge(d, on=["generator", "side", "seed", "gamma"])
def q25(s):
    return s.quantile(0.25)


def q75(s):
    return s.quantile(0.75)


def es_at(x, g):
    return x[x.gamma == g].set_index("seed").local_es_mean

rows = []
for gen, side, g_hat in hat[["generator", "side", "gamma_hat"]].itertuples(index=False):
    x = d[(d.generator == gen) & (d.side == side)]
    seeds = sorted(x.seed.unique())
    es_inf, es_0, es_h = es_at(x, np.inf), es_at(x, 0.0), es_at(x, g_hat)
    sep_wins = int((es_0 < es_inf).sum())
    detectable = sep_wins >= 9
    wins = int((es_h < es_inf).sum())
    p_sign = binomtest(wins, len(seeds), 0.5, alternative="greater").pvalue
    rx = r[(r.generator == gen) & (r.side == side) & (r.gamma == g_hat)]
    med_res, med_rv = rx.R_ES.median(), rx.R_V.median()
    if not detectable:
        verdict = "no detectable separation (S1)"
    elif med_res >= 0.5 and med_rv <= 0.5 and p_sign < 0.05:
        verdict = "H1 holds"
    else:
        verdict = "H1 falsified"
    rows.append(dict(generator=gen, side=side, gamma_hat=g_hat, n_seeds=len(seeds),
                     seeds_es0_below_var=sep_wins, R_ES_median=med_res, R_ES_q25=q25(rx.R_ES),
                     R_ES_q75=q75(rx.R_ES), R_V_median=med_rv, R_V_q25=q25(rx.R_V), R_V_q75=q75(rx.R_V),
                     seeds_eshat_below_var=wins, sign_test_p=p_sign, verdict=verdict))
pd.DataFrame(rows).to_csv(root / "results/h1_evaluation.csv", index=False)

# S2: separation |ES(0) - ES(inf)| / ES(inf), median over seeds, V1 must be below V2 per side
s2 = []
for gen in ("V1", "V2", "V4"):
    for side in ("seller", "buyer"):
        x = d[(d.generator == gen) & (d.side == side)]
        sep = (es_at(x, 0.0) - es_at(x, np.inf)).abs() / es_at(x, np.inf)
        s2.append(dict(generator=gen, side=side, separation_median=sep.median(),
                       separation_q25=q25(sep), separation_q75=q75(sep)))
s2 = pd.DataFrame(s2)
for side in ("seller", "buyer"):
    v1 = s2[(s2.generator == "V1") & (s2.side == side)].separation_median.iloc[0]
    v2 = s2[(s2.generator == "V2") & (s2.side == side)].separation_median.iloc[0]
    s2.loc[s2.side == side, "s2_pass"] = bool(v1 < v2)
s2.to_csv(root / "results/h1_s2_control.csv", index=False)

# descriptive frontier
cols = ["R_ES", "R_V", "local_es_mean", "local_var_mean", "mid_slope", "term_std", "term_es", "price", "hedge0"]
fr = r.groupby(["generator", "side", "gamma"])[cols].agg(["median", q25, q75])
fr.columns = [f"{c}_{s}" for c, s in fr.columns]
fr.reset_index().to_csv(root / "results/h1_frontier.csv", index=False)

n_specs = d.groupby(["generator", "side", "gamma"]).ngroups
pd.DataFrame([dict(scope="H1", specifications_evaluated_on_test=n_specs, test_set_evaluations=1)]).to_csv(
    root / "results/disclosure_counts.csv", index=False)
print(pd.DataFrame(rows).to_string())
print(s2.to_string())
print("specs", n_specs)
