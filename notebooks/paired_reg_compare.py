"""Paired per-seed comparison of each regulariser (at its best gamma, reg_compare_best.csv) against the W anchor.
VALIDATION only; the best gammas were chosen on the same paths, so this is descriptive, not a test.
Usage: python notebooks/paired_reg_compare.py <csv>... -> notebooks/reg_compare_paired.csv"""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
best = pd.read_csv(root / "notebooks/reg_compare_best.csv")
rows = []
for (gen, side, seed), x in d.groupby(["generator", "side", "seed"]):
    var, es = x[x.case == "variance"].iloc[0], x[x.case == "pure_es"].iloc[0]
    for _, b in best[(best.generator == gen) & (best.side == side)].iterrows():
        r = x[(x.case == b.case) & np.isclose(x.gamma, b.gamma)].iloc[0]
        rows.append(dict(generator=gen, side=side, seed=seed, case=b.case, gamma=b.gamma,
                         score=(var.local_es_mean - r.local_es_mean) / (var.local_es_mean - es.local_es_mean)
                         - (r.local_var_mean - var.local_var_mean) / (es.local_var_mean - var.local_var_mean)))
p = pd.DataFrame(rows)
ref = p[p.case == "anchor"].set_index(["generator", "side", "seed"]).score
p["diff_vs_anchor"] = p.score - p.set_index(["generator", "side", "seed"]).index.map(ref)
out = p[p.case != "anchor"].groupby(["generator", "side", "case"]).agg(
    gamma=("gamma", "first"), median_diff=("diff_vs_anchor", "median"),
    wins_vs_anchor=("diff_vs_anchor", lambda s: int((s > 0).sum())), n=("diff_vs_anchor", "size")).reset_index()
out.to_csv(root / "notebooks/reg_compare_paired.csv", index=False)
print(out.round(3).to_string(index=False))
