# Exploration log

One line per specification tried, including abandoned ones. Append-only. See `README.md` rule 2.

| Date | Notebook | Generator | Side ε | Case | Basis | γ | α | N paths | Δt | Seed(s) | What changed | What was seen |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-17 | scratch (explore.py) | GBM σ=0.20, r=0.05, K=S0=100, T=1 | n/a (variance) | 1 | monomial deg 2, 4 | – | – | 15000 | 1/25 | 100–109 | per-node MGF method, normal and empirical Z, μ ∈ {0.05,0.15,0.25,0.40,0.55} | μ=r: err ≈ −0.1 %. Error grows with Sharpe and falls with degree: deg 4 −0.40 %, −1.9 %, −13.8 %, −36.8 % at Sharpe 0.5–2.5; deg 2 worse. Normal ≈ empirical. |
| 2026-10-17 | scratch (grid_lrm.py) | same GBM | n/a | 1 | none (grid 4001, spline) | – | – | – | 1/25, 1/100, 1/400 | – | exact discrete-time LRM vs Black–Scholes | Discrete LRM ≠ BS when μ≠r; gap O(Δt): Sharpe 2.5 −10.1 %, −2.4 %, −0.6 % at n=25,100,400. At n=25 the per-node method matches it at Sharpe 0.5–1 (deg 4) and adds basis error beyond. |
| 2026-10-17 | 01_hmc_variance_gbm | GBM σ=0.20, r=0.05, K=S0=100, T=1 | n/a (variance) | 1 | monomial deg 2, 3, 4 | – | – | 15000 | 1/25 (grid also n=10–400) | 100–109 (gate), 7, 1 | Sharpe grid 0–2.5 step 0.5; split of error into discretisation gap (grid) and method error | Gates pass (parity exact; μ=r ≈ −0.13 %). Method error vs discrete LRM: deg 4 ≈ 0 up to Sharpe 1, then −4.5 %, −15.8 %, −29.7 % at 1.5, 2.0, 2.5. Polynomial fit gives negative call values out of the money at high Sharpe. |
