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
3. Charter §1 is framed around the *flattening* of the ES hedge. Descriptively, pure ES here does
   not flatten the mid-life delta: buyer slopes are steeper than the variance hedge's, seller slopes
   about equal. The reading of H1 as "underdetermination" must be stated in terms of the variance
   cost removed, not of a flatter delta.
4. Basis dependence of the W-anchor (charter A1): results hold for hinge16 only.
