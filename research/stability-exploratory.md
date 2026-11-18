# Stability of the hedge across training samples: anchor vs blend — exploratory, rule fixed before running (2026-11-17)

**Status: exploratory, VALIDATION paths only, not registered; no test evaluation.** Lead request (17 Nov):
"which is more stable, the anchor or the blend? Be fair: compare the solution, the blend, not its
ingredient (pure ES)." Base problem of the deck, no execution costs (c = 0).

**No prediction.** Theory does not order them. The blend is ψ* + w(ψ^ES − ψ*): it inherits pure ES's
sampling noise scaled by about w. The anchor never solves pure ES and is exactly ψ* above a finite γ, but
L1 selects directions and the selection can change from sample to sample (as in the lasso).

## Design

- ATM call, T = 1, 12 monthly dates, hinge16, α = 0.975, N = 15,000; V2 (GBM), V4 (Merton); both sides.
- **Seeds 0–19** (20 training samples). Seeds 0–9 were used before for scores and capital; their hedge
  dispersion has not been computed or read. Each seed is its own training sample, hinge knots included
  (the knots are part of the procedure).
- Cases (`notebooks/scratch_stability.py`, reusing `fit`/`evaluate` of `scratch_exec_cost_full.py` at
  c = 0, which reproduce the registered `PathwiseHMC`): variance, pure ES, anchor γ ∈ {.01, .03, .1, .2,
  .3, .5, 1} (the H1 grid without its ends), blend w ∈ {.1, …, .9}. With its two ends the blend has 11
  points against the anchor's 7.
- Fixed evaluation grid, independent of the seed: at each date j = 1..11 the 5 %, 10 %, …, 95 % quantiles
  of S_j in a reference sample (100,000 paths, seed 424242); at j = 0 the single point S_0.
- **Primary metric, D:** root mean (over dates, equally weighted; over grid points within a date) of the
  across-seed variance (ddof 1) of the hedge φ_j(S). In shares of stock.
- Capital for matching: median over seeds of the ES 97.5 % of the terminal loss on validation set A
  (offset 5000).

## Rule (`notebooks/evaluate_stability.py`, committed with this file)

For each cell (generator, side) and each anchor γ:

1. Counted only if the anchor **moved** (median capital at least 1 % below the variance hedge's) and can be
   **matched**: going along the blend family from w = 0 (variance) to w = 1 (pure ES), the first segment
   whose end capitals bracket the anchor's capital gives w* by linear interpolation. If none, the
   combination is reported as "unmatched" and not counted.
2. D_blend at w* by linear interpolation in w between the two bracketing blends. ρ = D_anchor / D_blend.
3. Bootstrap over seeds (2,000 resamples, seed 0; matching w* held fixed): 95 % percentile interval of ρ.
4. Verdict: **anchor more stable** if ρ ≤ 0.90 and the interval's upper end < 1; **blend more stable** if
   ρ ≥ 1/0.90 and the lower end > 1; otherwise **no clear difference**.

Overall, fixed now: "the anchor is more stable than a blend at equal capital" is **supported** if at least
2/3 of the counted combinations are *anchor more stable* and none is *blend more stable*; "the blend is
more stable" symmetrically; **inconclusive** if fewer than 8 combinations are counted; otherwise **no
general ordering**.

Descriptive only (no verdict, same matching): across-seed std of the price and of the initial delta;
median RMS turnover; D of the variance hedge and of pure ES as the two reference levels.

What each outcome means: anchor supported → a candidate fourth point for the "Anchor or blend" slide
(exploratory, validation), for the Lead to decide; blend supported or no ordering → stability is not an
argument for the anchor and QA.md gets the answer. No deck change by this note.

Caveats fixed now: one option, one basis, monthly dates; dispersion across 20 samples of one size
(N = 15,000), so nothing is claimed about how either scales with N; matching is on capital, a different
matching (same variance, same local score) could give a different picture and is not to be tried after
seeing this one.

Disclosure: 2 generators × 2 sides × (7 anchor + 9 blend + 2 ends) = 72 specifications on validation A.
