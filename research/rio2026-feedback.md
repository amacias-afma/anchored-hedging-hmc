# Feedback from RiO 2026 (talk given 2026-12-03)

Recorded 2026-12-03, as told by the Lead right after the talk. Section 1 is what the audience said,
in the Lead's words. Section 2 is our own first reading (Claude, to be reviewed). Nothing here is
decided, registered or run.

## 1. Comments received (Lead's report)

- **Explore other measures besides variance.** Not that the work is wrong, but variance is a poor
  measure of risk: why take it as the desk's criterion? The suggestion is to try other criteria.
- **Worst-case measures** were mentioned as one option.
- More comments to be added here as the Lead recalls them (who said what is not recorded yet).

## 1b. Work items named by the Lead (2026-12-03, after the talk)

Four points to work on.

1. **Semivariance instead of variance** as the desk's criterion.
2. **Causal inference in real options.**
3. **Expected shortfall in real options:** do the hedge with expected shortfall there too.
4. **Market-implied capital:** study the capital charge implied by market prices through our equation
   (the anchor program, with gamma = 1 / k).

Notes on where each one lands (ours, not decisions):
- Item 1 is the first candidate of the table below: it replaces the desk's criterion, turns the first
  problem into a QP and makes the desk's hedge depend on the side, as ES does.
- Item 2 connects with the causal Hedged Monte Carlo line on Bitcoin mining (project docs
  `causal-inference-hmc`, `causal-hmc-bitcoin-mining`) and with the Codelco real-options idea.
- Item 3 is the real-options "Next" of the RiO conclusions: there the hedge is never perfect, so the
  variance and ES hedges should differ more than in the option examples. Not tested.
- Item 4 is the first "Next" of the RiO conclusions and the bridge written on 28 Nov in the project doc
  `tail-capital-implied-surface.md`: for each strike, the gamma at which the anchored price matches the
  market price. Open there: dependence on the model for P, the narrow price band, gamma versus lambda,
  convexity in strike. Nothing computed.

## 2. First reading (not a plan)

Variance plays two separate roles in the anchor, and a new measure can replace either one:

1. **The desk's hedge** q* (the point the anchor pulls towards).
2. **The metric** W that measures the distance to it (h'h / N).

Candidates, with what each does to the program (to verify before any use):

| Measure | Replaces | Program | Note |
|---|---|---|---|
| Mean absolute deviation | desk criterion | LP | L1 analogue of variance; the L1 anchor already measures a distance of this kind |
| Semivariance / downside variance | desk criterion | QP | treats gains and losses differently; side-dependent, like ES |
| Expectiles | desk or tail criterion | QP (asymmetric least squares) | coherent and elicitable |
| Spectral measures (mixtures of ES at several levels) | tail criterion | LP | a family between ES and worst case |
| Worst case (maximum loss on the scenarios) | tail criterion | LP (minimax) | the limit of ES as alpha goes to 1; rests on a single scenario, so estimation noise is at its largest |
| Robust / distributionally robust ES | tail criterion | LP or conic, depending on the ambiguity set | worst case over models, not over paths |
| Entropic risk (exponential utility) | either | convex, not LP | classical indifference-pricing link |
| Black-Scholes delta as the anchor point | desk hedge | LP, no change | the desk's hedge need not be variance-optimal |

Points to keep in mind:

- **The premise of the talk is descriptive, not normative.** We take variance because that is what a
  desk running Hedged Monte Carlo minimises, not because it is a good risk measure. The comment is
  fair against a normative reading; the answer is to say this more clearly, and to show that the
  construction does not depend on variance (role 1 and role 2 above can both change).
- **Worst case and our reading of noise.** Our conjecture is that the anchor helps where the tail
  criterion is mostly estimation noise. A worst-case criterion is the noisiest tail criterion there
  is, so it is a natural place to test that conjecture, in either direction.
- **Process (non-negotiable).** Every new measure is a new set of specifications. Adding them after
  having seen the frontier results is a forking-paths risk: hypotheses, rival (the plain blend) and
  decision rule are registered before any run, and the counts of specifications and test-set
  openings continue from the current ones. The test set already opened twice stays closed for
  exploratory work.
- **Nothing in the RiO deck is contradicted** by exploring other measures; the registered results
  stand as presented.

## 3. Open questions for the Lead

- Which role should the first study change: the desk's criterion, the tail criterion, or the metric?
- One measure first, or a small family fixed in advance?
- Does this belong in the P3 paper, or in the cross-cutting line (anchored functional)?
