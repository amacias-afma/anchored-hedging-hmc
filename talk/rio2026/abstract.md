# Research in Options 2026 — talk abstract

- **Conference:** Research in Options (RiO) 2026, Rio de Janeiro, 2–6 December 2026.
- **Submission:** rolling; deadline 27 November 2026; slots may fill earlier.
- **Presenting author:** Álvaro F. Macías Araya. Not a student presenter. Registered as a USM academic (Lead, 2026-11-08); affiliations AFMA Ingeniería SpA and Universidad Técnica Federico Santa María.
- **Co-author:** Jorge P. Zubelli — **PENDING the Lead's decision** (`charter/00-charter.md` §7 item 3).

---

## Title

**Two Risk Measures, One Linear Program: Anchored Hedging for Monte Carlo Option Pricing** (Lead, 2026-11-08)

## Abstract

### As submitted (text supplied by the Lead, 2026-11-08)

Monte Carlo option pricing by local risk minimisation replaces replication with a hedging criterion, and
the criterion selects the price. Pochart and Bouchaud (2004) replace the quadratic objective of Potters,
Bouchaud and Sestovic (2001) by a local shortfall criterion, and report that under fat tails the optimal
hedge becomes a flatter function of the underlying - a lower Gamma - which they read as the economics of
hedging extreme losses. We ask how much of that flattening is economics and how much is
underdetermination: away from the tail the shortfall objective depends on no scenario at all, so the
fitted hedge is free to move for reasons the objective never evaluated. We separate the two by anchoring
the tail program to the variance solution through an L1 penalty, which keeps the problem linear and
admits an exact-penalty limit. What survives anchoring is the economic effect; what disappears was
degeneracy. We report the variance-CVaR frontier on a European call with a closed-form benchmark,
evaluated on held-out paths across seeds. This is work in progress.

### Proposed revision (Claude, 2026-11-08; only if the form still allows edits — Lead to decide)

Monte Carlo option pricing by local risk minimisation replaces replication with a hedging criterion, and
the criterion selects both the hedge and the price. A trading desk minimises the variance of its hedged
P&L (Potters, Bouchaud and Sestovic, 2001), while risk and capital are measured by expected shortfall;
Pochart and Bouchaud (2004) showed that a shortfall criterion changes the hedge under fat tails. We ask
how much of the extra variance carried by the shortfall hedge buys tail protection out of sample, and how
much is underdetermination: at the 97.5% level only the scenarios beyond the VaR enter the objective. We
anchor the shortfall program to the variance solution through an L1 penalty in the principal axes of the
least-squares problem; the problem stays a single linear program, admits an exact-penalty limit, and can
be read as the desk's problem with the capital charge inside. On a European call under diffusion and
jumps, with a closed-form variance benchmark and pre-registered tests on held-out paths across seeds, the
anchored hedge keeps most of the out-of-sample tail gain of pure shortfall for about a third of its
variance cost, and beats a generic regularisation of the shortfall program in three of four settings.
This is work in progress.

Differences from the submitted text, and why: (1) the question is posed as variance cost, not as
flattening — in our setting pure ES does not flatten the mid-life delta (results-h1.md, point 3);
(2) the result is stated, from results/h1_evaluation.csv and h1b_evaluation.csv; (3) the steelman and the
capital-charge reading are added. Word count and form limit not checked.

- **Length limit of the submission form: NOT YET CHECKED.**

---

## What the abstract commits to producing before the conference

1. The out-of-sample harness: residual P&L on fresh simulated paths, ≥ 10 seeds, median + IQR.
2. The γ path: the out-of-sample variance–CVaR frontier traced by the anchor weight.
3. The European-call control: the elliptical / Black–Scholes rung where methods must not separate.
4. A replication of Pochart & Bouchaud's configuration (fixed threshold Δ₀, 20-function
   adaptive-breakpoint basis) **before** attributing any difference to the anchor. **NOT DONE as of
   2026-11-08**; the deck says so ("not yet replicated") and makes no claim about their flattening.
