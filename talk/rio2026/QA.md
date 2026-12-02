# RiO 2026 — prepared answers (not in the deck)

Sources: `research/regularisers-exploratory.md`, `research/f1-rivals-exploratory.md`,
`research/f1-nig-exploratory.md`, `notebooks/put_parity_check.csv`. First section: `research/regularisers-exploratory.md` (validation paths only, 10 seeds;
`notebooks/reg_compare_best.csv`, `notebooks/reg_compare_paired.csv`). Say "exploratory, validation" every
time; the W anchor is the only regulariser evaluated on test.

## Q: "Why this anchor? Wouldn't any regularisation of the ES program do the same?"

**Short (≈20 s)**
> No — and we checked. What does the work is the target, not the penalty. Penalties that pull the hedge
> toward the variance hedge trade tail risk for variance. Penalties that only shrink or smooth the hedge
> don't: they give up ES without getting the variance back.

**Full (≈75 s)**
> We asked ourselves the same thing. After the main results we ran an exploratory comparison — on
> validation paths only, so take it as indicative — with five penalties added to the same ES linear program.
> Three of them anchor toward the variance hedge: ours, in the W metric; the same distance on raw
> coefficients; and the distance between the two hedges as functions of the spot. Two have no target: an
> L1 norm of the coefficients in the same W metric, and a total-variation penalty on the hedge slope.
>
> Three things came out. First, only the anchored penalties move along the frontier between the ES hedge
> and the variance hedge. The untargeted ones leave it: with a large penalty they give up ES and, in most
> settings, end with more variance than pure ES. So regularisation alone buys stability, not the trade-off.
> Second, the target matters more than the norm: the same W metric without the variance target loses to the
> anchor in almost every seed. Third, among anchors the metric matters: raw coefficients lose to W almost
> always, and an anchor on the hedge function does better for the buyer of the option, while W does better
> for the seller. That split is something we will register and test properly after this meeting.

## Likely follow-ups

**"So is the function-space anchor better?"**
> On the buyer side, in validation, yes — in every seed. On the seller side, no. But the penalty level was
> chosen on the same paths it was scored on, so it is a lead, not a result. It will be pre-registered before
> we touch the test set. What we presented today is the W anchor, which is the one tested out of sample.

**"Why W? What does it measure?"**
> W comes from the second moments of the regressors, so the distance in W coordinates is the distance in
> units of local P&L variance, direction by direction. A coefficient change that barely moves the P&L costs
> little; one that moves it a lot costs a lot. Without W, the penalty spends its budget on directions that
> do not matter for risk — and the raw-coefficient version is consistently worse.

**"Total variation beats you on GBM buyer."**
> Yes, and we report it. That is the same setting where our pre-registered comparison against the
> regularised ES failed. Under jumps it does not trade anything: its score is near zero or negative.

**"Why L1 and not L2?"**
> Structural, as in our static-liquidation chapter. L1 is an exact penalty: beyond a finite γ you get the
> variance hedge itself, so the anchor has a hurdle rate; L2 moves every direction a little at any γ. And the
> L1 distance is in currency, like ES, so γ = 1/k reads as a capital charge; the L2 penalty is in variance
> units. The problem also stays a linear program. Not a cost argument: we timed both with the same solver
> (5,000 to 100,000 scenarios) and they take about the same time (`notebooks/timing_same_solver.csv`,
> `notebooks/timing_100k.csv`). If pushed: we did run the exact L2 version (exploratory, validation); it does
> slightly better on our metric in three of four settings. We do not claim L1 is frontier-optimal.
> (`research/f1-rivals-exploratory.md`)

## Q: "What does the anchor buy over simply averaging the two hedges?" (Steelman 2 slide)

Source: `research/f1-rivals-exploratory.md`, `research/f1-nig-exploratory.md` (validation only).

**Short (≈20 s)**
> Averaging gets you a lot — that is the point of the slide, and it is guaranteed: at the variance hedge
> extra variance is second order and the ES gain first order. What averaging cannot do is choose: it drags
> along every move pure ES made, including the ones that buy no tail. Where pure ES overfits, GBM, the anchor
> wins clearly; under jumps the blend does as well, and for the Merton seller better.

**If they want the mechanism**
> Two directions: one buys a lot of tail for little variance, the other almost no tail for a lot of variance.
> Pure ES moves both. The blend inherits both and still lands in the target box — but far from the frontier.
> A joint criterion moves only the first. Our L1 anchor approximates that joint choice in the W metric; it
> is not the exact variance trade-off (that would be the L2 version).
> (Appendix slide "a blend inherits everything pure ES does": toy example, blend at w = 0.5 gives
> R_ES 0.75 for R_V 0.25; the anchor 0.95 for 0.09.)

**The defence of the anchor over a blend (main slide "Anchor or blend: why one and not the other", before Conclusions)**
> Three things a blend does not have, none of them empirical. One, a hurdle rate: a direction of the hedge
> moves only if its marginal tail gain exceeds γ, and above a finite γ you get the desk's hedge back exactly.
> Two, it buys the cheapest tail first: it leaves the variance hedge along the direction with the largest
> tail gain per unit of P&L risk, while a blend moves along everything pure ES did. Three, for its own
> budget — L1 distance from the desk's hedge — nothing has lower ES. And it never needs the pure ES hedge,
> which is the unstable object. What we do not claim: variance efficiency (that is L2) or more capital
> saved than a blend under jumps.

**"Then why not just blend?"**
> For a European call under jumps, on this evidence, a blend is a reasonable choice and we say so. The
> anchor gives one optimisation with a capital-charge reading (γ as the price of a unit of ES), and it
> extends where a blend does not: American exercise (two hedges with different exercise boundaries do not
> blend into a strategy), non-convex constraints, larger bases. Those are hypotheses, appendix slide.

**"Is the anchor more stable than a blend across training samples?"**
> Measured, exploratory, validation only (`research/stability-exploratory.md`, 20 seeds, rule fixed before
> the run): dispersion of the hedge function across training samples, anchor against the blend of equal
> capital. No general ordering. Where the anchor moves and a blend of equal capital exists (12 cases), the
> blend was never clearly more stable, the anchor was clearly more stable in 5, and 7 showed no clear
> difference. We do not claim the anchor is more stable in general.

## Q: "Under Merton, why not hedge with an option?" (review F7)
> That is the right answer for jump risk: with jumps the market is incomplete and the stock alone cannot
> remove the jump tail — which is exactly why pure ES buys so little for the Merton seller. In this framework
> an option as a hedging instrument is one more column in the same LP, with the same anchor. Not done yet;
> it is in the next steps.

## Q: "Desks hedge with the Black–Scholes delta, not the variance hedge."
> True in practice, and it matters for the argument. The blend and the anchor work because one end is the
> variance minimum: there the extra variance is second order. Blending with the BS delta, which is not
> variance-optimal under jumps, adds a first-order variance term and the guarantee is gone. Our variance
> hedge is the discrete-time variance-optimal hedge (it reproduces the exact one, validation gate); the BS
> delta is a different, simpler benchmark we have not evaluated here.

## Q: "Heston / Bates? Another basis?"
> Merton is the realistic case for index options: negative jumps, the skew. The natural next step is Bates
> (jumps plus stochastic volatility). For the basis: W is recomputed from the basis at every date, so the
> procedure is the same; what must be redone is the validation gate and the choice of γ. One caution: the
> L1 anchor depends on the parameterisation of the basis, not only on the space it spans (the L2 version
> does not), so our results are for hinge16 — 16 hinge functions with knots at equal-mass quantiles of the
> spot at each date, plus a constant and the spot.

## Q: "And a put?"
> Same result, by put–call parity: put = call − stock + bond, and the linear part is hedged exactly. We
> checked it on training paths (Merton): the put hedge equals the call hedge minus one share, and the local
> ES and variance are identical, for variance, ES and the anchor, both sides, to solver precision
> (`notebooks/put_parity_check.csv`). For American puts parity fails — a different problem.

## Q: "Why not a Student-t for fat tails?"
> With Student-t log-returns the expected price is infinite for any degrees of freedom, so neither the
> variance hedge nor the ES of the hedged P&L is defined; finite samples give numbers that do not converge.
> We used a symmetric NIG instead (exploratory): it behaved like GBM — symmetric tails give a stock hedge little
> tail to buy. The skew from negative jumps is what matters.

## Do not say
- "Any regulariser fails" — only the two untargeted ones were tried.
- "The anchor always beats a blend" — it loses for the Merton seller (validation, 0/10 seeds).
- "The anchor minimises variance" — L1 in W approximates it.
- "The QP is intractable" — it is ~13 s per fit; the argument is structural.
- Any number as a test result; the comparison never touched the test set.
- "The function-space anchor is better" without "buyer side, validation".

**"Why the real-world measure P and not the risk-neutral one? Could you use Q?"** (added 2 Dec)
> Because we are measuring risk. The variance and the expected shortfall of the hedging error are what the
> desk and the capital charge actually face, and those live under the real-world measure. In a complete market
> the drift cancels through the hedge and you recover the risk-neutral price, so nothing is lost. When the
> hedge is not perfect there is no unique risk-neutral measure: choosing one already puts a price on the
> residual risk. Here that choice is explicit, through the criterion. You can run the same program on
> risk-neutral paths: you get a price consistent with that measure, but the expected shortfall is then no
> longer a capital number. The cost of using P: the drift has to be estimated; in our examples it is given
> (synthetic data), and with real data that is a limit to state.

