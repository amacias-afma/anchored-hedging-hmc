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

## Results (2026-11-18) — rule applied unchanged

Run complete: V2 and V4, seeds 0–9, 220 specifications per seed (4 cells × (3 costs × 15 + 10 at c = 0)).
Two container restarts interrupted seeds in progress; those seeds were rerun from scratch by the runner
(no partial file kept), so every seed file is one complete run. Results were not read before all 20 seed
files existed. Files: `notebooks/exec_cost_full_{summary,pairs,verdict}.csv`.

**Verdict: equivalence NOT SUPPORTED.**

| family (rival) | moved | equivalent | anchor ahead | blend ahead | mixed | equivalent or better | cells with blend ahead at every moved γ |
|---|---|---|---|---|---|---|---|
| cost-aware (the rule) | 24 | 7 | 3 | 7 | 7 | 10/24 = 42 % (needs ≥ 80 %) | 1 (V2 seller, c = 8 %) |
| cost-blind (mechanism check) | 24 | 5 | 7 | 5 | 7 | 12/24 = 50 % | 0 |

Both conditions of the rule fail against the cost-aware family. Read from
`exec_cost_full_pairs.csv`, moved combinations only:

- **Where the anchor moved.** V2 seller (9 combinations), V4 buyer (6), V4 seller (9). V2 buyer: none at
  any cost (the anchor's capital on A is never 1 % below the cost-aware variance hedge). γ = 1 never moved.
- **By generator (cost-aware).** V2 seller: 3 anchor ahead, 1 equivalent, 5 blend ahead, 0 mixed. V4:
  0 anchor ahead, 6 equivalent, 2 blend ahead, 7 mixed.
- **By cost (cost-aware).** c = 2 %: 2 ahead / 2 equivalent / 2 blend / 3 mixed. c = 4 %: 1 / 5 / 1 / 2.
  c = 8 %: 0 / 0 / 4 / 2. The anchor is never ahead or equivalent at c = 8 %.
- **By γ (cost-aware).** γ = 0.03: 2 / 1 / 2 / 3. γ = 0.1: 1 / 3 / 1 / 3. γ = 0.3: 0 / 3 / 4 / 1. Near the
  variance end a cost-aware blend with no more std has lower capital (up to 9 % at V2 seller c = 8 %).
- **The "mixed" combinations under Merton are a trade, not a tie.** In 5 of the 7 the anchor has lower
  capital in ≥ 9/10 seeds (median −0.9 to −2.0 %) but 1.7 to 5.0 % more std than the paired blend, so the
  rule (std within +1 %) does not call it ahead. The other 2 (V4 seller, c = 8 %) are within ±0.5 % on
  capital with 1.2–2.0 % more std.
- **Mechanism check.** Against the cost-blind family the anchor does better (7 ahead vs 3), but the
  probe's expectation "anchor ahead under Merton" is not confirmed in the recursion: V4 has 2 ahead,
  4 equivalent, 2 blend ahead, 7 mixed. The 7 "ahead" are 5 on V2 seller and 2 on V4 seller.

**Consequence, as fixed before the run:** the execution-cost line gives the anchor no case over a blend
and is dropped from the paper's plan. The statement "with execution noise the anchor matches a cost-aware
blend using only the execution covariance" must not be written, in the deck or elsewhere. What may be said
if asked: the anchor's metric came from execution covariance in the liquidation chapter; in this hedging
problem, with execution noise, it was tested against a cost-aware blend and did not match it (exploratory,
validation).

**Not done, and not to be done on this evidence** (forking paths): changing the std tolerance, dropping
c = 8 % or γ = 0.3, re-pairing on capital instead of std, or reading the Merton "mixed" rows as wins. Any
of these would be a new rule written after seeing the results.

Disclosure: 220 specifications on validation A/B (full recursion with execution noise), kept apart from
the 228 read by the deck; no test evaluation.
