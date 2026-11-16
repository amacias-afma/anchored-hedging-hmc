"""Summarise the execution-cost probe (exploratory). Selection on set A (5000), scoring on set B (6000).
Ends of the ratios: cost-aware variance hedge (var_c) and cost-blind pure ES (es), on NET ES and NET variance.
Writes notebooks/probe_exec_cost_summary.csv and notebooks/probe_exec_cost_paired.csv.
Usage: python notebooks/evaluate_probe_execution_cost.py notebooks/probe_exec_cost_V*.csv"""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
key = ["generator", "side", "c", "seed", "eval_offset"]
v = d[d.case == "var_c"].set_index(key)[["net_es", "net_var"]].add_suffix("_v")
e = d[d.case == "es"].set_index(key)[["net_es", "net_var"]].add_suffix("_e")
x = d.join(v, on=key).join(e, on=key)
x["R_ES"] = (x.net_es_v - x.net_es) / (x.net_es_v - x.net_es_e)
x["R_V"] = (x.net_var - x.net_var_v) / (x.net_var_e - x.net_var_v)
x["score"] = x.R_ES - x.R_V
x["net_std"] = np.sqrt(x.net_var)
cell = ["generator", "side", "c"]
A, B = x[x.eval_offset == 5000], x[x.eval_offset == 6000]
fam = A[A.case.isin(["anchor", "mix", "mix_c"])]
med = fam.groupby(cell + ["case", "par"]).score.median().reset_index()
sel = med.loc[med.groupby(cell + ["case"]).score.idxmax()][cell + ["case", "par"]]
sc = B.merge(sel, on=cell + ["case", "par"])
ends = B[B.case.isin(["var_c", "es", "es_c"])]
allb = pd.concat([sc, ends])
summ = allb.groupby(cell + ["case"]).agg(par=("par", "first"), net_es=("net_es", "median"), net_std=("net_std", "median"),
                                          score=("score", "median"), turnover_rms=("turnover_rms", "median")).reset_index()
# sanity of the ratio denominators: ES gain of cost-blind pure ES over the cost-aware variance hedge, % (median)
gain = B[B.case == "es"].groupby(cell).apply(lambda z: 100 * ((z.net_es_v - z.net_es) / z.net_es_v).median()).rename("es_gain_pct")
summ = summ.join(gain, on=cell)
summ.to_csv(root / "notebooks/probe_exec_cost_summary.csv", index=False)
piv = sc.pivot_table(index=cell + ["seed"], columns="case", values=["score", "net_es", "net_std"])
rows = []
for k, z in piv.groupby(level=[0, 1, 2]):
    for rv in ("mix", "mix_c"):
        ds = z[("score", "anchor")] - z[("score", rv)]
        de = 100 * (z[("net_es", "anchor")] / z[("net_es", rv)] - 1)
        dv = 100 * (z[("net_std", "anchor")] / z[("net_std", rv)] - 1)
        rows.append(dict(generator=k[0], side=k[1], c=k[2], rival=rv, dscore_median=ds.median(), anchor_higher_score=int((ds > 0).sum()),
                         net_es_pct_median=de.median(), anchor_lower_es=int((de < 0).sum()),
                         net_std_pct_median=dv.median(), anchor_lower_std=int((dv < 0).sum()), n=len(ds)))
pr = pd.DataFrame(rows); pr.to_csv(root / "notebooks/probe_exec_cost_paired.csv", index=False)
pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200)
print(summ.round(3).to_string(index=False)); print(); print(pr.round(3).to_string(index=False))
