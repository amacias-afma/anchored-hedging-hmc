# Anchor vs linear blend: why one or the other — proposal (Lead, 2026-11-10)

**Status: proposal, nothing run. Not a registered hypothesis.** Lead decision (22:42): keep as a study,
to be evaluated before RiO only if time allows; otherwise after. Before any run, the two predictions below
are registered in `research/hypotheses.md` with grids, rule and kill criterion. Validation only unless
registered by amendment; any test evaluation adds to `results/disclosure_counts.csv`.

Origin: F1 (`research/f1-rivals-exploratory.md`, `research/f1-nig-exploratory.md`). On six cells the L1
anchor and the per-date blend q* + w(q^ES − q*) are close; the anchor is ahead where pure ES gains little
(GBM, NIG), level or behind where the gain is large (Merton). On terminal capital under Merton the blend is
level or ahead. The claim "the anchor reduces variance and ES jointly better than a blend" is **not**
supported: in sample the (ES, variance) frontier belongs to the L2 anchor.

## What can be proved (candidate short proposition for the paper)

1. **Blend.** R_V(w) = w², R_ES(w) ≥ w (in sample, per date). Guaranteed inside the H1 box for
   w ∈ [0.5, 0.71]; no efficiency guarantee.
2. **Exact penalty / entry threshold.** There is a finite γ* (dual norm, in the W metric, of an ES
   subgradient at q*) with anchor = q* for γ ≥ γ*. A W-direction moves only if its marginal ES gain exceeds
   γ: γ is a hurdle rate. The blend has no threshold.
3. **Direction of departure.** Leaving q*, the anchor moves first along the W-coordinate with the largest
   ES gain per unit of P&L std; the blend moves along d = q^ES − q*, the endpoint direction.
4. **Own-metric optimality.** At equal L1 distance from q*, ES(anchor) ≤ ES(blend). Not a statement
   about variance.

## Statistical reading (conjecture)

q^ES is estimated from the 2.5 % tail (~375 of 15,000 paths, 16 coefficients): d = signal + noise. The
blend shrinks everything uniformly (James–Stein / ridge toward q*); the L1 anchor soft-thresholds (lasso
centred at q*). Thresholding wins when the true difference is sparse or mostly noise; uniform shrinkage
wins when it is dense and real. One line: the anchor denoises ES; it does not buy more tail.

## Predictions (to register before running; each can fail)

- **P-A (sparsity).** The number of active W-directions of the anchor at γ̂ is small relative to q, and
  the anchor − blend score difference is larger in cells where d is sparser / noisier (GBM, NIG) than in
  Merton. Diagnostic on existing designs; training fits for the counts, validation B for the scores.
  Kill: no monotone relation between sparsity (or ES gain of pure ES) and the score difference.
- **P-B (scaling).** The anchor − blend score difference increases with basis size (hinge 8 / 16 / 32) and
  decreases with N (e.g. 7,500 / 15,000 / 30,000), because pure ES overfits more with more columns per tail
  observation and the blend inherits it. Kill: difference flat or opposite in basis size on ≥ 3/4 cells.
  Needs the validation gate re-run for each basis and γ re-selected; rule ≥ 9/10 seeds as F1.

## Against the anchor (to be stated wherever the above is used)

L1 is not variance-efficient (L2 is); near q* the blend is above the anchor in all six cells; on terminal
capital under jumps the blend is level or ahead; the blend is simpler (two hedges the desk already has); L1
depends on the parameterisation of the basis.

## For RiO regardless

No new claim. Optional: add the hurdle-rate reading (item 2) to the speaker note of the anchor frame.
