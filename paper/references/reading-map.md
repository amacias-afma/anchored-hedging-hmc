# Reading map (P3 paper)

Ledger of what each source was read for. One row per claim as the draft uses it.
Status: VERIFIED = source read in full. PASSAGE READ = the passage that supports the claim was
located and read, the rest of the source was not. UNVERIFIED = not retrieved.
PDFs are not in git; file names and versions are in `pdfs-INDEX.md`. Reading pass of 2026-12-28 was
done on the text extracted from the PDFs in the shared drive (formulas partly garbled by extraction).

| Claim in the draft | Key | Status | Where in the source | Date |
|---|---|---|---|---|
| Prices and hedges on simulated paths under the objective measure by minimising, date by date and backward from the payoff, the variance of the local wealth change over a finite basis | `potters2001hmc` | VERIFIED | Sec. 2, eqs. (1)-(4), pp. 3-4 | 2026-12-28 |
| The variance hedge is their least-squares problem | `potters2001hmc` | VERIFIED | eq. (4), p. 4 | 2026-12-28 |
| Recovers Black-Scholes when returns are log-normal and time is continuous; differs from the BS delta otherwise | `potters2001hmc` | VERIFIED as a statement of the paper | Sec. 1, p. 2 (statement, with the proof attributed to Bouchaud and Potters, *Theory of Financial Risks*, not retrieved); Sec. 1 bullet 2 p. 3 and Sec. 2 p. 4 ("in general the optimal strategy is not equal to the Black-Scholes Delta-hedge"); Sec. 3 numerical check under GBM | 2026-12-28 |
| Replace the quadratic criterion by a local shortfall criterion with a fixed threshold | `pochart2004shortfall` | VERIFIED | Sec. 2.2, eqs. (2)-(3), p. 4 | 2026-12-28 |
| The optimal hedge changes under fat tails; flatter hedge (lower Gamma) for extreme-loss hedging | `pochart2004shortfall` | VERIFIED | Sec. 3.3 and Fig. 3, p. 10; Sec. 4 opening, p. 15; Conclusion, pp. 17-19 | 2026-12-28 |
| 20 basis functions with adaptive breakpoints; evaluation on fresh paths | `pochart2004shortfall` | VERIFIED | Sec. 3.1, pp. 6-7 | 2026-12-28 |
| A quadratic criterion penalises profits and losses alike | `pochart2004shortfall` | VERIFIED | Sec. 1, p. 2 | 2026-12-28 |
| Same statement | `godin2016cvar` | PASSAGE READ | Sec. 1, p. 2 | 2026-12-28 |
| Global variance-optimal hedging: minimises the variance of the terminal net loss | `schweizer1995variance` | PASSAGE READ | Abstract and Sec. 0, problem (0.1), p. 1 | 2026-12-28 |
| Sample ES minimised by a linear program with one auxiliary variable per scenario | `rockafellar2000cvar` | PASSAGE READ | Theorems 1 and 2, pp. 5-6; eq. (17) and the reduction after it, pp. 8-9 | 2026-12-28 |
| Jump diffusion with Poisson arrivals and log-normal jump sizes | `merton1976jumps` | PASSAGE READ | Sec. 2, eq. (2); log-normal case in Sec. 3 | 2026-12-28 |

## What the sources do NOT say (checked)

- `schweizer1995variance` is about the **global** quadratic problem. It does not define the local
  risk-minimising hedge; it attributes that to Schweizer (1988, 1991) and relates the two in its
  Theorem 2.8. It says nothing about the delta or Black-Scholes. Draft v1 cited it for "the local
  risk-minimising hedge in the sense of" and for "reduces to the delta": both removed on 2026-12-28.
  `godin2016cvar` p. 2 independently describes it as the paper that pioneered global quadratic hedging.
- `potters2001hmc` does not prove the Black-Scholes limit; it states it and points to the book.
- `pochart2004shortfall` computes the hedge with the price at date k approximated by the price function
  of date k+1 and obtains the price in a separate least-squares step (Sec. 2.2, p. 5). The draft no
  longer says "the same recursion".
- `rockafellar2000cvar` assumes a density for the loss. The sample version is its eq. (17).
- `pochart2004shortfall`: the phrase "economics of hedging extreme losses" is ours. The source says that
  hedging extreme risks "generically leads to" a hedge that varies more slowly.

## Useful for related work (read at abstract and introduction level only)

- `godin2016cvar`, Sec. 1 pp. 2-3: splits hedging into local and global, names delta hedging and local
  variance minimisation as local, and calls local procedures myopic. It minimises the CVaR of the
  **terminal** error with transaction costs by dynamic programming. Our criterion is local: this is
  the paper a referee would set against the Limits paragraph.
- `buehler2019deep`, abstract and Sec. 1: hedging under frictions with neural-network strategies and
  convex risk measures; illustrated under Heston with transaction costs. Global, not date by date.

## Not retrieved

`lim2011fragility` (in the Related-work placeholder), `augustyniak2017`, `augustyniak2019`,
`carbonneau2021nontranslation`, `secomandi2020quadratic`. Schweizer (1988, 1991) and the Bouchaud-Potters
book are named by the sources above and would be needed to cite local risk-minimisation or the proof
of the Black-Scholes limit.

## Related-work paragraph (added 2026-12-28)

| Claim in the draft | Key | Status | Where in the source | Date |
|---|---|---|---|---|
| Minimises the CVaR of the terminal hedging error under transaction costs by dynamic programming | `godin2016cvar` | PASSAGE READ | Abstract, p. 1 | 2026-12-28 |
| Classes date-by-date criteria as local and names myopia as their flaw | `godin2016cvar` | PASSAGE READ | Sec. 1, p. 2 | 2026-12-28 |
| Benchmarks include global quadratic and semi-quadratic hedging | `godin2016cvar` | PASSAGE READ (headings and first lines of Sec. 4.2 only) | Sec. 4.2 | 2026-12-28 |
| Neural-network strategies under convex risk measures, with frictions | `buehler2019deep` | PASSAGE READ | Abstract, p. 1; Sec. 1, p. 2 | 2026-12-28 |
| Expected shortfall is among the risk measures covered | `buehler2019deep` | PASSAGE READ (one sentence located by search) | Sec. 3, around eq. (3.5) | 2026-12-28 |
| "Both take one criterion as the objective" | both | Inference from the two abstracts, not a statement of either source | – | 2026-12-28 |

`lim2011fragility` was dropped from the text: not retrieved.

## Second pass, 2026-12-29

`godin2016cvar` read in full (accepted manuscript, 34 pages): now VERIFIED, cited without flag. The four
claims above stand. Located: global CVaR problem, eq. (3), p. 6; local/global split and myopia, Sec. 1,
p. 2; quadratic penalty "sanctions both gains and losses", Sec. 1 p. 2 and Sec. 4.2.4 p. 17; benchmarks,
Sec. 4.2, pp. 16-18; dynamic programming, Lemma 2.2, pp. 8-9.

Not used in the draft, relevant to it:
- Sec. 3, pp. 10-12: a sequence of conditional CVaRs is not time-consistent in general (after Boda and
  Filar); a counter-example is in his Appendix C. Our criterion is a date-by-date ES of the pooled local
  error. A referee may raise this against the Limits paragraph.
- Tables 2 and 4, pp. 19-21: his CVaR-minimising hedge has a lower CVaR and a higher RMSE than global
  quadratic hedging, and global semi-quadratic hedging comes second on CVaR. This is the same trade-off
  as ours, at maturity, and bears on the semivariance line. No figure from those tables is in the draft.
- He takes the CVaR representation from Rockafellar and Uryasev (2002), the version for general
  distributions, not the 2000 paper we cite.

| Claim in the draft | Key | Status | Where in the source | Date |
|---|---|---|---|---|
| The anchor comes from the authors' work on static liquidation | `macias2025static` | PASSAGE READ; content confirmed by the Lead (author) on 2026-11-08 | Sec. 2.7.2, eqs. (2.26)-(2.30), pp. 71-72; Proposition 2.7.1 | 2026-12-29 |
| That chapter chose the L1 norm to keep a large problem linear and cheap to solve | `macias2025static` | PASSAGE READ | Sec. 2.7.1, p. 71 (quadratic term makes the problem harder to solve); Remark 2.7.2 and Sec. 2.7.3, pp. 72-73 | 2026-12-29 |

Consistency between papers: the chapter gives computational cost as the reason for L1; this paper finds
no cost difference between L1 and L2 in its own problem. The draft now says both and limits its statement
to the hedging problem. The chapter's objective is the convex combination gamma F + (1 - gamma) times the
distance; this paper writes ES + gamma times the distance. The two gammas are not the same parameter.
PDF held: the copy the Lead attached in the working session (33 pages), not in the shared folder.

Cross-check with the material filed on 2026-09-13: the Lead stated on 2026-12-29 that the paper does not
contradict it. Not checked independently here (the filed documents are not in this project).

## Third pass, 2026-12-29: the five remaining sources read in full

All five are now VERIFIED and cited without flag. Same caveat as before: the reading was done on text
extracted from the PDFs, where long formulas are partly garbled; a claim that rests on a formula should
be checked against the PDF by eye.

| Claim in the draft | Key | Where in the source |
|---|---|---|
| The local variance hedge corresponds to the sequential regression that defines xi^H, identified there as the locally risk-minimising strategy | `schweizer1995variance` | Proposition 2.6 (formula for xi^H), p. 11-12; identification with Schweizer (1988, 1991), p. 15 |
| The global variance-optimal strategy adds two terms to xi^H | `schweizer1995variance` | Theorem 2.8 and the paragraph after it, p. 15 |
| Global and local coincide when the price is a martingale | `schweizer1995variance` | Sec. 4.1, eq. (4.1), p. 19 |
| For normal losses with a fixed mean, minimum CVaR and minimum variance select the same solution | `rockafellar2000cvar` | Sec. 3, Proposition, p. 10 |
| Sample ES minimised by a linear program | `rockafellar2000cvar` | eq. (9) p. 6; eq. (17) and the reduction after it, pp. 8-9 |
| Jump diffusion with Poisson arrivals; log-normal jump sizes | `merton1976jumps` | Sec. 2, eq. (2), p. 128-129; log-normal case, p. 129 and p. 135 |
| Neural-network strategies under convex risk measures, expected shortfall among them, with frictions | `buehler2019deep` | Abstract; problem (3.1), p. 7; Example 3.9, p. 11; Sec. 5.2, p. 20 |
| The anchor: tail term plus an L1 distance, in the factor W of the covariance, to the minimum-variance solution | `macias2025static` | Sec. 2.7.1-2.7.2, eqs. (2.24)-(2.30), pp. 70-72; Lemma 2.7.1, p. 73 |
| The chapter's gamma runs the other way (gamma = 1 is no regularisation) | `macias2025static` | eq. (2.30); Sec. 2.8.2, p. 80 |
| The chapter reports a longer run time with the quadratic term | `macias2025static` | Sec. 2.7.1, p. 71; Sec. 2.8.2 and Fig. 2.13, pp. 82-83; Conclusions, p. 84 |

### Correction of a correction
The first pass (28-12) said that Schweizer (1995) "does not define the local risk-minimising hedge" and
removed the sentence. That was too strong. The paper is about the global problem, but its Proposition 2.6
gives the sequential-regression formula for xi^H and the text names it as the locally risk-minimising
strategy of Schweizer (1988, 1991). The draft now cites it for exactly that, and keeps the distinction
from the global strategy. The step from xi^H to the Hedged Monte Carlo regression (population, no basis)
is ours, not a statement of the source. Still true: the paper says nothing about the delta or
Black-Scholes.

### Found in the full readings, not used in the draft
- `rockafellar2000cvar`, Sec. 3 and Tables 5-6, pp. 11-15: with sampled scenarios the minimum-CVaR
  portfolio converges slowly to the minimum-variance one, and the authors note that at the optimum the
  risk measures are little sensitive to the positions. This is close to the question of the paper (the ES
  program moves the hedge where the tail scenarios do not constrain it) and to the conjecture in the
  Discussion.
- `rockafellar2000cvar` assumes a continuous loss distribution and leaves the general case to a later
  paper (p. 4). Godin cites that later paper (2002) instead.
- `merton1976jumps`, Sec. 2, p. 132: with a Black-Scholes hedge the writer earns a little most of the
  time and suffers large losses when a jump arrives; the buyer has the opposite profile. This is the
  asymmetry between seller and buyer that our Merton cells show. Sec. 2, p. 131: no portfolio of stock
  and option removes the jump risk.
- `buehler2019deep`, Sec. 5.2, p. 24: at higher risk aversion (95% and 99% CVaR) the strategy for a call
  spread "flattens". Same direction as Pochart and Bouchaud. Remark 5.1, p. 20: their experiments are
  under a risk-neutral measure; ours are under P. Remark 4.8, p. 13: an L1 penalty with a multiplier is
  used there for trading constraints, a different object from the anchor.
- `macias2025static`, Sec. 2.3.2, p. 57: the chapter itself states that the variance criterion treats
  profit and loss alike. Sec. 2.8.2, Table 2.12 and p. 83: at its gamma = 0.9 the quadratic version gives
  almost the variance solution "because the quadratic norm weighs too much"; this is a scale effect of
  its convex-combination weight and is not comparable with our L1-against-L2 scores. Remark 2.7.2, p. 73:
  the L1 norm is not used there to obtain a sparse q. Our threshold result is about the coordinates
  W'(q - q*), not about q, so the two statements are compatible. The chapter says the method first
  appeared in the first author's 2014 PhD thesis (IMPA); the draft's Conflicts line mentions only a 2015
  draft.

Added 2026-12-29 (Lead): the Conflicts line now names the 2014 PhD thesis. The source for that statement
is the chapter (`macias2025static`, end of Sec. 2.1, p. 55, and its reference [4]); the thesis itself was
not retrieved and has no bib key.
