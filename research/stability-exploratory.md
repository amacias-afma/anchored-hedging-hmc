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

## Results (2026-11-18)

Run complete: 2 generators × 20 seeds, rule above applied unchanged
(`notebooks/stability_{summary,pairs,verdict}.csv`).

**Verdict: no general ordering.** 12 combinations counted (anchor moved and
matched): anchor more stable 5, blend more stable 0, no clear difference 7.
5/12 = 42 %, below the 2/3 required. Neither side is supported.

| cell | counted | anchor more stable | blend more stable | no clear difference |
|---|---|---|---|---|
| V2 buyer | 0 (anchor never moved) | – | – | – |
| V2 seller | 2 | 1 (γ = 0.2, ρ = 0.79) | 0 | 1 |
| V4 buyer | 6 | 3 (γ = 0.01, 0.03, 0.1; ρ = 0.88, 0.82, 0.81) | 0 | 3 |
| V4 seller | 4 | 1 (γ = 0.1, ρ = 0.83) | 0 | 3 |

Not counted, by the rule:
- 5 combinations where the anchor moved but has no matching blend (V2 seller
  γ ∈ {0.01, 0.03, 0.1}, V4 seller γ ∈ {0.01, 0.03}): the anchor's capital on A
  is below every point of the blend path, pure ES included, so there is no
  blend of equal capital to compare with.
- V2 buyer: the anchor does not reach 1 % below variance at any γ. Where it is
  matched there (γ = 0.03, 0.1, 0.2) the blend is more stable (ρ = 1.90, 1.20,
  1.14): at small γ the anchor adds dispersion without a capital gain.

Descriptive (no verdict attached):
- D of the two ends: variance 0.0065 (V2) and 0.0206 (V4); pure ES 0.042 /
  0.023 (V2 buyer / seller) and 0.042 / 0.029 (V4), i.e. 1.4 to 6.5 times the
  variance hedge.
- Among the 7 "no clear difference", 2 have the interval entirely below 1
  (ρ = 0.90, 0.95, differences under the 10 % margin or just at it) and 3
  entirely above 1 (ρ = 1.02 to 1.08, all at γ ≥ 0.3).
- Post hoc reading, not a result: the anchor's advantage sits at small γ (far
  from the variance hedge, blend weight w* ≥ 0.38) and vanishes or reverses
  slightly at γ ≥ 0.3 (w* ≤ 0.55). Not predicted; would need its own rule and
  fresh seeds to be claimed.
- Across-seed std of the price and RMS turnover are within a few per cent
  between matched pairs; std of the initial delta is higher for the anchor in
  V4 buyer (0.014–0.023 vs 0.007–0.018).

Consequence (as fixed above): no fourth point for the "Anchor or blend" slide.
`talk/rio2026/QA.md` gets the answer: at equal capital the blend was never
more stable than the anchor where the anchor moves, the anchor was clearly
more stable in 5 of 12 cases, and there is no general ordering. Deck unchanged.
