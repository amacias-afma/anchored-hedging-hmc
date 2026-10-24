"""Build figures, tables and key numbers for the exploratory draft from the ladder CSVs.

Usage: python notebooks/scratch_ladder_report.py <ladder_dir> <draft_dir>
Writes <draft_dir>/figures/*.png, <draft_dir>/tables/*.md and <draft_dir>/numbers.json.
Every number in the draft is read from these outputs; none is typed by hand.
"""
import sys, json, pathlib, subprocess
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAD = pathlib.Path(sys.argv[1]); DR = pathlib.Path(sys.argv[2])
(DR / "figures").mkdir(parents=True, exist_ok=True); (DR / "tables").mkdir(parents=True, exist_ok=True)
NB = pathlib.Path(__file__).resolve().parent
plt.rcParams.update({"figure.dpi": 130, "axes.grid": True, "grid.alpha": 0.3, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
GENS = [g for g in ("V1", "V2", "V4") if (LAD / f"{g}_runs.csv").exists()]
GEN_LABEL = {"V1": "V1 GBM, weekly", "V2": "V2 GBM, monthly", "V4": "V4 Merton jumps, monthly"}
CASE_ORDER = ["var", "anchor c=3.0", "anchor c=2.0", "anchor c=1.0", "anchor c=0.5", "anchor c=0.25", "es"]
num = {}


def med_iqr(x):
    q = np.percentile(x, [25, 50, 75])
    return q[1], q[0], q[2]


def fmt(x, d=3):
    m, lo, hi = med_iqr(x)
    return f"{m:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


runs = pd.concat([pd.read_csv(LAD / f"{g}_runs.csv") for g in GENS])
prof = pd.concat([pd.read_csv(LAD / f"{g}_delta_profile.csv") for g in GENS])
diag = pd.concat([pd.read_csv(LAD / f"{g}_diag.csv") for g in GENS])
metas = {g: json.load(open(LAD / f"{g}_meta.json")) for g in GENS}
num["n_seeds"] = {g: int(runs[runs.generator == g].seed.nunique()) for g in GENS}
num["meta"] = metas

# ---------------------------------------------------------------- table 1: variance gate per generator
lines = ["| Generator | n | Variance price, median [IQR] | Exact discrete LRM | Error (%) | Hedge at t=0 | Exact hedge |",
         "|---|---|---|---|---|---|---|"]
for g in GENS:
    d = runs[(runs.generator == g) & (runs.side == "seller") & (runs.case == "var")]
    tp, th = d.truth_var_price.iloc[0], d.truth_var_h0.iloc[0]
    err = 100 * (d.price / tp - 1)
    lines.append(f"| {GEN_LABEL[g]} | {metas[g]['n_steps']} | {fmt(d.price)} | {tp:.3f} | {fmt(err, 3)} | {fmt(d.hedge0, 4)} | {th:.4f} |")
    num.setdefault("var_gate_err_pct", {})[g] = float(np.median(err))
(DR / "tables" / "t1_variance_gate.md").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- table 2: ladder per generator and side
for g in GENS:
    out = []
    for side in ("seller", "buyer"):
        out += [f"\n**{GEN_LABEL[g]} — {side}** (out of sample, {num['n_seeds'][g]} seeds, median [IQR])\n",
                "| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |", "|---|---|---|---|---|---|"]
        for case in CASE_ORDER:
            d = runs[(runs.generator == g) & (runs.side == side) & (runs.case == case)]
            if d.empty:
                continue
            out.append(f"| {case} | {fmt(d.price)} | {fmt(d.hedge0, 4)} | {fmt(d.oos_std)} | {fmt(d.oos_es)} | {fmt(d.oos_mean)} |")
    (DR / "tables" / f"t2_ladder_{g}.md").write_text("\n".join(out) + "\n")

# key numbers: ES-vs-variance gaps per generator/side (paired by seed)
for g in GENS:
    for side in ("seller", "buyer"):
        d = runs[(runs.generator == g) & (runs.side == side)].set_index(["seed", "case"])
        v = d.xs("var", level="case"); e = d.xs("es", level="case")
        k = f"{g}_{side}"
        num.setdefault("es_minus_var", {})[k] = {
            "price": float(np.median(e.price - v.price)),
            "price_pct": float(np.median(100 * (e.price / v.price - 1))),
            "hedge0": float(np.median(e.hedge0 - v.hedge0)),
            "oos_es_pct": float(np.median(100 * (e.oos_es / v.oos_es - 1))),
            "oos_std_pct": float(np.median(100 * (e.oos_std / v.oos_std - 1))),
            "es_lower_in_seeds": int(np.sum(e.oos_es < v.oos_es)),
            "std_higher_in_seeds": int(np.sum(e.oos_std > v.oos_std)),
            "n": int(len(v)),
        }
        for case in CASE_ORDER[1:-1]:
            a = d.xs(case, level="case")
            num.setdefault("anchor_vs", {}).setdefault(k, {})[case] = {
                "oos_es_pct_vs_var": float(np.median(100 * (a.oos_es / v.oos_es - 1))),
                "oos_std_pct_vs_var": float(np.median(100 * (a.oos_std / v.oos_std - 1))),
                "oos_es_pct_vs_es": float(np.median(100 * (a.oos_es / e.oos_es - 1))),
                "oos_std_pct_vs_es": float(np.median(100 * (a.oos_std / e.oos_std - 1))),
            }

# ---------------------------------------------------------------- table 3: price bracket
lines = ["| Generator | Variance price | ES price, seller | ES price, buyer | Seller − buyer | Variance price between buyer and seller ES prices (seeds) |",
         "|---|---|---|---|---|---|"]
for g in GENS:
    d = runs[runs.generator == g]
    v = d[(d.side == "seller") & (d.case == "var")].set_index("seed").price
    s = d[(d.side == "seller") & (d.case == "es")].set_index("seed").price
    b = d[(d.side == "buyer") & (d.case == "es")].set_index("seed").price
    inside = int(np.sum((b <= v) & (v <= s)))
    lines.append(f"| {GEN_LABEL[g]} | {fmt(v)} | {fmt(s)} | {fmt(b)} | {fmt(s - b)} | {inside}/{len(v)} |")
    num.setdefault("bracket", {})[g] = {"seller_minus_buyer": float(np.median(s - b)),
                                        "seller_minus_var_pct": float(np.median(100 * (s / v - 1))),
                                        "var_minus_buyer_pct": float(np.median(100 * (1 - b / v))),
                                        "inside": inside, "n": int(len(v))}
(DR / "tables" / "t3_price_bracket.md").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- table 4: kill criterion KA and c*
lines = ["| Generator | Skewness of the local variance-hedge loss | Excess kurtosis | c* median (ES case, seller) | c* median (buyer) |",
         "|---|---|---|---|---|"]
for g in GENS:
    d = runs[(runs.generator == g) & (runs.side == "seller") & (runs.case == "var")]
    cs = diag[(diag.generator == g) & (diag.case == "es") & (diag.side == "seller")].c_star_median
    cb = diag[(diag.generator == g) & (diag.case == "es") & (diag.side == "buyer")].c_star_median
    lines.append(f"| {GEN_LABEL[g]} | {fmt(d.local_err_skew, 2)} | {fmt(d.local_err_exkurt, 2)} | {np.median(cs):.2f} | {np.median(cb):.2f} |")
    num.setdefault("ka", {})[g] = {"skew": float(np.median(d.local_err_skew)), "exkurt": float(np.median(d.local_err_exkurt)),
                                    "c_star_seller": float(np.median(cs)), "c_star_buyer": float(np.median(cb))}
(DR / "tables" / "t4_ka_cstar.md").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- figure 1: frontier
markers = {"var": "s", "es": "o", "anchor c=0.25": "v", "anchor c=0.5": "<", "anchor c=1.0": "^",
           "anchor c=2.0": ">", "anchor c=3.0": "D"}
fig, axes = plt.subplots(len(GENS), 2, figsize=(9, 3.1 * len(GENS)), squeeze=False)
for i, g in enumerate(GENS):
    for jx, side in enumerate(("seller", "buyer")):
        ax = axes[i, jx]
        xs, ys = [], []
        for case in CASE_ORDER:
            d = runs[(runs.generator == g) & (runs.side == side) & (runs.case == case)]
            if d.empty:
                continue
            (xm, xl, xh), (ym, yl, yh) = med_iqr(d.oos_std), med_iqr(d.oos_es)
            ax.errorbar(xm, ym, xerr=[[xm - xl], [xh - xm]], yerr=[[ym - yl], [yh - ym]], fmt=markers[case],
                        color="0.15", mfc="white" if case.startswith("anchor") else "0.15", capsize=2, lw=0.8,
                        label=case)
            xs.append(xm); ys.append(ym)
        ax.plot(xs, ys, "-", color="0.6", lw=0.8, zorder=0)
        ax.set(title=f"{GEN_LABEL[g]} — {side}", xlabel="out-of-sample std of terminal P&L",
               ylabel="out-of-sample ES97.5 of loss")
axes[0, 0].legend(fontsize=7, ncol=2)
fig.suptitle("Variance–ES frontier traced by the anchor weight c (median, IQR over seeds)", y=1.0)
fig.tight_layout(); fig.savefig(DR / "figures" / "f1_frontier.png", bbox_inches="tight"); plt.close(fig)

# paired version: relative to variance, per seed, to remove seed noise
fig, axes = plt.subplots(len(GENS), 2, figsize=(9, 3.1 * len(GENS)), squeeze=False)
for i, g in enumerate(GENS):
    for jx, side in enumerate(("seller", "buyer")):
        ax = axes[i, jx]
        d = runs[(runs.generator == g) & (runs.side == side)].set_index(["seed", "case"])
        v = d.xs("var", level="case")
        xs, ys = [], []
        for case in CASE_ORDER:
            a = d.xs(case, level="case")
            dx, dy = 100 * (a.oos_std / v.oos_std - 1), 100 * (a.oos_es / v.oos_es - 1)
            (xm, xl, xh), (ym, yl, yh) = med_iqr(dx), med_iqr(dy)
            ax.errorbar(xm, ym, xerr=[[xm - xl], [xh - xm]], yerr=[[ym - yl], [yh - ym]], fmt=markers[case],
                        color="0.15", mfc="white" if case.startswith("anchor") else "0.15", capsize=2, lw=0.8, label=case)
            xs.append(xm); ys.append(ym)
        ax.plot(xs, ys, "-", color="0.6", lw=0.8, zorder=0)
        ax.axhline(0, color="k", lw=0.5); ax.axvline(0, color="k", lw=0.5)
        ax.set(title=f"{GEN_LABEL[g]} — {side}", xlabel="P&L std vs variance hedge (%)", ylabel="ES97.5 vs variance hedge (%)")
axes[0, 0].legend(fontsize=7, ncol=2)
fig.suptitle("Same frontier, paired by seed, relative to the variance hedge", y=1.0)
fig.tight_layout(); fig.savefig(DR / "figures" / "f1b_frontier_paired.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- figure 2: delta profiles
scols = [c for c in prof.columns if c.startswith("s") and c[1:].replace(".", "").isdigit()]
svals = np.array([float(c[1:]) for c in scols])
fig, axes = plt.subplots(len(GENS), 2, figsize=(9, 3.0 * len(GENS)), squeeze=False)
styles = {"var": ("-", 2.0), "es": (":", 1.6), "anchor c=0.5": ("--", 1.0), "anchor c=1.0": ("-.", 1.0), "anchor c=2.0": ("-", 0.8)}
for i, g in enumerate(GENS):
    for jx, side in enumerate(("seller", "buyer")):
        ax = axes[i, jx]
        base = prof[(prof.generator == g) & (prof.side == side) & (prof.case == "var")].set_index("seed")[scols]
        for case, (ls, lw) in styles.items():
            if case == "var":
                continue
            d = prof[(prof.generator == g) & (prof.side == side) & (prof.case == case)].set_index("seed")[scols]
            if d.empty:
                continue
            gap = (d - base.loc[d.index]).to_numpy()  # paired by seed
            ax.plot(svals, np.median(gap, 0), ls, color="0.1", lw=lw, label=case)
        ax.axhline(0, color="0.4", lw=0.6); ax.axvline(100, color="0.6", lw=0.6)
        ax.set(title=f"{GEN_LABEL[g]} — {side}, mid-life", xlabel="S", ylabel="phi − phi_var")
axes[0, 0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(DR / "figures" / "f2_delta_profiles.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- figure 3: price by case and side
fig, axes = plt.subplots(1, len(GENS), figsize=(3.4 * len(GENS), 3.2), squeeze=False)
for i, g in enumerate(GENS):
    ax = axes[0, i]
    cs = [np.inf if c == "var" else 0.0 if c == "es" else float(c.split("=")[1]) for c in CASE_ORDER]
    xpos = np.arange(len(CASE_ORDER))
    for side, mk in (("seller", "o"), ("buyer", "s")):
        meds = [np.median(runs[(runs.generator == g) & (runs.side == side) & (runs.case == c)].price) for c in CASE_ORDER]
        ax.plot(xpos, meds, mk + "-", color="0.15", mfc="white" if side == "buyer" else "0.15", lw=0.8, label=side)
    ax.set_xticks(xpos); ax.set_xticklabels(["var", "c=3", "c=2", "c=1", "c=0.5", "c=0.25", "ES"], fontsize=7)
    ax.set(title=GEN_LABEL[g], ylabel="price at t=0")
axes[0, 0].legend(fontsize=7)
fig.suptitle("Price at t=0 along the anchor path: variance end is side-free, ES end splits by side", y=1.03)
fig.tight_layout(); fig.savefig(DR / "figures" / "f3_price_by_side.png", bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- earlier variance-calibration figure (from LOG CSVs)
mix = NB / "scratch_mixed_nodes.csv"
if mix.exists():
    m = pd.read_csv(mix)
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for nodes, mk in zip(["P (N)", "martingale (N)", "half P + half mart (N)"], "s^o"):
        g_ = m[m.nodes == nodes].groupby("sharpe").truth_target_ratio
        med, lo, hi = g_.median(), g_.quantile(.25), g_.quantile(.75)
        ax.errorbar(med.index, med, yerr=[med - lo, hi - med], fmt=mk + "-", color="0.15", capsize=2, lw=0.8, label=nodes)
    ax.set(yscale="log", xlabel="Sharpe ratio (mu - r)/sigma", ylabel="OOS local variance / exact LRM",
           title="Variance model (GBM, n = 25): evaluation nodes")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(DR / "figures" / "f0_variance_nodes.png"); plt.close(fig)
    num["mixed_nodes_max_ratio"] = float(m[m.nodes == "half P + half mart (N)"].groupby("sharpe").truth_target_ratio.median().max())
    num["p_nodes_ratio_sharpe25"] = float(m[(m.nodes == "P (N)") & (m.sharpe == 2.5)].truth_target_ratio.median())
    num["p_nodes_price_err_sharpe25"] = float(m[(m.nodes == "P (N)") & (m.sharpe == 2.5)].price_err.median())
lv = NB / "scratch_local_variance_oos.csv"
if lv.exists():
    l = pd.read_csv(lv)
    sel = l[(l.model == "later | hinge16 P-nodes") & (l.sharpe == 2.5)]
    num["p_nodes_moment_t"] = {"mean": float(sel.t_mean.median()), "orth": float(sel.t_orth.median())}

# ---------------------------------------------------------------- moneyness diagnostic (scratch_anchor_moneyness.py)
for g in ("V2", "V4"):
    f = NB / f"scratch_anchor_moneyness_{g}.csv"
    if not f.exists():
        continue
    mm = pd.read_csv(f)
    out = {}
    for (side, case, zone), d in mm.groupby(["side", "case", "zone"]):
        z = "itm" if zone.startswith("ITM") else "otm"
        out.setdefault(side, {}).setdefault(case, {})[z] = {"mean_gap": float(d.mean_gap.median()),
                                                             "share_moved": float((d.share_up + d.share_down).median()),
                                                             "c_star": float(d.c_star_median.median())}
    num.setdefault("moneyness", {})[g] = {"n_seeds": int(mm.seed.nunique()), **out}

# ---------------------------------------------------------------- disclosure
log = (NB / "LOG.md").read_text().splitlines()
spec_rows = [l for l in log if l.startswith("| 20")]
num["disclosure"] = {"log_rows": len(spec_rows), "test_set_evaluations": 0,
                     "git_commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                                  cwd=NB.parent).stdout.strip()}
json.dump(num, open(DR / "numbers.json", "w"), indent=1, default=float)
print("report built:", sorted(p.name for p in (DR / "figures").iterdir()))
