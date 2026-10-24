# Desk variance, risk shortfall: one hedge between them — exploratory draft

**Status: exploratory working draft, 24 October 2026. Not pre-registered. Nothing here is a
result of the paper.** Every number is read from the CSV files produced by the scripts named in
each section (`notebooks/`); none is typed by hand. Repository `amacias-afma/anchored-hedging-hmc`,
commit `f390c98`. Authors: Álvaro F. Macías Araya and Jorge P. Zubelli (AFMA
Ingeniería SpA).

## Resumen para la revisión (español)

**Qué se hizo esta noche.** (1) Se fijó el modelo de varianza (caso 1) tras calibrarlo contra la
LRM discreta exacta. (2) Se implementaron el caso 2 (ES condicional por nodo) y el caso 3 (ES
anclado en L1 a la cobertura de varianza), con la misma recursión. (3) Se corrió la escalera V1
(GBM semanal), V2 (GBM mensual) y V4 (saltos de Merton, mensual), ambos lados (vendedor y
comprador), la frontera completa del ancla y 10 semillas, con evaluación fuera de muestra en
caminos nuevos.

**Decisiones tomadas.** La cobertura de varianza "de la mesa" es la LRM (recomendación aceptada).
Modelo de varianza: regress-later, base de bisagras de 16 nodos, nodos mixtos (mitad P, mitad
martingala).

**Hallazgos principales** — ver §6. Los tres generadores completos (10, 10 y 10 semillas).

1. **Compuerta de varianza.** Error del precio de varianza frente a la LRM discreta exacta (mediana): V2 0.015 %, V1 0.045 %, V4 0.202 %. Con saltos la compuerta es más débil (precio y cobertura en t = 0 algo sesgados; §6.1).
2. **Vendedor — frontera monótona en los tres generadores.** La cobertura ES baja el ES97.5 fuera de muestra y sube la std frente a la de varianza: V2 -6.4 % / +2.2 %, V4 -9.4 % / +7.2 % (10/10 semillas en cada signo). El ancla recorre la frontera sin puntos dominados; en V4, c = 0.5 logra -7.3 % de ES con +3.0 % de std.
3. **Comprador — la dominancia del ancla aparece solo en V2.** En V2 la cobertura ES casi no baja el ES (-1.2 %) y sube la std 12.1 %; las anclas c = 0.5 y 0.25 tienen menor ES y menor std que el ES puro. En V4 (cola pesada) y en V1 la frontera del comprador es monótona y el ES puro no está dominado (V4: ES -17.5 %, std +19.0 %). La dominancia es, por ahora, un fenómeno de cola delgada con rebalanceo grueso, no un resultado general.
4. **Precio (solo motivación):** el criterio mueve el precio solo vía (φ − φ_var)·E[ΔS̃] (identidad exacta, §2). Con saltos los precios ES encierran el de varianza (10/10 semillas; vendedor − comprador = 0.633); en GBM no (0/10), con diferencias de centésimas. El signo lo fija hacia dónde se desvía cada cobertura ES, que depende de la forma de la cola de ΔS (§6.3).
5. **Criterio KA:** asimetría del error local de la cobertura de varianza 3.06 (V2) y 6.75 (V4): no se activa.

**Qué revisar primero.** §6.2 (la frontera y el contraste V2/V4 del comprador), §6.4 (el precio por lado), §7 (lo que un backtest bajo
P puede y no puede validar) y §9 (decisiones abiertas).

## 1. Question and framing

A trading desk hedges an option to minimise the variance of its P&L; the risk function charges
capital on the expected shortfall of the same position. When the hedging error is elliptical the
two criteria pick the same hedge. For an option hedged in discrete time, or under jumps, the error
is skewed — the ½Γ(ΔS)² term — and they do not: the desk hedges with one criterion while risk
measures it with another.

The falsifiable question (charter §1) is how much of the flattening of the tail-optimal hedge
reported by Pochart & Bouchaud (2004) is economics and how much is underdetermination of the
shortfall objective away from the tail. The construction studied is the expected-shortfall hedge
with an L1 anchor to the minimum-variance hedge, which keeps the problem a linear programme and
traces a frontier between the two criteria. The price gap between criteria is motivation only
(charter §1, decided 2026-10-17); no claim is made about prices.

## 2. Setting and sign convention

Dates t_j = jΔt, j = 0..n, rate r, scenarios of S under the physical measure P. The seller of a
European call holds −C and φ units of S. Local discounted residual and loss at a node S:

- dW = C + φ·ΔS̃ − e^{−rΔt} C′, with ΔS̃ = e^{−rΔt} S′ − S and C′ = C_{t+Δt}(S′);
- loss L = ε·(−dW), ε = +1 for the seller and −1 for the buyer.

**Price condition.** E[dW | S] = 0 gives C = e^{−rΔt} E[C′|S] − φ E[ΔS̃|S]: the price follows from
the hedge, and the risk criterion acts on the hedge only. Expected shortfall is translation
invariant, so without this condition minimising it over the price would have no lower bound.

**Why the side matters.** Variance is symmetric in the sign of the P&L, so the variance hedge and
price are the same for buyer and seller. Expected shortfall is not: the hedge and the price depend
on the side.

**How a criterion moves the price.** Subtracting the price conditions of two criteria at the same
node gives the exact identity

C_t − C_t^var = e^{−rΔt} E[C′ − C′^var | S] − (φ − φ_var)·E[ΔS̃ | S].

The criterion reaches the price only through the hedge gap times the expected discounted gain of
the stock, which is of order (μ − r)Δt. With μ = r the price is the same under every criterion and
every side (up to estimation noise in the drift); with μ > r a criterion that hedges less than the
variance hedge charges more. Whether the seller's and buyer's ES prices bracket the variance price
is therefore not a property of ES: it depends on which way each side's ES hedge deviates, which
depends on the shape of the tail of ΔS (§6.4).

## 3. Method

### 3.1 Per-node, regress-later recursion

Backward from C_T = (S_T − K)⁺. At each date:

1. **One-step law**, estimated from the P-paths: α = ln(S′/S)/Δt = m(S) + s(S)Z, with Z the
   pooled standardised residuals, compressed to M equally weighted quantiles and moment-matched.
2. **Nodes** where C_t is computed: half P-paths, half *martingale nodes* (paths from the
   estimated law with the drift replaced by a martingale drift).
3. **Per-node solve** on the M successors S′_k = S·exp((m + s z_k)Δt), with C′_k from the fitted
   C_{t+Δt}:
   - case 1 (variance): φ = Cov(C′, S′)/Var(S′);
   - case 2 (ES): φ = argmin ES_α of L(φ);
   - case 3 (anchored ES): φ = argmin ES_α(L(φ)) + c·sd(ΔS̃|S)·|φ − φ_var|.
4. **Fit** C_t and φ_t on the nodes with a hinge basis {1, S, (S − k_j)⁺} (16 equal-mass knots),
   so they can be evaluated off the nodes and on fresh paths.

The anchor weight is γ = c·sd(ΔS̃|S) with c dimensionless, so one grid serves all dates, step
sizes and generators. Loss L is affine in φ, so ES_α(L(φ)) is convex and piecewise linear, the
anchor is convex, and the per-node problem is a one-dimensional convex programme (solved exactly
up to 1e-8 by golden section; equivalent to the per-node LP). c = 0 is pure ES; above the
node-wise threshold c* = dist(0, ∂ES/∂φ at φ_var)/sd(ΔS̃) the L1 penalty is exact and φ = φ_var.
Node by node and with a common continuation, φ_anchor lies between φ_ES and φ_var (V0 tests).

This scheme is regress-later (Glasserman & Yu; Beutner, Pelsser & Schweizer): an implementation
choice, not a contribution. The ES here is the *conditional* ES at each node, not the ES of the
pooled cross-section (theory §8.1).

### 3.2 The variance model, and how it was calibrated

Calibrated on GBM against the exact discrete-time LRM (grid solver), not Black–Scholes: in
discrete time the minimal martingale measure is not risk-neutral, and with μ ≠ r the LRM price
differs from Black–Scholes by O(Δt). With μ = r the method recovers Black–Scholes and its
out-of-sample hedged P&L matches the Black–Scholes-delta hedge, falling like n^{−1/2}.

The decisive design choice was the evaluation nodes. P-nodes leave the region the minimal
martingale measure weights uncovered; martingale nodes leave the region the hedge is used in. Half
and half is calibrated at every Sharpe ratio tested (up to 2.5): out-of-sample local variance
within 1.0014 × the exact LRM lower bound, against
19.4 × with P-nodes at Sharpe 2.5.

![Variance model on the calibration design (GBM, n = 25, not the V1 ladder generator): out-of-sample local variance relative to the exact LRM, by node design (5 seeds). Source: notebooks/scratch_mixed_nodes.csv.](figures/f0_variance_nodes.png)

*Variance model on the calibration design (GBM, n = 25, not the V1 ladder generator): out-of-sample local variance relative to the exact LRM, by node design (5 seeds). Source: notebooks/scratch_mixed_nodes.csv.*

The 2015 draft's formulation (regress-now on the paths, Black–Scholes terms plus 19 weighted
monomials) was ported to Python and replicated; its basis has condition number about 1e18 and its
hedge degrades with finer rebalancing (diagnostics in `notebooks/LOG.md`, 2026-10-23).

## 4. Calibration metrics and what a P-backtest can validate

- *Against the truth* (synthetic only): local residuals with the true continuation value; the
  exact LRM is a lower bound date by date.
- *Without truth* (any data): the LRM moment conditions E[e|S] = 0 and E[e·ΔS̃|S] = 0, tested out of
  sample by S-bins.
- The terminal P&L variance is not a calibration metric for the LRM: when μ ≠ r the global
  mean–variance hedge has lower terminal variance.

A model fitted on P-nodes at Sharpe 2.5 *passes* the moment tests (RMS t 1.24 and
1.01) while its price is -18.1 % off the exact LRM: a
P-measure backtest cannot see hedge errors where P rarely goes, which is where the minimal
martingale measure places the price. On historical data the hedge can be validated; the
minimum-variance price cannot.

## 5. Experiments

| Generator | Law of log-returns | Rebalancing dates n | Role |
|---|---|---|---|
| V1 | GBM, σ = 0.20 | 52 | finer rebalancing: smaller hedging error in level |
| V2 | GBM, σ = 0.20 | 12 | discrete-hedging skew only (½Γ(ΔS)²) |
| V4 | Merton: σ = 0.15, λ = 1.0, μ_J = -0.08, σ_J = 0.12 | 12 | down-jumps: heavy left tail of ΔS |

All three generators have total volatility near 0.20 and drift μ = 0.10 (r = 0.05). Train: 15,000
P-paths (law), 4,000 mixed nodes, M = 400 innovation nodes, α = 0.975 (so 10 innovation nodes in
the per-node tail). Out of sample: 20,000 fresh paths per seed; terminal P&L of each side with its
own price and hedge. Anchor grid c ∈ {0.25, 0.5, 1, 2, 3}. Seeds: 10 per generator by design; each table states how many had finished when the draft was rendered.

## 6. Results

### 6.1 Variance gate on each generator

| Generator | n | Variance price, median [IQR] | Exact discrete LRM | Error (%) | Hedge at t=0 | Exact hedge |
|---|---|---|---|---|---|---|
| V1 GBM, weekly | 52 | 10.447 [10.445, 10.450] | 10.443 | 0.045 [0.028, 0.071] | 0.6393 [0.6391, 0.6395] | 0.6394 |
| V2 GBM, monthly | 12 | 10.418 [10.410, 10.421] | 10.416 | 0.015 [-0.057, 0.052] | 0.6480 [0.6473, 0.6486] | 0.6480 |
| V4 Merton jumps, monthly | 12 | 10.912 [10.894, 10.939] | 10.890 | 0.202 [0.033, 0.443] | 0.6105 [0.6091, 0.6109] | 0.6065 |


The variance hedge is the baseline both other cases are measured against, so it is checked first on each generator against the exact discrete-time LRM computed on a grid from the true law. Under GBM it passes: median price error 0.015 % on V2 and 0.045 % on V1, hedge at t = 0 equal to the exact one to about four decimals. Under Merton jumps it is weaker: 0.202 % with a wider IQR, and the t = 0 hedge is above the exact one (table). The basis and node design were calibrated on GBM; with jumps the one-step law has a heavy left tail that 400 equally weighted innovation nodes and a 16-knot hinge basis resolve less well. The V4 ES/variance gaps below are an order of magnitude larger than this bias, but the V4 gate should be tightened (more innovation nodes, more knots) before any V4 number is used outside this draft.

### 6.2 The frontier

![Out-of-sample std of the terminal P&L against out-of-sample ES97.5 of the loss, one marker per case along the anchor path (median and IQR over seeds). Left: seller; right: buyer.](figures/f1_frontier.png)

*Out-of-sample std of the terminal P&L against out-of-sample ES97.5 of the loss, one marker per case along the anchor path (median and IQR over seeds). Left: seller; right: buyer.*

![The same frontier paired by seed and expressed relative to the variance hedge, which removes the seed-to-seed level noise.](figures/f1b_frontier_paired.png)

*The same frontier paired by seed and expressed relative to the variance hedge, which removes the seed-to-seed level noise.*

**Seller.** The ES hedge lowers out-of-sample ES97.5 and raises the P&L std relative to the variance hedge on every generator: V2 -6.4 % and +2.2 %, V4 -9.4 % and +7.2 %, V1 -3.7 % and +1.4 %; on V2 and V4 in 10 of 10 seeds for each sign. The anchor path is monotone in both coordinates and nothing on it is dominated. Most of the tail reduction comes early on the path: on V4, c = 0.5 gives -7.3 % of ES for +3.0 % of std; on V2, c = 0.5 gives -4.3 % for +1.3 %. At c = 3 every node is pinned to the variance hedge, so c = 3 reproduces the variance row.

**Buyer.** On V2 the long-gamma side has a thin loss tail. The pure ES hedge buys little (-1.17 % of ES) at a large cost in std (+12.1 %), and the anchored hedges with c = 0.5 and c = 0.25 have *both* lower ES and lower std than pure ES (c = 0.25: ES -0.34 %, std -5.2 % relative to ES). On V2, pure ES is dominated out of sample. This is consistent with the charter's underdetermination mechanism — the per-node ES objective is piecewise linear and can be nearly flat over a range of φ, the optimiser returns an arbitrary point in that range, and the anchor selects the point closest to the variance hedge — but flatness has not been measured directly.

The dominance does **not** carry over. On V4 the buyer's loss tail is heavy (crashes cost the long-delta buyer), the pure ES hedge cuts ES by -17.5 % for +19.0 % of std, and the anchor path is again a monotone frontier with pure ES at the low-ES end. V1 is also monotone for both sides (buyer: ES -3.7 %, std +3.9 %). Weekly rebalancing does not make the criteria coincide: the hedging error is smaller in level, but its shape — the skewness that separates variance from ES — is about the same (§6.5), so the relative trade-off persists. What V2 shows is a specific regime — thin tail, coarse rebalancing — in which part of the ES hedge is noise.


**V1 GBM, weekly — seller** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.447 [10.445, 10.450] | 0.6393 [0.6391, 0.6395] | 0.887 [0.885, 0.893] | 2.488 [2.471, 2.509] | 0.005 [-0.000, 0.012] |
| anchor c=3.0 | 10.447 [10.445, 10.450] | 0.6393 [0.6391, 0.6395] | 0.887 [0.885, 0.893] | 2.488 [2.471, 2.509] | 0.005 [-0.000, 0.012] |
| anchor c=2.0 | 10.447 [10.445, 10.450] | 0.6394 [0.6391, 0.6395] | 0.888 [0.886, 0.893] | 2.479 [2.462, 2.501] | 0.005 [0.000, 0.012] |
| anchor c=1.0 | 10.447 [10.445, 10.450] | 0.6395 [0.6392, 0.6396] | 0.890 [0.888, 0.894] | 2.462 [2.445, 2.483] | 0.005 [-0.000, 0.011] |
| anchor c=0.5 | 10.445 [10.444, 10.448] | 0.6397 [0.6394, 0.6399] | 0.893 [0.891, 0.897] | 2.433 [2.419, 2.454] | 0.004 [-0.000, 0.010] |
| anchor c=0.25 | 10.448 [10.447, 10.451] | 0.6398 [0.6395, 0.6400] | 0.895 [0.894, 0.899] | 2.410 [2.398, 2.431] | 0.004 [-0.000, 0.010] |
| es | 10.440 [10.439, 10.443] | 0.6415 [0.6408, 0.6421] | 0.899 [0.898, 0.903] | 2.395 [2.385, 2.414] | 0.004 [-0.000, 0.010] |

**V1 GBM, weekly — buyer** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.447 [10.445, 10.450] | 0.6393 [0.6391, 0.6395] | 0.887 [0.885, 0.893] | 2.250 [2.221, 2.259] | -0.005 [-0.012, 0.000] |
| anchor c=3.0 | 10.447 [10.445, 10.450] | 0.6393 [0.6391, 0.6395] | 0.887 [0.885, 0.893] | 2.250 [2.221, 2.259] | -0.005 [-0.012, 0.000] |
| anchor c=2.0 | 10.447 [10.446, 10.450] | 0.6393 [0.6391, 0.6395] | 0.887 [0.885, 0.893] | 2.250 [2.221, 2.259] | -0.005 [-0.012, 0.000] |
| anchor c=1.0 | 10.448 [10.446, 10.450] | 0.6393 [0.6390, 0.6394] | 0.889 [0.885, 0.895] | 2.243 [2.217, 2.248] | -0.005 [-0.013, 0.000] |
| anchor c=0.5 | 10.448 [10.446, 10.451] | 0.6390 [0.6388, 0.6392] | 0.899 [0.892, 0.904] | 2.225 [2.205, 2.234] | -0.006 [-0.013, 0.001] |
| anchor c=0.25 | 10.448 [10.446, 10.451] | 0.6388 [0.6385, 0.6389] | 0.909 [0.903, 0.915] | 2.194 [2.172, 2.208] | -0.007 [-0.014, 0.002] |
| es | 10.448 [10.446, 10.451] | 0.6368 [0.6362, 0.6379] | 0.922 [0.916, 0.929] | 2.162 [2.140, 2.182] | -0.007 [-0.014, 0.002] |


**V2 GBM, monthly — seller** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.418 [10.410, 10.421] | 0.6480 [0.6473, 0.6486] | 1.792 [1.782, 1.803] | 5.172 [5.160, 5.198] | 0.003 [-0.001, 0.006] |
| anchor c=3.0 | 10.418 [10.410, 10.421] | 0.6480 [0.6473, 0.6486] | 1.792 [1.782, 1.803] | 5.172 [5.160, 5.198] | 0.003 [-0.001, 0.006] |
| anchor c=2.0 | 10.417 [10.410, 10.422] | 0.6481 [0.6473, 0.6487] | 1.794 [1.785, 1.804] | 5.137 [5.121, 5.171] | 0.003 [-0.000, 0.006] |
| anchor c=1.0 | 10.415 [10.407, 10.418] | 0.6487 [0.6479, 0.6492] | 1.804 [1.796, 1.812] | 5.037 [5.019, 5.069] | 0.003 [0.001, 0.007] |
| anchor c=0.5 | 10.413 [10.407, 10.417] | 0.6494 [0.6486, 0.6499] | 1.813 [1.805, 1.821] | 4.960 [4.936, 4.998] | 0.003 [0.001, 0.007] |
| anchor c=0.25 | 10.424 [10.420, 10.428] | 0.6496 [0.6489, 0.6504] | 1.819 [1.812, 1.829] | 4.899 [4.868, 4.933] | 0.003 [0.002, 0.007] |
| es | 10.408 [10.405, 10.414] | 0.6513 [0.6506, 0.6532] | 1.830 [1.823, 1.838] | 4.860 [4.826, 4.895] | 0.002 [0.001, 0.007] |

**V2 GBM, monthly — buyer** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.418 [10.410, 10.421] | 0.6480 [0.6473, 0.6486] | 1.792 [1.782, 1.803] | 4.108 [4.101, 4.136] | -0.003 [-0.006, 0.001] |
| anchor c=3.0 | 10.418 [10.410, 10.421] | 0.6480 [0.6473, 0.6486] | 1.792 [1.782, 1.803] | 4.108 [4.101, 4.136] | -0.003 [-0.006, 0.001] |
| anchor c=2.0 | 10.418 [10.410, 10.422] | 0.6480 [0.6473, 0.6486] | 1.792 [1.782, 1.803] | 4.108 [4.102, 4.136] | -0.003 [-0.006, 0.001] |
| anchor c=1.0 | 10.417 [10.410, 10.422] | 0.6478 [0.6471, 0.6484] | 1.801 [1.790, 1.814] | 4.094 [4.083, 4.120] | -0.002 [-0.007, 0.001] |
| anchor c=0.5 | 10.418 [10.411, 10.422] | 0.6474 [0.6467, 0.6480] | 1.844 [1.832, 1.855] | 4.068 [4.054, 4.078] | -0.000 [-0.005, 0.004] |
| anchor c=0.25 | 10.418 [10.411, 10.422] | 0.6466 [0.6458, 0.6472] | 1.900 [1.895, 1.906] | 4.056 [4.047, 4.085] | -0.001 [-0.007, 0.005] |
| es | 10.421 [10.413, 10.424] | 0.6419 [0.6391, 0.6433] | 2.007 [2.001, 2.009] | 4.077 [4.044, 4.087] | -0.002 [-0.009, 0.007] |


**V4 Merton jumps, monthly — seller** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.912 [10.894, 10.939] | 0.6105 [0.6091, 0.6109] | 3.148 [3.124, 3.152] | 10.944 [10.868, 11.088] | 0.030 [0.010, 0.054] |
| anchor c=3.0 | 10.912 [10.894, 10.939] | 0.6105 [0.6091, 0.6109] | 3.148 [3.124, 3.152] | 10.944 [10.868, 11.088] | 0.030 [0.010, 0.054] |
| anchor c=2.0 | 10.916 [10.897, 10.942] | 0.6105 [0.6091, 0.6109] | 3.148 [3.125, 3.152] | 10.894 [10.814, 11.005] | 0.030 [0.008, 0.054] |
| anchor c=1.0 | 11.000 [10.973, 11.018] | 0.5863 [0.5808, 0.5925] | 3.164 [3.155, 3.178] | 10.487 [10.376, 10.627] | 0.034 [0.008, 0.052] |
| anchor c=0.5 | 11.093 [11.061, 11.109] | 0.5683 [0.5603, 0.5718] | 3.237 [3.227, 3.254] | 10.135 [10.099, 10.272] | 0.038 [0.008, 0.051] |
| anchor c=0.25 | 11.122 [11.083, 11.145] | 0.5687 [0.5594, 0.5725] | 3.290 [3.261, 3.320] | 10.098 [9.984, 10.196] | 0.035 [0.007, 0.049] |
| es | 11.190 [11.161, 11.210] | 0.5502 [0.5440, 0.5524] | 3.376 [3.358, 3.393] | 9.933 [9.842, 9.980] | 0.041 [0.010, 0.051] |

**V4 Merton jumps, monthly — buyer** (out of sample, 10 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.912 [10.894, 10.939] | 0.6105 [0.6091, 0.6109] | 3.148 [3.124, 3.152] | 5.674 [5.641, 5.726] | -0.030 [-0.054, -0.010] |
| anchor c=3.0 | 10.912 [10.894, 10.938] | 0.6104 [0.6091, 0.6109] | 3.148 [3.124, 3.152] | 5.674 [5.641, 5.726] | -0.030 [-0.054, -0.010] |
| anchor c=2.0 | 10.908 [10.888, 10.933] | 0.6102 [0.6089, 0.6106] | 3.154 [3.127, 3.157] | 5.672 [5.638, 5.723] | -0.030 [-0.054, -0.008] |
| anchor c=1.0 | 10.870 [10.853, 10.895] | 0.6086 [0.6073, 0.6092] | 3.211 [3.177, 3.219] | 5.591 [5.554, 5.642] | -0.028 [-0.046, -0.004] |
| anchor c=0.5 | 10.776 [10.759, 10.795] | 0.6101 [0.6067, 0.6153] | 3.337 [3.307, 3.351] | 5.140 [5.113, 5.178] | -0.025 [-0.044, -0.004] |
| anchor c=0.25 | 10.673 [10.656, 10.689] | 0.6414 [0.6395, 0.6441] | 3.504 [3.480, 3.528] | 4.824 [4.788, 4.869] | -0.020 [-0.043, -0.007] |
| es | 10.562 [10.547, 10.574] | 0.6733 [0.6707, 0.6753] | 3.740 [3.707, 3.768] | 4.702 [4.654, 4.750] | -0.016 [-0.044, -0.011] |


### 6.3 Hedge profiles

![Hedge gap to the variance hedge at mid-life, φ − φ_var, as a function of S (paired by seed, median), for the ES hedge and three anchor weights.](figures/f2_delta_profiles.png)

*Hedge gap to the variance hedge at mid-life, φ − φ_var, as a function of S (paired by seed, median), for the ES hedge and three anchor weights.*

Under GBM the seller's ES hedge differs from the variance hedge in opposite directions on the two sides of the strike: it hedges **less** in the money and **more** out of the money (figure above); the buyer's ES hedge is the mirror image. A node-level diagnostic on V2 (3 seeds, all dates, `notebooks/scratch_anchor_moneyness_V2.csv`) gives, for the seller, a median gap φ_ES − φ_var of -0.0063 in the money and +0.0139 out of the money, and a median exact-penalty threshold c* of 0.72 in the money against 0.58 out of the money. As c rises from 0 the anchor therefore removes the out-of-the-money deviations first: at c = 0.25 the out-of-the-money gap falls to +0.0056 while the in-the-money gap is unchanged (-0.0064). This is why the t = 0 hedge moves monotonically along the path while the price does not (§6.4). For the buyer c* is small on both sides (0.15 and 0.14), consistent with a nearly flat ES objective around the variance hedge.

With jumps the picture is simpler. On V4 the seller's ES hedge is below the variance hedge on both sides of the strike (-0.0573 in the money, -0.0471 out of the money; `notebooks/scratch_anchor_moneyness_V4.csv`, 3 seeds) — the seller's tail is the crash, where a long stock position loses — and the buyer's is above on both sides (+0.0870, +0.0383). One sign means the hedge and the price move monotonically along the anchor path. The thresholds c* are larger (1.28 and 1.25 for the seller), so the grid up to c = 3 spans the whole frontier.

### 6.4 Prices by side (motivation only)

| Generator | Variance price | ES price, seller | ES price, buyer | Seller − buyer | Variance price between buyer and seller ES prices (seeds) |
|---|---|---|---|---|---|
| V1 GBM, weekly | 10.447 [10.445, 10.450] | 10.440 [10.439, 10.443] | 10.448 [10.446, 10.451] | -0.008 [-0.009, -0.008] | 0/10 |
| V2 GBM, monthly | 10.418 [10.410, 10.421] | 10.408 [10.405, 10.414] | 10.421 [10.413, 10.424] | -0.009 [-0.014, -0.006] | 0/10 |
| V4 Merton jumps, monthly | 10.912 [10.894, 10.939] | 11.190 [11.161, 11.210] | 10.562 [10.547, 10.574] | 0.633 [0.626, 0.642] | 10/10 |


![Price at t = 0 along the anchor path for each side.](figures/f3_price_by_side.png)

*Price at t = 0 along the anchor path for each side.*

Price is motivation only; everything here follows from the identity of §2. **With jumps** the two ES prices bracket the variance price in 10/10 seeds (seller − buyer = 0.633; the seller's ES price is 2.53 % above the variance price and the buyer's 3.30 % below): the seller hedges less (t = 0 gap -0.0621) and, with μ > r, a smaller hedge means a higher price. **Under GBM** they do not bracket (0/10 seeds; seller − buyer = -0.009): lognormal increments are right-skewed, the seller's tail is the up-move, the seller's ES hedge is slightly larger at t = 0 (+0.0037) and the price slightly lower; along the anchor path the GBM price is not monotone in c, because the hedge gap changes sign with moneyness (§6.3). A "tail premium" read off ES prices therefore depends on the shape of the tail of ΔS and on μ − r, not on ES alone — which supports keeping the price as motivation and not as a result.

### 6.5 Kill criterion KA and the exact-penalty threshold

| Generator | Skewness of the local variance-hedge loss | Excess kurtosis | c* median (ES case, seller) | c* median (buyer) |
|---|---|---|---|---|
| V1 GBM, weekly | 3.40 [3.37, 3.43] | 20.96 [20.61, 21.56] | 0.35 | 0.24 |
| V2 GBM, monthly | 3.06 [3.04, 3.09] | 16.10 [15.66, 16.34] | 0.62 | 0.13 |
| V4 Merton jumps, monthly | 6.75 [6.67, 6.81] | 78.61 [75.02, 80.36] | 1.29 | 0.72 |


Kill criterion KA asks whether the local hedging error of the variance hedge is close enough to elliptical that variance and ES must coincide. It is not on any generator: median skewness of the local loss 3.40 (V1), 3.06 (V2), 6.75 (V4). The median node-wise threshold c* rises with the tail: for the seller 0.62 on V2 and 1.29 on V4; for the buyer 0.13 and 0.72. Above roughly these values of c most nodes are pinned to the variance hedge, which matches where each frontier flattens.

## 7. Reading the results

Three readings, all provisional (exploratory, no registered hypothesis).

1. **The desk/risk disagreement is real and the anchor is a usable dial.** For the short-gamma seller, on every generator, the ES hedge buys tail reduction with variance out of sample and the anchor traces a monotone frontier between the two; much of the tail reduction is obtained at small anchor weights with a fraction of the variance cost. This is the talk's main figure.
2. **Part of the ES hedge can be noise, but only in a thin-tail regime.** On V2 the buyer's pure ES hedge is dominated by anchored hedges — the underdetermination mechanism of the charter, visible without changing the objective. On V4 and V1 it is not. The honest statement is conditional: when the loss tail is thin relative to the per-node sample (α = 0.975 with 10 tail nodes), the anchor removes noise; when the tail is heavy, ES is informative and the anchor only trades it off.
3. **Price gaps between criteria have no fixed sign.** They follow the direction of each side's ES hedge deviation, set by the tail of ΔS; the bracket is a jump-model property, not an ES property.

## 8. Caveats

- Exploratory: no hypothesis is registered; the γ path is reported in full and no operating point
  is selected. Tonight's specifications are logged; the design of the evaluation nodes and the
  basis were chosen on the GBM calibration design (n = 25) and are frozen for V1, V2 and V4.
- Estimated law in S only. Valid for V1, V2 and V4 (i.i.d. log-returns); V3 (Heston) needs the
  variance state and is **not run**.
- The per-node ES uses 10 innovation nodes in the tail at α = 0.975; its noise is part of what
  the anchor is meant to control.
- Local criterion, terminal evaluation: hedges are chosen date by date and evaluated on the
  terminal P&L (desk and risk view); the sum of local ES is not the ES of the terminal P&L.
- Student-t log-returns are excluded on purpose: exp(cT) has no finite mean, so neither the
  minimum-variance hedge nor the ES of a stock-hedged P&L exists. The 2015 Example 4.1 uses them.
- Pochart & Bouchaud's own configuration (fixed threshold Δ₀, 20-function adaptive basis) is not
  yet replicated; nothing here is attributed to the anchor against their method.

## 9. Open decisions for the Lead

1. **What to pre-register, if anything.** The buyer-dominance result is V2-only and was found in exploration. A HARKing-safe candidate is a *conditional* H1: anchored ES dominates pure ES out of sample when the per-node loss tail is thin (stated through a measurable statistic, e.g. c* below a threshold), tested on a fresh design (new strike or maturity, new seeds) that has not been looked at. The seller frontier is descriptive and needs no hypothesis.
2. **Tighten the V4 variance gate** (more innovation nodes and knots) before any jump number leaves the notebooks.
3. **Talk framing:** seller frontier (desk vs risk) as the main figure; the buyer contrast V2 vs V4 as the second (where ES is noise and where it is not).
4. **V3 (Heston):** requires the law conditional on (S, v); not started.
5. **Pochart–Bouchaud replication** (fixed threshold, adaptive basis) before any claim against their method.
6. **Zubelli's co-author status** in the charter and the abstract (pending since 2026-10-17).

## 10. Disclosure

Specification rows in the exploration log at the time of writing: 19
(each row may cover several configurations). Test-set evaluations: 0
— no held-out test set has been defined; all evaluations are on fresh simulated paths.
