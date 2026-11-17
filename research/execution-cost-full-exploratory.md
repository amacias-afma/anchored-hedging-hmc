# Execution noise in the anchor metric, full recursion — exploratory, rule fixed before running (2026-11-17)

**Status: exploratory, VALIDATION paths only, not registered; no test evaluation.** Lead request (17 Nov):
the complete version of the one-date probe (`research/execution-cost-anchor-proposal.md`). The probe ruled
out a superiority claim; this run tests the modest reformulation as an **equivalence**: with execution
noise, the anchor — which sees costs only through the covariance Σ̃ — does as well as a blend whose ES leg
is solved on scenarios that contain the noise.

**Forking-paths flag (Risk).** Third look at anchor vs blend, designed after the two previous ones. One
cost model, one c grid, one rule, all fixed here before any run of this script; reported whichever way it
goes; nothing in the deck depends on it.

## Cost model (differs from the probe: exact turnover instead of the gamma approximation)

At date j+1 the hedge is rebalanced from φ_j(S_j) to a_{j+1} = φ_{j+1}(S_{j+1}) (at maturity a = 1{S_T > K},
physical delivery) and the trade is executed at S_{j+1}(1 + c z), z ~ N(0,1) independent. In the backward
recursion φ_{j+1} is known, so the noise is affine in ψ_j:
local loss_j = ε[(y − Kθ − Xψ) + z u (a − Bψ)], u = c e^{−rΔt} S_{j+1}. Then κ = c² and
Σ̃ = Σ + E[u² B'B]. The initial trade at t = 0 is not charged. The noise has zero mean: values and prices
are unchanged in expectation; it enters variance and ES only.

## Design

- ATM call, T = 1, 12 monthly dates, hinge16, α = 0.975, N = 15,000; V2 (GBM) and V4 (Merton); both sides;
  seeds 0–9; c ∈ {0, 2 %, 4 %, 8 %}.
- Cases (each its own recursion; `notebooks/scratch_exec_cost_full.py`): `var_c` cost-aware variance hedge
  (the desk); `es` cost-blind pure ES; `es_c` pure ES on scenarios with the noise; `anchor` = ES on market
  scenarios + γ‖W̃'(q − q*_c)‖₁, γ ∈ {0.03, 0.1, 0.3, 1}; `mix` cost-blind blend and `mix_c` cost-aware
  blend, w ∈ {0.2, 0.4, 0.6, 0.8}. With the two ends each blend family has 6 points against the anchor's 4
  (steelman). Checked before running: at c = 0 `var_c` and `anchor` reproduce the registered
  `PathwiseHMC` cases to machine precision (max |Δψ| = 0).
- Evaluation on fresh paths with fresh noise: set A (offset 5000) for pairing, set B (6000) for scoring.
  Primary metrics, net of execution noise: **capital** = ES 97.5 % of the terminal loss, and its std.
  Local ES / variance reported descriptively. The ratio score R_ES − R_V is not used (the probe showed its
  ES end is on the wrong side once costs are in).

## Rule (`notebooks/evaluate_exec_cost_full.py`, committed with this file)

For each cell (generator, side, c > 0) and each anchor γ:

1. On A, pick the rival: among the cost-aware family {var_c, es_c, mix_c(w)}, the lowest median capital
   among those with median std ≤ 1.005 × the anchor's (if none, the lowest-std member).
2. On B, paired by seed: d_cap = 100·(anchor/rival − 1), d_std likewise.
3. Verdict: **anchor ahead** if d_cap < 0 in ≥ 9/10 seeds, median d_cap < −1 % and median d_std ≤ +1 %;
   **blend ahead** if d_cap > 0 in ≥ 9/10 seeds, median d_cap > +1 % and median d_std ≥ −1 %;
   **equivalent** if |median d_cap| ≤ 1 % and |median d_std| ≤ 1 %; otherwise **mixed**.
4. Only combinations where the anchor **moved** count: median capital on A at least 1 % below `var_c`'s
   (otherwise the anchor is the variance hedge and equivalence is trivial).

Overall, fixed now: the equivalence claim is **supported** if ≥ 80 % of the moved combinations are
*equivalent* or *anchor ahead* and in no cell is the blend ahead at every γ; **not supported** otherwise;
**inconclusive** if fewer than 12 combinations moved. The same table against the cost-blind family
{var_c, es, mix(w)} is reported as the mechanism check (expected from the probe: anchor ahead under Merton).

What each outcome means: supported → "with execution noise the anchor matches a cost-aware blend using
only the execution covariance" may be written as an exploratory statement and is a candidate hypothesis to
register for the paper; not supported → the execution-cost line gives the anchor no case over a blend and
is dropped from the paper's plan.
