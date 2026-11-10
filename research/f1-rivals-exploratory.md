# F1 rivals: linear blend and exact L2 frontier — exploratory, rule fixed before running (2026-11-09)

**Status: exploratory, VALIDATION paths only, not registered as a hypothesis.** Origin: deck review of
2026-11-09 (Editor/Risk), finding F1: the H1 box (R_ES ≥ 0.5, R_V ≤ 0.5) is reachable by a linear blend of
the two hedges, since in sample and per date R_V(w) = w² and R_ES(w) ≥ w. The test set is not touched; no
test evaluation is spent. Any use of these rivals in the paper requires a registered amendment first.

This file was committed **before any validation run** of the two rivals. Grids come from one probe on
training paths (V4 seed 0, buyer), as in the regulariser comparison.

## Cases (same LP/data/basis/α/N as H1; path-wise backward recursion, one hedge per date)

| case | per-date hedge | parameter grid |
|---|---|---|
| `anchor` (registered) | argmin ES + γ‖W'(q − q*)‖₁ | H1 grid G \ {0} = {0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1} |
| `mix` | ψ = ψ* + w(ψ^ES − ψ*), both solved at that date | w ∈ {0.1, 0.2, …, 0.9} |
| `anchor_l2` | argmin ES + γ‖W'(q − q*)‖₂² = ES + γ·(excess local variance), a QP | {0.03, 0.1, 0.3, 1, 3, 10, 30} (probe below) |

The rivals get at least as many grid points as the anchor (steelman).

## Two validation sets

- **A** (eval offset 5000, the existing validation paths): selection only. Each case's parameter =
  argmax over its grid of median_seeds[R_ES − R_V] (the H1 rule).
- **B** (eval offset 6000, never used before): scoring only, at the parameter selected on A.

Training seeds 0–9; generators V2 (GBM) and V4 (Merton), monthly; seller and buyer: 4 cells.

## Rule

Per cell and seed, score S = R_ES − R_V on B (local metrics, as H1).

- Anchor **beats** a rival in a cell if S_anchor > S_rival in ≥ 9/10 seeds; **loses** if S_rival > S_anchor
  in ≥ 9/10; otherwise **tie**. (Same threshold as H1b.)

What we recommend to the Lead, fixed now:

1. **Anchor vs mix.** Anchor beats mix in ≥ 3/4 cells → keep the H1 headline and add the mixture curve to
   the frontier figure as the rival. Otherwise → the headline becomes "pure ES pays variance that buys no
   tail out of sample; moving toward the variance hedge recovers most of it", the L1 anchor is presented as
   the single-LP way to do it (exact penalty, capital-charge reading), with no claim that it beats blending.
2. **Anchor vs anchor_l2.** Anchor beats or ties in ≥ 3/4 cells → the deck says the L1 anchor matches the
   exact L2 (weighted-sum) frontier. Otherwise → the deck says L2 does better on this metric and L1 is kept
   for the LP structure and the exact penalty.
3. Independent of the result: propose removing "a quadratic term would turn every date into a large QP"
   from the anchor frame (review F1; the QP has ~16 quadratic variables).

Descriptive, not part of the rule: frontier curves on B for the three cases; terminal-P&L ratios
(review F3); matched-variance comparison.

## Probe and grid for anchor_l2

Recorded 2026-11-09, before any validation run. Training paths, V4 seed 0, buyer, in-sample mean over dates
of local ES / local variance: variance hedge 0.9426 / 0.8805; pure ES 0.6524 / 1.1934; anchor_l2 at
γ = 0.03: 0.6528 / 1.0922; 0.1: 0.6527 / 1.0682; 0.3: 0.6569 / 1.0309; 1: 0.6892 / 0.9549; 3: 0.7551 / 0.9078;
10: 0.8392 / 0.8872; 30: 0.8964 / 0.8820. The grid spans pure ES to (almost) the variance hedge; L2 has no
exact penalty, so it never reaches it at finite γ. Fit time ≈ 13 s.

Solver: Clarabel 0.11.1 (interior point; `es_qp` in `pathwise.py`). HiGHS QP (highspy 1.15.1, active set)
was tried first and abandoned: > 9 min for one fit. Note: in sample and per date, ES + γ·(excess variance)
traces the exact Pareto frontier of (local ES, local variance); out of sample and through the backward
recursion it need not.

## Results (2026-11-09, run after the rule above; rule applied unchanged)

Outputs: `notebooks/f1_selected.csv` (selection on A), `notebooks/f1_scores.csv` (per-seed scores on B),
`notebooks/f1_verdict.csv`, `notebooks/f1_frontier_B.csv`. Raw: `notebooks/scratch_f1_rivals_{V2,V4}_s*.csv`.
10 seeds per cell, all chunks completed. Numbers below are copied from the printed output of
`evaluate_f1_rivals.py`; the CSVs are the source.

Selected on A: anchor γ = 0.01 / 0.1 / 0.2 / 0.3 (V2 buyer / V2 seller / V4 buyer / V4 seller), the same as
H1; mix w = 0.5 in all four cells; anchor_l2 γ = 0.3 / 1 / 1 / 1 (interior of its grid in every cell).

Verdict on B (score S = R_ES − R_V, local; median over seeds; seeds where each wins):

| cell | anchor | mix | anchor vs mix | anchor_l2 | anchor vs anchor_l2 |
|---|---|---|---|---|---|
| V2 buyer | 0.914 | 0.699 | **beats** (9–1) | 1.036 | **loses** (0–10) |
| V2 seller | 0.848 | 0.546 | **beats** (10–0) | 0.728 | **beats** (10–0) |
| V4 buyer | 0.567 | 0.535 | **beats** (9–1) | 0.741 | **loses** (0–10) |
| V4 seller | 0.379 | 0.532 | **loses** (0–10) | 0.581 | **loses** (0–10) |

Rule outcomes:

1. Anchor beats mix in **3/4** cells → recommendation fixed in advance: **keep the H1 headline and add the
   mixture curve to the frontier figure as the rival.** The fourth cell (Merton seller) is a clean loss
   (0/10) and must be shown, not footnoted.
2. Anchor beats or ties anchor_l2 in **1/4** cells → recommendation fixed in advance: **the deck says the
   exact L2 (weighted-sum) penalty does better on this metric in three of four cells; the L1 anchor is kept
   for its LP structure and exact penalty**, not for a better frontier.
3. Remove "a quadratic term would turn every date into a large QP" from the anchor frame (fixed in advance;
   confirmed in practice: ~13 s per fit with Clarabel).

## Descriptive (not part of the rule)

- **Out of sample the blend crosses pure ES.** On B the mixture has median R_ES > 1 for w ≥ 0.6 on V2 buyer and
  w ≥ 0.8 on V2 seller (`f1_frontier_B.csv`): a blend toward the variance hedge has lower local ES than pure ES
  on fresh paths. In sample R_ES(w) ≤ 1 by construction, so this is pure ES overfitting the tail — the same
  mechanism H1 reports, now visible without any penalty.
- R_V on B tracks w² closely for the mixture (0.248 at w = 0.5 on V2), as the in-sample identity predicts.
- **Terminal ratios.** On Merton they agree with the local ones (anchor R_ES_term 0.63–0.71, R_V_term
  0.27–0.39). On GBM the terminal R_ES is ill-conditioned (values −1.1 to 2.6 across cases): terminal ES of
  the variance hedge and of pure ES are close on GBM, so the denominator is small. Terminal R_ES on GBM
  should not be quoted.
- Grid edge: the anchor's γ on V2 buyer is again at the bottom of the H1 grid (0.01), as in H1.

## Reading

The L1 anchor beats the naive linear blend in three of four cells, so the H1 result is not just "half-way
between the two hedges". It does not beat the exact L2 trade-off (ES + γ·excess variance) except on GBM
seller. Since L2 traces the in-sample Pareto frontier of (local ES, local variance) per date, losing to it
on this metric is expected; the honest claim for L1 is structural (single LP, exact penalty — reaches the
variance hedge at finite γ — capital-charge reading), not frontier dominance.

Nothing in the deck changes without the Lead's decision. No test evaluation was spent; disclosure counts
unchanged. Any use in the paper requires a registered amendment first (both rivals, grids and this rule).

## Lead decision on rule outcome 2 (2026-11-09, 22:55)

Deviation from the pre-committed recommendation 2, decided by the Lead after seeing the results and logged
as such: the exact L2 anchor is **not shown as a result in the deck** (no curve, no claim). Rationale (Lead):
L1 is chosen for implementation reasons (single LP, exact penalty; static-liquidation chapter §2.7), so L2
is not the comparison the talk makes. Conditions kept: (i) the deck must not claim or suggest that L1
matches or dominates the ES–variance frontier; (ii) the speaker note of the anchor frame and QA.md state
that L2 does slightly better on this metric (validation, exploratory) if asked; (iii) in the paper, L2 is
reported if the rivals are registered by amendment. Rule outcome 1 (mixture curve in the frontier figure)
is unaffected.
