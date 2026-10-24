# Desk variance, risk shortfall: one hedge between them — exploratory draft

**Status: exploratory working draft, 24 October 2026. Not pre-registered. Nothing here is a
result of the paper.** Every number is read from the CSV files produced by the scripts named in
each section (`notebooks/`); none is typed by hand. Repository `amacias-afma/anchored-hedging-hmc`,
commit `{{n:disclosure.git_commit|s}}`. Authors: Álvaro F. Macías Araya and Jorge P. Zubelli (AFMA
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

**Hallazgos principales** — ver §6. Los tres generadores completos ({{n:n_seeds.V1|d}}, {{n:n_seeds.V2|d}} y {{n:n_seeds.V4|d}} semillas).

1. **Compuerta de varianza.** Error del precio de varianza frente a la LRM discreta exacta (mediana): V2 {{n:var_gate_err_pct.V2|.3f}} %, V1 {{n:var_gate_err_pct.V1|.3f}} %, V4 {{n:var_gate_err_pct.V4|.3f}} %. Con saltos la compuerta es más débil (precio y cobertura en t = 0 algo sesgados; §6.1).
2. **Vendedor — frontera monótona en los tres generadores.** La cobertura ES baja el ES97.5 fuera de muestra y sube la std frente a la de varianza: V2 {{n:es_minus_var.V2_seller.oos_es_pct|.1f}} % / +{{n:es_minus_var.V2_seller.oos_std_pct|.1f}} %, V4 {{n:es_minus_var.V4_seller.oos_es_pct|.1f}} % / +{{n:es_minus_var.V4_seller.oos_std_pct|.1f}} % (10/10 semillas en cada signo). El ancla recorre la frontera sin puntos dominados; en V4, c = 0.5 logra {{n:anchor_vs.V4_seller.anchor c=0.5.oos_es_pct_vs_var|.1f}} % de ES con +{{n:anchor_vs.V4_seller.anchor c=0.5.oos_std_pct_vs_var|.1f}} % de std.
3. **Comprador — la dominancia del ancla aparece solo en V2.** En V2 la cobertura ES casi no baja el ES ({{n:es_minus_var.V2_buyer.oos_es_pct|.1f}} %) y sube la std {{n:es_minus_var.V2_buyer.oos_std_pct|.1f}} %; las anclas c = 0.5 y 0.25 tienen menor ES y menor std que el ES puro. En V4 (cola pesada) y en V1 la frontera del comprador es monótona y el ES puro no está dominado (V4: ES {{n:es_minus_var.V4_buyer.oos_es_pct|.1f}} %, std +{{n:es_minus_var.V4_buyer.oos_std_pct|.1f}} %). La dominancia es, por ahora, un fenómeno de cola delgada con rebalanceo grueso, no un resultado general.
4. **Precio (solo motivación):** el criterio mueve el precio solo vía (φ − φ_var)·E[ΔS̃] (identidad exacta, §2). Con saltos los precios ES encierran el de varianza ({{n:bracket.V4.inside|d}}/{{n:bracket.V4.n|d}} semillas; vendedor − comprador = {{n:bracket.V4.seller_minus_buyer|.3f}}); en GBM no (0/{{n:bracket.V2.n|d}}), con diferencias de centésimas. El signo lo fija hacia dónde se desvía cada cobertura ES, que depende de la forma de la cola de ΔS (§6.3).
5. **Criterio KA:** asimetría del error local de la cobertura de varianza {{n:ka.V2.skew|.2f}} (V2) y {{n:ka.V4.skew|.2f}} (V4): no se activa.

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
within {{n:mixed_nodes_max_ratio|.4f}} × the exact LRM lower bound, against
{{n:p_nodes_ratio_sharpe25|.1f}} × with P-nodes at Sharpe 2.5.

{{fig:f0_variance_nodes|Variance model on the calibration design (GBM, n = 25, not the V1 ladder generator): out-of-sample local variance relative to the exact LRM, by node design (5 seeds). Source: notebooks/scratch_mixed_nodes.csv.}}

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

A model fitted on P-nodes at Sharpe 2.5 *passes* the moment tests (RMS t {{n:p_nodes_moment_t.mean|.2f}} and
{{n:p_nodes_moment_t.orth|.2f}}) while its price is {{n:p_nodes_price_err_sharpe25|.1f}} % off the exact LRM: a
P-measure backtest cannot see hedge errors where P rarely goes, which is where the minimal
martingale measure places the price. On historical data the hedge can be validated; the
minimum-variance price cannot.

## 5. Experiments

| Generator | Law of log-returns | Rebalancing dates n | Role |
|---|---|---|---|
| V1 | GBM, σ = {{n:meta.V1.sigma|.2f}} | {{n:meta.V1.n_steps|d}} | finer rebalancing: smaller hedging error in level |
| V2 | GBM, σ = {{n:meta.V2.sigma|.2f}} | {{n:meta.V2.n_steps|d}} | discrete-hedging skew only (½Γ(ΔS)²) |
| V4 | Merton: σ = {{n:meta.V4.sigma|.2f}}, λ = {{n:meta.V4.lam|.1f}}, μ_J = {{n:meta.V4.mu_j|.2f}}, σ_J = {{n:meta.V4.sigma_j|.2f}} | {{n:meta.V4.n_steps|d}} | down-jumps: heavy left tail of ΔS |

All three generators have total volatility near 0.20 and drift μ = 0.10 (r = 0.05). Train: 15,000
P-paths (law), 4,000 mixed nodes, M = 400 innovation nodes, α = 0.975 (so 10 innovation nodes in
the per-node tail). Out of sample: 20,000 fresh paths per seed; terminal P&L of each side with its
own price and hedge. Anchor grid c ∈ {0.25, 0.5, 1, 2, 3}. Seeds: 10 per generator by design; each table states how many had finished when the draft was rendered.

## 6. Results

### 6.1 Variance gate on each generator

{{table:t1_variance_gate}}

The variance hedge is the baseline both other cases are measured against, so it is checked first on each generator against the exact discrete-time LRM computed on a grid from the true law. Under GBM it passes: median price error {{n:var_gate_err_pct.V2|.3f}} % on V2 and {{n:var_gate_err_pct.V1|.3f}} % on V1, hedge at t = 0 equal to the exact one to about four decimals. Under Merton jumps it is weaker: {{n:var_gate_err_pct.V4|.3f}} % with a wider IQR, and the t = 0 hedge is above the exact one (table). The basis and node design were calibrated on GBM; with jumps the one-step law has a heavy left tail that 400 equally weighted innovation nodes and a 16-knot hinge basis resolve less well. The V4 ES/variance gaps below are an order of magnitude larger than this bias, but the V4 gate should be tightened (more innovation nodes, more knots) before any V4 number is used outside this draft.

### 6.2 The frontier

{{fig:f1_frontier|Out-of-sample std of the terminal P&L against out-of-sample ES97.5 of the loss, one marker per case along the anchor path (median and IQR over seeds). Left: seller; right: buyer.}}

{{fig:f1b_frontier_paired|The same frontier paired by seed and expressed relative to the variance hedge, which removes the seed-to-seed level noise.}}

**Seller.** The ES hedge lowers out-of-sample ES97.5 and raises the P&L std relative to the variance hedge on every generator: V2 {{n:es_minus_var.V2_seller.oos_es_pct|.1f}} % and +{{n:es_minus_var.V2_seller.oos_std_pct|.1f}} %, V4 {{n:es_minus_var.V4_seller.oos_es_pct|.1f}} % and +{{n:es_minus_var.V4_seller.oos_std_pct|.1f}} %, V1 {{n:es_minus_var.V1_seller.oos_es_pct|.1f}} % and +{{n:es_minus_var.V1_seller.oos_std_pct|.1f}} %; on V2 and V4 in {{n:es_minus_var.V4_seller.es_lower_in_seeds|d}} of {{n:es_minus_var.V4_seller.n|d}} seeds for each sign. The anchor path is monotone in both coordinates and nothing on it is dominated. Most of the tail reduction comes early on the path: on V4, c = 0.5 gives {{n:anchor_vs.V4_seller.anchor c=0.5.oos_es_pct_vs_var|.1f}} % of ES for +{{n:anchor_vs.V4_seller.anchor c=0.5.oos_std_pct_vs_var|.1f}} % of std; on V2, c = 0.5 gives {{n:anchor_vs.V2_seller.anchor c=0.5.oos_es_pct_vs_var|.1f}} % for +{{n:anchor_vs.V2_seller.anchor c=0.5.oos_std_pct_vs_var|.1f}} %. At c = 3 every node is pinned to the variance hedge, so c = 3 reproduces the variance row.

**Buyer.** On V2 the long-gamma side has a thin loss tail. The pure ES hedge buys little ({{n:es_minus_var.V2_buyer.oos_es_pct|.2f}} % of ES) at a large cost in std (+{{n:es_minus_var.V2_buyer.oos_std_pct|.1f}} %), and the anchored hedges with c = 0.5 and c = 0.25 have *both* lower ES and lower std than pure ES (c = 0.25: ES {{n:anchor_vs.V2_buyer.anchor c=0.25.oos_es_pct_vs_es|.2f}} %, std {{n:anchor_vs.V2_buyer.anchor c=0.25.oos_std_pct_vs_es|.1f}} % relative to ES). On V2, pure ES is dominated out of sample. This is consistent with the charter's underdetermination mechanism — the per-node ES objective is piecewise linear and can be nearly flat over a range of φ, the optimiser returns an arbitrary point in that range, and the anchor selects the point closest to the variance hedge — but flatness has not been measured directly.

The dominance does **not** carry over. On V4 the buyer's loss tail is heavy (crashes cost the long-delta buyer), the pure ES hedge cuts ES by {{n:es_minus_var.V4_buyer.oos_es_pct|.1f}} % for +{{n:es_minus_var.V4_buyer.oos_std_pct|.1f}} % of std, and the anchor path is again a monotone frontier with pure ES at the low-ES end. V1 is also monotone for both sides (buyer: ES {{n:es_minus_var.V1_buyer.oos_es_pct|.1f}} %, std +{{n:es_minus_var.V1_buyer.oos_std_pct|.1f}} %). Weekly rebalancing does not make the criteria coincide: the hedging error is smaller in level, but its shape — the skewness that separates variance from ES — is about the same (§6.5), so the relative trade-off persists. What V2 shows is a specific regime — thin tail, coarse rebalancing — in which part of the ES hedge is noise.

{{table:t2_ladder_V1}}
{{table:t2_ladder_V2}}
{{table:t2_ladder_V4}}

### 6.3 Hedge profiles

{{fig:f2_delta_profiles|Hedge gap to the variance hedge at mid-life, φ − φ_var, as a function of S (paired by seed, median), for the ES hedge and three anchor weights.}}

Under GBM the seller's ES hedge differs from the variance hedge in opposite directions on the two sides of the strike: it hedges **less** in the money and **more** out of the money (figure above); the buyer's ES hedge is the mirror image. A node-level diagnostic on V2 ({{n:moneyness.V2.n_seeds|d}} seeds, all dates, `notebooks/scratch_anchor_moneyness_V2.csv`) gives, for the seller, a median gap φ_ES − φ_var of {{n:moneyness.V2.seller.es.itm.mean_gap|+.4f}} in the money and {{n:moneyness.V2.seller.es.otm.mean_gap|+.4f}} out of the money, and a median exact-penalty threshold c* of {{n:moneyness.V2.seller.es.itm.c_star|.2f}} in the money against {{n:moneyness.V2.seller.es.otm.c_star|.2f}} out of the money. As c rises from 0 the anchor therefore removes the out-of-the-money deviations first: at c = 0.25 the out-of-the-money gap falls to {{n:moneyness.V2.seller.anchor c=0.25.otm.mean_gap|+.4f}} while the in-the-money gap is unchanged ({{n:moneyness.V2.seller.anchor c=0.25.itm.mean_gap|+.4f}}). This is why the t = 0 hedge moves monotonically along the path while the price does not (§6.4). For the buyer c* is small on both sides ({{n:moneyness.V2.buyer.es.itm.c_star|.2f}} and {{n:moneyness.V2.buyer.es.otm.c_star|.2f}}), consistent with a nearly flat ES objective around the variance hedge.

With jumps the picture is simpler. On V4 the seller's ES hedge is below the variance hedge on both sides of the strike ({{n:moneyness.V4.seller.es.itm.mean_gap|+.4f}} in the money, {{n:moneyness.V4.seller.es.otm.mean_gap|+.4f}} out of the money; `notebooks/scratch_anchor_moneyness_V4.csv`, {{n:moneyness.V4.n_seeds|d}} seeds) — the seller's tail is the crash, where a long stock position loses — and the buyer's is above on both sides ({{n:moneyness.V4.buyer.es.itm.mean_gap|+.4f}}, {{n:moneyness.V4.buyer.es.otm.mean_gap|+.4f}}). One sign means the hedge and the price move monotonically along the anchor path. The thresholds c* are larger ({{n:moneyness.V4.seller.es.itm.c_star|.2f}} and {{n:moneyness.V4.seller.es.otm.c_star|.2f}} for the seller), so the grid up to c = 3 spans the whole frontier.

### 6.4 Prices by side (motivation only)

{{table:t3_price_bracket}}

{{fig:f3_price_by_side|Price at t = 0 along the anchor path for each side.}}

Price is motivation only; everything here follows from the identity of §2. **With jumps** the two ES prices bracket the variance price in {{n:bracket.V4.inside|d}}/{{n:bracket.V4.n|d}} seeds (seller − buyer = {{n:bracket.V4.seller_minus_buyer|.3f}}; the seller's ES price is {{n:bracket.V4.seller_minus_var_pct|.2f}} % above the variance price and the buyer's {{n:bracket.V4.var_minus_buyer_pct|.2f}} % below): the seller hedges less (t = 0 gap {{n:es_minus_var.V4_seller.hedge0|+.4f}}) and, with μ > r, a smaller hedge means a higher price. **Under GBM** they do not bracket ({{n:bracket.V2.inside|d}}/{{n:bracket.V2.n|d}} seeds; seller − buyer = {{n:bracket.V2.seller_minus_buyer|.3f}}): lognormal increments are right-skewed, the seller's tail is the up-move, the seller's ES hedge is slightly larger at t = 0 ({{n:es_minus_var.V2_seller.hedge0|+.4f}}) and the price slightly lower; along the anchor path the GBM price is not monotone in c, because the hedge gap changes sign with moneyness (§6.3). A "tail premium" read off ES prices therefore depends on the shape of the tail of ΔS and on μ − r, not on ES alone — which supports keeping the price as motivation and not as a result.

### 6.5 Kill criterion KA and the exact-penalty threshold

{{table:t4_ka_cstar}}

Kill criterion KA asks whether the local hedging error of the variance hedge is close enough to elliptical that variance and ES must coincide. It is not on any generator: median skewness of the local loss {{n:ka.V1.skew|.2f}} (V1), {{n:ka.V2.skew|.2f}} (V2), {{n:ka.V4.skew|.2f}} (V4). The median node-wise threshold c* rises with the tail: for the seller {{n:ka.V2.c_star_seller|.2f}} on V2 and {{n:ka.V4.c_star_seller|.2f}} on V4; for the buyer {{n:ka.V2.c_star_buyer|.2f}} and {{n:ka.V4.c_star_buyer|.2f}}. Above roughly these values of c most nodes are pinned to the variance hedge, which matches where each frontier flattens.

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

Specification rows in the exploration log at the time of writing: {{n:disclosure.log_rows|d}}
(each row may cover several configurations). Test-set evaluations: {{n:disclosure.test_set_evaluations|d}}
— no held-out test set has been defined; all evaluations are on fresh simulated paths.
