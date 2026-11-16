# Execution costs in the anchor metric — proposal (Lead, 2026-11-16)

**Status: proposal, nothing run, not registered.** Lead idea (16 Nov): carry over from the static-liquidation
chapter (Macías & Zubelli 2025, §2.6–2.7) the execution-adjusted covariance. Post-RiO. Before any run the
prediction below is registered in `research/hypotheses.md` with grid, rule and kill criterion.

**Forking-paths flag (Risk).** This extension is proposed *after* seeing that the anchor does not beat a
per-date blend (F1, capital table). It must not be run as a search for the setting where the anchor wins:
one cost model, one calibration, fixed in advance; the result is reported whichever way it goes.

## What the anchor did in the chapter

Execution price = market price + perturbation δ (intraday price, impact, costs), independent across
assets: Σ̃ = Σ + Δ, and W is the factor of Σ̃. The ES LP runs on market-price scenarios, without δ. The
anchor ‖W'(q − q*)‖₁ was therefore the channel through which execution information entered the ES
problem: it carried something the ES scenarios did not contain. In P3 today W comes from the same scenarios
the LP uses, so the anchor adds no information, only regularisation — a candidate reason why a blend
competes so well.

## Carrying it to hedging

The analogue of δ is the cost of rebalancing. Difficulty: the cost depends on φ_t − φ_{t−1}, unknown at
date t in the backward recursion. Options:

1. **Cost through gamma (preferred).** Rebalancing ≈ φ'(S) ΔS, so the expected quadratic cost is ψ'Dψ with
   D = E[b'(S) b'(S)' S² σ² dt], the Gram matrix of the basis derivatives (indicators for hinges). Local per
   date: Σ̃ = Σ + κD, q* = cost-aware variance hedge, W̃ from Σ̃. Neglects ∂φ/∂t.
2. **Execution noise in ΔS.** Hedge traded at S + δ: adds a diagonal term to the moment matrix. The literal
   analogue; less interesting financially.
3. **Proportional cost** (L1 in rebalancing). Note: the H1b rival (total variation on the kinks) is a
   proportional-cost penalty through gamma — a financial reading we did not give it.

## Anchor vs blend under costs

- Unchanged: q* also minimises the Σ̃ quadratic, so the blend's guarantee holds (cost-adjusted excess
  = w²). Adding the matrix does not by itself break the blend.
- Changed: pure ES does not see costs; its buyer hedge concentrates gamma at the strike, the most expensive
  to rebalance. The blend inherits w times that; the anchor with W̃ penalises expensive directions more. The
  toy example of the deck's appendix, with a financial reason for the costly direction.
- No-trade region: under proportional costs the optimal policy is inaction inside a band (Davis–Norman;
  Whalley–Wilmott — to verify before citing). The L1 threshold produces inaction; a blend never does.
- **Steelman required:** also compare against a blend whose ES leg sees the costs (ES of the P&L net of
  costs). A win against the cost-blind blend alone is a defect, not a result.

## Prediction (to register; can fail)

**P-C.** With Σ̃ = Σ + κD, the anchor − blend difference (score and terminal capital net of costs) is zero
within noise at κ = 0 and increases with κ, against both the cost-blind and the cost-aware blend. Kill: no
monotone increase in κ on ≥ 3/4 cells, or the cost-aware blend matches the anchor at every κ.

Related: `research/anchor-vs-blend-proposal.md` (P-A sparsity, P-B scaling).

## Probe (Lead request 16 Nov 01:04: "run some examples to see if it is relevant") — design fixed before running

**Exploratory probe, not the registered study; it does not test P-C in the paper's sense and decides
nothing.** Purpose: see whether execution noise of plausible size moves the anchor-vs-blend comparison at
all, to decide whether the study is worth registering. Script `notebooks/probe_execution_cost.py`.

- **What κ is.** The rebalancing over a period, ≈ φ'(S_t)·ΔS, is traded at S(1 + c z), z ~ N(0,1)
  independent (option 2 through gamma: execution *noise*, the chapter's δ, not an expected cost). Then
  κ = c², the variance of the relative execution price, and Σ̃ = Σ + κD with
  D = E[S² ΔS² b'(S) b'(S)']. No risk-aversion parameter is needed: both terms are variances of the P&L.
  Relevance is governed by ≈ 2c²/(σ² dt): the same c matters ~21× more with daily than monthly rebalancing.
- **Setting.** One hedging date (month 6 → 7), ATM call, hinge16, N = 15,000 training paths, seeds 0–9,
  V2 (GBM) and V4 (Merton), both sides. Next-date value from the registered variance HMC.
- **c grid (fixed):** 0, 2 %, 4 %, 8 % of the price. On training seed 0 (Merton) the execution variance of
  the cost-blind variance hedge is 0.09 / 0.36 / 1.45 against a local variance of 0.79 — i.e. from ~10 % to
  ~2× the hedging variance. These are large for a liquid stock at monthly frequency; 4 % monthly ≈ 0.9 %
  daily in the ratio above.
- **Hedges:** cost-aware variance hedge (analytic, Σ̃); pure ES on market scenarios; pure ES on scenarios
  with one draw of z (cost-aware); anchor = ES on market scenarios + γ‖W̃'(ψ − ψ*)‖₁, W̃W̃' = Σ̃, H1 γ
  grid; blend with the cost-blind ES; blend with the cost-aware ES (steelman), w ∈ {0.1,…,0.9}.
- **Evaluation:** fresh paths and fresh z; set A (offset 5000) selects γ and w by R_ES − R_V computed on
  net ES and net variance (ends: cost-aware variance hedge and cost-blind pure ES); set B (6000) scores.
  Reported: score, net ES and net std at the selected parameters, anchor − blend paired by seed, per c.
- **Caveats written now:** the anchor here lives in projected ψ-space, not the registered q-space (L1 is
  parameterisation-dependent), so c = 0 is *not* the registered anchor; one date, not the recursion; the
  cost-aware ES uses a single draw of z per path; if pure ES stops beating the variance hedge on net ES at
  large c the ratios are undefined and only raw numbers are reported.
- **What would make the study worth registering:** anchor − cost-aware-blend difference increasing with c
  in most cells. What would not: flat in c, or the cost-aware blend ahead throughout.
