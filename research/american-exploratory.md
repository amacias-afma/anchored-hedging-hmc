# American put under each hedging criterion — exploratory illustration (2026-11-10)

**Status: exploratory, TRAINING paths only, descriptive, not registered.** Lead request (10 Nov, evening):
"see what would happen with an American option, with the optimal γ we use, only to see the differences in
value", with a fat-tailed generator besides GBM. No hypothesis, no decision rule, no validation or test
evaluation; it adds nothing to the disclosure counts. Not for the main deck; at most an appendix line.

## Design (fixed before running)

- ATM put, K = 100, T = 1, 12 monthly dates, r = 0.05, μ = 0.10, N = 15,000 training paths, seeds 0–9.
- Generators: V2 (GBM, σ = 0.20) and V4 (Merton, as H1). A put, because an American call on a
  non-dividend stock is never exercised early (r > 0).
- Criteria: variance; pure ES; anchor at the registered γ̂ (`results/h1_gamma_hat.csv`, chosen for the
  call — by parity the same problem for the European put, not for the American); blend w = 0.5 (selected on
  validation A in F1). Both sides.
- Exercise inside the path-wise backward recursion: at each date j ≥ 1 the carried value on a path is
  max(exercise, fitted continuation K θ_j); at j = 0 the price is max(θ_0, (K − S0)⁺). Value-iteration
  style (Tsitsiklis–Van Roy): biased upward, but the same rule for every criterion, so differences between
  criteria are informative, levels less so.
- Reported (medians and IQR over seeds): European and American price, early-exercise premium, initial
  hedge, exercise boundary (largest S where exercise beats continuation) at 3, 6, 9, 11 months, share of
  paths exercised at 6 and 11 months. Script `notebooks/scratch_american.py`.

## Risk notes, written before running

- The hedge criterion moves the continuation value (through the price condition), so it can move the
  exercise boundary. That is the question.
- Correction to the voice call (10 Nov): inside this per-date recursion a blend *is* a coherent strategy —
  the blend is applied date by date and the exercise decision uses the blended value. The incoherence argued
  in the call applies to blending two *separately solved* American strategies with different exercise
  boundaries, not to the per-date blend run here. The appendix slide "Beyond European options" must say so.
- In-sample (training) prices: no out-of-sample claim. Exercise boundaries from 16 hinge functions are coarse.

## Results (2026-11-10; training paths, 10 seeds, medians; `notebooks/american_summary.csv`)

Raw: `notebooks/scratch_american_{V2,V4}_s{0-6,6-10}.csv` (run split by a container restart; same script).

| world, side | criterion | European | American | early-exercise premium | boundary at 6 m | boundary at 11 m |
|---|---|---|---|---|---|---|
| Merton, seller | variance | 5.99 | 6.57 | 0.580 | 87.4 | 94.65 |
| | pure ES | 6.22 | 6.85 | 0.639 | 87.3 | 94.70 |
| | anchor γ̂ | 6.15 | 6.74 | 0.602 | 87.3 | 94.65 |
| | blend 0.5 | 6.10 | 6.71 | 0.609 | 87.4 | 94.65 |
| Merton, buyer | variance | 5.99 | 6.57 | 0.580 | 87.4 | 94.65 |
| | pure ES | 5.67 | 6.20 | 0.531 | 87.6 | 94.45 |
| | anchor γ̂ | 5.79 | 6.36 | 0.576 | 87.7 | 94.65 |
| | blend 0.5 | 5.83 | 6.39 | 0.558 | 87.5 | 94.50 |
| GBM, seller | variance | 5.54 | 6.00 | 0.468 | 86.85 | 93.55 |
| | pure ES | 5.54 | 6.04 | 0.504 | 87.0 | 93.75 |
| | anchor γ̂ | 5.53 | 6.02 | 0.490 | 86.9 | 93.75 |
| | blend 0.5 | 5.54 | 6.02 | 0.486 | 86.9 | 93.65 |
| GBM, buyer | variance | 5.54 | 6.00 | 0.468 | 86.85 | 93.55 |
| | pure ES | 5.56 | 6.01 | 0.441 | 86.7 | 93.30 |
| | anchor γ̂ | 5.54 | 6.01 | 0.465 | 86.85 | 93.40 |
| | blend 0.5 | 5.55 | 6.00 | 0.452 | 86.75 | 93.45 |

Reading (descriptive):

- The criterion moves the **level** of the price under jumps, American as European: Merton seller 6.57
  (variance) → 6.85 (pure ES), buyer → 6.20; the anchor and the blend sit in between, within 0.03 of each other.
- The **early-exercise premium** moves in the same direction and consistently (seller: pure ES above variance
  in 10/10 seeds, both worlds; buyer: below in 10/10), but by a few hundredths: ±0.05 on ≈ 0.58 under Merton.
  For the buyer the anchor keeps the premium of the variance hedge (−0.004), the blend half-way (−0.025).
- The **exercise boundary barely moves**: ≤ 0.3 in spot at any of the four dates, below the resolution of a
  16-hinge value function. On this evidence the hedging criterion changes what the option is worth, not when
  it is exercised.
- Anchor vs blend: no material difference in price or boundary. Nothing here favours either.

Limits: in-sample (training) values, value-iteration exercise rule (upward biased), monthly exercise dates
(Bermudan), γ̂ and w taken from the European call, one payoff. No out-of-sample statement.
