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
