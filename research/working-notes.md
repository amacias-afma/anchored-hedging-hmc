# Anchored-CVaR Hedging inside Hedged Monte Carlo — working notes

**Status: pre-G0 working notes. NOT approved, NOT pre-registered.** Compiled 2026-09-19 from a
Spanish-language working session; written in English per the project's artifact-language rule.
Nothing here is a result. Every number is either a back-of-envelope calculation (labelled as such)
or quoted from `projects/h0-finding-martingale-defect.md`. References are cited from memory and are
**UNVERIFIED** until read — see §13.

Proposed file location: `projects/hmc-anchored-cvar-hedging.md`. Relation to the live charter
(`projects/hmc-diagnostics-charter.md`): this would be a **fourth framing**, and it moves the
project's focus from pricing to hedging. That is a scope decision for the Lead (§8).

**Standing assumption for everything below:** the setting is **incomplete** — no perfect hedge, no
normality — so variance and risk are **not** equivalent. Gaussian / Brownian processes are used only
as controls with known answers (§10), never as the target setting.

---

## 1. Why the price is not unique

- Under Black–Scholes the market is complete: one risk source, one traded hedge, perfect
  replication, unique price.
- **Non-constant volatility alone does not break this.** Deterministic σ(t) or local σ(S,t) keeps the
  market complete. What breaks uniqueness is an **additional non-traded risk source**: stochastic
  volatility with its own Brownian motion, jumps, or discrete rebalancing.
- With more risks than instruments there are infinitely many equivalent martingale measures. The
  no-arbitrage set of prices is an **interval** bounded by super- and sub-replication costs. For a
  call under unbounded stochastic volatility it is the useless `(S − Ke^{−rT})^+ ≤ C ≤ S`. A
  **selection criterion** is therefore unavoidable.
- The market price is the market's choice of measure. It embeds a **volatility risk premium** (the
  free parameter λ in Heston). The implied-volatility surface is that choice made visible.
- Adding a liquid option as a second hedge instrument (delta + vega) completes the market **relative
  to that option**. Prices become unique *relative to what is calibrated*, not absolutely.
- Delta hedging at implied vol Σ against realised σ_t leaves
  `P&L = ½ ∫ e^{r(T−t)} Γ_t S_t² (Σ² − σ_t²) dt` —
  a gamma-weighted bet on realised vs implied vol. It is not a zero.

**Link to our work.** Quadratic (Föllmer–Schweizer) hedging is one selection criterion: it picks the
minimal martingale measure (MMM), leaves a non-zero residual risk, and yields a price that depends on
the physical drift μ. In a complete market (continuous GBM) the MMM price must equal BS for every μ,
which is what makes E1 a clean test.

---

## 2. Hedging without a volatility market

Delta–vega is optimal only when an instrument priced off volatility is traded. Even then it carries
model risk in the vega, is first-order only (vanna and volga remain), and costs liquidity.

Without a vol market, four routes, most to least practical:

1. **Minimum-variance delta.** `Δ_MV = Δ_BS + Vega · ∂E[σ|S]/∂S` (Hull–White). It hedges the part
   of vol risk spanned by S through spot–vol correlation. **HMC's `φ_t = cov(ΔC, ΔS)/var(ΔS)` is this
   by construction.**
2. **Proxy hedge** with the vol of a correlated market. Basis risk. In multi-asset HMC the proxy is
   just another instrument, and the drop in residual variance measures its worth.
3. **Uncertain volatility** (Avellaneda–Levy–Parás): bound σ ∈ [σ_min, σ_max] and super-replicate
   with delta only. Robust and expensive.
4. **Accept incompleteness and charge for it:** choose a criterion and report **price and residual
   risk** together.

For real options routes 1 and 4 apply. The literature typically omits the residual risk; reporting
it tells the reader whether the price is nearly replicable or mostly an unhedged bet with a number
attached.

---

## 3. Variance vs CVaR as the hedging criterion

Not new: Pochart & Bouchaud (2004) minimise local expected shortfall inside HMC; Föllmer–Leukert
quantile/efficient hedging; deep hedging (Buehler et al. 2019) with convex risk measures. Enters as
a specification, not a contribution.

**Gains:** asymmetry (variance penalises hedging gains as much as losses); behaviour under heavy
tails and jumps.

**Losses:**
1. **Geometry.** Variance ⇒ one L2 projection per step, closed form. CVaR ⇒ a nonsmooth convex
   program per step (an LP via Rockafellar–Uryasev). The H0 principal-angle stability analysis is
   Hilbert-space geometry and **does not transfer**.
2. **Price linearity.** Variance ⇒ price is `E_Q[payoff]`. CVaR ⇒ an indifference-type price that
   depends on position size and sign.
3. **Tail sample size.** At α = 1% each local regression sees about αN observations. Foresight bias,
   `O(M/N)` under least squares, gets worse when the objective lives in the tail.
4. **Time consistency.** Iterated local CVaR ≠ global CVaR.

---

## 4. FLAG on the H0 finding — the signed minimal martingale measure

**Must be resolved before H1′ is registered.**

In discrete time the MMM density can be **signed**, producing negative prices for positive payoffs.
Back-of-envelope, GBM, one step:

```
density factor ≈ 1 − λ_t (ΔX − E_t ΔX) ≈ 1 − SR · √Δt · Z
SR = 2.5, n = 25 (√Δt = 0.2)  →  1 − 0.5 Z  <  0  when Z > 2  (≈ 2.3% per step, 25 steps)
```

This alternative explanation predicts **every** pattern reported in the H0 note: zero error at r = μ
(λ = 0, Q = P), error growing with Sharpe, improvement as n grows (SR·√Δt → 0), and negative call
prices. With discrete rebalancing GBM is incomplete, so the LRM price is the **discrete MMM price, not
Black–Scholes**. If so, the disentangling control does not discriminate: part of the −26% could be
the correct price of the quadratic criterion at finite Δt rather than method error.

**Decisive check (cheap):** compute the discrete-time MMM price **without a basis**, using exact
conditional expectations by quadrature or a fine grid, and compare HMC against it. If rich-basis HMC
converges to it rather than to BS, the finding is "the quadratic criterion in discrete time at high
Sharpe yields a signed measure", which is probably already known (to verify in Schweizer's work).

**Process note:** switching to CVaR *because* variance produced negative prices would be a forking
path that rescues a result. If the signed measure is the cause, that **is** the finding.

---

## 5. The technique from the ADIA Lab chapter

Macías & Zubelli, *Static Liquidation and Risk Management*, ADIA Lab volume (2025),
DOI 10.1142/9789819813049_0002. Only page 1 has been read in this session; the method below is as
described verbally by the author.

1. **Stage 1:** solve minimum variance → `w_var`.
2. **Stage 2:** `min_w CVaR_α(w) + λ ‖w − w_var‖₁`. CVaR is linear (Rockafellar–Uryasev) and the L1
   anchor is linear with auxiliary variables, so the whole problem is an LP. It uses both measures
   without mixing a quadratic objective into the LP.

**Exact-penalty property.** L1 is an exact penalty: there is a finite λ* with `w = w_var` exactly for
all λ ≥ λ*, and λ → 0 recovers pure CVaR. All content lives in λ ∈ (0, λ*). L1 also leaves many
components exactly at `w_var`, so only the ones CVaR "buys" move.

**Why it may have worked there and may not here.** If P&L is approximately elliptical, minimising
variance already minimises CVaR at fixed mean. A liquidation of mostly linear positions is close to
that. **Option hedging errors are not.** The discrete-rebalancing error contains `½Γ(ΔS)²`, which is
skewed. The property that made the technique reduce both risks is the one convex payoffs break.

Related prior art to check: Antonov, Lipton & López de Prado, chapter 3 of the same volume (weight
noise under estimated covariance; HRP vs Markowitz). Relevant to the noise of `φ_t` and to the
12-underlying case only. Also Lim, Shanthikumar & Vahn (2011) on CVaR fragility.

---

## 6. Transfer to HMC — two required modifications

### 6.1 CVaR does not identify the price

Each step has two blocks, value `C_t` and hedge `φ_t`, with
`ε = C_{t+1}e^{−rΔt} − C_t − φ_t ΔS`. CVaR is translation-equivariant: raising `C_t` by a constant
lowers the loss CVaR by the same constant. Minimising CVaR over the coefficients of `C_t` is
unbounded, or yields an arbitrary price. Least squares avoids this by forcing mean-zero error.

**Fix, LP-compatible:**
- Stage 2 chooses **only `φ_t`**.
- `C_t` is pinned by the orthogonality conditions `E[ε · K_a(S_t)] = 0` for every value-basis function
  `K_a`. These are linear equalities.
- `C_t` therefore remains a conditional expectation — the projection of `C_{t+1}e^{−rΔt} − φ_tΔX` on
  the value basis — which keeps the meaning of the price and much of the H0 analysis.

### 6.2 L1 on coefficients is basis-dependent

In liquidation, weights are positions, and `‖w − w_var‖₁` is essentially turnover. In HMC the
coefficients of an orthonormalised monomial basis have no meaning. A rescaling or rotation of the
basis changes the solution — a hidden researcher degree of freedom.

**Fix:** anchor in function space over the scenarios, `Σ_k |φ(S_t^k) − φ_var(S_t^k)|`. It is still
linear (N auxiliary variables) and invariant to the basis parameterisation.

---

## 7. What the technique does to the valuation

Because the projection is linear and `Δφ` is a function of `S_t` (approximate under a finite basis):

```
C_t^{cvar} − C_t^{var}  ≈  −(φ_t^{cvar} − φ_t^{var}) · E_t[ΔX]  +  (difference inherited from t+1)
```

- **μ = r (martingale):** `E_t[ΔX] = 0`, so the price is identical for every λ and α. Only residual
  risk is redistributed. Forced by construction — a unit test, not a finding.
- **With drift:** the price moves in proportion to hedge change × drift, which is the H0 regime, so
  the technique's price effect is confounded with the martingale-defect error unless measured on
  known truth.
- **Complete continuous-time market:** both hedges are perfect and coincide, and the price is BS.
  Differences exist only where incompleteness is material.

**Valuation gains:** a price meaningful to a downside-averse decision maker; possibly a lower risk
charge if the charge is tail-based; more stability than pure CVaR (the strongest argument).

**Valuation losses:** loss of linearity (bid ≠ ask, portfolio ≠ sum), so no longer an expectation
under any measure; loss of the Föllmer–Schweizer interpretation; α and λ become two knobs on the
reported number; higher residual variance by construction; in real options the exercise boundary can
move, which must be reported as a result.

**Conclusion reached:** the gain in valuation is likely small and the conceptual loss real. The
technique's value is in **hedging and reported residual risk**.

---

## 8. Scope decision (pending Lead sign-off at G0)

**Proposed 2026-09-19:** focus the paper on **hedging under incompleteness**, not pricing. Price is
pinned by orthogonality (§6.1) and no claim is made about it.

Grounds, recorded **before any run of the technique** so this is demonstrably not HARKing:
(i) the identity in §7 shows the price only moves through drift × Δφ; (ii) a hedge has a clean
out-of-sample metric — residual P&L on fresh simulated paths — while a price under incompleteness has
no observable truth.

**Market vs real options need different ladders — likely two papers.**
- *Market options:* traded implied vol exists, so **delta–vega is a mandatory rung**; deep hedging is
  the SOTA.
- *Real options:* no vol market, so the ladder is variance-HMC, pure CVaR, anchored CVaR, deep
  hedging.

Recommendation: a core paper on synthetic generators (§10) plus **one** application.

**The H0 martingale-defect finding does not belong in a hedging paper.** Keep it as a separate note,
resolved first against the signed-measure explanation (§4).

---

## 9. Estimating the tail — extension of the simplified PIT

The simplified PIT estimates `μ(S)` and `σ(S)` and standardises `z = (x − μ(S))/σ(S)`.

**Recommended order:**

1. **Location-scale with pooled tail (FHS-style).** Assume the law of z does not depend on S. Then
   `VaR_α(S) = μ(S) + σ(S)·q_α(z)` and `ES_α(S) = μ(S) + σ(S)·ES_α(z)`, with the tail estimated from
   **all** scenarios rather than about αN per node. Higher moments enter **as tests, not estimators**:
   add `E[(z³ − γ)·h(S)] = 0` and `E[(z⁴ − κ)·h(S)] = 0` to the moment system. Rejection means the
   tail shape depends on S.
2. **If rejected: joint VaR–ES regression** of `(VaR_α(S), ES_α(S))` by minimising FZ0 — strictly
   consistent for the pair (Fissler & Ziegel 2016; Dimitriadis & Bayer 2019). FZ0 is already in
   `src/scoring.py`, golden-tested.
3. **Cornish–Fisher for interpretation only.** Sample kurtosis has a variance governed by the 8th
   moment, which may not exist under heavy tails, and estimating it as a function of S is worse. CF
   quantiles are non-monotone outside a bounded skew/kurtosis region (Maillard 2012; modified ES in
   Boudt, Peterson & Croux 2008). If shape moments are needed, prefer **L-moments** (Hosking 1990).

**Hedging-specific complication.** The tail that matters is that of `ε(φ) = ΔC − φΔX`, which changes
with the φ being optimised. A univariate tail is not enough. Use **bivariate** standardised
residuals of (ΔC, ΔX), pooled across nodes. They feed the CVaR LP directly: the LP's scenarios are
the pooled z, mapped through each node's `μ(S)` and `Σ(S)`. **If the bivariate z are elliptical,
variance hedging already minimises CVaR** and all tail machinery adds nothing.

**Check before estimating:** under discrete rebalancing the leading error term is
`½Γ(ΔS² − E[ΔS²])`, a scaled χ²-type variable. Its skewness is **structural** and largely computable
from Γ (Greeks basis with the Gamma term, charter §7). If it dominates, the third moment needs no
estimation.

Every option above is one more specification: count them, and fix the one entering the paper before
seeing results.

---

## 10. Synthetic validation ladder — run in this order, never reordered

The target setting is non-Gaussian and incomplete. The Gaussian setting is where the right answer is
**known**, so it tests the machinery, not the thesis. The success criterion in the Gaussian rungs is
often **"no improvement"**: an apparent gain there is a bug.

| Rung | Generator | Known truth | Correct behaviour of the method |
|---|---|---|---|
| **V0** | none — unit tests | algebra | (a) μ = r ⇒ price identical for all λ, α; (b) λ ≥ λ* ⇒ φ = φ_var exactly; (c) λ = 0 ⇒ equals pure-CVaR LP; (d) golden tests of pinball / FZ0 / CVaR LP to 1e-10 |
| **V1** | GBM, fine rebalancing (Δt → 0) | BS price and delta; residual risk → 0 | All hedges converge to BS delta; **no method separates** from variance. A "gain" here fails the gate |
| **V2** | GBM, coarse discrete rebalancing | Exact quadratic hedge by quadrature (no basis); discrete MMM price (§4) | Stage 1 matches the exact quadratic hedge; error skewness matches the structural Γ prediction; **first rung where CVaR may legitimately differ**. Reference CVaR-optimal hedge by brute-force nested simulation at a few nodes |
| **V3** | Heston, vol-of-vol swept | Out-of-sample P&L on fresh paths | Hidden state outside the conditioning set; gain (if any) should grow with vol-of-vol |
| **V4** | Merton jump-diffusion | Out-of-sample P&L on fresh paths | Heavy tails; the regime CVaR exists for |

V1 is load-bearing, in the same way E1 is for the specification test: without it, gains in V3/V4 are
uninterpretable. V2 also answers the §4 flag.

---

## 11. Draft hypotheses, ladder, kill criteria (NOT registered)

**Research question (draft):**

> In incomplete markets, does a CVaR-minimising hedge anchored in L1 to the minimum-variance hedge
> reduce out-of-sample tail risk more than (a) the minimum-variance hedge and (b) unanchored CVaR, at
> a bounded cost in variance?

```
H1: Where the hedging error is skewed (convex payoff, discrete rebalancing, jumps), the
    out-of-sample residual CVaR_α of the anchored hedge is below that of the min-variance hedge.
  Metric:        out-of-sample residual CVaR_α on fresh paths; frontier (variance, CVaR_α)
  Test:          DM pairwise; MCS across the ladder; >= 10 seeds, median + IQR
  Falsified if:  gap within the across-seed IQR on V3 and V4

H2: The anchor matters: at equal validation CVaR, the anchored hedge has lower out-of-sample
    dispersion than pure CVaR (lambda = 0).
  Falsified if:  lambda = 0 matches the anchored hedge out of sample. Publishable null.

H3 (control): Where the error is near-elliptical (V1), the three methods do not separate.
  Falsified if:  any method separates in V1 -> harness bug, stop.
```

λ and α are selected **once** on a validation block and frozen; the full λ path is reported. Tail
estimates of the residual are scored with FZ0.

**Benchmark ladder (real-options version):**
1. Trivial floor — 2015 pipeline as published.
2. Industry standard — variance-HMC with two-pass independent paths.
3. Steelmanned SOTA — pure local CVaR (Pochart–Bouchaud); deep hedging with a CVaR objective, equal
   tuning budget logged. Market-options version adds **delta–vega**.
4. **Ablation — λ = 0 (no anchor).** The most informative row.

**Kill criteria:**
- **KA** Measured skewness of the local hedging error is low across V2–V4 ⇒ nothing to beat variance
  on. Stop before writing the LP.
- **KB** Anchored ≈ pure CVaR out of sample ⇒ the anchor adds nothing. Publishable null.
- **KC** Deep hedging dominates across the whole range ⇒ the paper becomes "when an LP suffices vs a
  network". Also publishable.

Disclosed integers: specifications evaluated; test-set evaluations.

---

## 12. Conflicts and independence

- The technique is the author's own (ADIA Lab chapter, with Zubelli) and would be applied to the
  author's own 2015 method (Brigatti, Macías, Souza & Zubelli). Double self-citation.
- Per charter §10: the Risk agent and the Replication Referee are **not told** that the method or the
  audited paper is the author's.
- The anchored estimator is shrinkage toward a prior. The author's VaR paper (*Stability Is Not
  Evidence*) documents exactly this artefact class. H2 and the λ = 0 ablation exist to test it.

---

## 13. Open items, in order

1. **Resolve §4** — discrete MMM price by quadrature vs HMC. Decides what the H0 note is.
2. **Skewness pre-test** — skew and kurtosis of the local min-variance hedging error on V2, V3, V4,
   compared with the structural Γ prediction. May end the project (KA).
3. **Lead: scope decision** (§8) — hedging focus; market vs real options; one application.
4. **Read the full ADIA chapter** (pp. 53–86) and confirm the objective and the λ selection rule as
   described in §5.
5. **Literature to read before claiming anything:** Pochart & Bouchaud (2004) estimation step;
   Buehler et al. (2019) deep hedging; tracking-error / turnover-constrained CVaR portfolios (is the
   L1 anchor already known?); Schweizer on signed MMM in discrete time.
6. Write `02-research/hypotheses.md`, committed and dated, before any evaluation.

### References cited in this session (all UNVERIFIED — from memory, not retrieved)

Avellaneda, Levy & Parás (1995) · Barone-Adesi et al. (1999) FHS · Boudt, Peterson & Croux (2008) ·
Buehler, Gonon, Teichmann & Wood (2019) · Dimitriadis & Bayer (2019) · El Karoui, Jeanblanc &
Shreve (1998) · Fissler & Ziegel (2016) · Föllmer & Leukert (1999, 2000) · Hosking (1990) ·
Hull & White (2017) · Lim, Shanthikumar & Vahn (2011) · Maillard (2012) · Pochart & Bouchaud (2004,
VERIFIED in `moment-hmc-literature.md`) · Rockafellar & Uryasev (2000) · Ruf & Wang (cited in the
charter) · Schweizer (1995).

---

## 14. Why two risk measures exist, and what a family of prices means (added 2026-09-28)

### 14.1 The two criteria answer different questions

- **Variance** measures the dispersion of the replication error. It is symmetric because its question
  is "how far is my portfolio from perfect replication?", and a favourable deviation is still a
  replication error. It carries the quadratic-hedging apparatus: Föllmer–Schweizer, the minimal
  martingale measure, a linear price, and `φ = cov/var` in closed form.
- **CVaR** measures the expected loss in the worst α% of outcomes. Its question is "how much capital
  do I need if this goes wrong?". It is coherent and subadditive, which is why regulators use it.

### 14.2 Both are used, in different departments — this is the practical motivation

Not "the market picks one". The same book is hedged on one criterion and charged on the other:

- The **desk** hedges with a model delta, in practice a dispersion criterion close to the
  minimum-variance delta. The P&L it watches is the variance of the hedging error.
- **Risk and capital** charge on the tail. Basel's trading-book revision moved from VaR to expected
  shortfall at 97.5%, and CCP margin models are tail-based. **(To verify before citing.)**

**Nobody measures the gap between the two.** That is the concrete relevance of the construction, and
it is stronger than the abstract statement "variance and CVaR have no known relation away from
normality".

### 14.3 Operational differences

| | Variance | CVaR |
|---|---|---|
| What it sees | the whole distribution | only the ~αN tail scenarios |
| Gains | penalised | ignored |
| Program | QP, closed form, unique solution | LP, vertex solution |
| Identification | delta determined across the state | **undetermined away from the tail** |
| Estimation noise | low | high; fragile as an objective (Lim, Shanthikumar & Vahn 2011) |
| Used for | replication and price | capital and margin |

### 14.4 When the choice does not matter

If the distribution is elliptical, CVaR is an affine function of the mean and standard deviation, so
minimising variance **is** minimising CVaR. Under Gaussian returns the two hedges coincide and the
anchored method has nothing to do. **This is the control, not a failure.**

They separate exactly where options live: discrete rebalancing (the asymmetric `½Γ(ΔS)²` term),
heavy tails, jumps. There, choosing one criterion leaves an exposure in the other that the objective
being optimised never reports.

### 14.5 Why a third construction

1. **The trade-off is not known in advance.** How much variance a unit of CVaR costs is an empirical
   quantity. The γ path traces the frontier; with a single criterion the choice is made blind.
2. **It allows hedging on the axis capital is charged on while bounding the dispersion cost.** The
   2015 chain `‖ΔW^a‖₂ ≤ ‖ΔW‖₂ ≤ ‖ΔW^a‖₂ + ‖ΔW − ΔW^a‖₁` is exactly that bound.
3. **Identification.** Pure CVaR leaves the delta loose away from the tail; the anchor pins it. Without
   it, the CVaR hedge moves in regions its objective never looked at, for numerical rather than
   economic reasons.

### 14.6 The consequence for valuation: a family, not a number

One payoff now yields a **family of (price, delta) pairs indexed by (γ, α)**. This must be stated in
the paper and in the talk, not left for a referee:

- The price under a tail criterion is **not an expectation under any measure**. It is
  indifference-like: it depends on the sign and the size of the position, so bid ≠ ask, and the price
  of a portfolio is not the sum of the prices.
- Only the γ → variance end has the Föllmer–Schweizer interpretation (minimal martingale measure,
  linear price).
- Therefore **the deliverable is a curve plus a residual-risk report, not a single number.** For each
  γ: the price, the delta, and both the variance and the CVaR of the residual, out of sample.

### 14.7 The residual exposure is the actual output

In an incomplete market the residual risk is non-zero by construction — that is what incompleteness
means. The literature usually reports the price and omits it. Reporting both, on both axes, says
whether the price is the cost of a nearly replicable claim or of a mostly unhedged position with a
number attached.

**Process constraint:** γ encodes the investor's risk preference. It is declared in advance and
selected once on a validation block. Choosing γ after seeing which value makes the method look best
is a forking path, and the whole point of reporting the frontier is that no such choice is needed.

---

## 15. Points the paper must contain (added 2026-09-28)

Derived from §14. These are required sections or claims, not optional material. Each exists because
a referee will otherwise raise it.

1. **Motivation from practice, in the introduction.** The same book is hedged on a dispersion
   criterion and charged capital on a tail criterion, and the gap between them is not measured. This
   replaces the abstract statement "variance and CVaR have no known relation away from normality",
   which is true but does not tell the reader what it costs them.
2. **The elliptical control, stated early.** Under elliptical returns the two criteria coincide, so
   the construction must add nothing there. Any measured gain in that regime is a bug. Presented as
   a validity check on the harness, never buried.
3. **Where the criteria separate, and why.** Discrete rebalancing (the asymmetric `½Γ(ΔS)²` term),
   heavy tails, jumps. Options live there; that is the scope of the contribution.
4. **The identification claim.** Away from the tail the CVaR objective leaves the hedge
   underdetermined; the anchor pins it. Requires: a figure showing the fitted delta departing from
   the variance solution far out of the money, and a statement that this is a vertex-selection
   artefact of the LP, not an economic choice. **This is probably the paper's real contribution.**
5. **A section on the plurality of prices.** One payoff, a family of (price, delta) pairs indexed by
   (γ, α). Only the variance end has the Föllmer–Schweizer interpretation. Away from it the price is
   indifference-like: sign- and size-dependent, bid ≠ ask, not additive across a portfolio. Concede
   this in the paper rather than let a referee find it.
6. **The deliverable is a frontier plus a residual-risk report.** For every γ: price, delta, and both
   the variance and the CVaR of the residual, out of sample. Never a single operating point.
7. **The residual exposure reported as a result.** Incompleteness means the residual is non-zero by
   construction; the literature reports the price and omits it. Reporting both axes tells the reader
   whether the price is the cost of a nearly replicable claim or of a mostly unhedged position.
8. **γ is a declared preference, not a fitted parameter.** Selected once on a validation block, fixed
   in advance, full path reported. Choosing γ after seeing which value flatters the method is a
   forking path.
9. **The American case.** What continuation value the intrinsic value is compared against when it
   comes from a tail criterion rather than a conditional expectation. Analytical section; may precede
   any computation.
10. **The two disclosed integers**, per the project non-negotiables: specifications evaluated,
    test-set evaluations.

**Figure candidate (the talk's central slide):** the out-of-sample variance–CVaR frontier, with the
three 2015 models (VM, ESM, VESM) marked on it and the γ path drawn through. It shows in one image
that the price is not unique, that the choice is a preference rather than a technique, and what
moving between the two axes costs.

**11. The institutional argument belongs in the Discussion, not the abstract (author's decision,
2026-09-28).** The observation that the same book is hedged on a dispersion criterion by the desk and
charged capital on a tail criterion by risk — and that nobody measures the gap — is the author's own
framing and is to be developed as a named part of the Discussion, not compressed into the abstract.
Two reasons: it is an empirical claim about practice and needs sources, which the abstract has no
room for; and it reads as the paper's interpretive contribution, which is where a Discussion earns
its place.

To verify before citing: Basel's trading-book revision replacing VaR 99% with expected shortfall at
97.5% (primary source BCBS d457, not a secondary summary); CCP margin models as tail-based. Both are
currently UNVERIFIED in this project.

The abstract keeps only the mechanical statement — each criterion leaves an exposure in the other
that it never reports — which needs no citation.

---

## 16. Pochart & Bouchaud (2004) read in full — three corrections (added 2026-09-28)

Source: arXiv cond-mat/0308570 (preprint version, hosted by CFM), read in full this session.
**VERIFIED.** Published as *Quantitative Finance* 4(5), 607–618 (2004). Supersedes the
abstract-level entry in `moment-hmc-literature.md`.

### 16.1 Their justification for the tail criterion

Stated, in their own order:

1. **Incompleteness first.** Without replication, no-arbitrage no longer yields a unique price;
   additional criteria tied to the agent's risk preferences must be introduced, and the absence of
   perfect replication implies an intrinsic residual risk.
2. **Two objections to variance, not one.** The risk function is quadratic and therefore penalises
   both profits and losses; and a quadratic risk measure does not strongly penalise extreme risks.
   The second objection is the stronger one and was missing from our framing.
3. **Positive justification: mark-to-market control.** Minimising `(Δ₀ − ΔW)^q₊` with q = 1 is
   financially sensible because one controls, in a marked-to-market way over the whole life of the
   option, the occurrence of downside moves; a large negative Δ₀ targets extreme losses.
4. **Their validation is our elliptical control.** Under Black–Scholes, where replication is
   possible, they expect and find that all strategies look very similar. Differences appear only
   under fat tails, where larger |Δ₀| gives a flatter φ(x) — a lower Gamma — which also reduces
   transaction costs.

**Technical difference from the 2015 draft:** they FIX the threshold Δ₀; the 2015 draft follows
Rockafellar–Uryasev and minimises over v as well. Their objective is a lower partial moment; the
2015 ESM is CVaR proper. The two are not the same objective and the paper must say so.

### 16.2 CORRECTION to §6.1 — pricing by projection is theirs, not ours

Their algorithm is already two-stage: first the φ coefficients minimising the shortfall, then, using
that the local wealth balance must have zero mean, the value coefficients γ by ordinary least
squares. **The fix proposed in §6.1 of these notes — let the tail criterion choose only the hedge and
pin the price by projection — is Pochart & Bouchaud's own construction. Cite it; do not claim it.**

### 16.3 CORRECTION to §14.6 — non-additivity is theirs too

They state that unlike the Black–Scholes case, where the optimal strategy for a portfolio is the
linear sum of the individual hedges, extreme-value hedges compose non-linearly. Our plurality-of-
prices section must cite them for this point.

### 16.4 The identification claim becomes a TEST of a published claim — and this is better

They interpret the flattening of φ under tail hedging as economics: hedging extreme losses implies a
lower Gamma. **Our hypothesis is that part of that flattening is underdetermination** — away from the
tail the objective sees nothing and the LP settles on an arbitrary vertex.

The anchor separates the two explanations. What survives anchoring is the economic effect they
describe; what disappears was degeneracy. Both outcomes are publishable, and the question is sharper
than proposing a construction: it re-examines a twenty-year-old published interpretation.

Caveat to handle: their basis is 20 piecewise-linear/quadratic functions with adaptive breakpoints,
and their objective fixes Δ₀. Our test must replicate their setup before attributing anything, or the
difference could be ours, not theirs.

### 16.5 Consequence for the 2015 draft

**Pochart & Bouchaud already evaluated out of sample in 2003**: they optimise on one set of paths and
then simulate a new set to compute performance, explicitly using different paths for optimisation and
for backtesting. This makes defect B1 of the 2015 draft harder to excuse — the field standard existed
in the paper the draft builds on — and confirms that the honest-labelled preprint is the right route.
