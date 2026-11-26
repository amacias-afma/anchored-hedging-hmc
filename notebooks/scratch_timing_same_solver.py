"""Timing only, same solver: the L1 anchor LP solved with HiGHS (default), HiGHS interior point and
Clarabel, against the exact L2 anchor QP with Clarabel. Follow-up to scratch_timing_l1_l2.py.

    python notebooks/scratch_timing_same_solver.py

Training paths only; nothing is scored. Same grid as the first timing run (Merton, N in 5000 / 15000 /
30000, seeds 0-1, both sides; gamma L1 0.2, L2 1.0). The LP solver is swapped by replacing
pathwise._lp; the problem handed to it is unchanged. Sanity columns: price (theta at t=0) and initial
hedge (psi at t=0) of each fit, to check that the solvers solve the same problem.
Writes notebooks/timing_same_solver.csv.
"""
import time, pathlib
import numpy as np, pandas as pd
from scipy import sparse
from scipy.optimize import linprog
import clarabel
from anchored_hedging import pathwise
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC
from anchored_hedging.regress_now import HingeBasis

S0, K, R, MU, T, ALPHA, n = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 12
call = lambda s: np.maximum(s - K, 0.0)
basis, dt = HingeBasis(16), T / n
_lp_default = pathwise._lp


def _lp_highs_ipm(c, a_ub, b_ub, bounds):
    res = linprog(c, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs-ipm")
    if res.status != 0:
        raise RuntimeError(res.message)
    return res.x, res.fun


def _lp_clarabel(c, a_ub, b_ub, bounds):
    nv = len(c)
    lo = [i for i, (l, u) in enumerate(bounds) if l is not None]
    assert all(bounds[i] == (0.0, None) for i in lo) and all(u is None for _, u in bounds)
    sel = sparse.csr_matrix((-np.ones(len(lo)), (np.arange(len(lo)), lo)), shape=(len(lo), nv))  # -x <= 0
    amat = sparse.vstack([sparse.csr_matrix(a_ub), sel]).tocsc()
    bvec = np.concatenate([b_ub, np.zeros(len(lo))])
    st = clarabel.DefaultSettings()
    st.verbose = False
    sol = clarabel.DefaultSolver(sparse.csc_matrix((nv, nv)), np.asarray(c, float), amat, bvec,
                                 [clarabel.NonnegativeConeT(amat.shape[0])], st).solve()
    if str(sol.status) not in ("Solved", "AlmostSolved"):
        raise RuntimeError(f"LP failed: {sol.status}")
    return np.array(sol.x), sol.obj_val


SOLVERS = {"highs": _lp_default, "highs-ipm": _lp_highs_ipm, "clarabel": _lp_clarabel}
FITS = [("anchor", 0.2, "highs"), ("anchor", 0.2, "highs-ipm"), ("anchor", 0.2, "clarabel"),
        ("anchor_l2", 1.0, "clarabel"), ("es", 0.0, "highs"), ("es", 0.0, "clarabel")]
rows = []
out = pathlib.Path(__file__).parent / "timing_same_solver.csv"
for N in (5000, 15000, 30000):
    for sd in (0, 1):
        tr = simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, N, sd)
        for side in ("seller", "buyer"):
            for case, g, solver in FITS:
                pathwise._lp = SOLVERS[solver]
                t0 = time.perf_counter()
                m = PathwiseHMC(R, dt, call, basis, K, case=case, side=side, alpha=ALPHA, gamma=g).fit(tr)
                sec = time.perf_counter() - t0
                rows.append(dict(generator="V4", N=N, seed=sd, side=side, case=case, gamma=g, solver=solver,
                                 seconds=sec, price=float(np.ravel(m.theta[0])[0]), hedge0=float(np.ravel(m.psi[0])[0])))
                print(rows[-1], flush=True)
                pd.DataFrame(rows).to_csv(out, index=False)
pathwise._lp = _lp_default
