"""Builds the HTML results page for the execution-cost full recursion (exploratory, validation).
Reads notebooks/exec_cost_full_{pairs,summary,verdict}.csv; every number on the page comes from them.
Usage: python3 notebooks/plot_exec_cost_full.py <out.html>"""
import sys, html
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
P = pd.read_csv(root / "notebooks/exec_cost_full_pairs.csv")
S = pd.read_csv(root / "notebooks/exec_cost_full_summary.csv")
V = pd.read_csv(root / "notebooks/exec_cost_full_verdict.csv").set_index("family")
GEN = {"V2": "GBM", "V4": "Merton"}; SIDE = {"buyer": "comprador", "seller": "vendedor"}
VERD = {"anchor ahead": ("ancla adelante", "a"), "equivalent": ("equivalente", "e"),
        "mixed": ("mixto", "m"), "blend ahead": ("mezcla adelante", "b")}
ORDER = ["anchor ahead", "equivalent", "mixed", "blend ahead"]
FAM = {"aware": "Mezcla que ve costos (la regla)", "blind": "Mezcla ciega (chequeo de mecanismo)"}
RIV = {"mix_c": "mezcla que ve costos", "mix": "mezcla ciega", "var_c": "cobertura de varianza",
       "es_c": "ES puro que ve costos", "es": "ES puro ciego"}
def pct(x, d=1): return f"{x:+.{d}f} %".replace("-", "−").replace(".", ",")
def num(x, d=2): return f"{x:.{d}f}".replace(".", ",")
def cellname(r): return f"{GEN[r.generator]} {SIDE[r.side]}, c = {int(round(r.c*100))} %"
def tip(r):
    riv = RIV[r.rival] + (f" w = {num(r.rival_par,1)}" if r.rival.startswith("mix") else "")
    return html.escape(f"{cellname(r)}, γ = {num(r.gamma)}|Rival: {riv}|Capital: {pct(r.dcap_median,2)} "
        f"(IQR {pct(r.dcap_q25,2)} a {pct(r.dcap_q75,2)})|Desv. estándar: {pct(r.dstd_median,2)}|"
        f"Ancla con menos capital en {int(r.anchor_lower_cap)} de {int(r.n)} semillas|"
        f"{'Veredicto: ' + VERD[r.verdict][0] if r.anchor_moved else 'El ancla no se movió: no cuenta'}", quote=True)

# ---------- 1. verdict table
def verdict_table():
    rows = ""
    for f in ["aware", "blind"]:
        v = V.loc[f]; ok = int(v.equivalent + v.anchor_ahead)
        rows += (f"<tr><th scope='row'>{FAM[f]}</th><td>{int(v.combos_moved)}</td><td>{int(v.equivalent)}</td>"
                 f"<td>{int(v.anchor_ahead)}</td><td>{int(v.blend_ahead)}</td><td>{int(v.mixed)}</td>"
                 f"<td><b>{ok} de {int(v.combos_moved)} = {round(100*ok/v.combos_moved)} %</b></td>"
                 f"<td>{int(v.cells_blend_ahead_all_gamma)}</td></tr>")
    return ("<div class='scroll'><table class='plain'><thead><tr><th>Rival</th><th>Movidas</th><th>Equivalente</th>"
            "<th>Ancla adelante</th><th>Mezcla adelante</th><th>Mixto</th><th>Equivalente o mejor</th>"
            "<th>Celdas con mezcla adelante en todo γ</th></tr></thead><tbody>" + rows + "</tbody></table></div>")

# ---------- 2. stacked bars
def bars(f):
    m = P[(P.family == f) & P.anchor_moved]
    groups = [(f"{GEN[g]} {SIDE[s]}", m[(m.generator == g) & (m.side == s)])
              for g in ["V2", "V4"] for s in ["buyer", "seller"]]
    groups.append(("Total", m))
    out = ""
    for name, d in groups:
        n = len(d)
        if n == 0:
            out += f"<div class='brow'><span class='bl'>{name}</span><span class='bempty'>el ancla no se movió con ningún costo</span></div>"; continue
        segs = ""
        for k in ORDER:
            c = int((d.verdict == k).sum())
            if c: segs += (f"<span class='seg v-{VERD[k][1]}' style='flex:{c}' data-tip='{name}|{VERD[k][0]}: {c} de {n}'>{c}</span>")
        out += f"<div class='brow{' btot' if name=='Total' else ''}'><span class='bl'>{name}</span><span class='bar' style='flex:{n}'>{segs}</span><span style='flex:{24-n}'></span></div>"
    return out

# ---------- 3. heat table
def heat(f):
    d = P[P.family == f]; gs = sorted(d.gamma.unique())
    head = "".join(f"<th>γ = {num(g)}</th>" for g in gs)
    body = ""
    for g in ["V2", "V4"]:
        for s in ["buyer", "seller"]:
            for c in sorted(d.c.unique()):
                tds = ""
                for ga in gs:
                    r = d[(d.generator == g) & (d.side == s) & (d.c == c) & (d.gamma == ga)].iloc[0]
                    if not r.anchor_moved:
                        tds += f"<td class='hc nm' data-tip='{tip(r)}'><span class='hv'>{pct(r.dcap_median)}</span><span class='ht'>no se movió</span></td>"; continue
                    a = min(abs(r.dcap_median) / 10, 1) * 60 + 12
                    col = "var(--neutral-fill)" if abs(r.dcap_median) <= 1 else (
                        f"color-mix(in srgb, var(--{'anchor' if r.dcap_median < 0 else 'blend'}) {a:.0f}%, var(--surface))")
                    tds += (f"<td class='hc' style='background:{col}' data-tip='{tip(r)}'><span class='hv'>{pct(r.dcap_median)}</span>"
                            f"<span class='ht'><i class='dot v-{VERD[r.verdict][1]}'></i>{VERD[r.verdict][0]}</span></td>")
                first = f"<th scope='row' class='rg'>{GEN[g]} {SIDE[s]}</th>" if c == min(d.c) else "<th class='rg'></th>"
                body += f"<tr class='{'gs' if c == min(d.c) else ''}'>{first}<th scope='row' class='rc'>{int(round(c*100))} %</th>{tds}</tr>"
    return f"<div class='scroll'><table class='heat'><thead><tr><th>Celda</th><th>c</th>{head}</tr></thead><tbody>{body}</tbody></table></div>"

# ---------- 4. scatter d_std vs d_cap
def scatter(f):
    d = P[(P.family == f) & P.anchor_moved]
    W, H, L, R, T, B = 640, 380, 56, 16, 14, 44
    x0, x1 = min(-1.5, d.dstd_median.min() - .5), max(5.5, d.dstd_median.max() + .5)
    y0, y1 = min(-4, d.dcap_q25.min() - 1), max(10, d.dcap_q75.max() + 1)
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R); Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    o = f"<svg viewBox='0 0 {W} {H}' role='img' aria-label='Diferencia de capital contra diferencia de desviación estándar'>"
    o += f"<rect x='{X(-1):.1f}' y='{Y(1):.1f}' width='{X(1)-X(-1):.1f}' height='{Y(-1)-Y(1):.1f}' fill='var(--neutral-fill)' stroke='var(--axis)' stroke-dasharray='3 3'/>"
    for t in range(int(y0) - int(y0) % 2, int(y1) + 1, 2):
        if y0 <= t <= y1:
            o += f"<line x1='{L}' x2='{W-R}' y1='{Y(t):.1f}' y2='{Y(t):.1f}' stroke='var(--{'axis' if t==0 else 'grid'})'/><text x='{L-8}' y='{Y(t)+4:.1f}' text-anchor='end' class='tk'>{pct(t,0)}</text>"
    for t in range(int(x0), int(x1) + 1):
        o += f"<line y1='{T}' y2='{H-B}' x1='{X(t):.1f}' x2='{X(t):.1f}' stroke='var(--{'axis' if t==0 else 'grid'})'/><text x='{X(t):.1f}' y='{H-B+16}' text-anchor='middle' class='tk'>{pct(t,0)}</text>"
    o += f"<text x='{(L+W-R)/2}' y='{H-6}' text-anchor='middle' class='ax'>Desviación estándar del ancla respecto de la mezcla (mediana)</text>"
    o += f"<text transform='translate(13 {(T+H-B)/2}) rotate(-90)' text-anchor='middle' class='ax'>Capital del ancla respecto de la mezcla</text>"
    o += f"<text x='{X(-1)+4:.1f}' y='{Y(-1)+13:.1f}' class='tk'>zona equivalente ±1 %</text>"
    for r in d.itertuples():
        k = VERD[r.verdict][1]; cx, cy = X(r.dstd_median), Y(r.dcap_median)
        o += f"<line x1='{cx:.1f}' x2='{cx:.1f}' y1='{Y(r.dcap_q25):.1f}' y2='{Y(r.dcap_q75):.1f}' class='wh'/>"
        if r.generator == "V2":
            o += f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='6' class='pt v-{k}' data-tip='{tip(r)}'/>"
        else:
            o += f"<rect x='{cx-5.5:.1f}' y='{cy-5.5:.1f}' width='11' height='11' transform='rotate(45 {cx:.1f} {cy:.1f})' class='pt v-{k}' data-tip='{tip(r)}'/>"
    return o + "</svg>"

# ---------- 5. frontiers
def frontier(c):
    out = ""
    for g in ["V2", "V4"]:
        for s in ["buyer", "seller"]:
            d = S[(S.generator == g) & (S.side == s) & (S.c == c)]
            W, H, L, R, T, B = 320, 230, 46, 12, 10, 34
            x0, x1 = d.term_std.min(), d.term_std.max(); y0, y1 = d.term_es.min(), d.term_es.max()
            px, py = (x1 - x0) * .08 + 1e-9, (y1 - y0) * .1 + 1e-9; x0, x1, y0, y1 = x0 - px, x1 + px, y0 - py, y1 + py
            X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R); Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
            var = d[d.case == "var_c"].iloc[0]
            def fam(mix, end):
                pts = [("cobertura de varianza", var)] + [(f"{RIV[mix]} w = {num(r.par,1)}", r) for r in d[d.case == mix].sort_values("par").itertuples()]
                pts += [(RIV[end], d[d.case == end].iloc[0])]; return pts
            anc = [("cobertura de varianza", var)] + [(f"ancla γ = {num(r.par)}", r) for r in d[d.case == "anchor"].sort_values("par", ascending=False).itertuples()]
            o = f"<figure class='panel'><figcaption>{GEN[g]} {SIDE[s]} <span class='note'>· capital en el eje vertical</span></figcaption><svg viewBox='0 0 {W} {H}' role='img' aria-label='Frontera capital contra desviación estándar, {GEN[g]} {SIDE[s]}'>"
            for i in range(4):
                yv = y0 + py + (y1 - y0 - 2 * py) * i / 3; xv = x0 + px + (x1 - x0 - 2 * px) * i / 3
                o += f"<line x1='{L}' x2='{W-R}' y1='{Y(yv):.1f}' y2='{Y(yv):.1f}' stroke='var(--grid)'/><text x='{L-6}' y='{Y(yv)+4:.1f}' text-anchor='end' class='tk'>{num(yv)}</text>"
                o += f"<text x='{X(xv):.1f}' y='{H-B+15}' text-anchor='middle' class='tk'>{num(xv)}</text>"
            o += f"<text x='{(L+W-R)/2}' y='{H-3}' text-anchor='middle' class='ax'>Desviación estándar</text>"
            for cls, pts in [("lb", fam("mix", "es")), ("lc", fam("mix_c", "es_c")), ("la", anc)]:
                o += f"<polyline class='ln {cls}' points='" + " ".join(f"{X(r.term_std):.1f},{Y(r.term_es):.1f}" for _, r in pts) + "'/>"
                for nm, r in pts[1:]:
                    o += f"<circle class='fp {cls}' r='4.5' cx='{X(r.term_std):.1f}' cy='{Y(r.term_es):.1f}' data-tip='{html.escape(GEN[g]+' '+SIDE[s]+', c = '+str(int(round(c*100)))+' %|'+nm+'|Capital: '+num(r.term_es,3)+'|Desv. estándar: '+num(r.term_std,3), quote=True)}'/>"
            o += f"<circle class='fp lv' r='5.5' cx='{X(var.term_std):.1f}' cy='{Y(var.term_es):.1f}' data-tip='{html.escape(GEN[g]+' '+SIDE[s]+'|cobertura de varianza|Capital: '+num(var.term_es,3)+'|Desv. estándar: '+num(var.term_std,3), quote=True)}'/>"
            out += o + "</svg></figure>"
    return out

def tabs(name, opts, fn):
    btn = "".join(f"<button type='button' id='{name}-{k}' data-g='{name}' data-k='{k}' aria-pressed='{'true' if i==0 else 'false'}'>{lab}</button>" for i, (k, lab) in enumerate(opts))
    pan = "".join(f"<div data-p='{name}' data-k='{k}'{'' if i==0 else ' hidden'}>{fn(k)}</div>" for i, (k, _) in enumerate(opts))
    return f"<div class='tabs' role='group'>{btn}</div>{pan}"

LEG = "".join(f"<span><i class='dot v-{VERD[k][1]}'></i>{VERD[k][0]}</span>" for k in ORDER)
va = V.loc["aware"]; ok = int(va.equivalent + va.anchor_ahead)
nseed = int(P.n.max()); nspec = len(S)
famopts = [("aware", "Contra la mezcla que ve costos"), ("blind", "Contra la mezcla ciega")]
page = f"""<title>Costos de ejecución P3</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">
<style>
/* layout: one reading column, verdict first, then the evidence from coarse to fine */
:root {{ --bg:#f9f9f7; --surface:#fcfcfb; --fg:#0b0b0b; --fg2:#52514e; --muted:#898781; --grid:#e1e0d9; --axis:#c3c2b7;
  --anchor:#2a78d6; --blend:#eb6834; --neutral:#898781; --neutral-fill:#efeeea; --blind:#a9a79f;
  --display:'Space Grotesk',system-ui,sans-serif; --body:'Inter',system-ui,sans-serif; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#0d0d0d; --surface:#1a1a19; --fg:#f0efec; --fg2:#c3c2b7; --muted:#898781; --grid:#2c2c2a; --axis:#383835;
  --anchor:#3987e5; --blend:#d95926; --neutral:#898781; --neutral-fill:#2c2c2a; --blind:#6b6a65; color-scheme:dark }} }}
:root[data-theme="dark"] {{ --bg:#0d0d0d; --surface:#1a1a19; --fg:#f0efec; --fg2:#c3c2b7; --muted:#898781; --grid:#2c2c2a; --axis:#383835;
  --anchor:#3987e5; --blend:#d95926; --neutral:#898781; --neutral-fill:#2c2c2a; --blind:#6b6a65; color-scheme:dark }}
body {{ background:var(--bg); color:var(--fg); font:15px/1.55 var(--body); padding-block:28px 56px;
  padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
main {{ max-width:900px; margin:0 auto; display:flex; flex-direction:column; gap:36px; }}
section {{ display:flex; flex-direction:column; gap:12px; min-width:0; }}
h1 {{ font:600 28px/1.2 var(--display); margin:0; text-wrap:balance; }}
h2 {{ font:600 19px/1.25 var(--display); margin:0; text-wrap:balance; }}
p {{ margin:0; max-width:68ch; }} .lead {{ font-size:17px; }} .note {{ color:var(--fg2); font-size:13.5px; }}
.eyebrow {{ font-size:12px; letter-spacing:.08em; text-transform:uppercase; color:var(--fg2); }}
.scroll {{ overflow-x:auto; }} table {{ border-collapse:collapse; font-variant-numeric:tabular-nums; }}
.plain {{ width:100%; min-width:640px; }} .plain th, .plain td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--grid); vertical-align:top; }}
.plain thead th {{ font-weight:500; font-size:12.5px; color:var(--fg2); }} .plain tbody th {{ font-weight:500; }}
.card {{ background:var(--surface); border:1px solid var(--grid); border-radius:10px; padding:16px; display:flex; flex-direction:column; gap:12px; min-width:0; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 16px; font-size:13px; color:var(--fg2); }} .legend span {{ display:inline-flex; align-items:center; gap:6px; }}
.dot {{ display:inline-block; width:10px; height:10px; border-radius:50%; flex:none; }}
.v-a {{ background:var(--anchor); fill:var(--anchor); }} .v-b {{ background:var(--blend); fill:var(--blend); }}
.v-e {{ background:var(--neutral); fill:var(--neutral); }}
.v-m {{ background:repeating-linear-gradient(45deg, var(--neutral) 0 2px, var(--surface) 2px 5px); fill:var(--surface); }}
.dot.v-m {{ background:var(--surface); box-shadow:inset 0 0 0 2px var(--neutral); }}
.tabs {{ display:flex; flex-wrap:wrap; gap:6px; }} .tabs button {{ font:500 13px var(--body); color:var(--fg2); background:transparent; border:1px solid var(--axis); border-radius:999px; padding:6px 12px; cursor:pointer; }}
.tabs button[aria-pressed="true"] {{ background:var(--fg); color:var(--bg); border-color:var(--fg); }} .tabs button:focus-visible {{ outline:2px solid var(--anchor); outline-offset:2px; }}
.brow {{ display:flex; align-items:center; gap:10px; margin-block:3px; }} .bl {{ width:140px; flex:none; font-size:13.5px; }} .btot {{ margin-top:8px; padding-top:10px; border-top:1px solid var(--grid); }} .btot .bl {{ font-weight:600; }}
.bar {{ display:flex; gap:2px; height:26px; min-width:0; }} .seg {{ display:flex; align-items:center; justify-content:center; color:#fff; font-size:12.5px; font-weight:600; min-width:14px; }}
.seg:first-child {{ border-radius:4px 0 0 4px; }} .seg:last-child {{ border-radius:0 4px 4px 0; }} .seg:only-child {{ border-radius:4px; }}
.seg.v-m {{ color:var(--fg); box-shadow:inset 0 0 0 1px var(--neutral); }} .bempty {{ font-size:13px; color:var(--muted); }}
.heat {{ width:100%; min-width:600px; border-spacing:0; }} .heat thead th {{ font-weight:500; font-size:12.5px; color:var(--fg2); text-align:left; padding:6px 8px; }}
.heat .rg {{ text-align:left; font-weight:500; font-size:13.5px; white-space:nowrap; padding-right:10px; }} .heat .rc {{ font-weight:400; color:var(--fg2); text-align:left; padding-right:10px; }}
.heat tr.gs > * {{ border-top:10px solid var(--surface); }}
.hc {{ padding:6px 8px; border:1px solid var(--surface); border-radius:6px; cursor:default; }} .hc.nm {{ background:transparent; box-shadow:inset 0 0 0 1px var(--grid); }}
.hv {{ display:block; font-weight:600; font-size:14px; }} .ht {{ display:flex; align-items:center; gap:5px; font-size:11.5px; color:var(--fg2); }} .nm .hv {{ color:var(--muted); font-weight:400; }} .nm .ht {{ color:var(--muted); }}
svg {{ display:block; width:100%; height:auto; }} .tk {{ font:11px var(--body); fill:var(--muted); }} .ax {{ font:12px var(--body); fill:var(--fg2); }}
.wh {{ stroke:var(--axis); stroke-width:1.5; }} .pt {{ stroke:var(--surface); stroke-width:2; cursor:default; }} .pt.v-m {{ stroke:var(--neutral); }}
.grid4 {{ display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:12px; }} .panel {{ margin:0; min-width:0; }} .panel figcaption {{ font:500 13.5px var(--body); margin-bottom:4px; }}
.ln {{ fill:none; stroke-width:2; }} .la {{ stroke:var(--anchor); }} .lc {{ stroke:var(--blend); }} .lb {{ stroke:var(--blind); stroke-dasharray:4 3; }}
.fp {{ stroke:var(--surface); stroke-width:2; cursor:default; }} .fp.la {{ fill:var(--anchor); }} .fp.lc {{ fill:var(--blend); }} .fp.lb {{ fill:var(--blind); }} .fp.lv {{ fill:var(--fg); }}
.sw {{ display:inline-block; width:18px; height:0; border-top:2px solid; }} .sw.b {{ border-top-style:dashed; }}
@media (max-width:620px) {{ .grid4 {{ grid-template-columns:1fr; }} }}
#tip {{ position:fixed; z-index:20; pointer-events:none; background:var(--fg); color:var(--bg); font-size:12.5px; line-height:1.45; padding:8px 10px; border-radius:6px; max-width:280px; }}
#tip b {{ display:block; }}
</style>
<main>
<header><section>
<span class="eyebrow">P3 · exploratorio · solo validación · {nseed} semillas · {nspec} especificaciones</span>
<h1>Con costos de ejecución, el ancla no iguala a la mezcla que ve los costos</h1>
<p class="lead">De las {int(va.combos_moved)} combinaciones donde el ancla se movió, {ok} son equivalentes o con el ancla adelante ({round(100*ok/va.combos_moved)} %). La regla, fijada antes de correr, pedía 80 %.</p>
<p class="note">Métrica: capital (ES 97,5 % de la pérdida terminal) y su desviación estándar, netos de ejecución, en el conjunto B y emparejados por semilla. Negativo significa que el ancla necesita menos capital que la mezcla elegida en el conjunto A.</p>
</section></header>

<section><h2>El veredicto de la regla</h2>{verdict_table()}
<p class="note">Solo cuentan las combinaciones donde el capital del ancla quedó al menos 1 % bajo el de la cobertura de varianza.</p></section>

<section><h2>Dónde gana cada una</h2>
<p>Cada barra reparte las combinaciones movidas de una celda según su veredicto.</p>
<div class="card"><div class="legend">{LEG}</div>{tabs('bars', famopts, bars)}</div></section>

<section><h2>Caso por caso: diferencia de capital</h2>
<p>Mediana de la diferencia de capital del ancla contra su rival, por celda, costo c y γ. Pasa el cursor por una casilla para ver el rival, el rango entre semillas y la desviación estándar.</p>
<div class="card"><div class="legend"><span><i class="dot" style="background:var(--anchor)"></i>ancla con menos capital</span><span><i class="dot" style="background:var(--blend)"></i>mezcla con menos capital</span><span><i class="dot" style="background:var(--neutral-fill);box-shadow:inset 0 0 0 1px var(--axis)"></i>dentro de ±1 %</span>{LEG}</div>
{tabs('heat', famopts, heat)}</div></section>

<section><h2>Los casos mixtos son un intercambio, no un empate</h2>
<p>Cada punto es una combinación movida. Hacia abajo, el ancla ahorra capital; hacia la derecha, lo paga con más desviación estándar. La barra vertical es el rango intercuartil entre semillas.</p>
<div class="card"><div class="legend">{LEG}<span>● GBM</span><span>◆ Merton</span></div>{tabs('sc', famopts, scatter)}</div></section>

<section><h2>Las fronteras: capital contra desviación estándar</h2>
<p>Medianas en el conjunto B. Abajo y a la izquierda es mejor. Cada panel tiene su propia escala, porque los niveles cambian mucho entre celdas.</p>
<div class="card"><div class="legend"><span><i class="sw" style="border-color:var(--anchor)"></i>ancla (γ de 1 a 0,03)</span><span><i class="sw" style="border-color:var(--blend)"></i>mezcla que ve costos, hasta ES puro que ve costos</span><span><i class="sw b" style="border-color:var(--blind)"></i>mezcla ciega, hasta ES puro ciego</span><span><i class="dot" style="background:var(--fg)"></i>cobertura de varianza</span></div>
{tabs('fr', [(c, f"c = {int(round(c*100))} %") for c in sorted(S.c.unique()) if c > 0], lambda c: "<div class='grid4'>" + frontier(c) + "</div>")}</div>
<p class="note">Fuente: notebooks/exec_cost_full_pairs.csv, exec_cost_full_summary.csv y exec_cost_full_verdict.csv (commit e7798d9). Regla en research/execution-cost-full-exploratory.md. No se usó el conjunto de test.</p></section>
</main>
<div id="tip" hidden></div>
<script>
document.querySelectorAll('.tabs button').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll(`.tabs button[data-g="${{b.dataset.g}}"]`).forEach(x => x.setAttribute('aria-pressed', x === b));
  document.querySelectorAll(`[data-p="${{b.dataset.g}}"]`).forEach(p => p.hidden = p.dataset.k !== b.dataset.k);
}}));
const tip = document.getElementById('tip');
function show(e) {{
  const t = e.target.closest('[data-tip]'); if (!t) {{ tip.hidden = true; return; }}
  const parts = t.dataset.tip.split('|'); tip.textContent = '';
  parts.forEach((p, i) => {{ const el = document.createElement(i ? 'div' : 'b'); el.textContent = p; tip.appendChild(el); }});
  tip.hidden = false; const r = tip.getBoundingClientRect();
  tip.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - r.width - 8)) + 'px';
  tip.style.top = Math.max(8, Math.min(e.clientY + 14, innerHeight - r.height - 8)) + 'px';
}}
document.addEventListener('pointermove', show); document.addEventListener('pointerdown', show);
document.addEventListener('scroll', () => tip.hidden = true, true);
</script>"""
Path(sys.argv[1]).write_text(page)
print("ok", len(page))
