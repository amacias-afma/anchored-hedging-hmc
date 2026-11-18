# Exploratory specifications ledger (for the paper's disclosure)

Validation/training only; **no test evaluation**. The deck's disclosure (82 specifications on test, 2 test
evaluations, `results/disclosure_counts.csv`) is unchanged. The paper must declare these as well.
Counting unit: (generator × side × case × parameter value), each evaluated on 10 seeds.

| date | study | generators | sides | specifications | data | source |
|---|---|---|---|---|---|---|
| 2026-11-09 | regulariser comparison: 5 penalties × 5 grid points (+1 extension γ = 3 for anchor_raw) | V2, V4 | 2 | 2 × 2 × (25 + 1) = 104 | validation (5000) | research/regularisers-exploratory.md |
| 2026-11-09 | F1 rivals: anchor (7) + mix (9) + anchor_l2 (7) | V2, V4 | 2 | 2 × 2 × 23 = 92 | validation A (5000) selection, B (6000) scoring | research/f1-rivals-exploratory.md |
| 2026-11-10 | F1 NIG addendum: anchor (7) + mix (9) | VN | 2 | 1 × 2 × 16 = 32 | validation A/B | research/f1-nig-exploratory.md |
| 2026-11-10 | put–call parity check: var, ES, anchor γ = 0.2, call and put | V4 | 2 | 12 (1 seed) | training only | notebooks/check_put_parity.py |

Running total (validation): 228 specifications (machine-readable: `notebooks/exploratory_counts.csv`, read by the deck); training-only checks not counted. Earlier exploratory work
(greeks, illustration, probes) is logged in `notebooks/LOG.md`; recount from there before submission.

Addendum 2026-11-16: execution-cost probe, one hedging date (not the recursion), 2 generators × 2 sides × 4 c × (7 anchor + 9 mix + 9 mix_c) = 400 single-date specifications on validation A/B. Kept apart from the 228 (different object: one date, ψ-space anchor); declare separately if the line is pursued.

Addendum 2026-11-18: execution-cost full recursion, 2 generators × 2 sides × (3 costs × 15 + 10 at c = 0) = 220 specifications on validation A/B (`research/execution-cost-full-exploratory.md`). Equivalence not supported; line dropped. Kept apart from the 228 (hedging problem with execution noise, not in the deck); declare separately in the paper's disclosure.

Addendum 2026-11-18 (stability): anchor vs blend across-seed stability, 2 generators × 2 sides × (var + ES + 7 anchor + 9 mix) = 72 specifications on validation A, 20 seeds (`research/stability-exploratory.md`). No general ordering. Kept apart from the 228 (no selection or scoring of a hedge; a property of the estimators); declare separately in the paper's disclosure.
