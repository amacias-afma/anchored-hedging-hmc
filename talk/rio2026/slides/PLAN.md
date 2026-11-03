# RiO 2026 talk: plan (20 min + 10 min questions)

Build: `make` (runs `build_assets.py`, then latexmk). Needs pdflatex/latexmk, python3 with
numpy, pandas, matplotlib. Figures, tables and `numbers.tex` are generated and git-ignored.

STATUS: all results are from the EXPLORATORY run of 24 Oct 2026 (`notebooks/ladder_2026-10-24`),
not pre-registered; every such frame carries the red "exploratory" stamp, and the figures embed it.
Before December: re-point `build_assets.py` to `results/` (from `run_all.py`) and drop the stamps.

| Frames | Block | min |
|---|---|---|
| 1-2 | title, roadmap | 0.5 |
| 3-4 | motivation, question | 3 |
| 5-6 | method: local step, L1 anchor | 4 |
| 7-8 | design, variance gate | 2.5 |
| 9-10 | seller frontier (+ numbers) | 3.5 |
| 11 | buyer, V2 vs V4 | 3 |
| 12-13 | hedge profile, price as by-product | 2.5 |
| 14-16 | status, before the paper, take-aways | 4.5 |
| backup | c*/skewness, design record | questions |

Total 23.5 min of nominal budget: cut frame 10 (table) and merge 13 into the status frame to land on 20.
