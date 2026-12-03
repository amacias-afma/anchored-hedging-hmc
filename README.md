# anchored-hedging-hmc

> **State at 2026-12-03 (talk given at RiO 2026):** see `research/handoff-2026-12-03.md` (in Spanish) for what was done, what can be claimed, where each file is and what comes next.

**Status at 2026-12-03:** hypotheses H1 and H1b are registered and were evaluated on the test set
(`research/hypotheses.md`, `research/results-h1.md`, `results/`); a work-in-progress talk was given at
RiO 2026 (`talk/rio2026/`). The paper is not written. The paragraph below is the original framing of the
question, kept as written before the work started.

In incomplete markets, a hedge chosen to minimise tail risk (CVaR / expected shortfall) inside Hedged
Monte Carlo is flatter than the minimum-variance hedge. Pochart & Bouchaud (2004) read that
flattening as the economics of hedging extreme losses. This paper asks how much of it is economics
and how much is underdetermination of the shortfall objective away from the tail, using an L1 anchor
to the minimum-variance hedge to separate the two, and reports the out-of-sample variance–CVaR
frontier traced by the anchor weight rather than a single operating point. The design record,
including the parts that were wrong, is `research/working-notes.md`; the G0 draft is
`charter/00-charter.md`.

## Gate ladder

Not yet written. The process standards and role agents for this project will be written in this
repository (`process/standards/`, `process/agents/`), not imported from other projects. G0 is
charter approval (`charter/00-charter.md`); pre-registration in `research/hypotheses.md` follows it.

## Layout

```
charter/00-charter.md     G0 draft, unsigned
process/standards/        empty — to be written for this project
process/agents/           empty — to be written for this project (mirrored to .claude/agents/)
research/                 working-notes.md (verbatim) · theory.md · literature.md · prior-art-2015.md · hypotheses.md (empty)
src/                      README only until G0
notebooks/                exploratory work; nothing there is a result (see notebooks/README.md)
results/  tests/  paper/  empty
talk/rio2026/abstract.md  Research in Options 2026
run_all.py                stub; exits 1 until G3
```

## Related repositories

This repository is the official one for this work. Two others exist and are not developed further:

- `amacias-afma/option_pricing_hmc` — archive. The 2015 draft *Pricing and Hedging with Minimum
  Local Expected Shortfall and Variance* (Macías & Zubelli, `article/POFMJZ20150423.tex`) and its
  MATLAB code, including the anchored solver `article/Examples/Bases/optionvares.m`. Reference for
  replication only.
- `amacias-afma/pricing_options` — superseded prototype (branch
  `research/numerical-pricing-benchmarks`, commit `9f5eade`): a variance-HMC in Python. Not a
  source of results; its `academic_article.tex` is withdrawn.

## Environment

- Python 3.11.15 (`python --version` at bootstrap, 2026-09-28).
- `requirements.txt`: numpy, scipy, pandas, pytest, pinned. No solver until the LP solver is chosen.
