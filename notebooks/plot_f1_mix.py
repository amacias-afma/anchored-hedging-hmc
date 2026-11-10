"""Exploratory (VALIDATION B, offset 6000): anchor vs linear blend on the (R_V, R_ES) plane, per cell.
Reads notebooks/f1_{frontier_B,selected,scores}.csv and the f1_nig_* counterparts. Writes notebooks/figs/f1_anchor_vs_mix.png
and notebooks/f1_mix_paired.csv. Not a deck figure."""
import pathlib, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
root = pathlib.Path(__file__).resolve().parents[1]; nb = root / "notebooks"
rd = lambda k: pd.concat([pd.read_csv(nb / f"f1_{k}.csv"), pd.read_csv(nb / f"f1_nig_{k}.csv")])
f, sel, sc = rd("frontier_B"), rd("selected"), rd("scores")
cells = [("V2", "buyer"), ("V2", "seller"), ("VN", "buyer"), ("VN", "seller"), ("V4", "buyer"), ("V4", "seller")]
name = {"V2": "GBM", "V4": "Merton", "VN": "NIG"}
fig, axs = plt.subplots(3, 2, figsize=(10, 13), constrained_layout=True)
for ax, (g, s) in zip(axs.flat, cells):
    ax.add_patch(plt.Rectangle((0, .5), .5, 1, color="#2a7", alpha=.08, lw=0))
    ax.plot([0, 1], [0, 1], color="0.6", ls=":", lw=1, label="diagonal")
    for case, col, lab in (("anchor", "#1f4e9c", "L1 anchor (γ grid)"), ("mix", "#c0392b", "linear blend (w = 0.1…0.9)")):
        z = f[(f.generator == g) & (f.side == s) & (f.case == case)].sort_values("R_V")
        x = np.r_[0, z.R_V, 1]; y = np.r_[0, z.R_ES, 1]
        ax.plot(x, y, "-o", color=col, ms=4, lw=1.5, label=lab)
        k = sel[(sel.generator == g) & (sel.side == s) & (sel.case == case)].iloc[0]
        p = z[np.isclose(z.gamma, k.gamma)].iloc[0]
        ax.plot(p.R_V, p.R_ES, "*", color=col, ms=16, mec="k", mew=.6)
    ax.plot([0, 1], [0, 1], "ks", ms=5)
    ax.annotate("variance hedge", (0, 0), (.03, -.08), fontsize=8); ax.annotate("pure ES", (1, 1), (.8, 1.03), fontsize=8)
    ax.set(xlim=(-.05, 1.05), ylim=(-.15, 1.35), xlabel="R_V  (share of ES's extra variance paid)",
           ylabel="R_ES  (share of ES's tail gain kept)", title=f"{name[g]} {s}")
    ax.grid(alpha=.3)
axs[0, 0].legend(fontsize=8, loc="lower right")
fig.suptitle("Anchor vs linear blend — validation B, median of 10 seeds; ★ = parameter chosen on validation A; green = H1 box",
             fontsize=10)
fig.savefig(nb / "figs/f1_anchor_vs_mix.png", dpi=140)
piv = sc.pivot_table(index=["generator", "side", "seed"], columns="case", values=["score", "R_ES", "R_V"])
rows = []
for (g, s), z in piv.groupby(level=[0, 1]):
    d = z[("score", "anchor")] - z[("score", "mix")]
    rows.append(dict(cell=f"{name[g]} {s}", anchor_RES=z[("R_ES", "anchor")].median(), anchor_RV=z[("R_V", "anchor")].median(),
                     mix_RES=z[("R_ES", "mix")].median(), mix_RV=z[("R_V", "mix")].median(),
                     diff_median=d.median(), diff_q25=d.quantile(.25), diff_q75=d.quantile(.75), anchor_wins=int((d > 0).sum())))
raw = pd.concat([pd.read_csv(x) for x in sorted(nb.glob("scratch_f1_rivals_V*_s*.csv"))])
raw = raw[raw.eval_offset == 6000]
for r in rows:
    g = {v: k for k, v in name.items()}[r["cell"].split()[0]]; s_ = r["cell"].split()[1]
    m = raw[(raw.generator == g) & (raw.side == s_)].groupby("case").local_es_mean.median()
    r["es_gain_pure_es_pct"] = 100 * (m["variance"] - m["pure_es"]) / m["variance"]
o = pd.DataFrame(rows); o.to_csv(nb / "f1_mix_paired.csv", index=False); print(o.round(3).to_string(index=False))
