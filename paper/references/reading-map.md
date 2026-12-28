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
