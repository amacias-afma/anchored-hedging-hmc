# Anchor vs blend: where the work stands (2026-11-18)

Working note for the future paper. It gathers every comparison of the L1 anchor
against a plain blend of the variance and ES hedges, what each one supports, and
the hypotheses left open. Numbers are in the files cited; none is restated here
beyond counts already in those notes.

## Measured (rule fixed before each run; validation paths; test set never opened)

| Study | Note | Verdict under its rule |
|---|---|---|
| Frontier, local score (F1 rivals) | `research/f1-rivals-exploratory.md` | Anchor ahead in 3 of 4 cells; behind for the Merton seller (0/10 seeds). |
| NIG addendum (added after Merton) | `research/f1-nig-exploratory.md` | See note; added cell, not a replacement. |
| Capital at maturity | deck appendix table, `notebooks/` capital CSVs | Blend ahead for the buyer in all three worlds; anchor ahead for the seller under GBM and NIG. |
| Execution noise, single-date probe | `research/execution-cost-anchor-proposal.md` | Probe only; ratio score unusable; led to the full-recursion design. |
| Execution noise, full recursion | `research/execution-cost-full-exploratory.md` | Equivalence with a cost-aware blend not supported (10 of 24 moved combinations); blend ahead at c = 8 %. |
| Stability across training samples | `research/stability-exploratory.md` | No general ordering: 12 counted, anchor more stable 5, blend 0, no clear difference 7. |
| American vs European put | `research/american-exploratory.md` | Training only, descriptive; anchor and blend close. |

## What cannot be claimed

- That the anchor beats a blend in general (it loses for the Merton seller on the
  local score and for the buyer at maturity).
- That the anchor is more stable than a blend in general.
- That with execution noise the anchor matches a cost-aware blend using only the
  execution covariance.

## Open hypotheses

Items 1 to 3 were read off results (post hoc). Each needs a registered rule and
fresh seeds before any claim. Items 4 and 5 predate the data.

1. **Same information under execution noise.** With the cost entering only as a
   covariance on both sides (cost-blind blend), the anchor with γ ≤ 0.1 was never
   behind (7 ahead, 5 equivalent, 4 mixed); the 5 "blend ahead" are all at γ = 0.3.
2. **Small γ and stability.** The anchor's stability advantage sits far from the
   variance hedge (matched blend weight w* ≥ 0.38) and vanishes or reverses
   slightly at γ ≥ 0.3.
3. **Capital below the whole blend path.** For the seller at small γ (5
   combinations) the anchor's capital on set A is below every blend, pure ES
   included. Seen on the selection set; must be scored on fresh paths.
4. **Structure (arguments, not results).** Hurdle rate per direction; γ as the
   price of a unit of ES; one LP that never solves pure ES; optimal for its own
   L1 budget in sample.
5. **Extensions.** American exercise (two separately solved strategies do not
   blend into one), larger bases (Asian, barrier).
5b. **Non-convex feasible sets (Lead, 2026-11-18; argument, not data).** Under
   convex constraints a blend of two feasible hedges is feasible, so the blend
   only fails when the feasible set is not convex. Examples to name:
   - cardinality: an exotic (e.g. a barrier) hedged with at most k vanilla
     strikes; variance and ES pick different strikes, the blend uses up to 2k;
   - minimum or integer lots: blending 0 and 10 contracts gives a quantity that
     cannot be traded; rounding leaves both optima;
   - American or Bermudan exercise (binary decision);
   - a VaR limit (VaR is not convex: two hedges within the limit can blend
     into one outside it);
   - fixed cost per trade: the blend is feasible but trades whenever either
     end trades.
   The anchor is one optimisation with the constraint inside, feasible by
   construction. Limits: it becomes a mixed-integer program, no longer an LP;
   this is a feasibility argument, not measured performance (a repaired blend
   may do as well). Verify the static-hedging literature before citing it.
6. **Unverified mechanism for the loss at high cost.** The anchor's ES term sees
   scenarios without costs, so the cost enters through second moments only, not
   the tail.

## Risk's position

Three comparisons have been run and each open item above grew out of the
previous one. Running more until one favours the anchor is a forking-paths
search. Recommended for the paper: state the anchor as an alternative to the
blend with a different reading and comparable performance, report the two nulls
as findings, and register at most one new hypothesis (item 1 or item 5, which
have an argument that does not come from the data).

## Disclosure (validation only, apart from the deck's 228)

400 single-date probe specifications; 220 execution-cost full-recursion
specifications; 72 stability specifications. See `research/exploratory-ledger.md`.
