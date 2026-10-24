# References status

Scope rule: cite only what `research/literature.md` lists (directly, or via its pointer to
`working-notes.md` §13). Pre-G0: one source is verified. Everything else is unverified and is cited in the
LaTeX with `\citeunv{}` (prints a visible red flag) until it is read; then switch to `\citep{}` and update
this file. Missing bibliographic fields in `refs.bib` are left missing on purpose, not guessed.

Status vocabulary: VERIFIED = source retrieved and read in full; UNVERIFIED = not read. (No ABSTRACT-ONLY
entries exist.) A source label here is the project's record, not a re-check by the writing chat.

## In `refs.bib`

| bib key | Reference | Status | Where recorded | Used in |
|---|---|---|---|---|
| `pochart2004shortfall` | Pochart & Bouchaud (2004), *Quant. Finance* 4(5), 607–618; arXiv cond-mat/0308570 | **VERIFIED** (read in full, per literature.md and notes §16; not re-read by the writing chat) | literature.md; notes §16 | intro, setup, method, experiments, discussion |
| `macias2025static` | Macías & Zubelli (2025), *Static Liquidation and Risk Management*, Trans. ADIA Lab, DOI 10.1142/9789819813049_0002 | UNVERIFIED beyond p. 1 (citable as existing; objective and λ rule not confirmed against pp. 53–86) | prior-art-2015.md §3 | disclosure/conflicts |
| `buehler2019deep` | Buehler, Gonon, Teichmann & Wood (2019), *Deep hedging* | UNVERIFIED | literature.md (to read) | experiments |
| `godin2016cvar` | Godin (2016), *Minimizing CVaR in global dynamic hedging with transaction costs*, Quant. Finance | UNVERIFIED | literature.md | discussion |
| `augustyniak2017` | Augustyniak, Godin & Simard (2017), Quant. Finance; title TODO | UNVERIFIED | literature.md | discussion |
| `augustyniak2019` | Augustyniak, Godin & Simard (2019), J. Econ. Dyn. Control; title TODO | UNVERIFIED | literature.md | discussion |
| `carbonneau2021nontranslation` | Carbonneau & Godin, non-translation-invariant risk measures, arXiv 2107.11340; title, year TODO (key year is a guess from the arXiv number: confirm) | UNVERIFIED | literature.md | discussion |
| `secomandi2020quadratic` | Secomandi, *Quadratic Hedging and Optimization of Option Exercise Policies*, arXiv 2001.05788; year TODO (key year from arXiv number: confirm) | UNVERIFIED | literature.md | discussion |
| `lim2011fragility` | Lim, Shanthikumar & Vahn (2011), CVaR fragility; title, venue TODO | UNVERIFIED | literature.md | discussion |
| `rockafellar2000cvar` | Rockafellar & Uryasev (2000); title, venue TODO | UNVERIFIED (from memory, notes §13) | notes §13 | method |
| `schweizer1995variance` | Schweizer (1995); which paper is intended is not recorded; key keyword is a placeholder | UNVERIFIED (from memory, notes §13) | notes §13 | method |

## Named in the project but NOT in `refs.bib` (not cited as references)

| Item | Why not entered |
|---|---|
| Potters–Bouchaud–Šestović (variance HMC) | Named in the charter's ladder, absent from literature.md. Flagged `\todo` in method and slides. Add to the reading queue, then enter. |
| Carbonneau & Godin, equal-risk pricing with deep hedging | In literature.md without year/title; not used in the skeleton. |
| RM-CVaR (IJCAI 2020); Shi (2020); arXiv 1111.2091; Caccioli, Still, Marsili & Kondor (2010) | Reading queue, portfolio-side anchor prior art; no authors/titles recorded for some. Not cited yet. |
| Föllmer–Leukert (1999, 2000), El Karoui et al., Avellaneda et al., FHS, Hosking, Boudt et al., Fissler–Ziegel, Dimitriadis–Bayer, Hull–White, Maillard, Ruf–Wang | Named from memory in notes §13, all UNVERIFIED, not used in the skeleton. |
| Antonov, Lipton & López de Prado (ADIA volume ch. 3) | Notes §5 "prior art to check"; not in literature.md. |

## Institutional premises — flagged TODO, not references

| Premise | Required source | Status |
|---|---|---|
| Basel trading-book revision to expected shortfall (level 97.5%) | BCBS d457 (primary document) | **UNVERIFIED.** Appears in slides and paper only as a flagged TODO; the level is not stated in the text. Verify before the 27 Nov 2026 abstract deadline. |
| CCP margin models as tail-based | Primary CCP/regulatory documents, not yet identified | **UNVERIFIED.** Flagged TODO. |

## Not independently checked here

The `pochart2004shortfall` paraphrases in slides and paper (flatter φ, lower Gamma, fixed Δ₀, 20-function
adaptive basis, out-of-sample evaluation, non-additivity of extreme-value hedges) are taken from
`working-notes.md` §16, not from a fresh reading of the paper. Page/section pointers for each claim
should be added to a reading map when a verifier pass is done.
