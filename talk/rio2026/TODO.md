> Closed 2026-12-03: the talk was given at RiO 2026. This list is the plan of 8 Nov and is kept for the record. Later decisions are in `slides/PLAN.md`; the state at closing is in `research/handoff-2026-12-03.md`.

# RiO 2026 deck: task list (Lead, 2026-11-08)

Tags: U urgent / NU not urgent; I important / NI not important. Priority: U-I first.
"Lead" = tag given by the Lead; "proposed" = change Claude proposes, pending discussion.

| # | Task | Lead | Proposed | Status / note |
|---|---|---|---|---|
| 1 | Change the title to the abstract's title | U-I | | DONE 2026-11-08: "Two Risk Measures, One Linear Program: Anchored Hedging for Monte Carlo Option Pricing" (main title + subtitle on the slide) |
| 2 | Verify the Basel claim on "Two criteria, one book" | U-I | | Verified 2026-11-08: Basel Framework MAR33.3, ES at 97.5th percentile one-tailed, base liquidity horizon 10 days (MAR33.4), version effective 1 Jan 2023. DONE: slide cites MAR33, CCP-margin claim dropped |
| 3 | α of ES: is it Basel's? | U-I | | Yes, α = 0.975 = MAR33.3. Difference to state: Basel's ES is on a 10-day portfolio P&L; ours on the one-period (monthly/weekly) local hedging error |
| 4 | Explain the introduction of the anchor better ("Three problems") | U-I (agreed) | | DONE 8 Nov: own frame 7 | Core contribution; one slide of its own: identity → excess variance → L1 → LP |
| 5 | Reduce the number of slides | U-I (agreed) | | DONE 8 Nov: 11 frames, rest in appendix; 20-min slot, draft 24 min. Discuss first what is shown. Removed slides go to the appendix for now, decided later (Lead) |
| 6 | Add USM affiliation | NU-I | | DONE on the title slide 2026-11-08. Lead decision: registered at RiO as USM academic, authorised by USM; deliberate exception to PLAN_POSICIONAMIENTO §3 (record it in project 30). Closed 9 Nov: string confirmed by the Lead, "Universidad Técnica Federico Santa María" (as on the slide); Zubelli: Khalifa University; exception recorded in project 30 |
| 7 | AFMA and USM logos | NU-I | | DONE 2026-11-08: logos supplied by the Lead, on the title slide (logos/) |
| 8 | Colloquial subtitle (in the tone of the title) | NU-I | | CLOSED 9 Nov (Lead): keep the current subtitle |
| 9 | Reclassified NU-NI 9 Nov (Lead): wording is good, review later. DONE 8 Nov (draft), frame 2: Personal-motivation slide: why this work was dusted off; risk–desk debate; explainable methods for a regulator in a world of black boxes | NU-I | | Resolved (Lead): an explanatory floor before anything more complex (avoid the word "easy"); the network inherits an interpretable objective. Future-work slide to be reframed so |
| 10 | "The question": a drawing or chart of the problem | NU-I | | DONE 8 Nov (illustration, training + separate paths).  Illustrative only (not test data), e.g. hedging-error distributions of the variance and ES hedges |
| 11 | "The question": remove the instrument (solution) | NU-NI | | DONE 8 Nov |
| 12 | Path-wise HMC slide: guide the audience | NU-I | | DONE 8 Nov (frame 5).  Lead: show quickly the classical hedged position, −C_t + φ_t S_t → −C_{t+1} + φ_t S_{t+1}, without much detail |
| 13 | Remove "Before the paper" | NU-NI | | DONE: appendix.  Honest limits already on "What this does and does not show" |
| 14 | Remove backup or move to appendix | NU-NI | | DONE.  Agreed: appendix after "Thank you"; same for every slide removed in #5 |
| 15 | Merge conclusions and future work; less on future work | NU-I | | DONE 8 Nov: one line in frame 11 | |

## Proposed 20-min structure (under discussion, 2026-11-08)

| # | Slide | min | Note |
|---|---|---|---|
| 1 | Title | — | |
| 2 | Why this work: an explanatory floor before anything more complex | 1.5 | new (#9) |
| 3 | Two criteria, one book | 1.5 | |
| 4 | The question + figure of the problem, no instrument | 1.5 | #10 (agreed: illustrative, training paths), #11 |
| 5 | HMC in one slide: −C_t + φ_t S_t → −C_{t+1} + φ_t S_{t+1}, local error, price condition | 2 | #12 |
| 6 | Variance and ES on the same data + one-line note that both are validated (details in appendix) | 1.5 | Lead: validation slide to appendix |
| 7 | The anchor: identity → excess variance → L1 → still an LP | 2.5 | #4 |
| 8 | Frontier out of sample + H1 verdict | 2.5 | open: money-terms line, design box |
| 9 | Steelman H1b | 2 | |
| 10 | What it does and does not show | 1.5 | |
| 11 | Conclusions + future work (network inherits the interpretable objective) | 1.5 | #15 |

Appendix: H1 table, money terms, both validation tables, design record, before the paper.
Decided (Lead, 8 Nov): (a) money terms as one line on the frontier frame, table in appendix; (b) design as a box on the frontier frame, record in appendix; (c) illustration agreed. Validation frame to appendix with a note on frame 6.

## 2026-11-08 — Lead review of the frontier frame (7 points)
V2/V4 never explained; grey area; λ undefined; H1 undefined; what is being solved; grey vs red line; the
square. DONE: frontier split into (8) "How we measure it" with one annotated cell and plain-language
axes, worlds, sides and H1; (9) the four settings, anchored only, panels titled in words with the H1
verdict; (10) steelman with λ defined in words and formula, and dot/square explained. V2/V4 labels
remain only in appendix tables (defined in the design record). Deck: 12 main frames.
- 2026-11-08 (Lead): "The question" rebuilt on results: comparison table ES hedge vs variance hedge (initial hedge, local and terminal ES and std, four settings; tables/practice.tex from results/h1_frontier.csv). Illustration moved to the appendix.
- 2026-11-08 (Lead): example slide rebuilt: option spelled out (European call, K = S0 = 100, 1 y, monthly), both worlds' parameters and premia; absolute P&L std and ES 97.5% per option at maturity for each hedge; message GBM similar tail risk, Merton different.
- 2026-11-08 (Lead): new frame 5 'Desk and risk value the same option differently': why each side uses its criterion, prices table (tables/prices.tex), with jumps risk loads the tail into the price; exact identity shows the band comes from hedge gap × expected stock gain (drift = r → one price), price as illustration (charter §1). Deck: 13 main frames — trim in rehearsal.
- 2026-11-08 (Lead): capital-charge narrative. Frame 5 ends with the incentive question (desk hedges by variance, capital charged on ES); anchor frame adds the exact equivalence min d + k·ES ⇔ min ES + (1/k)·d, γ = 1/k (interpretation, not calibration); new frame 12 "One hedge per position, both criteria inside" (tables/onehedge.tex); "What this does and does not show" and the price identity moved to the appendix; limits as one line in conclusions. Main body: 13 frames.
- 2026-11-08 (Lead): references frame after conclusions (9 entries, bibliographic records checked on index/publisher pages; only Pochart & Bouchaud read in full) and short inline citations on example, variance/ES, anchor and steelman frames. paper/refs.bib and REFERENCES-STATUS.md updated (new label RECORD CHECKED).
- 2026-11-08 (Lead question): why R_ES > 1. Explained on frame 10 (1 is the ceiling only in sample; out of sample pure ES overfits); dotted reference line at R_ES = 1 in the frontier figures.
- 2026-11-08 (Lead): Gamma term removed from frame 3 (never used again); replaced by symmetric vs skewed hedging error, which the example frame then shows (GBM similar, Merton different).
- 2026-11-08 (Lead): anchor frame states why L1 and not L2: keeps the ES problem an LP (one constraint per scenario, 15,000 per date; a quadratic term makes every date a large QP) and gives an exact penalty.
- 2026-11-08 (Lead): co-author J. P. Zubelli, Khalifa University; title slide with per-author affiliations and three logos.
- 2026-11-08 (Lead): affiliation logos (AFMA, USM, KU) in the top-right of every frame after the title, drawn as an overlay (no space taken); logo backgrounds made transparent.
- 2026-11-08 (Lead): header colour changed: white title band, AFMA navy title text, thin navy rule (overlay), navy structure colour; blocks in light navy.
- 2026-11-08 (Lead): example and prices frames show Merton only; GBM kept as one control line in each; full two-world tables in a new appendix frame.
- 2026-11-09 (Lead): Greeks frame added before 'One hedge per position' (tables/greeks.tex from notebooks/greeks_summary.csv, exploratory, Merton); appendix 'not shown' bullet corrected: flattening is side-specific (seller flattens, buyer concentrates at the strike). Main body: 14 frames.
- 2026-11-09 (Lead): speaker notes on the Greeks frame (trader reading; numbers as macros from greeks_summary.csv). Notes PDF: out/rio2026-slides-notes.pdf, built with -jobname=main-notes and \\withnotes.

## Post-RiO
- [ ] Regularisers: register the side-split hypothesis (function-space anchor for buyers vs W anchor) before any test use — see research/regularisers-exploratory.md, "Proposal for after RiO".
- Q&A prep for "why not any regulariser?": talk/rio2026/QA.md.

## 2026-11-09 — status (Lead)
- Email to the organisers sent 9 Nov (morning): talk length, minicourse programme, abstract-change deadline. Waiting for reply.
- Abstract re-send: pending the organisers' reply (proposal in abstract.md).
- Timed rehearsal and cuts: wait for the confirmed slot length.
- Zubelli has the deck ("Parece muito boa. Vamos marcar amanhã para conversar?"); not possible tomorrow, time to be agreed.
- Speaker notes on every main frame (title to conclusions), timings in brackets, numbers as macros; out/rio2026-slides-notes.pdf.
- [ ] When time allows: adversarial review of the deck by other agents (Risk / Editor / Referee roles) for feedback.

## 2026-11-09 (night) — Lead decision on L1 vs L2 wording

- [x] Anchor frame, step 2: "large QP" replaced by the static-liquidation chapter's argument (Macías & Zubelli 2025, §2.7.1/§2.7.4): a quadratic term turns each date into a QP of LP size; L1 adds O(q) variables, cost of the order of pure ES, ~250 dates/year with daily rebalancing; L1 exact penalty. No intractability claim; note says L2 is a fair rival that does slightly better on our metric (research/f1-rivals-exploratory.md). Duplicate footer citation removed (now in step 2).
- [ ] Pending Lead: frontier figure with mixture and L2 curves (F1), "4/4" wording and terminal ratios (F2/F3), "Registered" box (F4), minors F6–F11.
- [x] Lead (22:55): L2 not shown in the deck as a result; deviation from pre-committed recommendation 2 logged in research/f1-rivals-exploratory.md. Conditions: no frontier-dominance claim for L1; honest answer in note/QA.md if asked. Mixture curve (F1) still pending.

## 2026-11-10 — deck revision for Lead review (branch `deck-2026-11-10`, not merged)

Applied from the call of 10 Nov (doc "P3 · RiO 2026 – Decisiones y pendientes de la llamada"):
- New main message on "The frontier in all four settings", "One hedge per position" and Conclusions.
- New frame "Steelman 2: a plain blend of the two hedges" (exploratory, validation B), with the agreed
  blend sentence. NIG option A (`frame-blend-A.tex`, panels) vs option B (`frame-blend-B.tex`, one line):
  review PDFs in `talk/rio2026/out/review-2026-11-10/`. Lead to choose.
- Review fixes: F2 (size: two controls, one modest, one large), F3 (terminal ratios), F4 (Registered box),
  F6 (price = illustration on the slide), F8 (no "black boxes"; criterion, not architecture), F9 (GBM seller
  softened), F10 (appendix title). New appendix "Beyond European options — open questions" (not studied).
- QA.md: blend, L1 vs L2, option hedge under Merton (F7), BS delta, Heston/Bates/basis, put, Student-t.
- Put–call parity verified on training paths (`notebooks/put_parity_check.csv`).
- Exploratory ledger for the paper: `research/exploratory-ledger.md`.

Open for the Lead:
- [ ] Choose NIG option A or B; merge the branch.
- [ ] F11 / timing: per-frame budget is now ≈ 24 min (Steelman 2 adds 1.5). Proposal: move "The Greeks of the
  three hedges" to the appendix, or cut "How we measure it" to 1.5 min. Decide when the slot length arrives.
- Note: the voice call said hinge16 knots were "mixed, partly near the strike"; the code places 16 knots at
  equal-mass quantiles of S_t at each date (`regress_now.HingeBasis`). QA.md uses the correct version.
- [ ] Anchor vs blend study (Lead 10 Nov 22:42): proposal in `research/anchor-vs-blend-proposal.md` (two predictions, P-A sparsity, P-B scaling). Before RiO only if time allows; register in hypotheses.md before any run.

## 2026-11-11 — Lead decisions (review branch)
- [x] "Anchor or blend: why one and not the other" moved into the main deck, after "One hedge per position" and before Conclusions (results are close; then the reasons).
- [x] "The Greeks of the three hedges" moved to the appendix to make room (answers F11; time budget unchanged, ≈ 24 min by frame comments).
- [x] Appendix "Beyond European options": American bullet corrected (a per-date blend is coherent) and the American-put illustration added as one line (training only).
- [x] Lead 11 Nov: NIG option B (four panels, NIG as one line); branch merged into main.
- [ ] Still open: cuts once the slot length is known.
- [x] Lead 11 Nov 08:11: appendix reorganised, 16 → 11 frames in six groups (A example and price; B registered results; C anchor vs blend; D Greeks; E method and protocol; F next). Removed: "one hedging date, both distributions", "what this does and does not show", "NIG, the four hedges" (NIG rows stay in the capital table). Merged: "in money terms" into "H1, cell by cell"; the two validation gates into one frame. Design record now states the exploratory protocol (A/B, 9/10).

## 2026-11-11 (afternoon) — open-points review applied (Lead 15:54)
- [x] M1: split by side at maturity stated on slides 12, 14 and in the capital appendix; new appendix frame "anchor minus blend at maturity" with paired medians, IQR and seed counts (blend ahead for the buyer in 3/3 worlds; anchor for the seller under GBM and NIG; Merton seller mixed).
- [x] M2: conclusion says both metrics (Lead: say both).
- [x] M3, corrected: "Test set opened 2 times: 82 specifications evaluated on it. Exploratory: 228 more, validation only, never on test." The 82 *were* evaluated on test (hypotheses.md); the review's wording was not used. 228 read from `notebooks/exploratory_counts.csv`.
- [x] Minors m1, m3, m4, m5 (moot after m4), m6, m7, m8.
- [ ] m2 NOT applied: "so its cost is of the order of pure ES" on the anchor slide is the chapter's argument approved by the Lead on 9 Nov; no measured LP timings in the repo. Options: keep, or drop to the structural statement only.
- [ ] For the paper: register the side-split hypothesis before any test evaluation (appeared twice in exploratory work).
- Title: Lead keeps it, aware that after M1 it sells the anchor more than the capital evidence supports.
- [ ] Post-RiO (Lead 16 Nov): execution costs in the anchor metric, Σ̃ = Σ + κD as in the static-liquidation chapter. Proposal and prediction P-C in `research/execution-cost-anchor-proposal.md`; register before any run. Deck sentence proposed to the Lead, not applied.
