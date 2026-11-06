# RiO 2026 talk: plan (20 min + 10 min questions)

Build: `make` (runs `build_assets.py`, then latexmk). Needs pdflatex/latexmk, python3 with numpy,
pandas, matplotlib. Figures, tables and `numbers.tex` are generated and git-ignored.

STATUS (5 Nov 2026): rebuilt on the path-wise method (research/theory.md §3.0) and the registered
results H1 and H1b (research/hypotheses.md, research/results-h1.md). The 24 Oct exploratory ladder
is superseded and no longer read. Every number comes from results/ or from the validation CSVs of
the classical cases (research/validation-classical.md).

| Frames | Block | min |
|---|---|---|
| 1-3 | title, two criteria, the question | 3 |
| 4-5 | path-wise HMC, three problems (variance, ES, anchored ES) | 4.5 |
| 6-7 | gates: variance vs exact LRM; ES achieves its objective | 2.5 |
| 8 | design and registration | 1.5 |
| 9-11 | frontier (test), H1, money terms | 5 |
| 12-13 | steelman H1b; what is and is not shown | 4 |
| 14-16 | before the paper, take-aways, future work (neural hedge on the anchored objective; no results) | 3.5 |
| backup | design record, disclosure | questions |

Total 24 min nominal: merge 11 into 10 and shorten 14 if the rehearsal runs long.

Open before submission (27 Nov): title and abstract (abstract.md is TODO); co-authorship of
J. P. Zubelli (charter §7 item 3); verify BCBS d457 and CCP margin premises (frame 2 is stamped
UNVERIFIED).
