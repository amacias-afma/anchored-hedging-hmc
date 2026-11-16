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
