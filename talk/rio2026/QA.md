# RiO 2026 — prepared answers (not in the deck)

Source for every claim below: `research/regularisers-exploratory.md` (validation paths only, 10 seeds;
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

**"Why L1 and not L2?"** — see the anchor slide: L1 keeps the problem a linear program, the same LP as ES,
with no new solver and the price identity intact.

## Do not say
- "Any regulariser fails" — only the two untargeted ones were tried.
- Any number as a test result; the comparison never touched the test set.
- "The function-space anchor is better" without "buyer side, validation".
