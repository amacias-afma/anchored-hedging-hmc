"""Summarise the exploratory regulariser comparison (VALIDATION paths only; LOG 2026-11-09).

Per (generator, side, case, gamma): median [IQR] over seeds of R_ES, R_V, score = R_ES - R_V, term_std, term_es,
price.  Per (generator, side, case): best gamma by the H1 rule (argmax median score) and its numbers, plus
whether the large-gamma end reaches the variance hedge (R_V -> 0).
Usage: python notebooks/summarise_reg_compare.py <csv>... -> notebooks/reg_compare_{grid,best}.csv
"""
import sys, pathlib
import numpy as np, pandas as pd

root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
q = lambda p: (lambda s: s.quantile(p))

rows = []
for (gen, side, seed), x in d.groupby(["generator", "side", "seed"]):
    var = x[x.case == "variance"].iloc[0]
    es = x[x.case == "pure_es"].iloc[0]
    for _, r in x[~x.case.isin(["variance", "pure_es"])].iterrows():
        rows.append(dict(generator=gen, side=side, seed=seed, case=r.case, gamma=r.gamma,
                         R_ES=(var.local_es_mean - r.local_es_mean) / (var.local_es_mean - es.local_es_mean),
                         R_V=(r.local_var_mean - var.local_var_mean) / (es.local_var_mean - var.local_var_mean),
                         d_term_std=r.term_std / var.term_std - 1, d_term_es=r.term_es / var.term_es - 1,
                         d_price=r.price - var.price))
r = pd.DataFrame(rows)
r["score"] = r.R_ES - r.R_V
cols = ["R_ES", "R_V", "score", "d_term_std", "d_term_es", "d_price"]
g = r.groupby(["generator", "side", "case", "gamma"])[cols]
grid = pd.concat([g.median().add_suffix("_median"), g.quantile(0.25).add_suffix("_q25"),
                  g.quantile(0.75).add_suffix("_q75")], axis=1).reset_index()
grid.to_csv(root / "notebooks/reg_compare_grid.csv", index=False)

best = grid.loc[grid.groupby(["generator", "side", "case"]).score_median.idxmax()]
best["n_seeds"] = r.seed.nunique()
best.to_csv(root / "notebooks/reg_compare_best.csv", index=False)
pd.set_option("display.width", 200)
print(grid[["generator", "side", "case", "gamma", "R_ES_median", "R_V_median", "score_median", "score_q25",
            "score_q75", "d_term_es_median"]].round(3).to_string(index=False))
print("\nBEST (H1 rule)")
print(best[["generator", "side", "case", "gamma", "R_ES_median", "R_V_median", "score_median", "score_q25",
            "score_q75", "d_term_std_median", "d_term_es_median", "d_price_median"]].round(3).to_string(index=False))
