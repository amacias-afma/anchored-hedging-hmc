"""EXPLORATORY illustration (not registered; research/american-exploratory.md): American vs European put
under each hedging criterion, TRAINING paths only (no validation/test evaluation). Descriptive only.

Exercise rule inside the path-wise HMC backward recursion: at date j >= 1, on each path the carried value is
max(exercise payoff, fitted continuation value K theta_j); at j = 0 the price is max(theta_0, payoff(S0)).
(Value-iteration style, like Tsitsiklis-Van Roy; upward biased but the same rule for every criterion.)
Criteria: variance, pure ES, anchor at the registered gamma_hat (results/h1_gamma_hat.csv, chosen for the call),
blend w = 0.5 (selected on validation A in F1). Generators V2 (GBM) and V4 (Merton). ATM put, K = 100, T = 1, monthly.
Usage: python notebooks/scratch_american.py <out_csv> <generator> <seeds a:b>
"""
import sys, time, pathlib
import numpy as np, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(root / "src"))
from anchored_hedging import simulate_gbm
from anchored_hedging.generators import simulate_merton
from anchored_hedging.pathwise import PathwiseHMC
from anchored_hedging.regress_now import HingeBasis

S0, K, R, MU, T, ALPHA, N, n = 100.0, 100.0, 0.05, 0.10, 1.0, 0.975, 15000, 12
dt = T / n
GEN = {"V2": lambda m, sd: simulate_gbm(S0, MU, 0.20, T, n, m, seed=sd),
       "V4": lambda m, sd: simulate_merton(S0, MU, 0.15, 1.0, -0.08, 0.12, T, n, m, sd)}
put = lambda s: np.maximum(K - s, 0.0)
GH = pd.read_csv(root / "results/h1_gamma_hat.csv").set_index(["generator", "side"]).gamma_hat


class AmericanHMC(PathwiseHMC):
    def fit(self, paths):
        paths = np.asarray(paths, float); m = paths.shape[0] - 1
        disc = np.exp(-self.r * self.dt); self.n_steps = m
        self.ctx, self.theta, self.psi, self.diag = [None] * m, [None] * m, [None] * m, [None] * m
        self.ex_frac = [0.0] * m
        y_next = self.payoff(paths[-1])
        for j in range(m - 1, -1, -1):
            s, s1 = paths[j], paths[j + 1]
            dx, y = s1 * disc - s, y_next * disc
            if j == 0 or np.ptp(s) < 1e-12:
                ctx, k_mat, b_mat = None, np.ones((s.size, 1)), np.ones((s.size, 1))
            else:
                ctx = self.basis.context(s, s1, self.strike, self.r, self.dt)
                k_mat, b_mat = self.basis.design_c(s, ctx), self.basis.design_phi(s, ctx)
            theta, psi, psi_var, info = self.solve_date(k_mat, b_mat, dx, y, s)
            self.ctx[j], self.theta[j], self.psi[j], self.diag[j] = ctx, theta, psi, info
            cont, ex = k_mat @ theta, self.payoff(s)
            stop = (ex > cont) & (ex > 0)
            self.ex_frac[j] = float(stop.mean())
            y_next = np.where(stop, ex, cont)
        self.euro_like = float(self.theta[0][0])
        self.price = max(self.euro_like, float(self.payoff(np.array([S0]))[0]))
        self.hedge0 = float(self.psi[0][0])
        return self

    def boundary(self, j, grid):
        """Largest S on the grid where exercising beats continuing (put: exercise region is S below it)."""
        c, e = self.value(j, grid), self.payoff(grid)
        idx = np.where((e > c) & (e > 0))[0]
        return float(grid[idx].max()) if idx.size else np.nan


if __name__ == "__main__":
    out, gen, sa = sys.argv[1], sys.argv[2], sys.argv[3]
    a, b = map(int, sa.split(":")); rows, t0 = [], time.time(); grid = np.linspace(50, 100, 501)
    for seed in range(a, b):
        tr = GEN[gen](N, seed)
        for side in ("seller", "buyer"):
            for case, g in (("variance", 0.0), ("pure_es", 0.0), ("anchor", GH[(gen, side)]), ("mix", 0.5)):
                c = {"variance": "var", "pure_es": "es"}.get(case, case)
                kw = dict(case=c, side=side, alpha=ALPHA, gamma=g)
                eu = PathwiseHMC(R, dt, put, HingeBasis(16), K, **kw).fit(tr)
                am = AmericanHMC(R, dt, put, HingeBasis(16), K, **kw).fit(tr)
                rows.append(dict(generator=gen, seed=seed, side=side, case=case, gamma=g,
                                 price_eu=eu.price, price_am=am.price, premium=am.price - eu.price,
                                 hedge0_eu=eu.hedge0, hedge0_am=am.hedge0,
                                 ex_frac_6m=am.ex_frac[6], ex_frac_11m=am.ex_frac[11],
                                 boundary_3m=am.boundary(3, grid), boundary_6m=am.boundary(6, grid),
                                 boundary_9m=am.boundary(9, grid), boundary_11m=am.boundary(11, grid)))
        pd.DataFrame(rows).to_csv(out, index=False)
        print(f"{gen} seed {seed} done {time.time() - t0:.0f}s", flush=True)
    print("FINISHED", flush=True)
