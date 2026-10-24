# src/

Importable package `anchored_hedging`. **Pre-G0: code is allowed, results are not.** Nothing in
this package writes to `results/`, and no number it produces enters the paper or the talk until
the corresponding hypothesis is registered in `research/hypotheses.md` and re-run from
`run_all.py`. (Rule changed 2026-10-17 at the Lead's request: the previous wording barred any
code before G0.)

| Module | Content |
|---|---|
| `gbm.py` | GBM paths under P; Black–Scholes price and delta |
| `returns.py` | one-step return law `alpha = m(S) + s(S) Z`; normal and empirical innovations (MGF, quadrature) |
| `basis.py` | normalised monomial basis for `C_t` |
| `variance.py` | case 1: per-node explicit minimum-variance recursion (`VarianceHMC`) |
| `reference.py` | exact discrete-time minimum-variance price under GBM on a grid — the truth for the gates |

Tests: `python -m pytest tests`.

Pending: case 2 (expected shortfall, per-node 1-D search) and case 3 (L1 anchor); LP solver
choice still open (charter §7 item 5).
