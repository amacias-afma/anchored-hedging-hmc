# anchored-hedging-hmc

**Status: pre-G0.** Not approved, not pre-registered. No experiment has been run; `src/` is empty and
`research/hypotheses.md` carries a header only.

In incomplete markets, a hedge chosen to minimise tail risk (CVaR / expected shortfall) inside Hedged
Monte Carlo is flatter than the minimum-variance hedge. Pochart & Bouchaud (2004) read that
flattening as the economics of hedging extreme losses. This paper asks how much of it is economics
and how much is underdetermination of the shortfall objective away from the tail, using an L1 anchor
to the minimum-variance hedge to separate the two, and reports the out-of-sample variance–CVaR
frontier traced by the anchor weight rather than a single operating point. The design record,
including the parts that were wrong, is `research/working-notes.md`; the G0 draft is
`charter/00-charter.md`.

## Gate ladder

**PENDING vendoring of `process/standards/`.** The candidate source repositories disagree (below), so
no process files have been vendored and the ladder is not restated here until the Lead picks a
source.

## Layout

```
charter/00-charter.md     G0 draft, unsigned
process/standards/        vendored, unmodified — PENDING
process/agents/           vendored, unmodified — PENDING (mirrored to .claude/agents/)
research/                 working-notes.md (verbatim) · literature.md · prior-art-2015.md · hypotheses.md (empty)
src/                      README only until G0
results/  tests/  paper/  empty
talk/rio2026/abstract.md  Research in Options 2026
run_all.py                stub; exits 1 until G3
```

## Environment

- Python 3.11.15 (`python --version` at bootstrap, 2026-09-28).
- `requirements.txt`: numpy, scipy, pandas, pytest, pinned. No solver until the LP solver is chosen.

## Vendoring status

The handoff asks for `process/standards/` and `process/agents/` from `causal_hmc_difficulty` or
`causal_mc_mining`. Neither has that layout, and they disagree:

- `causal_hmc_difficulty@bc31d8e64cb027594fe59d6f516ba50a76b7a9de` (2026-09-03): has
  `process/standards/` (data-hygiene, figures-and-disclosure, validation-protocol) and
  `process/charters/` (six role charters: quant-lead, researcher, developer, risk, editor,
  replication-referee, gates G0–G7). No `process/agents/`, no `.claude/agents/`.
- `causal_mc_mining@707ab0e385a3e3893a817173187c6b800523eae3` (2026-09-20): no `process/` at all.
  Has `.claude/agents/` (seven agents with frontmatter: lead, bibliographer, developer, writer,
  reviewer, editor, replication-referee) and `.claude/skills/`. Its "G1–G5" are hypothesis goals in
  `charter/roadmap.md`, not process gates.

Per the handoff, they were not merged. Awaiting the Lead's choice.
