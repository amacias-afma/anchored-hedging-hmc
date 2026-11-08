# RiO 2026 deck: task list (Lead, 2026-11-08)

Tags: U urgent / NU not urgent; I important / NI not important. Priority: U-I first.
"Lead" = tag given by the Lead; "proposed" = change Claude proposes, pending discussion.

| # | Task | Lead | Proposed | Status / note |
|---|---|---|---|---|
| 1 | Change the title to the abstract's title | U-I | | DONE 2026-11-08: "Two Risk Measures, One Linear Program: Anchored Hedging for Monte Carlo Option Pricing" (main title + subtitle on the slide) |
| 2 | Verify the Basel claim on "Two criteria, one book" | U-I | | Verified 2026-11-08: Basel Framework MAR33.3, ES at 97.5th percentile one-tailed, base liquidity horizon 10 days (MAR33.4), version effective 1 Jan 2023. DONE: slide cites MAR33, CCP-margin claim dropped |
| 3 | α of ES: is it Basel's? | U-I | | Yes, α = 0.975 = MAR33.3. Difference to state: Basel's ES is on a 10-day portfolio P&L; ours on the one-period (monthly/weekly) local hedging error |
| 4 | Explain the introduction of the anchor better ("Three problems") | U-I (agreed) | | Core contribution; one slide of its own: identity → excess variance → L1 → LP |
| 5 | Reduce the number of slides | U-I (agreed) | | 20-min slot, draft 24 min. Discuss first what is shown. Removed slides go to the appendix for now, decided later (Lead) |
| 6 | Add USM affiliation | NU-I | | DONE on the title slide 2026-11-08. Lead decision: registered at RiO as USM academic, authorised by USM; deliberate exception to PLAN_POSICIONAMIENTO §3 (record it in project 30). Pending: exact affiliation string as registered; Zubelli's own affiliation |
| 7 | AFMA and USM logos | NU-I | | Depends on #6 |
| 8 | Colloquial subtitle (in the tone of the title) | NU-I | | |
| 9 | Personal-motivation slide: why this work was dusted off; risk–desk debate; explainable methods for a regulator in a world of black boxes | NU-I | | Resolved (Lead): an explanatory floor before anything more complex (avoid the word "easy"); the network inherits an interpretable objective. Future-work slide to be reframed so |
| 10 | "The question": a drawing or chart of the problem | NU-I | | Illustrative only (not test data), e.g. hedging-error distributions of the variance and ES hedges |
| 11 | "The question": remove the instrument (solution) | NU-NI | | |
| 12 | Path-wise HMC slide: guide the audience | NU-I | | Lead: show quickly the classical hedged position, −C_t + φ_t S_t → −C_{t+1} + φ_t S_{t+1}, without much detail |
| 13 | Remove "Before the paper" | NU-NI | | Honest limits already on "What this does and does not show" |
| 14 | Remove backup or move to appendix | NU-NI | | Agreed: appendix after "Thank you"; same for every slide removed in #5 |
| 15 | Merge conclusions and future work; less on future work | NU-I | | |
