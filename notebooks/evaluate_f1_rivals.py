"""Apply the rule fixed in research/f1-rivals-exploratory.md (committed 528d2a3 before any run).

Selection on validation A (offset 5000): per (generator, side, case) the grid point maximising
median_seeds[R_ES - R_V]. Scoring on validation B (offset 6000) at that point, per seed.
Anchor beats rival in a cell if S_anchor > S_rival in >= 9/10 seeds; loses if the reverse; else tie.
Outputs (VALIDATION, exploratory): notebooks/f1_selected.csv, notebooks/f1_scores.csv, notebooks/f1_verdict.csv,
notebooks/f1_frontier_B.csv (descriptive: medians on B over the whole grid, local and terminal ratios).
Usage: python notebooks/evaluate_f1_rivals.py <csv>...
"""
import sys, pathlib
import numpy as np, pandas as pd

root = pathlib.Path(__file__).resolve().parents[1]
TAG = ""  # set via --tag=<name> to write notebooks/f1<_name>_*.csv
if sys.argv[1].startswith("--tag="):
    TAG = "_" + sys.argv.pop(1).split("=", 1)[1]
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
RIVALS = tuple(c for c in ("mix", "anchor_l2") if c in set(d.case))


def ratios(x):
    out = []
    for (gen, side, seed, off), z in x.groupby(["generator", "side", "seed", "eval_offset"]):
        v, e = z[z.case == "variance"].iloc[0], z[z.case == "pure_es"].iloc[0]
        for _, r in z[~z.case.isin(["variance", "pure_es"])].iterrows():
            out.append(dict(generator=gen, side=side, seed=seed, eval_offset=off, case=r.case, gamma=r.gamma,
                            R_ES=(v.local_es_mean - r.local_es_mean) / (v.local_es_mean - e.local_es_mean),
                            R_V=(r.local_var_mean - v.local_var_mean) / (e.local_var_mean - v.local_var_mean),
                            R_ES_term=(v.term_es - r.term_es) / (v.term_es - e.term_es),
                            R_V_term=(r.term_std**2 - v.term_std**2) / (e.term_std**2 - v.term_std**2)))
    o = pd.DataFrame(out)
    o["score"] = o.R_ES - o.R_V
    return o


r = ratios(d)
a, b = r[r.eval_offset == 5000], r[r.eval_offset == 6000]
med_a = a.groupby(["generator", "side", "case", "gamma"]).score.median().reset_index()
sel = med_a.loc[med_a.groupby(["generator", "side", "case"]).score.idxmax()].rename(columns={"score": "score_A"})
sel.to_csv(root / f"notebooks/f1{TAG}_selected.csv", index=False)

sc = b.merge(sel[["generator", "side", "case", "gamma"]], on=["generator", "side", "case", "gamma"])
sc.to_csv(root / f"notebooks/f1{TAG}_scores.csv", index=False)
piv = sc.pivot_table(index=["generator", "side", "seed"], columns="case", values="score")
rows = []
for (gen, side), z in piv.groupby(level=[0, 1]):
    for rv in RIVALS:
        wins, losses = int((z.anchor > z[rv]).sum()), int((z[rv] > z.anchor).sum())
        verdict = "beats" if wins >= 9 else ("loses" if losses >= 9 else "tie")
        rows.append(dict(generator=gen, side=side, rival=rv, n=len(z), anchor_wins=wins, rival_wins=losses,
                         median_anchor=z.anchor.median(), median_rival=z[rv].median(), verdict=verdict))
ver = pd.DataFrame(rows)
ver.to_csv(root / f"notebooks/f1{TAG}_verdict.csv", index=False)

fr = b.groupby(["generator", "side", "case", "gamma"])[["R_ES", "R_V", "R_ES_term", "R_V_term", "score"]].median()
fr.reset_index().to_csv(root / f"notebooks/f1{TAG}_frontier_B.csv", index=False)

pd.set_option("display.width", 200)
print("SELECTED ON A\n", sel.round(3).to_string(index=False))
print("\nVERDICT ON B (rule: >= 9/10 seeds)\n", ver.round(3).to_string(index=False))
for rv in RIVALS:
    v = ver[ver.rival == rv]; k = int((v.verdict == "beats").sum()); kt = int((v.verdict != "loses").sum())
    print(f"anchor beats {rv} in {k}/{len(v)} cells; beats or ties in {kt}/{len(v)}")
