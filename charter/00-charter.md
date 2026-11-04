# Charter — anchored-hedging-hmc

**Status: pre-G0. Draft for G0. NOT approved. NOT pre-registered. Unsigned.**

Every item below is drawn from `research/working-notes.md` (cited by section as "notes §N"). Nothing
here is a result. No hypothesis is registered by this document; registration happens in
`research/hypotheses.md` after G0.

**Notation.** γ denotes the weight on the L1 anchor to the minimum-variance hedge (called λ in notes
§§5, 10, 11); γ = 0 is unanchored CVaR. α is the CVaR tail level.

---

## 1. Research question

In incomplete markets, how much of the flattening of the tail-optimal hedge reported by Pochart &
Bouchaud (2004) is the economics of hedging extreme losses, and how much is underdetermination of the
shortfall objective away from the tail?

Basis (notes §16.4): Pochart & Bouchaud interpret the flatter φ(x) — lower Gamma — produced by tail
hedging as economics. The competing explanation is that away from the tail the objective sees no
scenarios and the LP settles on an arbitrary vertex. The L1 anchor to the minimum-variance hedge
separates the two: what survives anchoring is the economic effect; what disappears was degeneracy.
Both outcomes are publishable.

**Scope (decided by the Lead, 2026-10-17):** hedging under incompleteness, not pricing. The price
gap between the variance and the shortfall criteria appears in the motivation only, as a
consequence of the hedge disagreement; no result about the price is claimed or reported (notes §8).
The price is pinned by a constraint on the local error — projection or a single mean condition, to
be decided (§7 item 7). The construction is Pochart & Bouchaud's own and is cited, not claimed
(notes §6.1 as corrected by §16.2).

## 2. Why it matters

- **Two criteria answer different questions** (notes §14.1). Variance measures the dispersion of the
  replication error; CVaR measures the expected loss in the worst α of outcomes. Under elliptical
  distributions they coincide; they separate exactly where options live — discrete rebalancing (the
  asymmetric `½Γ(ΔS)²` term), heavy tails, jumps (notes §14.4). Choosing one leaves an exposure in
  the other that the optimised objective never reports.
- **Why a third construction** (notes §14.5): (1) the variance–CVaR trade-off is an empirical
  quantity, and the γ path traces the frontier instead of choosing blind; (2) it allows hedging on the
  tail axis while bounding the dispersion cost; (3) identification — pure CVaR leaves the delta loose
  away from the tail, and the anchor pins it.
- **Deliverable is a frontier, not a number** (notes §§14.6–14.7, 15.6): for every γ, the price, the
  delta, and both the variance and the CVaR of the residual, out of sample. One payoff yields a family
  of (price, delta) pairs indexed by (γ, α); only the variance end has the Föllmer–Schweizer
  interpretation.

**Framing — decided by the Lead, 2026-10-17; requires sources before use** (notes §14.2, §15
item 11). The institutional argument — the desk hedges on a dispersion criterion, risk and capital
are charged on a tail criterion, and the gap between them is not measured — is the framing of the
RiO 2026 talk and of the Introduction. It motivates the question in §1; it is not the claim under
test, and no result is stated about it. The falsifiable question remains §1. Its factual premises
(Basel trading-book revision to expected shortfall at 97.5%, primary source BCBS d457; CCP margin
models as tail-based) are **UNVERIFIED** and must be verified against primary sources before the
talk abstract is submitted (deadline 27 November 2026). The abstract keeps the mechanical statement
that each criterion leaves an exposure in the other that it never reports.

## 3. Benchmark ladder

1. **Variance HMC** (Potters–Bouchaud–Šestović).
2. **Local shortfall as Pochart & Bouchaud specify it**, replicated including their fixed threshold
   Δ₀ and their 20-function adaptive-breakpoint basis (notes §16.4 caveat: replicate their setup
   before attributing anything, or the difference could be ours, not theirs).
3. **CVaR proper**, minimised over v (Rockafellar–Uryasev), as in the 2015 draft. Not the same
   objective as rung 2 — a lower partial moment at fixed Δ₀ vs CVaR — and the paper says so
   (notes §16.1).
4. **Ablation: anchored, at γ = 0** — the informative row (notes §11).
5. **Deep hedging with a CVaR objective**, equal tuning budget logged.

If the market-options application is chosen (§7), **delta–vega is a mandatory additional rung**
(notes §8).

The anchor is in function space over the scenarios, `Σ_k |φ(S_t^k) − φ_var(S_t^k)|`, not on basis
coefficients, so that the result is invariant to the basis parameterisation (notes §6.2).

## 4. Controls

**The elliptical / Black–Scholes rung is a gate, not a finding.** Where the error is near-elliptical
the correct behaviour is **no separation between methods**; an apparent gain there is a harness bug,
and work stops until it is found (notes §§10, 14.4, 15.2). Pochart & Bouchaud report the same check:
under Black–Scholes all strategies look very similar (notes §16.1 item 4).

Validation ladder, run in this order, never reordered (notes §10):

| Rung | Generator | Known truth | Correct behaviour |
|---|---|---|---|
| V0 | none — unit tests | algebra | μ = r ⇒ price identical for all γ, α; γ ≥ γ* ⇒ φ = φ_var exactly; γ = 0 ⇒ equals pure-CVaR LP; golden tests of pinball / FZ0 / CVaR LP to 1e-10 |
| V1 | GBM, fine rebalancing | BS price and delta; residual → 0 | all hedges converge to BS delta; no method separates |
| V2 | GBM, coarse discrete rebalancing | exact quadratic hedge by quadrature; discrete MMM price | stage 1 matches the exact quadratic hedge; error skewness matches the structural Γ prediction; first rung where CVaR may legitimately differ |
| V3 | Heston, vol-of-vol swept | out-of-sample P&L on fresh paths | gain (if any) grows with vol-of-vol |
| V4 | Merton jump-diffusion | out-of-sample P&L on fresh paths | heavy tails; the regime CVaR exists for |

Out-of-sample evaluation on fresh paths is the field standard since Pochart & Bouchaud (notes §16.5).

## 5. Kill criteria (restated for this framing; from notes §11)

- **KA — nothing to separate.** Measured skewness of the local minimum-variance hedging error is low
  across V2–V4. The tail and variance hedges then coincide up to noise, and there is no flattening to
  attribute. Stop before writing the LP.
- **KB — the anchor changes nothing.** The anchored hedge matches γ = 0 out of sample, i.e. the
  flattening survives anchoring intact. Then underdetermination is not material and Pochart &
  Bouchaud's economic interpretation stands. Publishable null.
- **KC — deep hedging dominates** across the whole range. The paper becomes "when an LP suffices vs a
  network". Also publishable.
- **Gate (not a kill):** any separation between methods on V1 is a harness bug — stop and fix.

γ and α are declared in advance, selected once on a validation block and frozen; the full γ path is
reported (notes §§11, 14.7, 15.8). Disclosed integers: specifications evaluated; test-set evaluations
(notes §15 item 10).

## 6. Related work kept outside this paper

The H0 martingale-defect finding does not belong in a hedging paper (notes §8). It is resolved first,
in a separate note, against the signed-minimal-martingale-measure explanation (notes §4, §13 item 1).

## 7. Open decisions for the Lead

1. **Scope — DECIDED 2026-10-17:** hedging, not pricing; the price gap appears in the motivation
   only (§1). Proposed 2026-09-19, before any run of the technique.
2. **Market vs real options.** Different ladders; likely two papers. Recommendation in the notes: a
   core paper on synthetic generators plus one application (notes §8).
3. **Co-authorship of the RiO 2026 talk:** whether Jorge P. Zubelli co-authors, given that this work
   audits a construction he co-authored (2015 draft; ADIA chapter).
4. **The American-exercise section:** what continuation value the intrinsic value is compared against
   when it comes from a tail criterion rather than a conditional expectation (notes §15 item 9).
   Analytical; may precede any computation.
5. **LP solver choice.** Not made; `requirements.txt` carries no solver until it is. The 2015 code
   used Gurobi (`option_pricing_hmc/article/Examples/Bases/creategurobilp.m`); a licence-free solver
   is required for the one-command reproduction path.
6. **Process standards and role agents** (`process/standards/`, `process/agents/`): to be written
   for this project; nothing is imported from other repositories.
7. **Price constraint — projection or single mean condition.** §1 states projection
   (orthogonality of the local error to the value basis: one condition per value-basis function).
   The 2015 anchored solver (`option_pricing_hmc/article/Examples/Bases/optionvares.m`) imposes a
   single condition, `Aeq = [mean(M1), mean(M2), …]`, `beq = mean(C2)`. These are different
   constructions. Choose one before G0 and state it in §1.
8. **Anchor space.** §3 states the anchor on φ alone, `Σ_k |φ(S_t^k) − φ_var(S_t^k)|`. The 2015
   solver anchors `W'(x − pa)` with `W = V·S` from the SVD of `[M1, M2]`, i.e. on the fitted values
   of value and hedge jointly. Decide which, and align §3.
9. **Sign bound on coefficients.** The 2015 solver sets `LB = zeros(nv,1)` — every basis
   coefficient ≥ 0 — with the unconstrained alternative commented out. A sign bound can flatten φ by
   itself: a third explanation for the flattening in §1, alongside economics and underdetermination.
   Either remove it, or keep it and add an ablation that relaxes it. Decided before any rung 2–4
   result is attributed.
10. **Reference version of the 2015 solver.** `Examples/Bases/optionvares.m` and
    `Examples/Example01/optionvares.m` in `option_pricing_hmc` differ. Name the one the 2015 draft's
    figures came from; replicate that one.

## 8. Declared conflicts

- The anchor is the authors' own construction (2015 draft, Macías & Zubelli; ADIA Lab chapter,
  Macías & Zubelli 2025), applied to the author's own 2015 method (Brigatti, Macías, Souza &
  Zubelli). Double self-citation (notes §12; `research/prior-art-2015.md`).
- The paper tests a published interpretation by Pochart & Bouchaud (2004).
- The anchored estimator is shrinkage toward a prior — the artefact class the author's VaR paper
  (*Stability Is Not Evidence*) documents. The γ = 0 ablation exists to test it (notes §12).
- Per notes §12, the Risk agent and the Replication Referee are **not told** that the construction or the audited method is the operator's.

---

## Amendments

### Amendment A1 — 2026-11-03 (Lead)
What changes: the anchor of case 3 is ‖W'(q − q*)‖₁ on the stacked coefficients q = (θ, ψ), with
W = VΛ^½ from (1/N) h'h = VΛV' (theory.md §3.0), not the function-space anchor
Σ_k |φ(S_t^k) − φ_var(S_t^k)| of §3. The price condition is projection (K'J = 0) in all three
cases; the benchmark ladder is the path-wise one (PBS variance; Rockafellar–Uryasev ES scenario by
scenario).
Why: the anchor is the L1 counterpart of the exact identity
(1/N)‖hq − y‖² = (1/N)‖hq* − y‖² + ‖W'(q − q*)‖², so the penalty measures the excess variance over
the optimum in its own principal axes (Lead, 2026-11-03).
Consequence: the invariance to the basis parameterisation claimed in §3 no longer holds; the L1
norm depends on the principal axes, hence on the basis. Results are stated for hinge16 only
(research/hypotheses.md, H1).
What was already observed when this was decided: case-1 and case-2 validation results
(validation-classical.md); no case-3 result on validation or test paths.

## Sign-off

| Role | Name | Date | Decision |
|---|---|---|---|
| Lead | — | — | — |
| Risk (veto holder) | — | — | — |
