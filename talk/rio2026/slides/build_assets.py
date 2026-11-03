"""Build the slide figures, tables and number macros from the exploratory ladder CSVs.

    python3 build_assets.py [ladder_dir]

Reads  notebooks/ladder_2026-10-24/{V1,V2,V4}_{runs,delta_profile,diag}.csv and *_meta.json
Writes figures/*.pdf, tables/*.tex (bare tabular fragments) and numbers.tex (\\newcommand macros).

STATUS: the inputs are EXPLORATORY (notebooks/README.md, rule 1). Every figure carries an
"exploratory" stamp and the deck says so. When run_all.py produces results/, switch the
paths here to results/ and drop the stamp; no number in main.tex is typed by hand.
"""
import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LAD = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[2] / "notebooks" / "ladder_2026-10-24"
FIG, TAB = HERE / "figures", HERE / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)

GENS = ["V1", "V2", "V4"]
GEN_LABEL = {"V1": "V1  GBM, weekly", "V2": "V2  GBM, monthly", "V4": "V4  Merton jumps, monthly"}
SIDES = ["seller", "buyer"]
CASES = ["var", "anchor c=3.0", "anchor c=2.0", "anchor c=1.0", "anchor c=0.5", "anchor c=0.25", "es"]
STAMP = "exploratory run, 24 Oct 2026 - not pre-registered"

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "pdf.fonttype": 42})
# greyscale-readable: distinct markers + a monotone dark ramp, not colour alone
MARK = {"var": "s", "anchor c=3.0": "o", "anchor c=2.0": "o", "anchor c=1.0": "^",
        "anchor c=0.5": "D", "anchor c=0.25": "v", "es": "*"}
SHORT = {"var": "variance", "anchor c=3.0": "c=3", "anchor c=2.0": "c=2", "anchor c=1.0": "c=1",
         "anchor c=0.5": "c=0.5", "anchor c=0.25": "c=0.25", "es": "ES (c=0)"}

runs = {g: pd.read_csv(LAD / f"{g}_runs.csv") for g in GENS}
prof = {g: pd.read_csv(LAD / f"{g}_delta_profile.csv") for g in GENS}
meta = {g: json.load(open(LAD / f"{g}_meta.json")) for g in GENS}


def paired_rel(g, side, metric):
    """Per-seed % change of `metric` vs the variance hedge, per case -> DataFrame seeds x cases."""
    d = runs[g][runs[g].side == side].pivot(index="seed", columns="case", values=metric)
    return (d.div(d["var"], axis=0) - 1.0) * 100.0


def med_iqr(x):
    return float(np.median(x)), float(np.percentile(x, 25)), float(np.percentile(x, 75))


def stamp(fig):
    fig.text(0.995, 0.005, STAMP, ha="right", va="bottom", fontsize=6.5, color="0.45", style="italic")


# ---------------------------------------------------------------- frontier figures
def frontier(side, name):
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.3))
    for ax, g in zip(axs, GENS):
        es, sd = paired_rel(g, side, "oos_es"), paired_rel(g, side, "oos_std")
        pts = []
        for c in CASES:
            (mx, lx, hx), (my, ly, hy) = med_iqr(sd[c]), med_iqr(es[c])
            pts.append((mx, my))
            ax.errorbar(mx, my, xerr=[[mx - lx], [hx - mx]], yerr=[[my - ly], [hy - my]],
                        fmt=MARK[c], ms=9 if c == "es" else 6, color="k" if c in ("var", "es") else "0.35",
                        mfc="w" if c == "var" else None, ecolor="0.6", elinewidth=0.8, capsize=0)
        ax.plot(*zip(*pts), color="0.5", lw=0.8, zorder=0)
        for c in ("es", "anchor c=0.5", "var"):
            (mx, _, _), (my, _, _) = med_iqr(sd[c]), med_iqr(es[c])
            ax.annotate(SHORT[c], (mx, my), textcoords="offset points", xytext=(6, 5), fontsize=7)
        ax.axhline(0, color="0.6", lw=0.6)
        ax.axvline(0, color="0.6", lw=0.6)
        ax.set_title(GEN_LABEL[g], fontsize=9)
        ax.set_xlabel("change in P&L std vs variance hedge (%)")
    axs[0].set_ylabel("change in ES$_{97.5}$ of loss (%)")
    fig.suptitle(f"{side.capitalize()}: out-of-sample, paired by seed, median and IQR over 10 seeds", fontsize=9, y=1.0)
    fig.tight_layout()
    stamp(fig)
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


frontier("seller", "frontier-seller")
frontier("buyer", "frontier-buyer")

# ---------------------------------------------------------------- delta profile (seller)
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.2), sharey=False)
for ax, g in zip(axs, ["V2", "V4"]):
    p = prof[g][prof[g].side == "seller"]
    scols = [c for c in p.columns if c.startswith("s") and c[1:].isdigit()]
    S = np.array([int(c[1:]) for c in scols])
    base = p[p.case == "var"].set_index("seed")[scols]
    for c, ls in [("es", "-"), ("anchor c=0.25", "--"), ("anchor c=0.5", "-."), ("anchor c=1.0", ":")]:
        gap = p[p.case == c].set_index("seed")[scols] - base
        ax.plot(S, gap.median(), ls, color="k", lw=1.2 if c == "es" else 1.0, label=SHORT[c])
    ax.axvline(100, color="0.6", lw=0.6)
    ax.axhline(0, color="0.6", lw=0.6)
    ax.set_title(f"{GEN_LABEL[g]} - seller", fontsize=9)
    ax.set_xlabel("S (strike 100)")
axs[0].set_ylabel(r"$\varphi-\varphi_{\mathrm{var}}$  (median over seeds)")
axs[0].legend(fontsize=7, frameon=False)
fig.tight_layout()
stamp(fig)
fig.savefig(FIG / "delta-profile.pdf", bbox_inches="tight")
plt.close(fig)


# ---------------------------------------------------------------- tables
def pm(x, d=1):
    m, l, h = med_iqr(x)
    return f"${m:+.{d}f}$ [{l:+.{d}f}, {h:+.{d}f}]"


rows = []
for g in GENS:
    for side in SIDES:
        es, sd = paired_rel(g, side, "oos_es"), paired_rel(g, side, "oos_std")
        for c in ("es", "anchor c=0.5"):
            k = int((es[c] < 0).sum())
            rows.append(f"{g} & {side} & {SHORT[c]} & {pm(es[c])} & {pm(sd[c])} & {k}/{len(es)} \\\\")
    rows.append("\\midrule")
rows = rows[:-1]
(TAB / "summary-vs-var.tex").write_text(
    "\\begin{tabular}{@{}lllccc@{}}\n\\toprule\n"
    "Gen. & Side & Hedge & $\\Delta$ ES$_{97.5}$ (\\%) & $\\Delta$ std (\\%) & seeds ES$\\downarrow$\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# variance gate: price error vs exact discrete-time LRM (truth_var_price)
rows = []
for g in GENS:
    r = runs[g][(runs[g].side == "seller") & (runs[g].case == "var")]
    err = (r.price / r.truth_var_price - 1) * 100
    h0 = r.hedge0
    rows.append(f"{GEN_LABEL[g]} & {meta[g]['n_steps']} & {pm(err, 3)} & "
                f"{h0.median():.4f} & {r.truth_var_h0.median():.4f} \\\\")
(TAB / "gate.tex").write_text(
    "\\begin{tabular}{@{}lcccc@{}}\n\\toprule\n"
    "Generator & $n$ & price error vs exact LRM (\\%) & hedge$_0$ & exact hedge$_0$\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# generators / setup
rows = []
for g in GENS:
    m = meta[g]
    law = (f"GBM, $\\sigma={m['sigma']:.2f}$" if m["model"] == "GBM" else
           f"Merton: $\\sigma={m['sigma']:.2f}$, $\\lambda={m['lam']:.1f}$, $\\mu_J={m['mu_j']:.2f}$, $\\sigma_J={m['sigma_j']:.2f}$")
    rows.append(f"{g} & {law} & {m['n_steps']} \\\\")
(TAB / "setup.tex").write_text(
    "\\begin{tabular}{@{}llc@{}}\n\\toprule\nRung & Law of log-returns & dates $n$\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# prices by side (motivation only)
rows = []
for g in GENS:
    d = runs[g]
    pv = d[(d.side == "seller") & (d.case == "var")].set_index("seed").price
    ps = d[(d.side == "seller") & (d.case == "es")].set_index("seed").price
    pb = d[(d.side == "buyer") & (d.case == "es")].set_index("seed").price
    inside = int(((pb < pv) & (pv < ps)).sum())
    rows.append(f"{GEN_LABEL[g]} & {pv.median():.3f} & {ps.median():.3f} & {pb.median():.3f} & {inside}/{len(pv)} \\\\")
(TAB / "price-by-side.tex").write_text(
    "\\begin{tabular}{@{}lcccc@{}}\n\\toprule\n"
    "Generator & variance & ES seller & ES buyer & variance between (seeds)\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# KA / skew and c*
rows = []
for g in GENS:
    dg = pd.read_csv(LAD / f"{g}_diag.csv")
    sk = runs[g].dropna(subset=["local_err_skew"]).local_err_skew
    ck = {s: dg[(dg.side == s) & (dg.case != "var")].c_star_median.median() for s in SIDES}
    rows.append(f"{GEN_LABEL[g]} & {sk.median():.2f} & {ck['seller']:.2f} & {ck['buyer']:.2f} \\\\")
(TAB / "ka-cstar.tex").write_text(
    "\\begin{tabular}{@{}lccc@{}}\n\\toprule\n"
    "Generator & skew of local loss & $c^\\ast$ seller & $c^\\ast$ buyer\\\\\n\\midrule\n"
    + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

# ---------------------------------------------------------------- number macros
num = {"Seeds": len(runs["V2"].seed.unique()), "Alpha": meta["V2"]["alpha"], "Npaths": meta["V2"]["n_oos"],
       "Ntrain": meta["V2"]["n_train"]}
spell = {"V1": "Vone", "V2": "Vtwo", "V4": "Vfour"}
lines = ["% generated by build_assets.py - do not edit"]
for g in GENS:
    for side in SIDES:
        es, sd = paired_rel(g, side, "oos_es"), paired_rel(g, side, "oos_std")
        for c, tag in (("es", "Es"), ("anchor c=0.5", "Half")):
            lines.append(f"\\newcommand{{\\n{spell[g]}{side.capitalize()}{tag}ES}}{{{np.median(es[c]):+.1f}}}")
            lines.append(f"\\newcommand{{\\n{spell[g]}{side.capitalize()}{tag}Std}}{{{np.median(sd[c]):+.1f}}}")
# buyer: anchored vs *pure ES* (the dominance contrast), % change relative to the ES hedge
for g in GENS:
    d = runs[g][runs[g].side == "buyer"]
    for c, tag in (("anchor c=0.25", "Quarter"), ("anchor c=0.5", "Half")):
        for met, nm in (("oos_es", "ES"), ("oos_std", "Std")):
            piv = d.pivot(index="seed", columns="case", values=met)
            rel = (piv[c] / piv["es"] - 1) * 100
            lines.append(f"\\newcommand{{\\n{spell[g]}BuyerVsEs{tag}{nm}}}{{{np.median(rel):+.1f}}}")
for k, v in num.items():
    lines.append(f"\\newcommand{{\\n{k}}}{{{v}}}")
(HERE / "numbers.tex").write_text("\n".join(lines) + "\n")
print("built:", sorted(p.name for p in FIG.iterdir()), sorted(p.name for p in TAB.iterdir()))
