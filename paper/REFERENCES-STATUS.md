# References status

Scope rule: cite only what `research/literature.md` lists (directly, or via its pointer to
`working-notes.md` §13). Pre-G0: one source is verified. Everything else is unverified and is cited in the
LaTeX with `\citeunv{}` (prints a visible red flag) until it is read; then switch to `\citep{}` and update
this file. Missing bibliographic fields in `refs.bib` are left missing on purpose, not guessed.

Status vocabulary: VERIFIED = source retrieved and read in full; RECORD CHECKED = bibliographic record (authors, title, venue, volume, pages) confirmed on an index or publisher page, content not read; UNVERIFIED = not read. (No ABSTRACT-ONLY
entries exist.) A source label here is the project's record, not a re-check by the writing chat.

## In `refs.bib`

| bib key | Reference | Status | Where recorded | Used in |
|---|---|---|---|---|
| `pochart2004shortfall` | Pochart & Bouchaud (2004), *Quant. Finance* 4(5), 607–618; arXiv cond-mat/0308570 | **VERIFIED** (read in full, per literature.md and notes §16; not re-read by the writing chat) | literature.md; notes §16 | intro, setup, method, experiments, discussion |
| `macias2025static` | Macías & Zubelli (2025), *Static Liquidation and Risk Management*, Trans. ADIA Lab, DOI 10.1142/9789819813049_0002 | RECORD CHECKED 2026-11-08 (IDEAS); the Lead (author) confirmed 2026-11-08 that the chapter has an anchored variance–CVaR objective | prior-art-2015.md §3 | disclosure/conflicts |
| `buehler2019deep` | Buehler, Gonon, Teichmann & Wood (2019), *Deep hedging* | RECORD CHECKED 2026-11-08 | literature.md (to read) | experiments |
| `godin2016cvar` | Godin (2016), *Minimizing CVaR in global dynamic hedging with transaction costs*, Quant. Finance | UNVERIFIED | literature.md | discussion |
| `augustyniak2017` | Augustyniak, Godin & Simard (2017), Quant. Finance; title TODO | UNVERIFIED | literature.md | discussion |
| `augustyniak2019` | Augustyniak, Godin & Simard (2019), J. Econ. Dyn. Control; title TODO | UNVERIFIED | literature.md | discussion |
| `carbonneau2021nontranslation` | Carbonneau & Godin, non-translation-invariant risk measures, arXiv 2107.11340; title, year TODO (key year is a guess from the arXiv number: confirm) | UNVERIFIED | literature.md | discussion |
| `secomandi2020quadratic` | Secomandi, *Quadratic Hedging and Optimization of Option Exercise Policies*, arXiv 2001.05788; year TODO (key year from arXiv number: confirm) | UNVERIFIED | literature.md | discussion |
| `lim2011fragility` | Lim, Shanthikumar & Vahn (2011), CVaR fragility; title, venue TODO | RECORD CHECKED 2026-11-08 (ORL 39(3) 163–171) | literature.md | discussion |
| `rockafellar2000cvar` | Rockafellar & Uryasev (2000); title, venue TODO | RECORD CHECKED 2026-11-08 (J. Risk 2(3) 21–41) | notes §13 | method |
| `schweizer1995variance` | Schweizer (1995); which paper is intended is not recorded; key keyword is a placeholder | RECORD CHECKED 2026-11-08 (MOR 20(1) 1–32) | notes §13 | method |

## Named in the project but NOT in `refs.bib` (not cited as references)

| Item | Why not entered |
|---|---|
| Potters–Bouchaud–Šestović (variance HMC) | Entered 2026-11-08 as `potters2001hmc`, RECORD CHECKED (Physica A 289(3) 517–525); reading queue. Also entered: `merton1976jumps`, `bcbs_mar33` (MAR33.3–33.4 read). |
| Carbonneau & Godin, equal-risk pricing with deep hedging | In literature.md without year/title; not used in the skeleton. |
| RM-CVaR (IJCAI 2020); Shi (2020); arXiv 1111.2091; Caccioli, Still, Marsili & Kondor (2010) | Reading queue, portfolio-side anchor prior art; no authors/titles recorded for some. Not cited yet. |
| Föllmer–Leukert (1999, 2000), El Karoui et al., Avellaneda et al., FHS, Hosking, Boudt et al., Fissler–Ziegel, Dimitriadis–Bayer, Hull–White, Maillard, Ruf–Wang | Named from memory in notes §13, all UNVERIFIED, not used in the skeleton. |
| Antonov, Lipton & López de Prado (ADIA volume ch. 3) | Notes §5 "prior art to check"; not in literature.md. |

## Institutional premises — flagged TODO, not references

| Premise | Required source | Status |
|---|---|---|
| Basel trading-book ES level 97.5% | Basel Framework MAR33 (primary) | **VERIFIED 2026-11-08**: MAR33.3, 97.5th percentile one-tailed; MAR33.4, 10-day base horizon. Cite MAR33, not d457. |
| CCP margin models as tail-based | Primary CCP/regulatory documents, not yet identified | **UNVERIFIED.** Dropped from the slides 2026-11-08. |

## Not independently checked here

The `pochart2004shortfall` paraphrases in slides and paper (flatter φ, lower Gamma, fixed Δ₀, 20-function
adaptive basis, out-of-sample evaluation, non-additivity of extreme-value hedges) are taken from
`working-notes.md` §16, not from a fresh reading of the paper. Page/section pointers for each claim
should be added to a reading map when a verifier pass is done.

## Draft v0 (2026-12-05): what the text cites

Cited without flag (VERIFIED): `pochart2004shortfall`; `bcbs_mar33` (MAR33.3, read 2026-11-08).
Cited with the red `[unv.]` flag (not read in full; each must be read, or the sentence dropped, before
circulation): `potters2001hmc`, `schweizer1995variance` (which 1995 paper is intended is still not
recorded), `rockafellar2000cvar`, `merton1976jumps`, `macias2025static`, and, inside the Related-work
TODO only, `godin2016cvar`, `buehler2019deep`, `lim2011fragility`.
Not cited in v0 (out of scope under option A): Roman, Darby-Dowman & Mitra (2007); Davis & Norman;
Whalley & Wilmott; static hedging of barriers; MAR50. Statements about Pochart & Bouchaud in v0 are
limited to: they replace the quadratic criterion by a local shortfall criterion with a fixed threshold
inside the same recursion, the hedge changes under fat tails, and they read the flatter hedge as the
economics of hedging extreme losses. These come from working-notes §16, not from a fresh reading.

## Reading pass 2026-12-28 (draft v1)

Seven PDFs supplied by the Lead; versions in `references/pdfs-INDEX.md`, claims and locations in
`references/reading-map.md`.

- VERIFIED (read in full, preprint versions): `potters2001hmc`, `pochart2004shortfall`. Cited without flag.
- PASSAGE READ (the supporting passage only): `schweizer1995variance`, `rockafellar2000cvar`,
  `merton1976jumps`, `godin2016cvar`. Still cited with the red flag: the scope rule above asks for a
  full reading, and whether a passage-level reading clears the flag is for the Lead to decide.
- Abstract and introduction only: `buehler2019deep` (Related-work placeholder).
- Corrections made to the text: Schweizer (1995) was cited for the local risk-minimising hedge and for
  the Black-Scholes limit; it supports neither and both uses were removed. "The same recursion" for
  Pochart and Bouchaud was reworded.
- Still not retrieved: `lim2011fragility`; `macias2025static` and `bcbs_mar33` are not in the folder.

Update 2026-12-29: `godin2016cvar` read in full, VERIFIED, cited without flag. `macias2025static`: passage
read (Sec. 2.7, pp. 71-73), still flagged. Still flagged pending a full reading or a decision of the Lead:
`schweizer1995variance`, `rockafellar2000cvar`, `merton1976jumps`, `buehler2019deep`, `macias2025static`.

Update 2026-12-29 (later): `schweizer1995variance`, `rockafellar2000cvar`, `merton1976jumps`,
`buehler2019deep` and `macias2025static` read in full. Every key cited in the draft is now VERIFIED and no
citation carries the red flag. Versions read are in `references/pdfs-INDEX.md`; three of them are
preprints or manuscripts, not the journal text. The sentence on Schweizer (1995) was restored in a
narrower form (see the reading map, "Correction of a correction").
