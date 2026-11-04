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

(none)
