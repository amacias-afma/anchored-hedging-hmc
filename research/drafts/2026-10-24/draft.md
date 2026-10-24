# Desk variance, risk shortfall: one hedge between them — exploratory draft

**Status: exploratory working draft, 24 October 2026. Not pre-registered. Nothing here is a
result of the paper.** Every number is read from the CSV files produced by the scripts named in
each section (`notebooks/`); none is typed by hand. Repository `amacias-afma/anchored-hedging-hmc`,
commit `cb65b06`. Authors: Álvaro F. Macías Araya and Jorge P. Zubelli (AFMA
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

**Hallazgos principales** — ver §6. (Borrador con V2 completo — 10 semillas —; V1 y V4 se agregan cuando terminen.)

1. **Compuerta de varianza.** En V2 el precio de varianza queda a 0.015 % de la LRM discreta exacta (mediana), con la cobertura en t = 0 igual a la exacta a 4 decimales.
2. **Vendedor (V2):** la cobertura ES baja el ES97.5 fuera de muestra en -6.4 % y sube la desviación estándar en 2.2 % frente a la de varianza (10/10 semillas). El ancla traza una frontera monótona entre ambos extremos: con c = 0.5, ES -4.3 % y std +1.3 %.
3. **Comprador (V2):** la cobertura ES casi no baja el ES (-1.2 %) y sube la std en 12.1 %. Las anclas c = 0.5 y c = 0.25 **dominan** al ES puro: menor ES (-0.34 % con c = 0.25) y menor std (-5.2 %). Es la primera señal directa de la pregunta del charter: con cola delgada, parte de lo que hace la cobertura ES es ruido de un objetivo subdeterminado, y el ancla lo elimina sin perder cola.
4. **Precio (solo motivación):** el criterio mueve el precio solo vía (φ − φ_var)·E[ΔS̃], de orden (μ − r)Δt (identidad exacta, §2). En GBM los precios ES de vendedor y comprador **no** encierran el de varianza (0/10 semillas) y el precio no es monótono a lo largo del ancla; el diagnóstico por moneyness (§6.3) lo explica.
5. **Criterio KA:** asimetría del error local de la cobertura de varianza 3.06 en V2: lejos de elíptico; el criterio de muerte no se activa.

**Qué revisar primero.** §6.2 (la frontera), §6.3 (el precio por lado), §7 (lo que un backtest bajo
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

![Variance model on V1 (GBM, n = 25): out-of-sample local variance relative to the exact LRM, by node design (5 seeds). Source: notebooks/scratch_mixed_nodes.csv.](figures/f0_variance_nodes.png)

*Variance model on V1 (GBM, n = 25): out-of-sample local variance relative to the exact LRM, by node design (5 seeds). Source: notebooks/scratch_mixed_nodes.csv.*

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
| V1 | GBM, σ = 0.20 | 52 | gate: small discrete-hedging error, criteria should barely separate |
| V2 | GBM, σ = 0.20 | 12 | discrete-hedging skew only (½Γ(ΔS)²) |
| V4 | Merton: σ = (pending), λ = (pending), μ_J = (pending), σ_J = (pending) | (pending) | down-jumps: heavy left tail of ΔS |

All three generators have total volatility near 0.20 and drift μ = 0.10 (r = 0.05). Train: 15,000
P-paths (law), 4,000 mixed nodes, M = 400 innovation nodes, α = 0.975 (so 10 innovation nodes in
the per-node tail). Out of sample: 20,000 fresh paths per seed; terminal P&L of each side with its
own price and hedge. Anchor grid c ∈ {0.25, 0.5, 1, 2, 3}. Seeds: 10 per generator by design; each table states how many had finished when the draft was rendered.

## 6. Results

### 6.1 Variance gate on each generator

| Generator | n | Variance price, median [IQR] | Exact discrete LRM | Error (%) | Hedge at t=0 | Exact hedge |
|---|---|---|---|---|---|---|
| V1 GBM, weekly | 52 | 10.451 [10.451, 10.451] | 10.443 | 0.083 [0.083, 0.083] | 0.6394 [0.6394, 0.6394] | 0.6394 |
| V2 GBM, monthly | 12 | 10.418 [10.410, 10.421] | 10.416 | 0.015 [-0.057, 0.052] | 0.6480 [0.6473, 0.6486] | 0.6480 |


The variance hedge is the baseline both other cases are measured against, so it is checked first on each generator against the exact discrete-time LRM computed on a grid from the true law. On V2 the median price error is 0.015 % and the hedge at t = 0 agrees with the exact one to four decimals; the IQR of the price across seeds brackets the exact value. The V1 row is a single seed so far and is read as a check, not a distribution.

### 6.2 The frontier

![Out-of-sample std of the terminal P&L against out-of-sample ES97.5 of the loss, one marker per case along the anchor path (median and IQR over seeds). Left: seller; right: buyer.](figures/f1_frontier.png)

*Out-of-sample std of the terminal P&L against out-of-sample ES97.5 of the loss, one marker per case along the anchor path (median and IQR over seeds). Left: seller; right: buyer.*

![The same frontier paired by seed and expressed relative to the variance hedge, which removes the seed-to-seed level noise.](figures/f1b_frontier_paired.png)

*The same frontier paired by seed and expressed relative to the variance hedge, which removes the seed-to-seed level noise.*

**Seller, V2.** The ES hedge lowers out-of-sample ES97.5 by -6.4 % and raises the P&L std by 2.2 % relative to the variance hedge, in 10 of 10 seeds for each sign. The anchor path is monotone in both coordinates: c = 2 already moves ES by -0.68 % for a std change of 0.10 %, and c = 0.25 reaches -5.4 %. At c = 3 every node is snapped to the variance hedge (c above every node's threshold c*), so c = 3 reproduces the variance row exactly.

**Buyer, V2.** The long-gamma side has a thin loss tail. The pure ES hedge buys little (-1.17 % of ES) at a large cost in std (+12.1 %). The anchored hedges with c = 0.5 and c = 0.25 have *both* lower ES and lower std than pure ES (c = 0.25: ES -0.34 %, std -5.2 % relative to ES). Pure ES is dominated out of sample: the part of the ES hedge that the anchor removes does not improve the tail it targets. This is consistent with the charter's underdetermination mechanism: the per-node ES objective is piecewise linear and can be flat over a range of φ; the optimiser then returns an arbitrary point in that range, and the anchor selects the point closest to the variance hedge. Flatness has not been measured directly yet.


**V1 GBM, weekly — seller** (out of sample, 1 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.885 [0.885, 0.885] | 2.490 [2.490, 2.490] | 0.018 [0.018, 0.018] |
| anchor c=3.0 | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.885 [0.885, 0.885] | 2.490 [2.490, 2.490] | 0.018 [0.018, 0.018] |
| anchor c=2.0 | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.886 [0.886, 0.886] | 2.482 [2.482, 2.482] | 0.018 [0.018, 0.018] |
| anchor c=1.0 | 10.451 [10.451, 10.451] | 0.6395 [0.6395, 0.6395] | 0.888 [0.888, 0.888] | 2.467 [2.467, 2.467] | 0.018 [0.018, 0.018] |
| anchor c=0.5 | 10.449 [10.449, 10.449] | 0.6397 [0.6397, 0.6397] | 0.891 [0.891, 0.891] | 2.436 [2.436, 2.436] | 0.018 [0.018, 0.018] |
| anchor c=0.25 | 10.452 [10.452, 10.452] | 0.6398 [0.6398, 0.6398] | 0.894 [0.894, 0.894] | 2.418 [2.418, 2.418] | 0.018 [0.018, 0.018] |
| es | 10.443 [10.443, 10.443] | 0.6417 [0.6417, 0.6417] | 0.898 [0.898, 0.898] | 2.397 [2.397, 2.397] | 0.018 [0.018, 0.018] |

**V1 GBM, weekly — buyer** (out of sample, 1 seeds, median [IQR])

| Case | Price | Hedge t=0 | P&L std | ES97.5 of loss | Mean P&L |
|---|---|---|---|---|---|
| var | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.885 [0.885, 0.885] | 2.240 [2.240, 2.240] | -0.018 [-0.018, -0.018] |
| anchor c=3.0 | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.885 [0.885, 0.885] | 2.240 [2.240, 2.240] | -0.018 [-0.018, -0.018] |
| anchor c=2.0 | 10.451 [10.451, 10.451] | 0.6394 [0.6394, 0.6394] | 0.885 [0.885, 0.885] | 2.240 [2.240, 2.240] | -0.018 [-0.018, -0.018] |
| anchor c=1.0 | 10.452 [10.452, 10.452] | 0.6393 [0.6393, 0.6393] | 0.887 [0.887, 0.887] | 2.232 [2.232, 2.232] | -0.017 [-0.017, -0.017] |
| anchor c=0.5 | 10.452 [10.452, 10.452] | 0.6391 [0.6391, 0.6391] | 0.895 [0.895, 0.895] | 2.214 [2.214, 2.214] | -0.017 [-0.017, -0.017] |
| anchor c=0.25 | 10.452 [10.452, 10.452] | 0.6388 [0.6388, 0.6388] | 0.906 [0.906, 0.906] | 2.185 [2.185, 2.185] | -0.017 [-0.017, -0.017] |
| es | 10.452 [10.452, 10.452] | 0.6361 [0.6361, 0.6361] | 0.920 [0.920, 0.920] | 2.156 [2.156, 2.156] | -0.017 [-0.017, -0.017] |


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

*Table t2_ladder_V4: pending (generator still running).*


### 6.3 Hedge profiles

![Hedge gap to the variance hedge at mid-life, φ − φ_var, as a function of S (paired by seed, median), for the ES hedge and three anchor weights.](figures/f2_delta_profiles.png)

*Hedge gap to the variance hedge at mid-life, φ − φ_var, as a function of S (paired by seed, median), for the ES hedge and three anchor weights.*

Under GBM the seller's ES hedge differs from the variance hedge in opposite directions on the two sides of the strike: it hedges **less** in the money and **more** out of the money (figure above), and the buyer's ES hedge is the mirror image. If the node-wise exact-penalty threshold c* is smaller out of the money (being checked in `notebooks/scratch_anchor_moneyness_V2.csv`), then as c rises from 0 the anchor first removes the out-of-the-money deviations and keeps the in-the-money ones. This is why the t = 0 hedge moves monotonically along the path while the price does not (§6.4).

### 6.4 Prices by side (motivation only)

| Generator | Variance price | ES price, seller | ES price, buyer | Seller − buyer | Variance price between buyer and seller ES prices (seeds) |
|---|---|---|---|---|---|
| V1 GBM, weekly | 10.451 [10.451, 10.451] | 10.443 [10.443, 10.443] | 10.452 [10.452, 10.452] | -0.009 [-0.009, -0.009] | 0/1 |
| V2 GBM, monthly | 10.418 [10.410, 10.421] | 10.408 [10.405, 10.414] | 10.421 [10.413, 10.424] | -0.009 [-0.014, -0.006] | 0/10 |


![Price at t = 0 along the anchor path for each side.](figures/f3_price_by_side.png)

*Price at t = 0 along the anchor path for each side.*

Price is motivation only. Two observations, both explained by the identity of §2. (i) Under GBM the seller's and buyer's ES prices do **not** bracket the variance price (0/10 seeds; seller − buyer = -0.009): lognormal increments are right-skewed, so the seller's tail is the up-move, the seller's ES hedge is slightly *larger* at t = 0 (+0.0037) and, with μ > r, a larger hedge means a lower price. (ii) Along the anchor path the price is not monotone in c, because the hedge gap changes sign with moneyness and the anchor removes the two signs at different c (§6.3). Neither is a defect of the method; both say that a "tail premium" read off ES prices depends on the shape of the tail of ΔS and on μ − r, not on ES alone. The sizes involved are hundredths of a currency unit on a price of about 10.

### 6.5 Kill criterion KA and the exact-penalty threshold

| Generator | Skewness of the local variance-hedge loss | Excess kurtosis | c* median (ES case, seller) | c* median (buyer) |
|---|---|---|---|---|
| V1 GBM, weekly | 3.44 [3.44, 3.44] | 21.90 [21.90, 21.90] | 0.27 | 0.24 |
| V2 GBM, monthly | 3.06 [3.04, 3.09] | 16.10 [15.66, 16.34] | 0.62 | 0.13 |


Kill criterion KA asks whether the local hedging error of the variance hedge is close enough to elliptical that variance and ES must coincide. It is not: the median skewness of the local loss is 3.06 on V2 (excess kurtosis 16.1). The median node-wise threshold c* is 0.62 for the seller and 0.13 for the buyer: above roughly these values of c most nodes are pinned to the variance hedge, which matches where the frontier flattens.

## 7. Reading the results

Three readings, all provisional (V4 pending, no registered hypothesis).

1. **The seller's ES hedge is a real, monotone trade-off.** Out of sample, each step along the anchor path buys tail reduction with variance; nothing is dominated. For the short-gamma side the desk/risk disagreement is genuine and the anchor gives risk a one-parameter dial.
2. **The buyer's ES hedge is partly noise.** With a thin loss tail the per-node ES objective is nearly flat; the ES optimum is underdetermined, and its out-of-sample cost in variance is not repaid in tail. A small anchor removes the noise and improves both coordinates. This is the mechanism the charter attributes the Pochart–Bouchaud flattening to; here it is visible without any change of objective.
3. **Price gaps between criteria are small and sign-ambiguous** under these generators, which supports keeping the price as motivation only.

## 8. Caveats

- Exploratory: no hypothesis is registered; the γ path is reported in full and no operating point
  is selected. Tonight's specifications are logged; the design of the evaluation nodes and the
  basis were chosen on V1 and are frozen for V2–V4.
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

1. **Whether to pre-register the buyer-dominance result** as hypothesis H1 (anchored ES dominates pure ES out of sample on the long-gamma side for c in a stated range), with the V1/V2/V4 design frozen as is. It was found in exploration, so registering it now and testing on a fresh generator (V3 Heston, or new seeds and a different strike) is the HARKing-safe route.
2. **Talk framing:** the seller frontier (desk vs risk) as the main figure, the buyer dominance as the second.
3. **V3 (Heston):** requires the law conditional on (S, v); not started.
4. **Pochart–Bouchaud replication** (fixed threshold, adaptive basis) before any claim against their method.
5. **Zubelli's co-author status** in the charter and the abstract (pending since 2026-10-17).

## 10. Disclosure

Specification rows in the exploration log at the time of writing: 14
(each row may cover several configurations). Test-set evaluations: 0
— no held-out test set has been defined; all evaluations are on fresh simulated paths.
