"""Paper-only numbers and tables that the RiO deck generator does not produce.

Reads notebooks/f1_verdict.csv, notebooks/timing_same_solver.csv, notebooks/timing_100k.csv and
notebooks/exploratory_counts.csv, notebooks/exploratory_counts_other.csv and notebooks/LOG.md
(row dates only). Writes paper/numbers-extra.tex and paper/tables/timing.tex.
No number is typed here: every value is computed from those files.
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
NB = HERE.parent / "notebooks"
TAB = HERE / "tables"
TAB.mkdir(exist_ok=True)
macros = {}

# ---- exact L2 anchor against the L1 anchor (exploratory, validation B)
fv = pd.read_csv(NB / "f1_verdict.csv")
l2 = fv[fv.rival == "anchor_l2"]
macros["nLtwoCells"] = len(l2)
macros["nLtwoAhead"] = int((l2.verdict == "loses").sum())      # cells where L2 beats the L1 anchor
macros["nLtwoBehind"] = int((l2.verdict == "beats").sum())
mx = fv[fv.rival == "mix"]
macros["nMixBehind"] = int((mx.verdict == "beats").sum())      # cells where the anchor beats the blend
macros["nMixAhead"] = int((mx.verdict == "loses").sum())

# ---- timing, same solver (Clarabel), seconds per 12-date recursion, median over seeds
t = pd.read_csv(NB / "timing_same_solver.csv")
t = t[(t.solver == "clarabel") & t.case.isin(["anchor", "anchor_l2"])]
u = pd.read_csv(NB / "timing_100k.csv")
u = u[u.case.isin(["anchor", "anchor_l2"])]
if "solver" in u.columns:
    u = u[u.solver == "clarabel"]
tt = pd.concat([t, u])
med = tt.groupby(["N", "side", "case"]).seconds.median().unstack("case")
nseed = tt.groupby("N").seed.nunique()
rows = [r"\begin{tabular}{rl rrr r}\toprule",
        r"scenarios & side & L1 anchor (s) & L2 anchor (s) & L2 / L1 & seeds \\ \midrule"]
for (n, side), r in med.iterrows():
    rows.append(f"{int(n):,}".replace(",", "{,}") + f" & {side} & {r['anchor']:.1f} & {r['anchor_l2']:.1f} & "
                f"{r['anchor_l2'] / r['anchor']:.2f} & {int(nseed[n])} \\\\")
rows.append(r"\bottomrule\end{tabular}")
(TAB / "timing.tex").write_text("\n".join(rows) + "\n")
ratio = med["anchor_l2"] / med["anchor"]
macros["nTimeRatioLo"] = f"{ratio.min():.2f}"
macros["nTimeRatioHi"] = f"{ratio.max():.2f}"
macros["nTimeNmin"] = f"{int(tt.N.min()):,}".replace(",", "{,}")
macros["nTimeNmax"] = f"{int(tt.N.max()):,}".replace(",", "{,}")

# ---- exploratory counts by study (validation only)
ec = pd.read_csv(NB / "exploratory_counts.csv")
macros["nExplStudies"] = len(ec)

# ---- counts kept apart from the validation total, and the development log
import subprocess, re
eo = pd.read_csv(NB / "exploratory_counts_other.csv")
macros["nProbeSpecs"] = int(eo[eo.data.str.startswith("validation")].specifications.sum())
macros["nTrainOnlySpecs"] = int(eo[eo.data == "training only"].specifications.sum())
dates = [m.group(1) for m in (re.match(r"\| (\d{4}-\d{2}-\d{2}) \|", l) for l in (NB / "LOG.md").read_text().splitlines()) if m]
macros["nLogRows"] = len(dates)
macros["nLogRowsPre"] = sum(d < "2026-11-03" for d in dates)     # H1 was registered on 2026-11-03
# ---- commit of the registered results and of the code that produced them
# With git history: ask git, and keep the tracked record results-commit.txt in step with it.
# Without it (a source archive): read the tracked record, so the build does not need git.
record = HERE / "results-commit.txt"
try:
    commit = subprocess.run(
        ["git", "log", "-1", "--format=%h", "--", "results", "src"], cwd=HERE.parent,
        capture_output=True, text=True, check=True).stdout.strip()
except (OSError, subprocess.CalledProcessError):
    commit = ""
if commit:
    if not record.exists() or record.read_text().strip() != commit:
        record.write_text(commit + "\n")
else:
    commit = record.read_text().strip()
macros["nResultsCommit"] = commit

(HERE / "numbers-extra.tex").write_text(
    "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()))
print("wrote", len(macros), "extra macros and tables/timing.tex")
