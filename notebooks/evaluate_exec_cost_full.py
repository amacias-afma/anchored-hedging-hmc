"""Apply the rule fixed in research/execution-cost-full-exploratory.md (committed before any run).
Usage: python notebooks/evaluate_exec_cost_full.py notebooks/scratch_exec_cost_full_*.csv
Writes notebooks/exec_cost_full_{summary,pairs,verdict}.csv."""
import sys, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
cell = ["generator", "side", "c"]
A, B = d[d.eval_offset == 5000], d[d.eval_offset == 6000]
medA = A.groupby(cell + ["case", "par"])[["term_es", "term_std"]].median().reset_index()
summ = B.groupby(cell + ["case", "par"])[["term_es", "term_std", "local_es_mean", "local_var_mean", "price", "hedge0", "turnover_rms"]].median().reset_index()
summ.to_csv(root / "notebooks/exec_cost_full_summary.csv", index=False)
FAM = {"aware": ("var_c", "es_c", "mix_c"), "blind": ("var_c", "es", "mix")}
rows = []
for key, z in medA.groupby(cell):
    if key[2] == 0:
        continue
    v = z[z.case == "var_c"].iloc[0]
    for _, a in z[z.case == "anchor"].iterrows():
        moved = a.term_es <= 0.99 * v.term_es
        for fam, cases in FAM.items():
            cand = z[z.case.isin(cases)]
            ok = cand[cand.term_std <= 1.005 * a.term_std]
            r = (ok if len(ok) else cand.nsmallest(1, "term_std")).nsmallest(1, "term_es").iloc[0]
            sel = lambda case, par: B[(B.generator == key[0]) & (B.side == key[1]) & (B.c == key[2]) & (B.case == case)
                                      & np.isclose(B.par, par)].set_index("seed")
            ba, br = sel("anchor", a.par), sel(r.case, r.par)
            dc, ds = 100 * (ba.term_es / br.term_es - 1), 100 * (ba.term_std / br.term_std - 1)
            n_lo, n_hi, n = int((dc < 0).sum()), int((dc > 0).sum()), len(dc)
            thr = int(np.ceil(0.9 * n))
            if n_lo >= thr and dc.median() < -1 and ds.median() <= 1:
                verdict = "anchor ahead"
            elif n_hi >= thr and dc.median() > 1 and ds.median() >= -1:
                verdict = "blend ahead"
            elif abs(dc.median()) <= 1 and abs(ds.median()) <= 1:
                verdict = "equivalent"
            else:
                verdict = "mixed"
            rows.append(dict(generator=key[0], side=key[1], c=key[2], gamma=a.par, family=fam, rival=r.case, rival_par=r.par,
                             anchor_moved=bool(moved), dcap_median=dc.median(), dcap_q25=dc.quantile(.25), dcap_q75=dc.quantile(.75),
                             anchor_lower_cap=n_lo, dstd_median=ds.median(), n=n, verdict=verdict))
p = pd.DataFrame(rows); p.to_csv(root / "notebooks/exec_cost_full_pairs.csv", index=False)
out = []
for fam in FAM:
    q = p[(p.family == fam) & p.anchor_moved]
    cnt = q.verdict.value_counts()
    okc = int(cnt.get("equivalent", 0) + cnt.get("anchor ahead", 0))
    allblend = q.groupby(cell).verdict.apply(lambda s: (s == "blend ahead").all()).sum()
    status = "inconclusive (< 12 combos moved)" if len(q) < 12 else (
        "supported" if okc >= 0.8 * len(q) and allblend == 0 else "not supported")
    out.append(dict(family=fam, combos_moved=len(q), equivalent=int(cnt.get("equivalent", 0)), anchor_ahead=int(cnt.get("anchor ahead", 0)),
                    blend_ahead=int(cnt.get("blend ahead", 0)), mixed=int(cnt.get("mixed", 0)), cells_blend_ahead_all_gamma=int(allblend),
                    equivalence_or_better=status))
ver = pd.DataFrame(out); ver.to_csv(root / "notebooks/exec_cost_full_verdict.csv", index=False)
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300)
print("seeds:", sorted(d.seed.unique())); print(p.round(2).to_string(index=False)); print(); print(ver.to_string(index=False))
