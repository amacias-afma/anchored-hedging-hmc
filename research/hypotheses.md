# Hypotheses — anchored-hedging-hmc

**Status: REGISTERED 2026-11-03 (H1), approved by the Lead, before any test-set evaluation.**
Append-only from this commit on; changes are dated amendment blocks below.

Context at registration (disclosed): cases 1 and 2 were validated on validation paths
(research/validation-classical.md, results seen). For case 3, one in-sample timing run on V4 seed 0
training paths located the saturation of γ between 1 and 3 and fixed the grid G. A validation sweep
(eval offset 5000, seeds 0–2) was running when this was written; its results had not been looked at.
The test set (eval offset 9000) has never been evaluated.

## H1 — the anchor keeps the tail gain at a fraction of its variance cost

Setting (fixed): path-wise HMC, theory.md §3.0; basis hinge16 (validation-classical.md basis rule);
projection price condition in all cases; α = 0.975; N = 15,000 training paths, seeds 0–9;
evaluation on 20,000 fresh paths per seed. Generators V2 (GBM, n = 12), V4 (Merton, n = 12),
V1 (GBM, n = 52, control). Sides: seller and buyer. Grid
G = {0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1} plus γ = ∞ (case 1).

Per seed, cell (generator, side) and γ, out of sample:
ES(γ) = mean over dates t = 1..n−1 of the cross-sectional ES_α of the local loss −ε·ΔW_t;
V(γ) = mean over the same dates of the cross-sectional variance of ΔW_t.
Retained tail gain R_ES(γ) = [ES(∞) − ES(γ)] / [ES(∞) − ES(0)];
variance cost R_V(γ) = [V(γ) − V(∞)] / [V(0) − V(∞)].

γ̂ per cell is selected ONCE on validation paths (eval offset 5000, seeds 0–2) as the γ in
G \ {0} that maximises the median of R_ES − R_V, and frozen before any test-set evaluation.

H1: In each cell with detectable separation, the anchored hedge at γ̂ keeps at least half of the
    out-of-sample tail gain of pure ES while paying at most half of its variance cost.
  Metric:        R_ES(γ̂), R_V(γ̂) per seed on TEST paths (eval offset 9000), 10 seeds.
  Test:          median over seeds; one-sided sign test (10 seeds) that ES(γ̂) < ES(∞), α = 0.05
                 (≥ 9/10 seeds).
  Falsified if:  median R_ES(γ̂) < 0.5, or median R_V(γ̂) > 0.5, or the sign test fails, in that cell.
  Registered:    2026-11-03, before any test-set evaluation.

Interpretation (charter §1). H1 true in a cell: most of the variance cost of pure ES buys no
out-of-sample tail protection — underdetermination away from the tail. H1 false: the ES gain is not
separable from its variance cost at any γ in G — consistent with Pochart & Bouchaud's economic
reading (KB, publishable null).

Stopping rules.
S1 A cell where ES(0) < ES(∞) in fewer than 9/10 test seeds is reported "no detectable
   separation"; H1 is not evaluated there (neither pass nor fail). Expected candidates: V2 buyer.
S2 Control V1: every quantity is reported; the separation |ES(0) − ES(∞)| / ES(∞) must be smaller
   on V1 than on V2 for each side (median). If not, stop: harness bug (charter gate).
S3 No other γ, α, basis or generator is evaluated on TEST under H1. Any further test run is a new
   dated amendment and is counted.

Reported but not tested (descriptive): the full frontier (ES, V) over G per cell with median and
IQR; mid-life hedge slope (φ(110) − φ(90))/20 at t = T/2 against γ (the flattening); terminal-P&L
std and ES; price against γ (motivation only, no claim, charter §1 scope).

Disclosure integers for this registration: specifications evaluated on TEST = 3 generators ×
2 sides × 9 values of γ = 54; test-set evaluations = 1.

Known limits, stated now: (i) the L1 norm of W'(q − q*) depends on the basis parameterisation
(theory §3.0); results are for hinge16 only. (ii) Training paths for validation and test runs share
seeds; the two differ only in the evaluation paths. (iii) R ratios are unstable where ES(∞) − ES(0)
is small; S1 handles that.

## Amendments

### Amendment A1 — 2026-11-04 (Lead): steelman benchmark and H1b
What changes: one benchmark rung is added — **regularised pure ES**, case `es_reg` in
`src/anchored_hedging/pathwise.py`: ES_α(L(ψ)) + λ Σ_{j≥2} rms(X_j)|ψ_j| over the hinge (kink)
coefficients of the hedge, i.e. an L1 total-variation penalty on the hedge's slope that uses no
variance information. Same LP class, same basis, data, price condition and metrics as case 3.
Grid Λ = {0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1} (8 values, the same budget as G), log-spaced to
span its own range: one in-sample probe on V4 seed 0 training paths showed its ES rising from the
pure-ES level at λ = 0.01 to far above it at λ = 1. λ̂ per cell is selected ONCE on validation paths
(offset 5000, seeds 0–2) by the rule used for γ̂ (max median R_ES − R_V, λ > 0), and frozen before
any test evaluation of this rung. Cells: V2 and V4 only, both sides (V1 is not re-run).

H1b: In each cell, the anchor at γ̂ beats the regularised pure ES at λ̂ on the registered score.
  Metric:        S = R_ES − R_V per seed on TEST (offset 9000, seeds 0–9), both computed against the
                 same ES(0), ES(∞), V(0), V(∞) of that seed; D = S_anchor(γ̂) − S_reg(λ̂).
  Test:          one-sided sign test on D over 10 seeds, α = 0.05 (D > 0 in ≥ 9/10).
  Falsified if:  D > 0 in fewer than 9/10 seeds, in that cell.
  Registered:    2026-11-04, before any validation or test evaluation of `es_reg`.
Interpretation: H1b true → the gain of the anchor is not reproduced by generic regularisation of the
tail LP; H1b false → at least part of what H1 showed is regularisation, and the paper says so.
Also reported (not tested): whether `es_reg` at λ̂ itself meets H1's conditions.

Why: steelman the benchmark (project rule). H1 showed the anchored hedge beating pure ES on its own
objective out of sample on V2 (R_ES > 1), which a regulariser of any kind could also produce.
What was already observed when this was decided: H1's full test result (research/results-h1.md).
Nothing about `es_reg` beyond the single in-sample probe above.
Disclosure after this amendment: specifications evaluated on test = 54 + 2 cells × 2 sides × 7
values of λ > 0 = 82 (λ = 0 and ∞ coincide with H1's cases and are recomputed, not new);
test-set evaluations = 2.

### Amendment A2 — 2026-12-26 (Lead): reporting status of the blend and L2 rivals
What changes: nothing is evaluated. The per-date blend (`mix`) and the exact L2 anchor (`anchor_l2`)
are reported in the paper as exploratory, on validation paths only (selection on set A, scoring on
set B), with the rules and results of `research/f1-rivals-exploratory.md`,
`research/f1-nig-exploratory.md`, `research/stability-exploratory.md` and
`research/execution-cost-full-exploratory.md`. No hypothesis about them is tested, and no claim of
superiority, equivalence or separation by side is made. The observation that the terminal ordering
splits by side was read off those results and is stated as such.
Conditions set by the Lead on approval:
  1. Status only: no new decision rule and no evaluation on TEST.
  2. This amendment is dated after the results it covers. It is not a pre-registration of them and
     the paper does not present it as one.
  3. The results that go against the anchor are reported with the rest, including the cells where
     the L2 anchor scores above the L1 anchor and the cell where the blend scores above the anchor.
Why: the blend is the natural rival of the anchor (in sample it meets H1's thresholds for
w in [0.5, 0.71]); leaving it out would be a win against a weaker benchmark.
What was already observed when this was decided: all results in the notes above.
Not done, and requiring a new dated amendment before any run: evaluating either rival on TEST.
Disclosure after this amendment: specifications evaluated on test = 82; test-set evaluations = 2
(unchanged).
