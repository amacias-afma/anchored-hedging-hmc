"""Applies the rule of research/stability-exploratory.md (written before any run).
Usage: python notebooks/evaluate_stability.py   (reads notebooks/scratch_stability_*_{metrics,hedge}.csv)
Writes notebooks/stability_{summary,pairs,verdict}.csv."""
import glob, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
M = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(str(root / "notebooks/scratch_stability_*_metrics.csv"))))
Hd = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(str(root / "notebooks/scratch_stability_*_hedge.csv"))))
cell = ["generator", "side"]; NB = 2000


def cube(h):
    """seeds x dates x grid array of phi (NaN-padded: date 0 has one grid point)."""
    return h.pivot_table(index="seed", columns=["date", "g"], values="phi").sort_index()


def disp(arr, dates):
    """arr: seeds x points; dates: date label of each point. Root of the date-equal-weighted mean variance."""
    v = pd.Series(arr.var(axis=0, ddof=1), index=dates)
    return float(np.sqrt(v.groupby(level=0).mean().mean()))


summ, pairs = [], []
rng = np.random.default_rng(0)
for (g, s), m in M.groupby(cell):
    h = Hd[(Hd.generator == g) & (Hd.side == s)]
    agg = m.groupby(["case", "par"]).agg(cap=("term_es", "median"), std=("term_std", "median"), price_sd=("price", "std"),
                                         hedge0_sd=("hedge0", "std"), turnover=("turnover_rms", "median"), n=("seed", "nunique")).reset_index()
    cubes = {}
    for (case, par), hh in h.groupby(["case", "par"]):
        cb = cube(hh); cubes[(case, round(par, 6))] = (cb.to_numpy(), cb.columns.get_level_values(0).to_numpy())
    agg["D"] = [disp(*cubes[(r.case, round(r.par, 6))]) for r in agg.itertuples()]
    summ.append(agg.assign(generator=g, side=s))
    row = lambda case, par: agg[(agg.case == case) & np.isclose(agg.par, par)].iloc[0]
    fam = [(0.0, row("var", 0.0), ("var", 0.0))] + [(w, row("mix", w), ("mix", round(w, 6))) for w in sorted(agg[agg.case == "mix"].par)] \
        + [(1.0, row("es", 0.0), ("es", 0.0))]
    capvar = row("var", 0.0).cap
    nseed = cubes[("var", 0.0)][0].shape[0]; idx = rng.integers(0, nseed, size=(NB, nseed))
    for ga in sorted(agg[agg.case == "anchor"].par):
        a = row("anchor", ga); moved = bool(a.cap <= 0.99 * capvar); match = None
        for (w0, r0, k0), (w1, r1, k1) in zip(fam[:-1], fam[1:]):
            lo, hi = min(r0.cap, r1.cap), max(r0.cap, r1.cap)
            if lo <= a.cap <= hi and r0.cap != r1.cap:
                t = (a.cap - r0.cap) / (r1.cap - r0.cap); match = (w0 + t * (w1 - w0), t, k0, k1); break
        rec = dict(generator=g, side=s, gamma=ga, anchor_cap=a.cap, var_cap=capvar, anchor_moved=moved, matched=match is not None,
                   D_anchor=a.D, price_sd_anchor=a.price_sd, hedge0_sd_anchor=a.hedge0_sd, turnover_anchor=a.turnover)
        if match is not None:
            wstar, t, k0, k1 = match
            ca, da = cubes[("anchor", round(ga, 6))]; c0, c1 = cubes[k0][0], cubes[k1][0]
            dmix = lambda ii: (1 - t) * disp(c0[ii], da) + t * disp(c1[ii], da)
            allv = np.arange(nseed); rho = a.D / dmix(allv)
            boot = np.array([disp(ca[ii], da) / dmix(ii) for ii in idx])
            lo, hi = np.percentile(boot, [2.5, 97.5])
            verdict = ("anchor more stable" if rho <= 0.90 and hi < 1 else
                       "blend more stable" if rho >= 1 / 0.90 and lo > 1 else "no clear difference")
            r0, r1 = row(*k0) if k0[0] != "mix" else row("mix", k0[1]), row(*k1) if k1[0] != "mix" else row("mix", k1[1])
            ip = lambda col: (1 - t) * r0[col] + t * r1[col]
            rec.update(w_star=wstar, D_blend=dmix(allv), rho=rho, rho_lo=lo, rho_hi=hi, verdict=verdict,
                       price_sd_blend=ip("price_sd"), hedge0_sd_blend=ip("hedge0_sd"), turnover_blend=ip("turnover"))
        pairs.append(rec)
summ = pd.concat(summ)[cell + ["case", "par", "n", "cap", "std", "D", "price_sd", "hedge0_sd", "turnover"]]
pairs = pd.DataFrame(pairs)
summ.to_csv(root / "notebooks/stability_summary.csv", index=False); pairs.to_csv(root / "notebooks/stability_pairs.csv", index=False)
cnt = pairs[pairs.anchor_moved & pairs.matched]
na, nb, nn, tot = [(cnt.verdict == v).sum() for v in ("anchor more stable", "blend more stable", "no clear difference")] + [len(cnt)]
overall = ("inconclusive" if tot < 8 else "anchor more stable: supported" if na >= 2 * tot / 3 and nb == 0 else
           "blend more stable: supported" if nb >= 2 * tot / 3 and na == 0 else "no general ordering")
ver = pd.DataFrame([dict(seeds=int(M.seed.nunique()), counted=tot, anchor_more_stable=na, blend_more_stable=nb, no_clear_difference=nn,
                         moved_unmatched=int((pairs.anchor_moved & ~pairs.matched).sum()), overall=overall)])
ver.to_csv(root / "notebooks/stability_verdict.csv", index=False)
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 300); pd.set_option("display.max_columns", 40)
print(pairs.round(4).to_string(index=False)); print(); print(ver.to_string(index=False))
