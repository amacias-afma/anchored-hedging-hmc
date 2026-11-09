# Greeks of the three hedges — exploratory (2026-11-09)

**Status: exploratory, not registered, not used in the deck.** Script `notebooks/scratch_greeks.py`,
summary `notebooks/summarise_greeks.py` → `notebooks/greeks_summary.csv`; raw
`notebooks/scratch_greeks_V*.csv`. Training paths only (seed s, the same training sets as the H1 test run):
greeks are properties of the fitted functions, so no validation or test path was used and no test
evaluation was spent. Basis hinge16, α = 0.975, γ̂ from `results/h1_gamma_hat.csv`. 10 seeds; numbers
below are medians [IQR] from `greeks_summary.csv`.

Definitions: delta0 = hedge at t = 0; phi_atm = hedge at t = 6/12, S = 100; dCdS_atm = slope of the
fitted value C_t at the same point; gamma_* = dφ/dS at mid-life averaged over S ∈ [80, 90] (OTM),
[95, 105] (ATM), [110, 120] (ITM); gamma_late = dφ/dS at t = 11/12, S ∈ [95, 105]; theta_atm =
(C_{t+1}(100) − C_t(100))/Δt at mid-life; vega = central difference of the price in the diffusion σ,
h = 0.01, common random numbers.

Black–Scholes reference (GBM, σ = 0.20, r = 0.05): delta0 0.6368; mid-life delta 0.5977, gamma 0.0274;
late gamma 0.0687; vega 37.52; dC/dt at mid-life −8.12.

## What each hedge gains and loses

**Variance hedge.**
- Gains: the most stable greeks across seeds (e.g. vega IQR 0.10 in GBM against 0.61–2.18 for pure ES);
  smooth gamma profile; under GBM gamma and vega match Black–Scholes (ATM gamma 0.0270 vs 0.0274;
  vega 37.52 vs 37.52).
- Loses: ignores the tail. Under Merton its mid-life hedge (0.569) sits well below the slope of its own
  value function (0.648): it under-hedges relative to the price it quotes, the jump risk left open.

**Pure ES hedge.**
- Delta: under Merton, opposite moves by side: seller hedges less (delta0 0.554, mid 0.538), buyer
  more (0.671, 0.683). Under GBM it stays at the variance delta.
- Gamma — the shape changes, and differently by side:
  - **Seller: flatter.** Lower gamma OTM (Merton 0.0146 vs 0.0195; GBM 0.0205 vs 0.0236) and near
    maturity (Merton 0.0443 vs 0.0551; GBM 0.0450 vs 0.0596). This is the Pochart–Bouchaud flattening,
    seen on the seller side.
  - **Buyer: concentrated at the strike.** Higher ATM and late gamma (late: Merton 0.0873 vs 0.0551;
    GBM 0.0859 vs 0.0596) and almost no ITM gamma (Merton 0.0054 vs 0.0116; GBM 0.0045 vs 0.0111):
    a kinked hedge that rebalances hard near the strike close to maturity (pin-risk-like) and stops
    hedging deep in the money.
- Vega of the price, Merton: buyer 27.9 vs 23.4 (+19 %), seller 21.2 (−9 %). Under GBM ≈ 37.5 for all.
- Loses: estimation stability. Greeks scatter across seeds: GBM buyer delta0 IQR 0.030 vs 0.002,
  vega IQR 2.18 vs 0.10.

**Anchored hedge (γ̂).**
- Delta: keeps the direction of the ES move under Merton — seller close to ES (0.562), buyer half way
  (0.647).
- Gamma: restores the variance shape away from the strike — seller OTM gamma 0.0193 (variance 0.0195),
  buyer ITM gamma 0.0111 (variance 0.0116). Near maturity it is partly restored in Merton (seller 0.0508,
  buyer 0.0632) but not in GBM buyer (0.0855 ≈ ES), where γ̂ = 0.01 is small.
- Vega follows pure ES (Merton 28.0 buyer, 21.7 seller), not the variance hedge.
- Stability: price and vega dispersion back near the variance hedge (GBM buyer vega IQR 0.19 vs 2.18 for
  ES); delta0 dispersion only partly reduced (GBM buyer 0.021 vs 0.030; not reduced in Merton).
- Theta: no material difference among the three (GBM −8.4 to −8.5; Merton −9.2 to −9.4, overlapping IQRs).

## Consistency flags (for the Lead; the deck was not changed)

1. The appendix frame "what this does and does not show" and results-h1.md point 3 say pure ES does not
   flatten the delta, based on the mid-life slope (φ(110) − φ(90))/20. These greeks show flattening for
   the **seller** OTM and near maturity, and the opposite (concentration at the strike) for the buyer. The
   averaged slope hid both. The statement should become side-specific before it is presented.
2. Gamma near maturity uses a 16-hinge basis at t = 11/12: piecewise-linear φ, so dφ/dS is piecewise
   constant and band-averaged; read as shape, not as a precise number.
3. Vega bumps the diffusion σ only; under Merton the jump parameters are held fixed.
