# Does any regulariser work? — exploratory comparison (2026-11-09)

**Status: exploratory, VALIDATION paths only (offset 5000), not registered, not in the deck.** No test path
was used and no test evaluation was spent; disclosure counts (`results/disclosure_counts.csv`) unchanged.
Lead question: is the gain of the anchor specific to anchoring toward the variance hedge in the W metric, or
does any L1 penalty on the ES program do the same?

Scripts: `notebooks/scratch_reg_compare.py` (runs), `notebooks/summarise_reg_compare.py` →
`notebooks/reg_compare_grid.csv`, `notebooks/reg_compare_best.csv`; `notebooks/paired_reg_compare.py` →
`notebooks/reg_compare_paired.csv`. Raw: `notebooks/scratch_reg_compare_{V2,V4}_s*.csv`,
`notebooks/scratch_reg_compare_ext_{V2,V4}.csv`. Same generators, basis (hinge16), α = 0.975, N, metrics and
γ-selection rule (argmax over the grid of median_seeds[R_ES − R_V]) as H1. 10 seeds, both sides.

## Regularisers (all added to the same ES LP)

| case | penalty | pulls toward |
|---|---|---|
| `anchor` (registered) | γ‖W'(q − q*)‖₁, W = VΛ^½ of h'h/N | variance hedge, spectral metric |
| `anchor_raw` | γ‖q − q*‖₁ | variance hedge, raw coefficients |
| `anchor_fn` | γ · mean over 50 S_t-quantiles of rms(ΔS̃)·\|φ − φ*\| | variance hedge as a function of S |
| `es_wnorm` | γ‖W'q‖₁ | zero (W metric), no target |
| `es_reg` (H1b rival) | λ Σ_j rms(X_j)\|ψ_j\| (kinks j ≥ 2) | a linear hedge (total variation) |

Grids: one in-sample probe per case (V4 seed 0 buyer, training paths), 5 points each. Post-hoc extension
logged before the final results: γ = 3 for `anchor_raw` (best γ was at its grid top with 4 seeds). With 10
seeds γ = 3 scores below γ = 1 in every cell, so the optimum was interior and nothing changes.

## Results (medians over 10 seeds; score = R_ES − R_V at each case's best γ; `reg_compare_best.csv`)

| case | V2 buyer | V2 seller | V4 buyer | V4 seller |
|---|---|---|---|---|
| anchor (W) | 0.888 | **0.834** | 0.534 | **0.394** |
| anchor_fn | 0.962 | 0.737 | **0.685** | 0.331 |
| anchor_raw | 0.764 | 0.580 | 0.446 | 0.261 |
| es_wnorm | 0.362 | 0.023 | 0.484 | 0.103 |
| es_reg | **0.995** | 0.382 | −0.058 | 0.158 |

Paired, same seed, against the W anchor (`reg_compare_paired.csv`, seeds where the case scores higher):

| case | V2 buyer | V2 seller | V4 buyer | V4 seller |
|---|---|---|---|---|
| anchor_fn | 10/10 | 1/10 | 10/10 | 1/10 |
| anchor_raw | 2/10 | 0/10 | 0/10 | 0/10 |
| es_wnorm | 0/10 | 0/10 | 2/10 | 0/10 |
| es_reg | 6/10 | 0/10 | 0/10 | 0/10 |

## Reading

1. **Not any regulariser.** The three penalties that pull toward the variance hedge trace a path from pure
   ES (γ = 0) to the variance hedge (large γ): at the top of every grid R_ES and R_V → 0 (`reg_compare_grid.csv`).
   The two that have no variance target do not: at the top of their grids `es_reg` and `es_wnorm` have
   R_ES < 1 in all 8 cells with R_V ≥ 0.33, and R_V > 1 in 5 of 8 (worse variance than pure ES while giving
   up ES) — they leave the segment between the two hedges instead of moving along it. Regularising alone buys stability, not a trade.
2. **The target matters more than the norm.** `es_wnorm` uses the same W as the anchor and loses to it in
   38 of 40 seed-cells. The exception is V4 buyer (0.484, 2/10), where shrinking toward zero happens to move
   the buyer's over-hedge toward the variance hedge — a side-specific coincidence, not a mechanism.
3. **Among anchors, the metric matters.** Raw coefficients lose to W in 38/40 seed-cells: without W the
   penalty weights directions of the basis that carry little P&L variance.
4. **Function space vs W: split by side, cleanly.** `anchor_fn` beats W on the buyer side in 20/20 seeds,
   W beats `anchor_fn` on the seller side in 18/20. Conjecture (not tested): the buyer's ES hedge differs
   from φ* mainly in a localised band near the strike (greeks note: Γ concentrated ATM), which a pointwise
   penalty on φ − φ* targets directly; the seller's difference is spread OTM, where W's P&L-variance weighting
   is the better metric.
5. **`es_reg` on V2 buyer** (0.995, 6/10 vs W) reproduces the H1b failure cell; it is negative or near zero on
   Merton.

## Caveats

- Best γ chosen on the same validation paths it is scored on, for every case alike (5 grid points each):
  the table ranks in-sample optima, not out-of-sample performance.
- Grid edges: the best γ is at the bottom of the grid for `anchor` and `anchor_raw` on V2 buyer (0.01),
  `es_reg` on V4 (0.001) and `es_wnorm` on V4 seller (0.003). Not extended.
- `anchor_fn` is a 50-quantile approximation of the full-sample function-space penalty (speed).
- Grids from one probe cell (V4 buyer).

## Implication

Nothing presented changes: the deck shows the W anchor, the one evaluated on test. If the Lead wants to
pursue the side split (function-space anchor for buyers), it must be registered as a new hypothesis with
its grid and rule fixed before any test use, and would add to the disclosure counts.

## Proposal for after RiO (Lead, 2026-11-09)

Lead decision: continue this line **after RiO 2026**, as a proposal, not yet a hypothesis. Next step when
resumed: register in `research/hypotheses.md` — before any test use — a hypothesis on the side split
(function-space anchor vs W anchor: buyer vs seller), with the function-space penalty definition, its γ
grid, the selection rule and a kill criterion fixed in advance; add seeds or a fresh validation offset to
replace the in-sample γ choice; extend the grids whose optimum sat at an edge. Any test evaluation adds to
`results/disclosure_counts.csv`. Prepared Q&A answer for the talk: `talk/rio2026/QA.md`.
