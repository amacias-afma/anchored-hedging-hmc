# F1 addendum: anchor vs linear blend under symmetric NIG — exploratory, rule fixed before running (2026-11-09)

**Status: exploratory, VALIDATION paths only, not registered.** Lead request (23:08), after seeing F1
(`research/f1-rivals-exploratory.md`): test an intermediate generator between GBM (no tails) and Merton
(jumps): symmetric, diffusion-like, fat-tailed.

**Forking-paths flag (Risk, stated before the run).** This generator is added *after* seeing the anchor tie
or lose to the blend on Merton. It is therefore an added cell, never a replacement: Merton stays in every
statement, including the Merton-seller loss. The result is reported whichever way it goes. No parameter is
tuned on results; nothing here touches the test set or the disclosure counts. Any use in the paper requires
a registered amendment.

## Generator (fixed before any run)

Student-t log-returns are excluded (`generators.py` docstring: E[exp(cT)] = ∞, the variance hedge and ES of
the hedged P&L are undefined). Symmetric NIG instead, `simulate_nig` (`src/anchored_hedging/generators.py`,
test `tests/test_generators.py::test_nig_moments`), label `VN`:

- annual variance σ² with σ = 0.20 (V2's; V4's total vol is 0.208);
- per-step (monthly) excess kurtosis = half of V4's: V4 has 7.783 (cumulants of the Merton step with
  σ = 0.15, λ = 1, μ_J = −0.08, σ_J = 0.12, dt = 1/12), so **3.891**;
- drift set so that E[S_{t+dt}/S_t] = exp(μ dt), μ = 0.10; α_NIG = √(3/(3.891·σ²·dt)) ≈ 15.2 > 1.

Calibration by moments only; the halfway point was proposed to the Lead before any NIG path was simulated.

## Protocol (identical to F1 except where stated)

- Cases: variance, pure ES, `anchor` (H1 grid {0.01, …, 1}), `mix` (w ∈ {0.1, …, 0.9}). `anchor_l2` is
  **not** run (Lead decision 22:55: L2 is not a comparison the talk makes).
- Same basis (hinge16), α = 0.975, N = 15,000, N_eval = 20,000, n = 12, seeds 0–9, both sides.
- Selection on validation A (offset 5000), scoring on validation B (offset 6000), score S = R_ES − R_V
  (local), per seed.
- Rule (unchanged): anchor **beats** mix in a cell if S_anchor > S_mix in ≥ 9/10 seeds; **loses** if the
  reverse; otherwise **tie**.

## What each outcome means (fixed now)

- Anchor beats mix on both NIG sides → the talk may say "the anchor adds over a plain blend under moderate
  symmetric tails (NIG) and when ES overfits (GBM), but not under jumps (Merton seller loses, buyer ~tie)".
- Anchor beats on one side only → reported per side, same wording restricted to that side.
- Tie or loss on both sides → "beyond light tails a plain blend does as well as the anchor"; the anchor is
  presented as the single-LP formulation with the capital-charge reading only.
- In no case does NIG change the Merton statements or the H1 test result.

Run: `notebooks/scratch_f1_rivals.py <csv> VN <a:b> anchor,mix`; evaluation:
`notebooks/evaluate_f1_rivals.py --tag=nig notebooks/scratch_f1_rivals_VN_*.csv` →
`notebooks/f1_nig_{selected,scores,verdict,frontier_B}.csv`.

## Results (2026-11-10, rule applied unchanged)

Outputs: `notebooks/f1_nig_{selected,scores,verdict,frontier_B}.csv`; joint table with F1
`notebooks/f1_mix_paired.csv`; exploratory figure `notebooks/figs/f1_anchor_vs_mix.png` (6 panels).

Selected on A: anchor γ = 0.03 (buyer), 0.1 (seller); mix w = 0.5 on both sides.

| cell | anchor S | mix S | anchor wins | verdict | ES gain of pure ES over variance hedge (B) |
|---|---|---|---|---|---|
| NIG buyer | 0.730 | 0.615 | 9/10 | **beats** | 6.4 % |
| NIG seller | 0.885 | 0.703 | 7/10 | **tie** | 1.0 % |

Pre-committed outcome: **beats on one side only → reported per side**: the anchor beats a plain blend on the
NIG buyer side; tie on the seller side (median difference +0.20, IQR 0.04–0.32: positive but not in 9/10).

## Reading

- NIG did not turn out to be "intermediate" in the quantity that matters. With half Merton's kurtosis, the ES
  gain of pure ES over the variance hedge is 1.0 % (seller) and 6.4 % (buyer), close to GBM (1.8 %, 2.1 %)
  and far from Merton buyer (31 %). Symmetric fat tails give a stock hedge little tail to buy; Merton's
  negative jumps (skew) are what create the large buyer gain.
- Across the six cells one pattern holds: the anchor beats the blend where the ES gain is small and pure ES
  overfits out of sample (R_ES > 1: GBM, NIG); it is level or behind where the gain is large or jump-driven
  (Merton buyer +0.04, Merton seller −0.15). Near the variance hedge (small R_V) the blend is above the anchor
  in every cell.
- Nothing here changes the Merton statements. Not tested: why (sparsity conjecture), other kurtosis levels
  (not to be searched; one calibration fixed in advance).
