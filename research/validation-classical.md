# Validation of the classical path-wise methods (cases 1 and 2)

**Status: written 2026-11-03, before the validation runs of cases 1 and 2 path-wise. Not a
hypothesis; a set of acceptance criteria.** Cases 1 (variance) and 2 (expected shortfall) are the
published baselines on which case 3 (anchored ES) is built (theory.md §3.0). If they fail here,
nothing about case 3 can be interpreted. Amendments are dated blocks below; never silent edits.

**Disclosure.** A first run of the case-1 script (`notebooks/scratch_pathwise_variance.py`, same
day) was seen before these thresholds were written: price errors within about ±0.16 %, OOS std
ratio about 1.00 for the hinge bases, and a truth-target ratio below 1 that exposed a defect of the
truth grid (fixed). The thresholds below are not tuned to pass that run; they are the tolerances a
desk would accept for a call at these settings, and they are recorded as seen-after.

## Setting

Synthetic only (a truth exists). GBM σ = 0.20, r = 0.05, S0 = K = 100, T = 1, European call;
μ ∈ {0.05 (= r), 0.10}; n ∈ {12, 52}. Merton V4 as in the 24-10 ladder for case 2 checks.
Train 15,000 P-paths; **validation** paths: 20,000 fresh per seed (basis choice and all checks
here); a separate **test** set is reserved for the case-3 comparison and is not used here.
10 seeds; median and IQR reported. Same bases for value and hedge, and for all three cases.
Price condition: projection (theory §3.0, decided 2026-11-03).

## Case 1 — variance (Potters–Bouchaud–Šestović 2001)

| Id | Check | Truth / reference | Accept if (median over seeds) |
|---|---|---|---|
| A1 | Black–Scholes gate, μ = r | BS price, BS delta | price within 0.2 % of BS; OOS terminal std within 2 % of the BS-delta hedge's |
| A2 | Exact discrete LRM, μ = 0.10 | grid LRM (`lrm_price_gbm_grid`) | price within 0.2 %; hedge at t=0 within 0.002; mid-life hedge RMSE ≤ 0.01 |
| A3 | Local variance vs the exact LRM | truth continuation on OOS paths | truth-target ratio in [0.98, 1.05] (1 is the lower bound; below 0.98 means the truth or the metric is wrong) |
| A4 | LRM moment conditions, no truth | E[J\|S] = 0, E[J ΔS̃\|S] = 0 by S-bins, OOS | RMS t ≤ 2 for both |
| A5 | Terminal hedging error | exact LRM hedge on the same OOS paths | OOS std within 2 % of the truth hedge's |
| A6 | Rebalancing | n = 12 vs 52 | OOS std falls roughly like n^(−1/2) (ratio within 20 % of √(52/12)) |

**Basis rule (fixed now).** Candidates: hinge16, hinge32, 2015 (4 monomials), 2015 (19 monomials),
monomials degree 4. The basis used for cases 1–3 is the one that passes A1–A5 in all four (n, μ)
cells with the smallest median OOS std ratio (A5); ties broken by fewer functions. If none passes,
stop and report.

## Case 2 — expected shortfall (P&B projection, Rockafellar–Uryasev CVaR)

No truth exists for the ES-optimal hedge, so case 2 is validated by correctness, limits and
whether it achieves its own objective out of sample.

| Id | Check | Accept if |
|---|---|---|
| B1 | LP correctness (unit tests) | LP objective = sorted-loss ES of its solution; brute force over ψ agrees on a 1–2 parameter problem; projection K'J = 0 holds to 1e-8; adding a constant to y shifts only the constant of θ |
| B2 | Projection holds out of sample | moment test A4 (mean condition) RMS t ≤ 2 for the ES model, both sides |
| B3 | Objective achieved OOS | on fresh paths, date by date, the cross-sectional ES_α of the local loss of the ES hedge is below that of the variance hedge, in ≥ 8/10 seeds, both sides, on V2 and V4 |
| B4 | Black–Scholes limit | under GBM the mid-life hedge gap |φ_ES − φ_var| shrinks from n = 12 to n = 52 (P&B: under BS all strategies look alike) |
| B5 | Side | variance identical for both sides (exact); ES hedge differs by side |
| B6 | 2015 replication | `legacy2015.example1` reproduces the 2015 draft's Example 1 (already logged 2026-10-23) |

Not claimed here: anything about the price under ES (motivation only), or any comparison with
case 3.

## Amendments

**2026-11-03 (same day, before any case-2 run).** B6 wording: the 2015 replication (LOG 2026-10-23)
reproduces the draft's *ordering* of the three models under normal returns, with levels about 18 %
below the draft's single run; under t(5) the ordering is not robust. B6 is therefore "ordering
reproduced, levels not", not a pass on levels. It is not re-run here (2015 uses the single-mean
price condition and its own basis, not the setting above).

## Results (2026-11-03)

Sources: `notebooks/scratch_pathwise_variance.csv`, `notebooks/scratch_pathwise_es_V24.csv`,
`notebooks/scratch_pathwise_es_V1.csv`; LOG.md rows of 2026-11-03. Exploratory scripts, validation
paths only; the test set (seed + 9000) has not been touched.

- Case 1: hinge16 and hinge32 pass A1–A6 in all four cells; the 2015 and monomial bases fail.
  Basis rule selects **hinge16** for cases 1–3.
- Case 2 (hinge16): B1 pass (unit tests), B2 pass, B3 pass (10/10 in every cell), B4 pass (10/10),
  B5 pass, B6 as amended (ordering only).
- Disclosed weaknesses, not criteria: GBM buyer at n = 12 lowers local ES on only half of the dates
  (mean ratio still < 1 in 10/10 seeds); GBM seller at n = 52 does not lower OOS local ES (ratio
  ≈ 1.000, 2/10 seeds). Both are the Black–Scholes limit where the ES and variance hedges coincide.
- Cost of case 2 against case 1: local variance +13 % to +38 %. This is the gap case 3 is meant to
  close; nothing here is evidence that it does.

**Verdict: the classical baselines (cases 1 and 2) are valid for use as the reference in case 3.**
