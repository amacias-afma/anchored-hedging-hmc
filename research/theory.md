# Theory — working notes

**Status: working notes, 2026-10-18. Not pre-registered. Nothing here is a result.**
This file collects the mathematics as it is agreed, so that notebooks, charter and paper read from
one place. Open choices are marked **OPEN** and cross-referenced to `charter/00-charter.md` §7.

---

## 1. Setting and notation

- Dates $t_0 < t_1 < \dots < t_n = T$, step $\Delta t$, constant rate $r$.
- Underlying $S_t$, simulated under the physical measure $\mathbb{P}$ on $N$ scenarios
  $k = 1,\dots,N$. No risk-neutral measure is assumed.
- Claim with payoff $H(S_T)$; for the European call $H = (S_T - K)^+$.
- Discounted one-step increments:
  $$\Delta\tilde S_t = e^{-r\Delta t}S_{t+\Delta t} - S_t,\qquad
    \Delta\tilde C_t = e^{-r\Delta t}C_{t+\Delta t} - C_t .$$
- $C_t = C_t(S_t)$ is the value, $\phi_t = \phi_t(S_t)$ the hedge ratio, both functions of the state.
- $\mathcal F_t$ is the information at $t$.

## 2. Position and sign convention

The classical derivation is for a **long call**: the holder owns the option and hedges by selling
$\phi_t$ units of the underlying, portfolio $\Pi_t = C_t - \phi_t S_t$. To cover both sides with one
derivation, introduce $\varepsilon \in \{+1\ \text{(long)}, -1\ \text{(short)}\}$.

**Local discounted P&L**
$$J_t(C_t,\phi_t) = \varepsilon\,\big[\,\Delta\tilde C_t - \phi_t\,\Delta\tilde S_t\,\big],
\qquad \text{loss } L_t = -J_t .$$

Both sides are run and reported. The short side carries the heavy loss tail (§6) and is the main
case of the motivation.

## 3. The problem at each date

Backward from $C_T = H(S_T)$, at each date:

1. **Price condition** $\;\mathbb{E}[J_t \mid \mathcal F_t] = 0$, which gives
   $$C_t = \mathbb{E}\big[e^{-r\Delta t}C_{t+\Delta t} - \phi_t\,\Delta\tilde S_t \,\big|\, \mathcal F_t\big].$$
   Given $\phi_t$, the value is determined; the optimisation is over $\phi_t$ only.
2. **Hedge** $\;\min_{\phi_t} \mathcal R\big[L_t \mid \mathcal F_t\big]$ for a risk measure
   $\mathcal R$.

Why the price condition is needed: expected shortfall is translation invariant,
$\mathrm{ES}(L - c) = \mathrm{ES}(L) - c$, so minimising it over the price has no lower bound.
Condition 1 pins the price; the risk measure acts on the hedge.

**Finite-basis form.** With $C_t(s) = \sum_a \theta_a K_a(s)$ and $\phi_t(s) = \sum_b \psi_b B_b(s)$,
condition 1 becomes one of:

- **Projection:** $\frac1N\sum_k K_a(S_t^k)\,J_t^k = 0$ for every value-basis function $a$
  (orthogonality of the local error to the value basis — the conditional statement projected).
- **Single mean:** $\frac1N\sum_k J_t^k = 0$ (one condition; what the 2015 code imposes).

**DECIDED (Lead, 2026-11-03, §3.0):** projection, in all three cases. (Was OPEN, charter §7 item 7.)

### 3.0 Path-wise formulation — the primary method (Lead, 2026-11-03)

**Decision (Lead, 2026-11-03).** The three cases are computed **path-wise**, in the form of
Potters, Bouchaud & Šestović (2001) for the variance and of Pochart & Bouchaud (2004) and the 2015
draft for the expected shortfall: one optimisation per date over basis coefficients, on the same
$\mathbb P$-paths, backward from the payoff. No one-step law is estimated and no evaluation nodes
are built. The per-node, regress-later scheme of §3.1–3.2 is **superseded** as the method of the
paper; it stays in the code as an exploratory alternative, and its 2026-10-24 results do not carry
over (different ES: conditional per node there, cross-sectional here). The method is fixed here,
before any path-wise ladder result is seen, on the ground that it is the published standard — not on
results.

**Data at date $t$.** Paths $k = 1..N$; $y_k = e^{-r\Delta t} C_{t+\Delta t}(S^k_{t+\Delta t})$ with
$C_{t+\Delta t}$ the function fitted at the previous step (the payoff at $T$); $\Delta\tilde S_k$;
value basis $K$ ($N\times p$, contains the constant) and hedge basis $B$ ($N\times q$), both
evaluated at $S^k_t$; $X = \operatorname{diag}(\Delta\tilde S)\,B$. Then $C_t = K\theta$,
$\phi_t = B\psi$ on the paths, and
$$J(\theta,\psi) = \varepsilon\,\big[\,y - K\theta - X\psi\,\big],\qquad L = -J .$$

**Price condition by projection (DECIDED, Lead, 2026-11-03).** Impose $K^\top J = 0$: the local error
is orthogonal to every value-basis function, the sample analogue of $\mathbb E[J\mid\mathcal F_t]=0$
(§3, item 1). It gives the value coefficients as a function of the hedge,
$$\theta(\psi) = (K^\top K)^{-1}K^\top (y - X\psi),$$
and, with the annihilator $M_K = I - K(K^\top K)^{-1}K^\top$,
$$J(\psi) = \varepsilon\, M_K\,(y - X\psi) \qquad\text{— affine in } \psi .$$
The value coefficients are eliminated. **Every case is one problem in $\psi$ alone:**
$$\psi^\star = \arg\min_\psi\ \mathcal R\big(-\varepsilon\, M_K(y - X\psi)\big) \;[+\ \text{anchor}],\qquad
\theta^\star = \theta(\psi^\star).$$
This is the path-wise counterpart of the per-node identity "loss $= \varepsilon(a - \phi b)$ with
$a$, $b$ demeaned": demeaning is projection on the constant; here it is projection on the value basis.

| Case | $\mathcal R$ | Programme in $\psi$ | Published form it reproduces |
|---|---|---|---|
| 1 Variance | $\frac1N\sum_k J_k^2$ | least squares of $M_K y$ on $M_K X$ | PBS (2001) joint least squares — identical, by Frisch–Waugh–Lovell |
| 2 ES | $\mathrm{ES}_\alpha(L)$, Rockafellar–Uryasev | LP in $(\psi, v, u)$ | P&B (2004) two-stage construction, with CVaR in place of their fixed-threshold shortfall |
| 3 Anchored ES | $\mathrm{ES}_\alpha(L) + \gamma\,\lVert W^\top(q - q^\star)\rVert_1$ | LP in $(q, v, u, \eta)$ | ours (2015 VESM lineage; prior-art-2015.md) |

**Case 1 needs no new choice.** Minimising $\|J\|^2$ jointly in $(\theta,\psi)$ — PBS, and
`regress_now.RegressNowVariance` / `legacy2015.option_variance` — has normal equations
$K^\top J = 0$ and $X^\top J = 0$; the first is exactly the projection condition. So the projected
problem and the joint least squares are the same estimator, and $X^\top J = 0$ is the sample
analogue of $\mathbb E[J\,\Delta\tilde S\mid\mathcal F_t]=0$. Variance is side-symmetric ($\varepsilon^2=1$).

**Case 2, and how it differs from the two published variants.**

- *Pochart & Bouchaud (2004).* Objective: the lower partial moment $\frac1N\sum_k(\Delta_0 - J_k)^+$
  with the threshold $\Delta_0$ **fixed**; hedge coefficients first, then the value coefficients by
  ordinary least squares from the zero-mean wealth balance (working-notes §16.1–16.2). Same
  projection idea; different objective. **To verify in the paper:** which value function enters $J$
  during their hedge stage (the projected one, as here, or another).
- *Macías & Zubelli (2015), ESM (`legacy2015.option_exsh`).* CVaR proper (threshold $v$ optimised),
  but the price condition is a **single mean** $\frac1N\sum_k J_k = 0$ and $\theta$ sits inside the
  LP. Then the shape of $C_t(S)$ is chosen by the shortfall: the value basis acts as extra hedging
  instruments across the cross-section, and only its level is pinned. With $K = \{1\}$ it coincides
  with case 2 here. The 2015 code also bounds coefficients at zero (`lb_zero`).
- *Here.* CVaR proper as in 2015, projection as in P&B. ES is translation invariant, so the
  projection (not the objective) fixes the price, and the risk criterion acts on the hedge only —
  the same division of labour as in §3.

**Case 3 (Lead, 2026-11-03).** Same bases in all three cases; $q = (\theta,\psi)$ the stacked
coefficients and $h_k = [K(S_k),\ B(S_k)\Delta\tilde S_k]$, so $J_k = \varepsilon(y_k - h_k q)$.

1. *Variance first.* $q^\star = \arg\min_q \operatorname{Var}_N(hq - y)$ subject to the price
   condition.
2. *Spectral form of the variance.* $\Sigma = \frac1N h^\top h = V\Lambda V^\top$,
   $W = V\Lambda^{1/2}$ (equivalently $W = V S/\sqrt N$ from the SVD $h = U S V^\top$; uncentred, as in
   the 2015 code). Because $q^\star$ solves the least-squares normal equations, $h^\top J(q^\star) = 0$,
   and for **every** $q$
   $$\tfrac1N\lVert hq - y\rVert^2 = \tfrac1N\lVert hq^\star - y\rVert^2 + \lVert W^\top (q - q^\star)\rVert_2^2 .$$
   For $q$ satisfying the price condition the local error has mean zero, so the left side is its
   variance. The excess variance of any strategy over the optimum is a squared norm of
   $W^\top(q-q^\star)$ — the mean square of the local-P&L gap between the two strategies.
3. *Anchor.* Replace the L2 norm by L1, which keeps the problem linear:
   $$\min_{q,v,u,\eta}\; v + \frac{1}{(1-\alpha)N}\sum_k u_k + \gamma\sum_i \eta_i
   \quad\text{s.t.}\quad u_k \ge L_k - v,\; u_k \ge 0,\; -\eta \le W^\top(q - q^\star) \le \eta,
   \;\text{price condition}.$$
   $\gamma = 0$ is case 2; above a finite $\gamma^\star$ the L1 penalty is exact and $q = q^\star$.
   Since $W^\top q$ is in units of money, $\gamma$ is dimensionless (ES is in money too).

**Consistency rule (Lead, 2026-11-03).** The three problems use the same bases and the **same price
condition**. The identity in step 2 is exact only under that rule; the anchor measures distance to
the variance optimum within the same feasible set.

**This is the 2015 VESM** (`legacy2015.option_vares`, $W = VS$ from the SVD of $h$). Differences to
settle when porting: the 2015 code uses the same uncentred SVD of $h$, and the convex weighting
`gama·ES + (1−gama)·anchor` with a $\lVert U\rVert_1/N$ factor (§5).

**Notes for later (not blocking).** (i) The L2 norm is invariant to reparameterising the basis; the
L1 norm of $W^\top(q-q^\star)$ depends on the principal axes, hence on the basis. (ii)
$\lVert\cdot\rVert_1 \le \sqrt{p}\,\lVert\cdot\rVert_2$, so the scale of $\gamma^\star$ grows with the
number of basis functions $p$; compare grids across bases with care.

**DECIDED (Lead, 2026-11-03): projection $K^\top J = 0$ in all three cases** (rejected: the 2015
single mean, under which pure ES also chooses the shape of $C_t(S)$). With projection,
$\theta = \theta(\psi)$ is linear in $\psi$, so $q = (\theta(\psi), \psi)$ and the anchor
$W^\top(q - q^\star)$ are linear in $\psi$ and the LP is in $(\psi, v, u, \eta)$.

**What "ES" means here.** $\mathrm{ES}_\alpha$ of the **cross-section** of local losses at date $t$,
pooled over all $S_t$ — not the conditional ES at each $S_t$. Only paths beyond the cross-sectional
VaR enter the objective; hedge-basis functions supported where no such path lies are unidentified
by case 2. That is the underdetermination the charter's question is about (§4.2), and the reason the
anchor matters. The sum over dates of local ES is not the ES of the terminal P&L (§8).

**Side.** As in §2: $\varepsilon = +1$ long, $-1$ short. (The code's `side` argument in
`tail.TailHMC` uses seller $= +1$ on the seller's P&L; same economics, opposite label — keep the
mapping explicit when porting.)

**Implementation status.** Case 1: `regress_now.RegressNowVariance` (hinge, 2015 and monomial
designs). Cases 2–3 path-wise with projection: **to write**. 2015 replication: `legacy2015`.
P&B replication (fixed $\Delta_0$, their adaptive 20-function basis): to write after the 2015 one.

### 3.1 Implemented scheme for case 1 (per-node, regress-later) — SUPERSEDED 2026-11-03 by §3.0

**Status: implemented (`src/anchored_hedging/`), exploratory evidence only (`notebooks/01`, `02`,
`scratch_law_oos.py`; `notebooks/LOG.md`). Not registered.**

**Algorithm.** Backward from $C_T = H$; at each date $t_j$:

1. **One-step law.** From the P-paths, $\alpha = \ln(S_{t+\Delta t}/S_t)/\Delta t = m(S) + s(S)\,Z$:
   $m$, $s^2$ low-order polynomials in $\ln S$ by least squares; $Z$ the pooled standardised
   residuals (or $N(0,1)$). Empirical $Z$ compressed to $M$ quantiles **rescaled to the sample
   mean and variance** (unscaled mid-point quantiles under-disperse: variance 0.97 at $M=50$, a
   −0.3 % price bias).
2. **Nodes.** States $S^\ell_t$ where $C_t$ is computed. Default: the P-paths. Preferred:
   *martingale nodes* — paths from the estimated law with drift $\tilde m = r - \ln M_Z(s\Delta t)/\Delta t$.
3. **Per-node moments.** With $S' = S e^{(m + sZ)\Delta t}$ and $C' = C_{t+\Delta t}(S')$:
   $\phi = \mathrm{Cov}(C',S'\mid S)/\mathrm{Var}(S'\mid S)$,
   $C = e^{-r\Delta t}(\mathbb E[C'\mid S] - \phi\,\mathbb E[S'\mid S]) + \phi S$.
   Monomial basis: closed form through $M_Z$; any other basis, or the last step: quadrature of $Z$.
4. **Project** $C_t$ on the basis at the nodes, to evaluate it at off-node successors next step.

This is regress-later (Glasserman & Yu; Beutner, Pelsser & Schweizer) — an implementation choice,
not a contribution.

**Findings so far (GBM, $n = 25$, $N = 15{,}000$, 10 seeds; truth = exact discrete LRM on a grid).**

- Gates: call–put parity to round-off at any drift; $\mu = r$ recovers Black–Scholes (−0.1 %).
- With $\mu \ne r$ the discrete LRM price is not Black–Scholes (§9); compare against the grid truth.
- With P-nodes, error grows with the Sharpe ratio (monomial deg 4: −30 % at Sharpe 2.5; hinge 32:
  −11 %). The basis is fitted where P sends the paths, not where the MMM weights.
- With martingale nodes, error ≤ 0.06 % (hinge 16, normal $Z$) and the $t=0$ hedge error falls
  from +0.23 to −0.0005 at Sharpe 2.5; with estimated $Z$ (moment-matched) −0.06 to +0.33 % across
  seeds, no Sharpe dependence.
- The estimated law holds out of sample: test exceedances of the training 2.5/97.5 % quantiles
  4.9–5.5 %. The marginal PIT is weak against a misspecified $s(S)$; a conditional PIT (by $S$
  bucket, or $z^2$ on $S$) is the right check when $s$ depends on the state.

**Note — known generator.** In the synthetic rungs (V1–V4) we simulate the scenarios ourselves,
so the generator is known: $\mu$, $\sigma$, the law of $Z$, and for Heston/Merton the full
transition. The law can then be **plugged in** instead of estimated — exact $m$, $s$, $M_Z$ and
quadrature — which removes estimation error and isolates the method (basis, nodes, risk
measure). Use both modes:

| Mode | Law | Use |
|---|---|---|
| Oracle | true transition of the simulator | method gates; separates basis/node error from estimation error |
| Estimated | $m(S), s(S), Z$ from the P-paths | the realistic setting, and the only one for historical data (Nivel 2) |

Report oracle and estimated side by side on each rung; the gap between them is the cost of
estimating the law. Do not spend more effort on the estimator than that comparison requires.
For Heston the one-step law also depends on the variance state, so the oracle uses the true
two-factor transition and the estimated mode needs $v_t$ (or a proxy) as a state; decided at V3.

### 3.2 Variance model fixed for the next steps (Lead, 2026-10-23) — SUPERSEDED 2026-11-03 by §3.0

**Decision.** Case 1 is computed with the regress-later recursion (§3.1), hinge basis with 16
equal-mass knots, on **mixed nodes**: half P-paths, half martingale nodes, same total count
(`returns.mixed_nodes`; amended 2026-10-23 from martingale-only, see below). Chosen on V1 (GBM, known truth) after comparing it with the
2015 / Potters–Bouchaud regress-now form and five bases (`notebooks/LOG.md`, 2026-10-23): it is the
only configuration within 0.06 % of the exact discrete LRM price, with hedge error ≤ 0.0003 at
t = 0, at every Sharpe ratio up to 2.5. The 2015 basis (Black–Scholes terms + weighted monomials)
is ill-conditioned (condition number ~1e18) and degrades with finer rebalancing. To be re-checked,
not re-chosen, on V3/V4.

*Amendment (2026-10-23).* Martingale-only nodes leave few nodes where P sends the paths; at
Sharpe 2.5 the out-of-sample moment tests rose to 1.67 / 1.35. Half P + half martingale, same node
count, is best on every metric (V1, 5 seeds): price error ≤ 0.02 %, hedge error at t = 0 ≤ 0.0005,
truth-target local-variance ratio 1.0004–1.0014, moment tests 0.92–1.08 — at every Sharpe up to
2.5. Doubling the nodes (union) adds nothing.

**Calibration metrics for case 1** (`src/anchored_hedging/evaluation.py`). Local residual on fresh
paths $e_j = C_j(S_j) + \phi_j(S_j)\,\Delta\tilde S_j - e^{-r\Delta t}C^{\rm next}_{j+1}(S_{j+1})$.

1. *Against the truth* (synthetic rungs): $C^{\rm next}$ = exact LRM value. Date by date the exact
   LRM pair minimises $\mathrm{Var}(e_j) = \mathbb E[\mathrm{Var}(e_j\mid S_j)] + \mathrm{Var}(\mathbb E[e_j\mid S_j])$,
   so the ratio $\sum_j e^{-2rt_j}\mathrm{Var}(e_j)$ / (same for the exact LRM) is ≥ 1, = 1 iff
   calibrated.
2. *Without truth* (any data): the LRM moment conditions $\mathbb E[e_j\mid S_j]=0$ and
   $\mathbb E[e_j\,\Delta\tilde S_j\mid S_j]=0$ with $C^{\rm next}$ = the model's own value, tested
   out of sample within quantile bins of $S_j$; RMS of the bin t-statistics ≈ ≤ 1 if calibrated.

*Correction (2026-10-23).* A first version used the self-consistent sum of local variances (each
model against its own $C_{j+1}$) and called the exact LRM a lower bound for it. That is false: a
model with a flatter continuation value can have smaller self-consistent residuals, and biased
fits did (ratio 0.40 at Sharpe 2.5). Nor is the terminal P&L variance a calibration metric: when
μ ≠ r the global mean–variance hedge (Schweizer) has lower terminal variance than LRM.

**DECIDED (Lead, 2026-10-23): the desk's variance hedge is the LRM.** It is what HMC and the
2015 draft compute, it is local like the ES it is paired with, and it is the anchor. The global
mean–variance hedge (Schweizer), which minimises the variance of the terminal P&L, is named in the
Discussion as the terminal-variance benchmark; the two coincide when μ = r.

## 4. The three cases

### 4.1 Case 1 — variance

$$\phi_t^{\mathrm{var}} = \frac{\operatorname{Cov}\big(e^{-r\Delta t}C_{t+\Delta t},\, e^{-r\Delta t}S_{t+\Delta t} \mid \mathcal F_t\big)}
{\operatorname{Var}\big(e^{-r\Delta t}S_{t+\Delta t} \mid \mathcal F_t\big)} .$$

- **Side-symmetric:** $\operatorname{Var}(J) = \operatorname{Var}(-J)$, so $\phi^{\mathrm{var}}$ and the
  price do not depend on $\varepsilon$.
- This is the local-risk-minimising hedge (Föllmer–Schweizer); the price is the expectation under
  the minimal martingale measure. With a basis, it is the joint least-squares problem of Potters,
  Bouchaud & Šestović (2001).
- Under the tower property, minimising $\mathbb E[J^2]$ over a basis on the scenario cross-section
  is consistent with minimising the conditional variance.

### 4.2 Case 2 — expected shortfall

Rockafellar–Uryasev representation, at tail level $\alpha$:
$$\mathrm{ES}_\alpha(L) = \min_{v}\Big\{ v + \tfrac{1}{1-\alpha}\,\mathbb E\big[(L - v)^+\big]\Big\}.$$

Linear programme at date $t$, variables $(\theta,\psi,v,u)$:
$$\min\; v + \frac{1}{(1-\alpha)N}\sum_k u_k
\quad\text{s.t.}\quad u_k \ge L_t^k - v,\;\; u_k \ge 0,\;\; \text{price condition (§3)}.$$

- **Side-dependent:** the tail of $L$ differs from the tail of $-L$, so $\phi^{\mathrm{ES}}$ and the
  price depend on $\varepsilon$.
- **Underdetermined away from the tail:** only scenarios beyond the VaR level enter the objective;
  elsewhere the LP can settle on an arbitrary vertex. This is the degeneracy the anchor addresses.

### 4.3 Case 3 — expected shortfall anchored to the variance hedge

$$\min\; \underbrace{v + \frac{1}{(1-\alpha)N}\sum_k u_k}_{\mathrm{ES}}
\;+\; \gamma\,\frac1N\sum_k w_k$$
$$\text{s.t.}\quad \text{constraints of 4.2},\qquad
w_k \ge \phi_t(S_t^k) - \phi_t^{\mathrm{var}}(S_t^k),\quad
w_k \ge -\big(\phi_t(S_t^k) - \phi_t^{\mathrm{var}}(S_t^k)\big).$$

- Still a linear programme. This is the point: a weighted sum $\mathrm{ES} + \lambda\,\mathrm{Var}$
  would be quadratic, and is just one more criterion inside Pochart & Bouchaud's framework.
- **Limits:** $\gamma = 0$ is the pure-ES LP; for $\gamma$ above a finite threshold $\gamma^*$ the L1
  penalty is exact and $\phi = \phi^{\mathrm{var}}$ (V0 unit tests).
- The anchor lives in function space over the scenarios, so it is invariant to how the basis is
  parameterised. **OPEN** (charter §7 item 8): anchor $\phi$ alone (as written here) or the fitted
  values of value and hedge jointly (as in the 2015 code).
- Deliverable: the frontier traced by $\gamma$ — for each $\gamma$, the hedge, and the out-of-sample
  variance and ES of the residual. Not a single operating point.

## 5. Notation note

$\gamma$ is the weight on the anchor ($\gamma = 0$ is unanchored ES), as in the charter. The 2015
code uses the opposite convex weighting, `gama·ES + (1−gama)·anchor`; translate when replicating.

## 6. Why the side matters

For a delta-hedged position the local P&L is, to leading order,
$$J_t \approx \varepsilon\Big[\tfrac12\Gamma_t(\Delta S_t)^2 - \Theta_t\,\Delta t\Big]
\quad(\text{sign conventions of the Greeks aside}).$$

- **Long ($\varepsilon=+1$):** long gamma; right-skewed P&L, gains on large moves, bounded loss (theta)
  on small moves. Thin loss tail — variance and ES may nearly coincide (risk of kill criterion KA).
- **Short ($\varepsilon=-1$):** short gamma; the loss tail is the large moves. This is where the desk
  (variance) and risk (ES) disagree, and the main case of the motivation.

Text for the paper: *Variance is symmetric in the sign of the P&L, so the minimum-variance price and
hedge do not depend on the side. Expected shortfall is not: the hedge and the price depend on the
side.* (The earlier claim that the two prices always form a bid/ask bracket is withdrawn — see §7
amendment.)

**To verify:** which side Potters–Bouchaud–Šestović (2001) and Pochart–Bouchaud (2004) take.

## 7. Price — motivation only

No result about the price is claimed (charter §1). For the motivation:

- Variance: one price, the minimal-martingale price, no tail premium.
- ES: side-dependent prices. The seller's price carries a tail load; the gap to the variance price
  reads as a valuation adjustment.
- Consistency check (not a backtest): call–put parity must hold **exactly** under variance (the
  projection is linear in the payoff and the forward is replicated with $\phi = 1$), and only as an
  **inequality** under ES:
  $C^{\mathrm{ask}} - P^{\mathrm{bid}} \ge F \ge C^{\mathrm{bid}} - P^{\mathrm{ask}}$.
- Parity does **not** detect the martingale defect (§9): the bias is identical for the call and the
  put and cancels in the difference.

**Amendment (2026-10-24, from the exploratory ladder).** Under the price condition, two criteria at
the same node satisfy exactly
$$C_t - C_t^{\mathrm{var}} = e^{-r\Delta t}\,\mathbb{E}[C' - C'^{\mathrm{var}}\mid S]
 - (\phi - \phi_{\mathrm{var}})\,\mathbb{E}[\Delta\tilde S\mid S].$$
The criterion moves the price only through hedge gap × expected discounted stock gain, $O((\mu-r)\Delta t)$.
With $\mu = r$ every criterion and side gives the same price. The "bid/ask bracket" in §6 is
therefore **not** a property of ES: it holds iff the seller's ES hedge sits below the variance hedge
and the buyer's above. Observed: Merton with down-jumps brackets (seller's tail = crash, hedges
less); GBM with monthly rebalancing does not (lognormal right skew, the seller's tail is the up-move,
hedges more, prices lower). The §6 paper sentence must be made conditional.

## 8. Consistency issues to state, not hide

1. **Cross-sectional vs conditional ES.** The LP minimises the ES of the scenario cross-section at
   date $t$ (all $S_t^k$ pooled), not the conditional ES at each state. There is no tower property
   for ES, so the two differ; the pooled tail is dominated by the riskiest states. The paper states
   the measure as computed.
2. **Local vs global.** The ES is minimised step by step; the motivation and the backtest concern
   the ES of the terminal P&L. Sums of local ES are not the global ES. Measure or disclose the gap.
3. **Tail sample size.** At $\alpha = 97.5\%$ and $N = 10{,}000$, about 250 scenarios lie in the
   tail of the pooled cross-section. Quantify the noise of the local ES; it motivates the anchor.
4. **Choice of $\gamma$, $\alpha$.** Researcher degrees of freedom. Report the full frontier; any
   single point is chosen once on a validation block.
5. **Sign bound in the 2015 code** (`LB = 0` on all coefficients) can flatten $\phi$ by itself.
   **OPEN** (charter §7 item 9).

## 9. Known hazard — the martingale defect

When the discounted underlying is not a $\mathbb P$-martingale ($\mu \ne r$), basis-restricted HMC
is biased even under GBM, where the true price is Black–Scholes for any drift (exploratory finding,
not yet registered; `projects/h0-finding-martingale-defect.md` in the lab notes). The anchor target
$\phi^{\mathrm{var}}$ inherits that bias. Kept outside this paper (charter §6), but every experiment
records $\mu - r$, and the control $\mu = r$ is always run.

**Exploratory correction (2026-10-17, not registered; `notebooks/LOG.md`).** In *discrete* time the minimal martingale measure is not risk-neutral, so with μ ≠ r the exact discrete-time minimum-variance price under GBM is **not** Black–Scholes; the gap is O(Δt) (grid solver `reference.py`: −10.1 %, −2.4 %, −0.6 % at Sharpe 2.5 for n = 25, 100, 400). Part of what was read as a method defect is this discretisation gap; the rest is basis error, which grows with the Sharpe ratio and falls with the basis degree. The truth for the gates at finite n is the discrete LRM price from the grid solver; Black–Scholes only in the limit.

**Exploratory (2026-10-17, not registered; `notebooks/02_bases_and_nodes`).** The recursion is regress-later (Glasserman & Yu; Beutner, Pelsser & Schweizer): P-paths only estimate the one-step law, and the states where $C_t$ is computed and fitted are free. The basis error at high Sharpe comes from fitting $C_t$ where P sends the paths, while the minimum-variance price is an expectation under the minimal martingale measure, which weights the region below. *Martingale nodes* — generated from the estimated law with a martingale drift — remove most of the error (price and hedge) on GBM. **OPEN:** (i) dedicated literature search on the node design before any novelty claim; (ii) behaviour under V3/V4, where the martingale drift is not the MMM; (iii) node design for expected shortfall, which weights the P-tail at each node; (iv) basis and node design frozen before V3/V4.

## 10. Evaluation (summary; design in the charter and the talk notes)

- **Gates with known truth:** V0 algebra (limits of §4.3, golden LP tests), V1 GBM fine rebalancing
  (no method separates), V2 GBM coarse rebalancing. Any separation on V1 is a harness bug.
- **Then:** V3 Heston (vol-of-vol swept), V4 Merton jumps.
- **Object evaluated:** the hedged P&L at maturity, out of sample on fresh paths, ≥ 10 seeds,
  median + IQR. Metrics: std, ES at 97.5 %, mean. Comparisons: Diebold–Mariano; Acerbi–Székely for ES.
- **PIT as validation, not estimation:** realised terminal P&L evaluated in the predicted
  distribution, built from scenarios not used in fitting; tail-focused test (Berkowitz type).
