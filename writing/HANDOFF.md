# Writing → code chat handoff

Branch `claude/writing-rio2026`. Written 2026-10-17, pre-G0. The writing chat does not edit `src/`,
`run_all.py`, `tests/` or `results/`. Nothing below is a result.

## 1. State

**Final (structure, not content-complete):**
- Slide scaffold `talk/rio2026/slides/` (`main.tex`, `Makefile`, `latexmkrc`). 20 frames, built with
  `make` (pdflatex + latexmk; installed in this container via apt, they were not present before).
- Paper skeleton `paper/` (`main.tex`, `refs.bib`, `sections/*.tex`, `Makefile`). Builds, 6 pages.
- `paper/REFERENCES-STATUS.md`.
- Author line: Macías Araya and Zubelli (the user confirmed Zubelli in this session). The charter §7
  item 3 and `talk/rio2026/abstract.md` still say PENDING; the Lead should update them (not touched here).

**Placeholder / open (do not treat as written):**
- Title and abstract (TODO for the author, in both slides' title and the paper).
- Every figure and table below. The macros `\resfig` / `\restab` draw a labelled box when the file is
  missing; no number appears anywhere in the text.
- Pre-registered outcomes subsection (needs `research/hypotheses.md`, empty).
- Basel BCBS d457 and CCP-margin premises: flagged UNVERIFIED in slides, intro, discussion.
- All references except Pochart & Bouchaud (2004) are UNVERIFIED and print a red `[unv.]` flag.
- Variance-HMC citation (Potters–Bouchaud–Šestović) not in literature.md: flagged TODO.
- Open charter decisions the text leaves as flagged TODOs: §7 items 4, 7, 8, 9 (American case; price
  constraint; anchor space; sign bound). The method section will need rewriting once decided.
- The exact-penalty property of the L1 anchor is stated as "to be checked in V0", not as established.

## 2. File convention requested (a proposal; adjust and tell me)

Slides and paper copy files, with `make sync`, from:
- `results/figures/<name>.pdf` (vector; greyscale-readable: distinct markers/linestyles, not colour alone)
- `results/tables/<name>.tex`: a bare `tabular` fragment (booktabs; no `table` environment, no caption;
  captions are mine). Alongside it `results/tables/<name>.csv` as the source of truth.

CSV conventions (adapted from the project-agnostic parts of the results pipeline I was given; the code
chat decides what is actually adopted):
- First line `# produced by <script> at <git commit> on <UTC timestamp>`.
- First column `rung` or `gamma` slug without braces. Ladder rows in charter §3 order, every rung always
  present, including rows that beat the proposed method.
- Stochastic quantities: columns `median`, `iqr_low`, `iqr_high`, `n_seeds` (at least 10). No `best`.
- Both risk axes always present for any hedge: residual variance and residual CVaR$_\alpha$, out of sample.
- Declare `alpha`, `gamma` grid, rebalancing frequency, and path counts (train/validation/test) in a
  header comment or a companion `*_meta.csv`.

## 3. Requests

| # | File | Rows | Columns | Used in |
|---|---|---|---|---|
| 1 | `figures/frontier.pdf` | one marker per γ on the grid; ladder rungs 1–5 marked | x = residual variance, y = residual CVaR_α, out of sample; median, IQR as bars; axes in stated units | slides (central), paper §Results |
| 2 | `figures/delta-profile.pdf` | φ(x) over moneyness for variance HMC, γ=0, 2–3 intermediate γ | median curve, IQR band | slides, paper |
| 3 | `tables/control-call.tex` (+csv) | full ladder on V1 (European call, GBM, fine rebalancing) | `rung, var_median, var_iqr_low, var_iqr_high, cvar_median, cvar_iqr_low, cvar_iqr_high, n_seeds` | slides, paper. Correct outcome: no separation. |
| 4 | `tables/pb-replication.tex` (+csv) | replication of P&B setup (fixed Δ₀, 20-function adaptive-breakpoint basis) vs variance HMC | same columns as #3, plus `delta0` | slides, paper. Must exist before any anchor attribution. |
| 5 | `tables/ladder-v2-v4.tex` (+csv) | full ladder × {V2, V3, V4} | as #3, plus `generator`, and the swept parameter (vol-of-vol, jump intensity) | paper |
| 6 | `tables/gamma-path.csv` | one row per γ | `gamma, var_*, cvar_*, n_seeds`, and `gamma_star` if the exact-penalty threshold is computed | source for #1 |
| 7 | `tables/skewness.csv` | V2–V4 | skewness and kurtosis of the local min-variance hedging error, with the structural Γ prediction | paper §Setup (kill criterion KA) |
| 8 | `tables/disclosure-counts.csv` | two rows | `specifications_evaluated` (incl. abandoned), `test_set_evaluations`; computed, not typed | slides, paper disclosure |
| 9 | `tables/validation-ladder.tex` | V0–V4 | descriptive only, no numbers, if you prefer to generate it; otherwise I write it by hand | paper |
| 10 | run metadata | | commit hash, hardware, total runtime | paper disclosure block |

Also needed from you:
- Confirmation of file names; I used hyphens (`delta-profile`), change to whichever you prefer.
- Statement of the LP solver chosen (charter §7 item 5) so Method and Disclosure name it.

## 4. How my side consumes it

`make -C talk/rio2026/slides` and `make -C paper` copy from `results/` and build. A missing file stays a
visible placeholder box; nothing is ever copied into git (synced folders are git-ignored).
