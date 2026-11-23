"""Build the slide figures, tables and number macros from the registered results.

    python3 build_assets.py

Reads (no number in main.tex is typed by hand):
  results/h1_evaluation.csv, h1_s2_control.csv, h1_frontier.csv, h1_gamma_hat.csv
  results/h1b_evaluation.csv, h1b_lambda_hat.csv, h1b_test_*.csv, h1_test_*.csv
  results/disclosure_counts.csv
  notebooks/scratch_pathwise_variance.csv, scratch_pathwise_es_V24.csv, scratch_pathwise_es_V1.csv
    (validation of the classical cases, research/validation-classical.md)
  notebooks/f1_{selected,verdict,frontier_B}.csv, f1_nig_*.csv, scratch_f1_rivals_VN_*.csv
    (EXPLORATORY, validation set B: anchor vs linear blend, research/f1-rivals-exploratory.md,
     research/f1-nig-exploratory.md; never test data)
Writes figures/*.pdf, tables/*.tex (bare tabular fragments) and numbers.tex (\\newcommand macros).
"""
import glob
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RES, NB = ROOT / "results", ROOT / "notebooks"
sys.path.insert(0, str(NB))
from select_gamma_hat import ratios  # noqa: E402

FIG, TAB = HERE / "figures", HERE / "tables"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "pdf.fonttype": 42})
CELLS = [("V2", "seller"), ("V2", "buyer"), ("V4", "seller"), ("V4", "buyer")]
GEN = {"V1": "GBM, weekly", "V2": "GBM, monthly", "V4": "Merton jumps, monthly"}
ACCENT, GREY, RIVAL = "#1f5fbf", "0.55", "#b5651d"
macros = {}


def mac(name, value):
    macros[name] = value


def f2(x):
    return f"{x:.2f}"


def pct(x, d=1):
    return f"{x:+.{d}f}"


load = lambda pat: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(pat)))])

# ------------------------------------------------------------------ validation, case 1
v1 = pd.read_csv(NB / "scratch_pathwise_variance.csv")
v1 = v1[v1.basis == "hinge16"].copy()
v1["std_ratio"] = v1.oos_std / v1.truth_oos_std
g1 = v1.groupby(["n", "mu"])[["price_err_pct", "hedge0_err", "truth_target_ratio", "t_mean", "std_ratio"]].median()
lines = [r"\begin{tabular}{lrrrrr}\toprule",
         r"$n$, $\mu$ & price vs exact (\%) & $\varphi_0$ error & local var / exact & moment RMS $t$ & OOS std / exact \\ \midrule"]
for (n, mu), r in g1.iterrows():
    lines.append(f"{n}, {mu:.2f}{' $(=r)$' if abs(mu - 0.05) < 1e-9 else ''} & {r.price_err_pct:+.3f} & "
                 f"{r.hedge0_err:.4f} & {r.truth_target_ratio:.3f} & {r.t_mean:.2f} & {r.std_ratio:.3f} \\\\")
lines += [r"\midrule threshold & $\pm0.2$ & $\pm0.002$ & $[0.98,1.05]$ & $\le 2$ & $\pm2\%$ \\", r"\bottomrule\end{tabular}"]
(TAB / "gate-var.tex").write_text("\n".join(lines) + "\n")
s12 = v1[v1.n == 12].groupby("seed").oos_std.median()
s52 = v1[v1.n == 52].groupby("seed").oos_std.median()
mac("nStdRatioRebal", f2(np.median(s12 / s52)))
mac("nStdRatioTheory", f2(np.sqrt(52 / 12)))
mac("nPriceErrMax", f"{g1.price_err_pct.abs().max():.2f}")

# ------------------------------------------------------------------ validation, case 2
e24 = pd.read_csv(NB / "scratch_pathwise_es_V24.csv")
e1 = pd.read_csv(NB / "scratch_pathwise_es_V1.csv")
ge = e24.groupby(["generator", "side"])
lines = [r"\begin{tabular}{llrrrr}\toprule",
         r"gen. & side & local ES: ES/var & local var: ES/var & price cond.\ RMS $t$ & seeds ES lower \\ \midrule"]
for gen, side in CELLS:
    x = e24[(e24.generator == gen) & (e24.side == side)]
    lines.append(f"{gen} & {side} & {x.local_es_ratio_mean.median():.3f} & {x.local_var_ratio_mean.median():.2f} & "
                 f"{x.t_mean_es.median():.2f} & {(x.local_es_ratio_mean < 1).sum()}/{len(x)} \\\\")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "gate-es.tex").write_text("\n".join(lines) + "\n")
mac("nEsSeedsMin", str(int(min((e24[(e24.generator == g) & (e24.side == sd)].local_es_ratio_mean < 1).sum()
                                 for g, sd in CELLS))))
for side, tag in (("seller", "Seller"), ("buyer", "Buyer")):
    a = e24[(e24.generator == "V2") & (e24.side == side)].hedge_mid_gap_rms.median()
    b = e1[e1.side == side].hedge_mid_gap_rms.median()
    mac(f"nGap{tag}Twelve", f"{a:.3f}")
    mac(f"nGap{tag}FiftyTwo", f"{b:.3f}")

# ------------------------------------------------------------------ H1, H1b
h1 = pd.read_csv(RES / "h1_evaluation.csv")
h1b = pd.read_csv(RES / "h1b_evaluation.csv")
s2 = pd.read_csv(RES / "h1_s2_control.csv")
dc = pd.read_csv(RES / "disclosure_counts.csv").set_index("scope")
fr = pd.read_csv(RES / "h1_frontier.csv")
mac("nSpecsHone", str(int(dc.loc["H1", "specifications_evaluated_on_test"])))
mac("nSpecsTotal", str(int(dc.loc["H1+H1b", "specifications_evaluated_on_test"])))
mac("nTestEvals", str(int(dc.loc["H1+H1b", "test_set_evaluations"])))
mac("nHoneHolds", str(int((h1.verdict == "H1 holds").sum())))
mac("nHonebHolds", str(int((h1b.verdict == "H1b holds").sum())))
mac("nResLo", f2(h1.R_ES_median.min()))
mac("nResHi", f2(h1.R_ES_median.max()))
mac("nRvLo", f2(h1.R_V_median.min()))
mac("nRvHi", f2(h1.R_V_median.max()))
mac("nRegRvLo", f2(h1b.R_V_reg_median.min()))
mac("nRegRvHi", f2(h1b.R_V_reg_median.max()))
mac("nSignP", f"{h1.sign_test_p.max():.3f}")
for side, tag in (("seller", "Seller"), ("buyer", "Buyer")):
    for gen, gt in (("V1", "One"), ("V2", "Two")):
        mac(f"nSep{gt}{tag}", f"{100 * s2[(s2.generator == gen) & (s2.side == side)].separation_median.iloc[0]:.2f}")

lines = [r"\begin{tabular}{llrcccl}\toprule",
         r"gen. & side & $\hat\gamma$ & $R_{ES}$ median [IQR] & $R_V$ median [IQR] & seeds ES$(\hat\gamma)<$ES$(\infty)$ & verdict \\ \midrule"]
for gen, side in CELLS:
    r = h1[(h1.generator == gen) & (h1.side == side)].iloc[0]
    lines.append(f"{gen} & {side} & {r.gamma_hat:g} & {r.R_ES_median:.2f} [{r.R_ES_q25:.2f}, {r.R_ES_q75:.2f}] & "
                 f"{r.R_V_median:.2f} [{r.R_V_q25:.2f}, {r.R_V_q75:.2f}] & {r.seeds_eshat_below_var}/{r.n_seeds} & "
                 f"{'holds' if r.verdict == 'H1 holds' else r.verdict} \\\\")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "h1.tex").write_text("\n".join(lines) + "\n")

# absolute changes vs the variance hedge at gamma = 0 and gamma_hat
lines = [r"\begin{tabular}{llrrrr}\toprule",
         r" & & \multicolumn{2}{c}{local ES vs variance hedge (\%)} & \multicolumn{2}{c}{local variance vs variance hedge (\%)} \\",
         r"gen. & side & pure ES & anchor at $\hat\gamma$ & pure ES & anchor at $\hat\gamma$ \\ \midrule"]
for gen, side in CELLS:
    x = fr[(fr.generator == gen) & (fr.side == side)].set_index("gamma")
    gh = h1[(h1.generator == gen) & (h1.side == side)].gamma_hat.iloc[0]
    b = x.loc[np.inf]
    rel = lambda k, c: 100 * (x.loc[k, c + "_median"] / b[c + "_median"] - 1)
    lines.append(f"{gen} & {side} & {pct(rel(0.0, 'local_es_mean'))} & {pct(rel(gh, 'local_es_mean'))} & "
                 f"{pct(rel(0.0, 'local_var_mean'), 0)} & {pct(rel(gh, 'local_var_mean'), 0)} \\\\")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "abs-change.tex").write_text("\n".join(lines) + "\n")
gg = []
for sd in ("seller", "buyer"):
    y = fr[(fr.generator == "V2") & (fr.side == sd)].set_index("gamma")
    gg.append(-100 * (y.loc[0.0, "local_es_mean_median"] / y.loc[np.inf, "local_es_mean_median"] - 1))
mac("nGbmGainLo", f"{min(gg):.1f}")
mac("nGbmGainHi", f"{max(gg):.1f}")
x = fr[(fr.generator == "V4") & (fr.side == "buyer")].set_index("gamma")
gh = h1[(h1.generator == "V4") & (h1.side == "buyer")].gamma_hat.iloc[0]
b = x.loc[np.inf]
mac("nVfourBuyerEsES", f"{-100 * (x.loc[0.0, 'local_es_mean_median'] / b.local_es_mean_median - 1):.0f}")
mac("nVfourBuyerEsVar", f"{100 * (x.loc[0.0, 'local_var_mean_median'] / b.local_var_mean_median - 1):.0f}")
mac("nVfourBuyerAnES", f"{-100 * (x.loc[gh, 'local_es_mean_median'] / b.local_es_mean_median - 1):.0f}")
mac("nVfourBuyerAnVar", f"{100 * (x.loc[gh, 'local_var_mean_median'] / b.local_var_mean_median - 1):.0f}")
y = fr[(fr.generator == "V4") & (fr.side == "seller")].set_index("gamma")
mac("nVfourSellerEsES", f"{-100 * (y.loc[0.0, 'local_es_mean_median'] / y.loc[np.inf, 'local_es_mean_median'] - 1):.1f}")
# terminal-P&L ratios at gamma_hat (Merton; ratios of test medians), review F3
tres, trv = [], []
for side in ("seller", "buyer"):
    z = fr[(fr.generator == "V4") & (fr.side == side)].set_index("gamma")
    g_ = h1[(h1.generator == "V4") & (h1.side == side)].gamma_hat.iloc[0]
    ev, e0, eg = (z.loc[k, "term_es_median"] for k in (np.inf, 0.0, g_))
    sv, s0, sg = (z.loc[k, "term_std_median"] ** 2 for k in (np.inf, 0.0, g_))
    tres.append((ev - eg) / (ev - e0))
    trv.append((sg - sv) / (s0 - sv))
mac("nTermResLo", f2(min(tres)))
mac("nTermResHi", f2(max(tres)))
mac("nTermRvLo", f2(min(trv)))
mac("nTermRvHi", f2(max(trv)))
# practical impact: ES hedge (gamma = 0) vs variance hedge (gamma = inf), test medians, absolute values
NAMEW = {"V2": "GBM", "V4": "Merton jumps"}
lines = [r"\begin{tabular}{ll cc cc cc}\toprule",
         r" & & \multicolumn{2}{c}{initial hedge (shares)} & \multicolumn{2}{c}{P\&L std at maturity} & \multicolumn{2}{c}{P\&L ES 97.5\% at maturity} \\",
         r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}",
         r"world & side & variance & ES & variance & ES & variance & ES \\ \midrule"]
for gen, side in [("V2", "seller"), ("V2", "buyer"), ("V4", "seller"), ("V4", "buyer")]:
    x = fr[(fr.generator == gen) & (fr.side == side)].set_index("gamma")
    v, e = x.loc[np.inf], x.loc[0.0]
    if gen == "V4" and side == "seller":
        lines.append(r"\addlinespace")
    lines.append(f"{NAMEW[gen]} & {side} & {v.hedge0_median:.2f} & {e.hedge0_median:.2f} & {v.term_std_median:.2f} & "
                 f"{e.term_std_median:.2f} & {v.term_es_median:.2f} & {e.term_es_median:.2f} \\\\")
    tag = ("Gbm" if gen == "V2" else "Mer") + ("Sel" if side == "seller" else "Buy")
    mac(f"nPrac{tag}EsChg", f"{100 * (e.term_es_median / v.term_es_median - 1):+.0f}".replace("-", "$-$"))
    mac(f"nPrac{tag}StdChg", f"{100 * (e.term_std_median / v.term_std_median - 1):+.0f}")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "practice.tex").write_text("\n".join(lines) + "\n")
# Merton-only version for the main frame (header = first 4 lines, then the two Merton rows)
mer = [l for l in lines[4:] if l.startswith("Merton")]
(TAB / "practice-mer.tex").write_text("\n".join(lines[:4] + mer + [r"\bottomrule\end{tabular}"]) + "\n")
# slim version for the main frame (23 Nov): one cell per quantity, variance hedge -> ES hedge, change in bold
slim = [r"\begin{tabular}{l ccc}\toprule",
        r" & shares held on day one & P\&L std at maturity & P\&L ES 97.5\% at maturity \\ \midrule"]
for side in ("seller", "buyer"):
    x = fr[(fr.generator == "V4") & (fr.side == side)].set_index("gamma")
    v, e = x.loc[np.inf], x.loc[0.0]
    ds = f"{100 * (e.term_std_median / v.term_std_median - 1):+.0f}".replace("-", "$-$")
    de = f"{100 * (e.term_es_median / v.term_es_median - 1):+.0f}".replace("-", "$-$")
    slim.append(f"option {side} & {v.hedge0_median:.2f} $\\to$ {e.hedge0_median:.2f} & "
                f"{v.term_std_median:.2f} $\\to$ {e.term_std_median:.2f}\\ \\ \\textbf{{{ds}\\%}} & "
                f"{v.term_es_median:.2f} $\\to$ {e.term_es_median:.2f}\\ \\ \\textbf{{{de}\\%}} \\\\")
slim.append(r"\bottomrule\end{tabular}")
(TAB / "practice-mer-slim.tex").write_text("\n".join(slim) + "\n")
gbm_es = []
for side in ("seller", "buyer"):
    x = fr[(fr.generator == "V2") & (fr.side == side)].set_index("gamma")
    gbm_es.append(abs(100 * (x.loc[0.0, "term_es_median"] / x.loc[np.inf, "term_es_median"] - 1)))
mac("nGbmTermEsMax", f"{max(gbm_es):.1f}")
for gen, tag in (("V2", "Gbm"), ("V4", "Mer")):
    mac(f"nPremium{tag}", f"{fr[(fr.generator == gen)].set_index('gamma').loc[np.inf, 'price_median'].iloc[0]:.1f}")

# prices: one variance price, ES price per side (test medians); motivation only (charter §1)
lines = [r"\begin{tabular}{lccc}\toprule",
         r"world & variance price (both sides) & ES price, seller & ES price, buyer \\ \midrule"]
for gen in ("V2", "V4"):
    x = fr[fr.generator == gen]
    pv = x[x.gamma == np.inf].price_median.iloc[0]
    ps = x[(x.gamma == 0.0) & (x.side == "seller")].price_median.iloc[0]
    pb = x[(x.gamma == 0.0) & (x.side == "buyer")].price_median.iloc[0]
    lines.append(f"{NAMEW[gen]} & {pv:.2f} & {ps:.2f} & {pb:.2f} \\\\")
    tag = "Gbm" if gen == "V2" else "Mer"
    mac(f"nPrice{tag}Var", f"{pv:.2f}")
    mac(f"nPrice{tag}Sel", f"{ps:.2f}")
    mac(f"nPrice{tag}Buy", f"{pb:.2f}")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "prices.tex").write_text("\n".join(lines) + "\n")
(TAB / "prices-mer.tex").write_text("\n".join(lines[:2] + [l for l in lines[2:] if l.startswith("Merton")]
                                               + [r"\bottomrule\end{tabular}"]) + "\n")

# one hedge for both: variance / pure ES / anchor at gamma_hat, terminal P&L, test medians (Merton)
lines = [r"\begin{tabular}{ll ccc}\toprule",
         r" & & variance hedge & pure ES hedge & anchored, $\hat\gamma$ \\ \midrule"]
for side in ("seller", "buyer"):
    x = fr[(fr.generator == "V4") & (fr.side == side)].set_index("gamma")
    gh = h1[(h1.generator == "V4") & (h1.side == side)].gamma_hat.iloc[0]
    cols = [np.inf, 0.0, gh]
    lines.append(f"{side} & P\\&L std & " + " & ".join(f"{x.loc[c, 'term_std_median']:.2f}" for c in cols) + r" \\")
    lines.append(f" & P\\&L ES 97.5\\% & " + " & ".join(f"{x.loc[c, 'term_es_median']:.2f}" for c in cols) + r" \\")
    lines.append(f" & initial hedge & " + " & ".join(f"{x.loc[c, 'hedge0_median']:.2f}" for c in cols) + r" \\")
    if side == "seller":
        lines.append(r"\addlinespace")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "onehedge.tex").write_text("\n".join(lines) + "\n")
x = fr[(fr.generator == "V2") & (fr.side == "seller")].set_index("gamma")
gh = h1[(h1.generator == "V2") & (h1.side == "seller")].gamma_hat.iloc[0]
mac("nGsTermEsVar", f2(x.loc[np.inf, "term_es_median"]))
mac("nGsTermEsEs", f2(x.loc[0.0, "term_es_median"]))
mac("nGsTermEsAn", f2(x.loc[gh, "term_es_median"]))
mac("nGsTermStdVar", f2(x.loc[np.inf, "term_std_median"]))
mac("nGsTermStdAn", f2(x.loc[gh, "term_std_median"]))

# greeks (exploratory, training paths only; notebooks/greeks_summary.csv from summarise_greeks.py)
gs = pd.read_csv(NB / "greeks_summary.csv")
rowsdef = [("initial hedge $\\varphi_0$", "delta0", 2), ("$\\Gamma$ away from the strike$^{a}$", None, 3),
           ("$\\Gamma$ at the strike, 1 month left", "gamma_late", 3), ("vega of the price", "vega", 1),
           ("vega spread across seeds (IQR)", "vega_iqr", 2)]
lines = [r"\begin{tabular}{l ccc ccc}\toprule",
         r" & \multicolumn{3}{c}{seller} & \multicolumn{3}{c}{buyer} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
         r" & variance & ES & anchor & variance & ES & anchor \\ \midrule"]
def gv(side, case, key):
    r = gs[(gs.generator == "V4") & (gs.side == side) & (gs.case == case)].iloc[0]
    if key is None:  # seller: OTM gamma; buyer: ITM gamma
        return r["gamma_otm_med"] if side == "seller" else r["gamma_itm_med"]
    if key == "vega_iqr":
        return r["vega_q75"] - r["vega_q25"]
    return r[key + "_med"]
for lab, key, dec in rowsdef:
    vals = [gv(sd, c, key) for sd in ("seller", "buyer") for c in ("variance", "ES", "anchor")]
    lines.append(lab + " & " + " & ".join(f"{v:.{dec}f}" for v in vals) + r" \\")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "greeks.tex").write_text("\n".join(lines) + "\n")
r2 = gs[(gs.generator == "V2") & (gs.side == "buyer")].set_index("case")
mac("nGkGbmBuyVegaIqrEs", f2(r2.loc["ES", "vega_q75"] - r2.loc["ES", "vega_q25"]))
mac("nGkGbmBuyVegaIqrVar", f2(r2.loc["variance", "vega_q75"] - r2.loc["variance", "vega_q25"]))
mac("nGkGbmBuyVegaIqrAn", f2(r2.loc["anchor", "vega_q75"] - r2.loc["anchor", "vega_q25"]))
def g4(side, case, col):
    return gs[(gs.generator == "V4") & (gs.side == side) & (gs.case == case)].iloc[0][col]
mac("nGkSelDzVar", f2(g4("seller", "variance", "delta0_med")))
mac("nGkSelDzEs", f2(g4("seller", "ES", "delta0_med")))
mac("nGkSelDzAn", f2(g4("seller", "anchor", "delta0_med")))
mac("nGkBuyDzEs", f2(g4("buyer", "ES", "delta0_med")))
mac("nGkBuyLateEs", f"{g4('buyer', 'ES', 'gamma_late_med'):.3f}")
mac("nGkBuyLateAn", f"{g4('buyer', 'anchor', 'gamma_late_med'):.3f}")
mac("nGkBuyLateVar", f"{g4('buyer', 'variance', 'gamma_late_med'):.3f}")
mac("nGkBuyVegaPct", f"{100 * (g4('buyer', 'ES', 'vega_med') / g4('buyer', 'variance', 'vega_med') - 1):.0f}")
mac("nGkSelVegaPct", f"{-100 * (g4('seller', 'ES', 'vega_med') / g4('seller', 'variance', 'vega_med') - 1):.0f}")
mac("nGkGbmVegaRatio", f"{(r2.loc['ES', 'vega_q75'] - r2.loc['ES', 'vega_q25']) / (r2.loc['variance', 'vega_q75'] - r2.loc['variance', 'vega_q25']):.0f}")

# mid-life slope (flattening): pure ES vs variance, V4
for side, tag in (("seller", "Seller"), ("buyer", "Buyer")):
    y = fr[(fr.generator == "V4") & (fr.side == side)].set_index("gamma")
    mac(f"nSlope{tag}Es", f"{y.loc[0.0, 'mid_slope_median']:.3f}")
mac("nSlopeVar", f"{fr[(fr.generator == 'V4')].set_index('gamma').loc[np.inf, 'mid_slope_median'].iloc[0]:.3f}")

lines = [r"\begin{tabular}{llrcccl}\toprule",
         r"gen. & side & $\hat\lambda$ & rival $R_{ES}$ / $R_V$ & score anchor $-$ rival, median [IQR] & seeds anchor ahead & verdict \\ \midrule"]
for gen, side in CELLS:
    r = h1b[(h1b.generator == gen) & (h1b.side == side)].iloc[0]
    lines.append(f"{gen} & {side} & {r.lambda_hat:g} & {r.R_ES_reg_median:.2f} / {r.R_V_reg_median:.2f} & "
                 f"{r.D_median:+.2f} [{r.D_q25:+.2f}, {r.D_q75:+.2f}] & {r.seeds_D_positive}/{r.n_seeds} & "
                 f"{'holds' if r.verdict == 'H1b holds' else 'falsified'} \\\\")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "h1b.tex").write_text("\n".join(lines) + "\n")

# ------------------------------------------------------------------ frontier figure (test set)
ta = load(RES / "h1_test_V[24]_s*.csv")
tb = load(RES / "h1b_test_V*_s*.csv")
ra = ratios(ta).groupby(["generator", "side", "gamma"])[["R_ES", "R_V"]].median().reset_index()
rb = ratios(tb).groupby(["generator", "side", "gamma"])[["R_ES", "R_V"]].median().reset_index()
lh = pd.read_csv(RES / "h1b_lambda_hat.csv")
NAME = {"V2": "GBM, monthly", "V4": "Merton jumps, monthly"}
XL, YL = "variance cost still paid  $R_V$", "tail gain kept  $R_{ES}$"


def frame_ax(ax, xmax=1.12, ymin=-0.08, ymax=1.4):
    ax.add_patch(plt.Rectangle((0, 0.5), 0.5, ymax - 0.5, color="0.92", zorder=0, lw=0))
    ax.plot([0, 1], [0, 1], ls="--", lw=0.8, color="0.6", zorder=1)
    ax.axhline(0, color="0.8", lw=0.6, zorder=0)
    ax.axhline(1, color="0.6", lw=0.7, ls=":", zorder=1)
    ax.text(xmax - 0.02, 1.02, "pure ES", ha="right", va="bottom", fontsize=6, color="0.5")
    ax.set_xlim(-0.03, xmax)
    ax.set_ylim(ymin, ymax)


def anchored(gen, side):
    return ra[(ra.generator == gen) & (ra.side == side) & np.isfinite(ra.gamma)].sort_values("gamma")


def rival(gen, side):
    return rb[(rb.generator == gen) & (rb.side == side) & np.isfinite(rb.gamma)].sort_values("gamma")


def ghat(gen, side):
    return h1[(h1.generator == gen) & (h1.side == side)].gamma_hat.iloc[0]


# (a) one cell, annotated: how to read the frontier
gen, side = "V4", "buyer"
a = anchored(gen, side)
fig, ax = plt.subplots(figsize=(5.6, 3.5))
frame_ax(ax)
ax.plot(a.R_V, a.R_ES, "-", color=GREY, lw=1.6, marker="o", ms=4, zorder=3)
for g, x, y in zip(a.gamma, a.R_V, a.R_ES):
    if g not in (0.0, ghat(gen, side)) and g in (0.03, 0.1, 0.5):
        ax.annotate(rf"$\gamma$={g:g}", (x, y), xytext=(6, -10), textcoords="offset points", fontsize=7, color="0.35")
p = a[a.gamma == ghat(gen, side)].iloc[0]
ax.plot(p.R_V, p.R_ES, "o", color=ACCENT, ms=9, zorder=4)
ax.annotate(rf"$\hat\gamma$={ghat(gen, side):g} (chosen on validation)", (p.R_V, p.R_ES), xytext=(10, -16),
            textcoords="offset points", ha="left", color=ACCENT, fontsize=8)
ax.annotate("pure ES ($\\gamma=0$)", (1, 1), xytext=(1.0, 1.22), ha="center", fontsize=8,
            arrowprops=dict(arrowstyle="->", color="0.4", lw=0.8))
ax.annotate("variance hedge ($\\gamma\\to\\infty$)", (0, 0), xytext=(0.18, -0.03), fontsize=8, va="center",
            arrowprops=dict(arrowstyle="->", color="0.4", lw=0.8))
ax.text(0.02, 1.33, "target (H1): keep at least half of the tail gain\nfor at most half of the variance cost",
        fontsize=7.5, va="top", color="0.25")
ax.text(0.62, 0.42, "diagonal: gain and cost\nshrink in the same proportion", fontsize=7, color="0.5", rotation=0)
ax.set_xlabel(XL)
ax.set_ylabel(YL)
ax.set_title(f"{NAME[gen]}, {side}", fontsize=9)
fig.tight_layout()
fig.savefig(FIG / "frontier-read.pdf")
plt.close(fig)

# (b) four cells, anchored only
fig, axes = plt.subplots(1, 4, figsize=(10.0, 3.0), sharey=True)
for ax, (gen, side) in zip(axes, CELLS):
    frame_ax(ax)
    a = anchored(gen, side)
    ax.plot(a.R_V, a.R_ES, "-", color=GREY, lw=1.4, marker="o", ms=3, zorder=3)
    p = a[a.gamma == ghat(gen, side)].iloc[0]
    ax.plot(p.R_V, p.R_ES, "o", color=ACCENT, ms=7, zorder=4)
    ax.annotate(rf"$\hat\gamma$={ghat(gen, side):g}", (p.R_V, p.R_ES), xytext=(0, 9), textcoords="offset points",
                ha="center", color=ACCENT, fontsize=8)
    ok = h1[(h1.generator == gen) & (h1.side == side)].verdict.iloc[0] == "H1 holds"
    ax.set_title(f"{NAME[gen]}\n{side}: H1 {'holds' if ok else 'fails'}", fontsize=8.5)
    ax.set_xlabel(XL, fontsize=8)
axes[0].set_ylabel(YL)
fig.text(0.995, 0.005, "test set, 10 seeds, medians; pure ES at (1, 1), variance hedge at (0, 0); shaded: H1 target; "
         "above the dotted line: lower out-of-sample ES than pure ES itself",
         ha="right", va="bottom", fontsize=6.5, color="0.4")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "frontier-test.pdf")
plt.close(fig)

# (c) steelman: anchored vs regularised ES
fig, axes = plt.subplots(1, 4, figsize=(10.0, 3.0), sharey=True)
for ax, (gen, side) in zip(axes, CELLS):
    frame_ax(ax, xmax=1.45, ymin=-0.45, ymax=1.75)
    a, b = anchored(gen, side), rival(gen, side)
    ax.plot(b.R_V, b.R_ES, "-", color=RIVAL, lw=1.2, marker="s", ms=2.5, label="ES + slope penalty ($\\lambda$)", zorder=2)
    ax.plot(a.R_V, a.R_ES, "-", color=GREY, lw=1.4, marker="o", ms=3, label="ES + anchor ($\\gamma$)", zorder=3)
    p = a[a.gamma == ghat(gen, side)].iloc[0]
    ax.plot(p.R_V, p.R_ES, "o", color=ACCENT, ms=7, zorder=4, label="$\\hat\\gamma$ (chosen on validation)")
    lam = lh[(lh.generator == gen) & (lh.side == side)].gamma_hat.iloc[0]
    q = b[b.gamma == lam].iloc[0]
    ax.plot(q.R_V, q.R_ES, "s", color=RIVAL, ms=6, mfc="white", mew=1.5, zorder=4,
            label="$\\hat\\lambda$ (chosen on validation)")
    wins = h1b[(h1b.generator == gen) & (h1b.side == side)].verdict.iloc[0] == "H1b holds"
    ax.set_title(f"{NAME[gen]}\n{side}: anchor {'better' if wins else 'not better'}", fontsize=8.5)
    ax.set_xlabel(XL, fontsize=8)
axes[0].set_ylabel(YL)
axes[0].legend(loc="lower left", fontsize=6.3, frameon=True, framealpha=0.9)
fig.text(0.995, 0.005, "test set, 10 seeds, medians; for larger λ the rival leaves the window (its hedge tends to a straight line)",
         ha="right", va="bottom", fontsize=6.5, color="0.4")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "frontier-steelman.pdf")
plt.close(fig)


# (d) EXPLORATORY: anchor vs a linear blend of the two hedges, validation set B (never test)
BLEND = "#8e2c2c"
bf = pd.concat([pd.read_csv(NB / "f1_frontier_B.csv"), pd.read_csv(NB / "f1_nig_frontier_B.csv")])
bs = pd.concat([pd.read_csv(NB / "f1_selected.csv"), pd.read_csv(NB / "f1_nig_selected.csv")])
bv = pd.concat([pd.read_csv(NB / "f1_verdict.csv"), pd.read_csv(NB / "f1_nig_verdict.csv")])
bv = bv[bv.rival == "mix"]
NAMEB = {"V2": "GBM", "V4": "Merton jumps", "VN": "NIG (exploratory)"}


def blend_panel(ax, gen, side):
    frame_ax(ax, xmax=1.12, ymin=-0.08, ymax=1.4)
    for case, col, mk, lab in (("mix", BLEND, "s", "blend $w$"), ("anchor", GREY, "o", "anchor $\\gamma$")):
        z = bf[(bf.generator == gen) & (bf.side == side) & (bf.case == case)].sort_values("R_V")
        ax.plot(np.r_[0, z.R_V, 1], np.r_[0, z.R_ES, 1], "-", color=col, lw=1.3, marker=mk, ms=2.8, zorder=3, label=lab)
        k = bs[(bs.generator == gen) & (bs.side == side) & (bs.case == case)].gamma.iloc[0]
        p = z[np.isclose(z.gamma, k)].iloc[0]
        ax.plot(p.R_V, p.R_ES, mk, color=ACCENT if case == "anchor" else BLEND, ms=6.5, zorder=4,
                mfc=ACCENT if case == "anchor" else "white", mew=1.4)
    r = bv[(bv.generator == gen) & (bv.side == side)].iloc[0]
    word = {"beats": "anchor better", "loses": "blend better", "tie": "tie"}[r.verdict]
    ax.set_title(f"{NAMEB[gen]}, {side}\n{word} ({r.anchor_wins}/{r.n} seeds)", fontsize=8.2)
    ax.set_xlabel(XL, fontsize=7.5)


for tag, cells, shape, size in (("frontier-blend", CELLS, (1, 4), (10.0, 3.0)),
                                ("frontier-blend-nig", CELLS + [("VN", "seller"), ("VN", "buyer")], (2, 3), (10.0, 5.4))):
    fig, axes = plt.subplots(*shape, figsize=size, sharey=True)
    for ax, (gen, side) in zip(axes.flat, cells):
        blend_panel(ax, gen, side)
    for ax in (axes.flat[0], axes.flat[3]) if shape == (2, 3) else (axes.flat[0],):
        ax.set_ylabel(YL)
    axes.flat[0].legend(loc="lower right", fontsize=6.3, frameon=True, framealpha=0.9)
    fig.text(0.995, 0.005, "EXPLORATORY: validation set B (not test), 10 seeds, medians; parameter of each method chosen on "
             "validation set A; blend = variance hedge + w (ES hedge - variance hedge) at every date",
             ha="right", va="bottom", fontsize=6.3, color="0.4")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / f"{tag}.pdf")
    plt.close(fig)

four = bv[bv.generator.isin(["V2", "V4"])]
mac("nBlendBeats", str(int((four.verdict == "beats").sum())))
mac("nBlendCells", str(len(four)))
cell = lambda g, sd: bv[(bv.generator == g) & (bv.side == sd)].iloc[0]
mac("nBlendMerSelWins", str(int(cell("V4", "seller").anchor_wins)))
mac("nBlendMerBuyWins", str(int(cell("V4", "buyer").anchor_wins)))
mac("nBlendMerBuyDiff", f2(cell("V4", "buyer").median_anchor - cell("V4", "buyer").median_rival))
mac("nBlendNigBuyWins", str(int(cell("VN", "buyer").anchor_wins)))
mac("nBlendNigSelWins", str(int(cell("VN", "seller").anchor_wins)))
mac("nBlendW", f"{bs[bs.case == 'mix'].gamma.median():g}")
rawn = load(NB / "scratch_f1_rivals_VN_s*.csv")
rawn = rawn[rawn.eval_offset == 6000]
ng = []
for sd in ("seller", "buyer"):
    m_ = rawn[rawn.side == sd].groupby("case").local_es_mean.median()
    ng.append(100 * (m_["variance"] - m_["pure_es"]) / m_["variance"])
mac("nNigGainLo", f"{min(ng):.1f}")
mac("nNigGainHi", f"{max(ng):.1f}")

# NIG (EXPLORATORY, validation set B): hedges side by side incl. the blend, medians over 10 seeds
nselB = pd.read_csv(NB / "f1_nig_selected.csv")
rn = rawn.copy()
lines = [r"\begin{tabular}{ll cccc}\toprule",
         r" & & variance hedge & pure ES hedge & anchored, $\gamma$ & blend, $w$ \\ \midrule"]
for side in ("seller", "buyer"):
    z = rn[rn.side == side]
    pick = {"variance": (z.case == "variance"), "pure_es": (z.case == "pure_es")}
    for c in ("anchor", "mix"):
        g_ = nselB[(nselB.side == side) & (nselB.case == c)].gamma.iloc[0]
        pick[c] = (z.case == c) & np.isclose(z.gamma, g_)
        mac(f"nNig{side.capitalize()}{'An' if c == 'anchor' else 'Mix'}Par", f"{g_:g}")
    med = {k: z[v].median(numeric_only=True) for k, v in pick.items()}
    cols = ("variance", "pure_es", "anchor", "mix")
    rows_ = [("local ES 97.5\\% (mean over dates)", "local_es_mean", 3), ("local variance (mean over dates)", "local_var_mean", 3),
             ("P\\&L ES 97.5\\% at maturity", "term_es", 2), ("P\\&L std at maturity", "term_std", 2),
             ("initial hedge", "hedge0", 2), ("price", "price", 2)]
    for i, (lab, key, dec) in enumerate(rows_):
        lines.append((side if i == 0 else "") + f" & {lab} & " + " & ".join(f"{med[c][key]:.{dec}f}" for c in cols) + r" \\")
    if side == "seller":
        lines.append(r"\addlinespace")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "nig-onehedge.tex").write_text("\n".join(lines) + "\n")

# Capital view (EXPLORATORY, validation set B): terminal P&L ES 97.5% (capital) and std vs the variance hedge,
# per-seed paired % change, medians over 10 seeds; parameters chosen on validation set A
rawb = pd.concat([load(NB / "scratch_f1_rivals_V[24]_s*.csv"), load(NB / "scratch_f1_rivals_VN_s*.csv")])
rawb = rawb[rawb.eval_offset == 6000]
selb = pd.concat([pd.read_csv(NB / "f1_selected.csv"), pd.read_csv(NB / "f1_nig_selected.csv")])
lines = [r"\begin{tabular}{l rrr rrr rrr rrr}\toprule",
         r" & \multicolumn{3}{c}{variance hedge (desk)} & \multicolumn{3}{c}{pure ES hedge} & \multicolumn{3}{c}{anchored} & \multicolumn{3}{c}{blend} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(lr){8-10}\cmidrule(lr){11-13}",
         r" & capital & std & $\varphi_0$ & capital & std & $\varphi_0$ & capital & std & $\varphi_0$ & capital & std & $\varphi_0$ \\ \midrule"]
capd = {}
for gen, side in (("V4", "seller"), ("V4", "buyer"), ("V2", "seller"), ("V2", "buyer"), ("VN", "seller"), ("VN", "buyer")):
    z = rawb[(rawb.generator == gen) & (rawb.side == side)]
    per = {"var": z[z.case == "variance"].set_index("seed"), "es": z[z.case == "pure_es"].set_index("seed")}
    for c in ("anchor", "mix"):
        g_ = selb[(selb.generator == gen) & (selb.side == side) & (selb.case == c)].gamma.iloc[0]
        per[c] = z[(z.case == c) & np.isclose(z.gamma, g_)].set_index("seed")
    cells = [f2(per["var"].term_es.median()), f2(per["var"].term_std.median()), f2(per["var"].hedge0.median())]
    for c in ("es", "anchor", "mix"):
        dc = (100 * (per[c].term_es / per["var"].term_es - 1)).median()
        ds = (100 * (per[c].term_std / per["var"].term_std - 1)).median()
        sv = (per["var"].term_es - per[c].term_es).median()
        capd[(gen, side, c)] = (dc, ds, sv)
        cells += [f"{dc:+.1f}\\%".replace("-", "$-$"), f"{ds:+.1f}\\%".replace("-", "$-$"), f2(per[c].hedge0.median())]
    lab = {"V4": "Merton", "V2": "GBM", "VN": "NIG$^{*}$"}[gen] + f" {side}"
    lines.append(lab + " & " + " & ".join(cells) + r" \\")
    if (gen, side) in (("V4", "buyer"), ("V2", "buyer")):
        lines.append(r"\addlinespace")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "capital.tex").write_text("\n".join(lines) + "\n")
# anchor minus blend at maturity, paired by seed, in points of the variance hedge's capital / std (review M1)
lines = [r"\begin{tabular}{l rcc rc}\toprule",
         r" & \multicolumn{3}{c}{capital, anchor $-$ blend (points)} & \multicolumn{2}{c}{std, anchor $-$ blend (points)} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-6}",
         r" & median & IQR & seeds anchor lower & median & seeds anchor lower \\ \midrule"]
nb_buy, nb_sel = 0, 0
sg = lambda x: f"{x:+.1f}".replace("-", "$-$")
for gen, side in (("V4", "seller"), ("V2", "seller"), ("VN", "seller"), ("V4", "buyer"), ("V2", "buyer"), ("VN", "buyer")):
    z = rawb[(rawb.generator == gen) & (rawb.side == side)]
    v_ = z[z.case == "variance"].set_index("seed")
    pr = {}
    for c in ("anchor", "mix"):
        g_ = selb[(selb.generator == gen) & (selb.side == side) & (selb.case == c)].gamma.iloc[0]
        pr[c] = z[(z.case == c) & np.isclose(z.gamma, g_)].set_index("seed")
    dc = 100 * (pr["anchor"].term_es - pr["mix"].term_es) / v_.term_es
    ds = 100 * (pr["anchor"].term_std - pr["mix"].term_std) / v_.term_std
    n_c, n_s = int((dc < 0).sum()), int((ds < 0).sum())
    if side == "buyer" and n_c <= 1:
        nb_buy += 1
    if side == "seller" and n_c >= 9:
        nb_sel += 1
    lab = {"V4": "Merton", "V2": "GBM", "VN": "NIG$^{*}$"}[gen] + f" {side}"
    lines.append(f"{lab} & {sg(dc.median())} & [{sg(dc.quantile(.25))}, {sg(dc.quantile(.75))}] & {n_c}/{len(dc)} & {sg(ds.median())} & {n_s}/{len(ds)} \\\\")
    if (gen, side) == ("VN", "seller"):
        lines.append(r"\addlinespace")
lines.append(r"\bottomrule\end{tabular}")
(TAB / "capital-diff.tex").write_text("\n".join(lines) + "\n")
mac("nCapBlendBuyerCells", str(nb_buy))
mac("nCapAnchorSellerCells", str(nb_sel))
mac("nExplSpecs", str(int(pd.read_csv(NB / "exploratory_counts.csv").specifications.sum())))

for (gen, side, c), (dc, ds, sv) in capd.items():
    if gen == "V4":
        t = f"Cap{'Sel' if side == 'seller' else 'Buy'}{ {'es': 'Es', 'anchor': 'An', 'mix': 'Mix'}[c] }"
        mac("n" + t + "Pct", f"{-dc:.1f}")
        mac("n" + t + "Std", f"{ds:.1f}")
        mac("n" + t + "Abs", f2(sv))
mac("nCapPrice", f2(rawb[(rawb.generator == "V4") & (rawb.case == "variance")].price.median()))

# American put illustration (EXPLORATORY, training paths only; research/american-exploratory.md)
ams = pd.read_csv(NB / "american_summary.csv").set_index(["generator", "side", "case"])
mac("nAmSelVar", f2(ams.loc[("V4", "seller", "variance"), "price_am"]))
mac("nAmSelEs", f2(ams.loc[("V4", "seller", "pure_es"), "price_am"]))
bcols = ["boundary_3m", "boundary_6m", "boundary_9m", "boundary_11m"]
bmax = max((ams.loc[(g, sd)][bcols] - ams.loc[(g, sd, "variance")][bcols]).abs().to_numpy().max()
           for g in ("V2", "V4") for sd in ("seller", "buyer"))
mac("nAmBndMax", f"{np.ceil(bmax * 10) / 10:.1f}")
gap = max(abs(ams.loc[("V4", sd, "anchor"), "price_am"] - ams.loc[("V4", sd, "mix"), "price_am"]) for sd in ("seller", "buyer"))
mac("nAmAnMixGap", f2(np.ceil(gap * 100) / 100))

# (e) TOY EXAMPLE (not data): why a blend is not a joint criterion. Two directions, Sigma = I.
# ES(q) = A (1 - q1)^2 + eps (1 - q2 / M)^2 (convex, minimum at q_ES = (1, M)); variance excess = |q|^2; q* = 0.
# Direction 1 buys most of the tail at unit variance; direction 2 buys eps of tail for M^2 of variance.
TA, TE, TM = 1.0, 0.05, 3.0
tf = lambda q1, q2: TA * (1 - q1) ** 2 + TE * (1 - q2 / TM) ** 2
tr = lambda q1, q2: ((tf(0, 0) - tf(q1, q2)) / tf(0, 0), (q1 ** 2 + q2 ** 2) / (1 + TM ** 2))
w = np.linspace(0, 1, 201)
bl = np.array([tr(x, x * TM) for x in w])
lam = np.r_[0, np.geomspace(1e-4, 1e4, 400)]
l2 = np.array([tr(TA / (TA + l), (TE / TM) / (TE / TM ** 2 + l)) for l in lam])
gam = np.linspace(0, 2 * TA, 401)
l1 = np.array([tr(max(0.0, 1 - g / (2 * TA)), max(0.0, TM - g * TM ** 2 / (2 * TE))) for g in gam])
fig, ax = plt.subplots(figsize=(5.4, 3.5))
ax.add_patch(plt.Rectangle((0, 0.5), 0.5, 0.65, color=ACCENT, alpha=0.06, lw=0))
ax.plot([0, 1], [0, 1], ":", color="0.6", lw=1)
ax.plot(bl[:, 1], bl[:, 0], "-", color=BLEND, lw=1.8, label="blend $q^\\star + w(q^{ES}-q^\\star)$")
ax.plot(l2[:, 1], l2[:, 0], "--", color="0.35", lw=1.3, label="exact trade-off (ES + $\\lambda$ variance)")
ax.plot(l1[:, 1], l1[:, 0], "-", color=ACCENT, lw=1.8, label="L1 anchor (ES + $\\gamma\\|q-q^\\star\\|_1$)")
p_b = tr(0.5, 0.5 * TM); g_ = 0.1; p_a = tr(1 - g_ / (2 * TA), 0.0)
ax.plot(p_b[1], p_b[0], "s", color=BLEND, mfc="white", mew=1.5, ms=7, zorder=5)
ax.plot(p_a[1], p_a[0], "o", color=ACCENT, ms=7, zorder=5)
ax.annotate(f"blend, $w=0.5$\n({p_b[1]:.2f}, {p_b[0]:.2f})", (p_b[1], p_b[0]), (0.38, 0.5), fontsize=7.5, color=BLEND,
            arrowprops=dict(arrowstyle="-", color=BLEND, lw=0.6))
ax.annotate(f"anchor, $\\gamma={g_}$\n({p_a[1]:.2f}, {p_a[0]:.2f})", (p_a[1], p_a[0]), (0.16, 1.03), fontsize=7.5, color=ACCENT,
            arrowprops=dict(arrowstyle="-", color=ACCENT, lw=0.6))
ax.set(xlim=(-0.02, 1.02), ylim=(-0.02, 1.15), xlabel=XL, ylabel=YL)
ax.legend(loc="lower right", fontsize=6.8, frameon=False)
fig.text(0.99, 0.01, f"toy example, not data: A={TA:g}, eps={TE:g}, M={TM:g}", ha="right", fontsize=6.3, color="0.45")
fig.tight_layout(); fig.savefig(FIG / "toy-blend.pdf"); plt.close(fig)
mac("nToyBlendRes", f2(p_b[0])); mac("nToyBlendRv", f2(p_b[1]))
mac("nToyAnRes", f2(p_a[0])); mac("nToyAnRv", f2(p_a[1]))

# ---- exploratory stage after the frontier: execution cost (full recursion) and stability
_ev = pd.read_csv(NB / "exec_cost_full_verdict.csv").set_index("family").loc["aware"]
_ep = pd.read_csv(NB / "exec_cost_full_pairs.csv")
_ep = _ep[(_ep.family == "aware") & _ep.anchor_moved]
_hi = _ep[_ep.c == _ep.c.max()]
_ok = ["equivalent", "anchor ahead"]
mac("nExecMoved", str(int(_ev.combos_moved)))
mac("nExecEqOrBetter", str(int(_ev.equivalent + _ev.anchor_ahead)))
mac("nExecHiCost", f"{100 * _ep.c.max():.0f}")
mac("nExecHiMoved", str(len(_hi)))
mac("nExecHiEqOrBetter", str(int(_hi.verdict.isin(_ok).sum())))
mac("nExecHiBlend", str(int((_hi.verdict == "blend ahead").sum())))
mac("nExecSpecs", str(len(pd.read_csv(NB / "exec_cost_full_summary.csv"))))
_sv = pd.read_csv(NB / "stability_verdict.csv").iloc[0]
mac("nStabSeeds", str(int(_sv.seeds)))
mac("nStabCounted", str(int(_sv.counted)))
mac("nStabAnchor", str(int(_sv.anchor_more_stable)))
mac("nStabBlend", str(int(_sv.blend_more_stable)))
mac("nStabUnclear", str(int(_sv.no_clear_difference)))
mac("nStabUnmatched", str(int(_sv.moved_unmatched)))
mac("nStabSpecs", str(len(pd.read_csv(NB / "stability_summary.csv"))))

# ------------------------------------------------------------------ number macros
(HERE / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
print(f"wrote {len(macros)} macros, tables {sorted(p.name for p in TAB.glob('*.tex'))}, figures "
      f"{sorted(p.name for p in FIG.glob('*.pdf'))}")

# ------------------------------------------------------------------ illustration for "The question"
ill = HERE / "data" / "illustration_problem.csv"
if ill.exists():
    sys.path.insert(0, str(ROOT / "src"))
    from anchored_hedging.pathwise import es_sorted
    d = pd.read_csv(ill)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 2.5), gridspec_kw={"width_ratios": [1.15, 1]})
    bins = np.linspace(d.min().min(), d.max().max(), 120)
    for col, lab, colr in (("loss_variance_hedge", "variance hedge", GREY), ("loss_es_hedge", "ES hedge", ACCENT)):
        x = d[col].values
        es, sd = es_sorted(x, 0.975), x.std()
        a1.hist(x, bins=bins, histtype="step", lw=1.3, color=colr, label=f"{lab}: std {sd:.2f}")
        xs = np.sort(x)
        exc = 1.0 - np.arange(1, xs.size + 1) / xs.size
        keep = exc > 0
        a2.plot(xs[keep], exc[keep], color=colr, lw=1.5, label=f"{lab}: ES {es:.2f}")
        a2.axvline(es, color=colr, ls="--", lw=0.9)
    a1.set_yscale("log")
    a1.set_title("whole distribution: the ES hedge is wider", fontsize=8.5)
    a1.set_xlabel("one-period hedging loss")
    a1.set_ylabel("paths (log)")
    a1.legend(frameon=False, fontsize=7, loc="upper left")
    a2.set_yscale("log")
    a2.set_xlim(np.quantile(d.values, 0.9), d.max().max() + 0.05)
    a2.set_ylim(1.0 / len(d), 0.1)
    a2.set_title("loss tail: lower ES for the ES hedge", fontsize=8.5)
    a2.set_xlabel("one-period hedging loss")
    a2.set_ylabel("P(loss > x)")
    a2.axhline(0.025, color="0.6", lw=0.7, ls=":")
    a2.legend(frameon=False, fontsize=7, loc="upper right")
    fig.text(0.995, 0.005, "illustration (not a result): Merton jumps, buyer, mid-life date; training seed 0, separate "
             "illustration paths; dashed: ES at 97.5%; dotted: 2.5% exceedance", ha="right", va="bottom",
             fontsize=6, color="0.45")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG / "illustration-problem.pdf")
    plt.close(fig)
    mac("nIllEsVar", f2(es_sorted(d.loss_variance_hedge.values, 0.975)))
    mac("nIllEsEs", f2(es_sorted(d.loss_es_hedge.values, 0.975)))
    mac("nIllSdVar", f2(d.loss_variance_hedge.std()))
    mac("nIllSdEs", f2(d.loss_es_hedge.std()))
    (HERE / "numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
