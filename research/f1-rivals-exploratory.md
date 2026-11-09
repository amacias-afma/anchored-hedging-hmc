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
