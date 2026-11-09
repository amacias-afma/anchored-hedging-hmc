# H1 — result (test set, 2026-11-04)

Registered 2026-11-03 (research/hypotheses.md, commit d74847a); γ̂ frozen on validation (3a807f1);
single test run, eval offset 9000, seeds 0–9. Evaluation by `notebooks/evaluate_h1.py`, committed
before the test outputs were read. Sources: results/h1_evaluation.csv, results/h1_s2_control.csv,
results/h1_frontier.csv, results/disclosure_counts.csv.

**Verdict: H1 holds in all four cells** (V2 and V4, seller and buyer). In every cell the anchored
hedge at γ̂ keeps more than half of the pure-ES out-of-sample tail gain at less than half of its
variance cost, and beats the variance hedge on local ES in 10/10 seeds (one-sided sign test
p = 0.001). S1: separation detectable in every cell. S2 (control V1): passes, narrowly on the buyer
side.

Disclosure: specifications evaluated on test = 54; test-set evaluations = 1.

Points a referee will raise (Risk), stated now:
1. R_ES > 1 on V2: the anchored hedge beats pure ES on its own objective out of sample. Pure ES at
   α = 0.975 with N = 15,000 fits ~375 tail scenarios and overfits; the anchor acts as a
   regulariser. A steelmanned benchmark is a regularised pure ES (e.g. a ridge on ψ or a smaller
   basis at equal tuning budget). Without it, part of the gain may be "any regularisation", not
   "this anchor". Not evaluated; it would be a new specification.
2. The absolute V2 gains are small (local ES −1.6 % to −2.3 % vs the variance hedge); the result is
   about the shape of the trade-off, not about large tail savings, except V4 buyer (−26 %).
3. **[Corrected 2026-11-09, see below.]** Charter §1 is framed around the *flattening* of the ES hedge. Descriptively, pure ES here does
   not flatten the mid-life delta: buyer slopes are steeper than the variance hedge's, seller slopes
   about equal. The reading of H1 as "underdetermination" must be stated in terms of the variance
   cost removed, not of a flatter delta.
4. Basis dependence of the W-anchor (charter A1): results hold for hinge16 only.

## H1b — steelman benchmark (test set, 2026-11-05)

Registered as amendment A1 (5a30e88); λ̂ frozen on validation (95402b5); evaluation by
`notebooks/evaluate_h1b.py`, committed before any es_reg result. Source: results/h1b_evaluation.csv.

**Verdict: H1b holds in 3 of 4 cells, falsified on V2 buyer.** The anchor at γ̂ beats the
regularised pure ES at λ̂ on S = R_ES − R_V in 10/10 seeds on V2 seller, V4 buyer and V4 seller
(p = 0.001). On V2 buyer it does not (4/10 seeds): there the regulariser keeps more of the tail gain
(R_ES 1.55) at a larger variance cost (R_V 0.58), and the two scores are not separable.

What this changes in the reading of H1:
- Generic regularisation of the tail LP does reproduce the out-of-sample ES improvement over pure
  ES (es_reg R_ES > 1 on V2 seller, V2 buyer and V4 seller). So R_ES > 1 for the anchor is not
  evidence for the anchor in particular; it is the tail LP overfitting.
- What regularisation does not reproduce is the variance reduction: es_reg leaves 58–96 % of
  pure ES's variance cost and meets H1's conditions in no cell. The anchor's distinctive
  contribution is removing the variance cost while keeping the tail gain.
- V2 buyer (GBM, thin tail, smallest separation) is the cell where the two are not distinguishable.

Disclosure after H1b: specifications evaluated on test = 82; test-set evaluations = 2.

## Correction to point 3 (2026-11-09)

The "no flattening" reading rested on one averaged mid-life slope, (φ(110) − φ(90))/20. The exploratory
Greeks (research/greeks-exploratory.md; training paths only, not registered) show the effect is
side-specific: pure ES **flattens the seller's hedge** (lower Γ out of the money and near maturity, in both
worlds — the Pochart–Bouchaud flattening, seen on the seller side) and **concentrates the buyer's hedge at
the strike** (higher Γ near maturity, almost none in the money). The averaged slope hid both. Point 3 is
replaced by this side-specific statement; the deck's appendix frame was corrected the same day.
