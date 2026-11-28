# RiO 2026 talk: plan (15 min + 5 min questions; cut of 20 Nov)

Build: `make` (runs `build_assets.py`, then latexmk). Needs pdflatex/latexmk, python3 with numpy,
pandas, matplotlib. Figures, tables and `numbers.tex` are generated and git-ignored.

STATUS (5 Nov 2026): rebuilt on the path-wise method (research/theory.md §3.0) and the registered
results H1 and H1b (research/hypotheses.md, research/results-h1.md). The 24 Oct exploratory ladder
is superseded and no longer read. Every number comes from results/ or from the validation CSVs of
the classical cases (research/validation-classical.md).

Structure agreed with the Lead on 8 Nov (TODO.md): 11 frames, about 20 min; removed frames kept in
the appendix until the Lead decides.

| Frame | Content | min |
|---|---|---|
| 1 | title | — |
| 2 | why revisit this: an explanatory floor (Lead to revise wording) | 1.5 |
| 3 | two criteria, one book (Basel MAR33.3) | 1.5 |
| 4 | the question + illustration (make_illustration.py; not a result) | 1.5 |
| 5 | Hedged Monte Carlo in one slide | 2 |
| 6 | variance and ES on the same data + validation note | 1.5 |
| 7 | the anchor | 2.5 |
| 8 | frontier out of sample, H1, money line, "Registered" box | 2.5 |
| 9 | steelman H1b | 2 |
| 10 | what this does and does not show | 1.5 |
| 11 | conclusions (+ next: neural hedge inheriting the objective) | 1.5 |
| A1-A6 | H1 table, money terms, two validation tables, design record, before the paper | — |

Open before submission (27 Nov): title and abstract (abstract.md is TODO); co-authorship of
J. P. Zubelli (charter §7 item 3); verify BCBS d457 and CCP margin premises (frame 2 is stamped
UNVERIFIED).

## Cut to 15 minutes (Lead, 20 Nov 2026)

Main deck, 12 frames: title (0.3), why revisit this (1), two criteria (1), example (1.5), HMC (1.5),
variance and ES (1), the anchor (2.5), how we measure (1.5), frontier in four settings (1.5, now with
one line on H1b), steelman: a plain blend (1), anchor or blend (1), conclusions (1, one line on the
exploratory checks). Moved to the appendix: desk and risk value the option differently; steelman
(regularisation, H1b); one hedge per position; after the frontier (exploratory checks).
Spoken script: `../script.in.md` -> `../out/rio2026-script.md` (`python3 ../render_script.py`).

## Simplification pass (Lead, 23 Nov 2026)

Main deck, 13 frames: the anchor split in two (construction; what gamma means: a capital charge).
Text frames reduced to short points; design details, sizes and caveats moved to grey footnotes or
speaker notes. Anchor-vs-blend results stated once (blend frame); reasons on the next frame;
Conclusions carries the verdict. Limits are said aloud (notes), not shown.

## Appendix cut (Lead, 23 Nov 2026)

Seven frames stay: the example in both worlds; validation gates; steelman (regularisation, H1b);
anchor minus blend at maturity; the toy (a blend inherits what pure ES does); after the frontier
(exploratory checks); beyond European options. Nine frames are parked in `appendix-paper.tex`
(not input by main.tex): desk/risk prices, price identity, one hedge per position, H1 and steelman
cell by cell, capital saved at maturity, Greeks, design record, before the paper.

## Order change (Lead, 25 Nov 2026)

The example ("one call, two hedges") now comes after the method and the two formulations, and
before the anchor: title, why revisit, two criteria, HMC, variance and ES, example, the anchor,
what gamma means, how we measure, four settings, blend, anchor or blend, conclusions.

## Cut for time (Lead, 28 Nov 2026)

Rehearsal: 1,650 spoken words took 18 minutes (about 92 words per minute). Target 14 minutes.
Script cut to about 1,160 words by removing redundancy, no slide removed. Deck: Conclusions reduced
to three items (the three reasons for the anchor stay on the previous slide only); the anchor
footnote no longer suggests that L2 costs more (timed with the same solver: same cost, see
notebooks/timing_same_solver.csv and timing_100k.csv); QA.md answer on L1 vs L2 rewritten.

