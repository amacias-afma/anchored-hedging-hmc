# notebooks/

**Exploratory. Nothing in this folder is a result.**

This is where the author works out the mechanics before anything is frozen. It sits outside `src/`
on purpose: `src/` is the importable package that `run_all.py` runs, and it stays empty of
estimation code until G0 and the dated pre-registration in `research/hypotheses.md`.

## Rules

1. **Exploratory by definition.** No number produced here enters `results/`, `paper/` or the talk.
   If something here looks like a finding, it is registered in `research/hypotheses.md` first and
   then re-run from `src/`. A finding discovered by exploring and reported without that step is
   HARKed.
2. **Log every specification tried in `LOG.md`**, one line each, including the ones abandoned:
   date, notebook, what changed (generator, basis, γ, α, N, Δt, side ε), what was seen. This log is
   what makes the disclosed integer *specifications evaluated* a count rather than a lower bound.
3. **Do not choose γ or α by looking at outcomes.** Explore the mechanism freely on rungs V0–V2
   (algebra, GBM fine and coarse rebalancing), where the truth is known and the rungs are gates,
   not findings. Parameter selection happens later, on a validation block, once.
4. **Fix and record seeds** from the first cell. A notebook that cannot be re-run to the same
   numbers is not evidence of anything, including of a bug.
5. **Promote, do not copy.** When a function stabilises, move it to `src/` with a unit test and
   import it here. Two copies of the same function will drift.
6. **Commit without outputs.** Clear all outputs before committing (or use `nbstripout`), so diffs
   stay readable and no stale figure is mistaken for a current one.

## Conventions (from the methodology notes of 2026-10-17)

- Local discounted P&L, side `ε ∈ {+1 long, −1 short}`:
  `J_t = ε [ (e^{−rΔt} C_{t+Δt} − C_t) − φ_t (e^{−rΔt} S_{t+Δt} − S_t) ]`, loss `L_t = −J_t`.
- Price fixed by `E[J_t | F_t] = 0`; the risk measure is minimised over `φ_t`.
- Case 1: variance. Case 2: expected shortfall of `L_t`. Case 3: expected shortfall plus an L1
  anchor to the case-1 hedge, kept as a linear programme.
- Report both sides. Variance is side-symmetric; expected shortfall is not.

## Suggested order

| Notebook | Content | Gate it must pass |
|---|---|---|
| `01_hmc_variance_gbm` | Case 1 on GBM with the `ε` convention | μ = r recovers the Black–Scholes price; call–put parity holds exactly |
| `02_es_lp` | Case 2 as an LP | behaviour of the cross-sectional ES away from the tail |
| `03_anchor_l1` | Case 3 and the γ frontier | γ large ⇒ φ = φ_var; γ = 0 ⇒ pure-ES LP |

Note: call–put parity holding under variance does **not** validate prices when μ ≠ r — the
martingale-defect bias is identical for the call and the put and cancels in the difference.
