"""Genera la herramienta SIMHID 'Pérdidas de carga' a partir del HTML original.
Solo cambia presentación (estructura, textos, colores), elimina las descargas HTML/TXT
y convierte el fundamento científico en una sección visible. La lógica de cálculo no cambia.

Uso: python -I build_perdidas.py <original.html> <salida index.html>
"""
import re, sys, pathlib, subprocess, tempfile

src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
t = src.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"esperaba {count} ocurrencia(s), hay {n}: {old[:90]!r}")
    t = t.replace(old, new)


def rep_re(pattern, new, count=1, flags=re.S):
    global t
    t, n = re.subn(pattern, lambda m: new, t, flags=flags)
    if n != count:
        raise SystemExit(f"regex esperaba {count}, hubo {n}: {pattern[:90]!r}")


# Colores de serie (orden fijo SIMHID)
DW, HW, CM, SJ = "#2f6f9f", "#d99a00", "#b5523b", "#111827"
EGL = "#3f8f6b"

# ---------- <head> ----------
TOOL_CSS = """  <link rel="stylesheet" href="../assets/simhid.css" />
  <style>
    .main-grid { display: grid; grid-template-columns: 380px 1fr; gap: 20px; align-items: start; }
    .main-grid > div { min-width: 0; }
    @media (max-width: 1080px) { .main-grid { grid-template-columns: 1fr; } }

    .solve-bar {
      background: var(--sw-bg); border: 1px solid var(--sw-line); border-radius: var(--radius-sm);
      padding: 12px; margin-bottom: 16px;
    }
    .solve-bar label { display: block; font-size: 13.5px; font-weight: 600; color: var(--sw-ink); margin-bottom: 6px; }

    .param-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0 12px; }
    .param-item { margin-bottom: 12px; }
    .param-item label {
      display: flex; justify-content: space-between; align-items: flex-end; gap: 6px; min-height: 34px;
      font-size: 12.5px; font-weight: 600; color: var(--sw-ink); line-height: 1.3; margin-bottom: 4px;
    }
    .param-item label .unit { color: var(--sw-muted); font-weight: 500; font-size: 12px; white-space: nowrap; }
    input.computed-field { background: var(--sw-yellow-light); border-color: var(--sw-yellow-hover); font-weight: 700; }

    .btn-sm {
      background: #fff; color: var(--sw-text); border: 1px solid var(--sw-line-strong);
      padding: 5px 10px; font: 500 12.5px/1.3 var(--font); border-radius: 6px; cursor: pointer;
      transition: background 0.15s, border-color 0.15s, color 0.15s;
    }
    .btn-sm:hover { background: var(--sw-dark); border-color: var(--sw-dark); color: #fff; }
    .btn-sm:focus-visible { outline: 2px solid var(--sw-yellow-hover); outline-offset: 2px; }

    .fitting-head, .fitting-row { display: grid; grid-template-columns: 1fr 56px 76px; gap: 8px; align-items: center; }
    .fitting-head { font-size: 12px; color: var(--sw-muted); padding-bottom: 6px; border-bottom: 1px solid var(--sw-line); }
    .fittings-box { max-height: 330px; overflow-y: auto; padding-right: 4px; }
    .fitting-row { padding: 6px 0; border-bottom: 1px solid var(--sw-subtle); font-size: 13px; }
    .fitting-row:last-child { border-bottom: none; }
    .fitting-row input { padding: 5px 6px; }
    .fitting-name { color: var(--sw-ink); font-weight: 500; line-height: 1.3; }
    .fitting-name small { display: block; color: var(--sw-muted); font-size: 12px; font-weight: 400; }
    .k-summary {
      margin-top: 12px; padding: 10px 12px; background: var(--sw-bg); border: 1px solid var(--sw-line);
      border-radius: var(--radius-sm); display: flex; justify-content: space-between; align-items: center;
      gap: 12px; font-size: 13px; color: var(--sw-text);
    }
    #kTotalVal { font-size: 17px; font-weight: 700; color: var(--sw-ink); font-variant-numeric: tabular-nums; }

    .methods-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    @media (max-width: 640px) { .methods-grid { grid-template-columns: 1fr; } }
    .method-card {
      background: #fff; border: 1px solid var(--sw-line); border-top: 3px solid var(--m, var(--sw-line-strong));
      border-radius: var(--radius-sm); padding: 12px 14px;
    }
    .method-card.dw { --m: """ + DW + """; }
    .method-card.hw { --m: """ + HW + """; }
    .method-card.cm { --m: """ + CM + """; }
    .method-card.extra { --m: """ + SJ + """; }
    .method-header { font-size: 14.5px; font-weight: 700; color: var(--sw-ink); }
    .method-sub { font-size: 12.5px; color: var(--sw-muted); margin: 2px 0 8px; padding-bottom: 8px; border-bottom: 1px solid var(--sw-subtle); }
    .m-row { display: flex; justify-content: space-between; gap: 8px; font-size: 13px; padding: 2px 0; font-variant-numeric: tabular-nums; }
    .m-row span { color: var(--sw-muted); }
    .m-row strong { color: var(--sw-ink); font-weight: 600; text-align: right; }
    .m-total {
      margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--sw-line);
      display: flex; justify-content: space-between; font-size: 14px; font-weight: 700; color: var(--sw-ink);
      font-variant-numeric: tabular-nums;
    }

    .svg-box { border: 1px solid var(--sw-line); border-radius: var(--radius-sm); padding: 10px; }
    .swatch.dash-hw { background: repeating-linear-gradient(90deg, """ + HW + """ 0 6px, transparent 6px 9px); }
    .swatch.dash-cm { background: repeating-linear-gradient(90deg, """ + CM + """ 0 3px, transparent 3px 6px); }
    .swatch.dash-sj { background: repeating-linear-gradient(90deg, """ + SJ + """ 0 8px, transparent 8px 10px, """ + SJ + """ 10px 12px, transparent 12px 14px); }

    .mdot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; vertical-align: 1px; }
    .cmp-table th:first-child, .cmp-table td:first-child { text-align: left; }
    .cmp-table td:first-child { color: var(--sw-ink); font-weight: 500; }
    .cmp-table tbody tr { cursor: auto; }

    .fund-card { margin-top: 20px; }
    .fund-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 36px; }
    @media (max-width: 860px) { .fund-grid { grid-template-columns: 1fr; } }
    .fund-item.wide { grid-column: 1 / -1; }
    .fund-item h3 { font-size: 14.5px; font-weight: 700; color: var(--sw-ink); margin-bottom: 6px; }
    .fund-item p, .fund-item li { font-size: 13.5px; color: var(--sw-text); line-height: 1.6; }
    .fund-item ul { padding-left: 18px; display: grid; gap: 4px; }
    .fund-item .eq {
      margin-top: 10px; padding: 10px 14px; display: grid; gap: 6px;
      background: var(--sw-bg); border: 1px solid var(--sw-line); border-radius: 8px;
      font-family: var(--font-math); font-size: 15.5px; color: var(--sw-ink);
    }
    .fund-item .eq small { font-family: var(--font); font-size: 12.5px; color: var(--sw-muted); }
  </style>"""
rep_re(r"  <style>.*?</style>", TOOL_CSS)
rep("<title>Pérdidas de Carga en Tuberías a Presión — Tanque a Válvula de Compuerta</title>",
    "<title>Pérdidas de carga · SIMHID · Smart Water Network UTPL</title>")

# ---------- <body> (estructura nueva, mismos id y manejadores) ----------
ICON_IMG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>'
ICON_TABLE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M9 4v16"/></svg>'

BODY = f"""<body>
  <nav class="sh-topbar" aria-label="Navegación SIMHID">
    <div class="sh-topbar-in">
      <a class="sh-brand" href="/" title="Smart Water Network — UTPL"><img src="/assets/swam-logo-full.png" alt="UTPL Smart Water Network" /></a>
      <a class="sh-back" href="/#simhid">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
        Volver a SIMHID
      </a>
    </div>
  </nav>

  <div class="container">
    <header class="sh-head">
      <div>
        <div class="sh-rule"></div>
        <p class="sh-eyebrow">SIMHID · Tuberías</p>
        <h1>Pérdidas de carga</h1>
        <p class="sh-lead">Conducción a presión de un tanque a una válvula de compuerta. Compara Darcy–Weisbach (Colebrook–White), Hazen–Williams, Chézy–Manning y Swamee–Jain, y traza las líneas de energía y piezométrica.</p>
      </div>
      <div class="sh-actions">
        <button type="button" class="btn btn-outline" onclick="exportPNG()">{ICON_IMG}Exportar PNG</button>
        <button type="button" class="btn btn-outline" onclick="exportCSV()">{ICON_TABLE}Exportar CSV</button>
      </div>
    </header>

    <div class="main-grid">
      <!-- Columna izquierda: datos y accesorios -->
      <div>
        <div class="card">
          <div class="card-title">
            <h2>Datos del sistema</h2>
            <span class="badge" id="reBadge">Re = —</span>
          </div>

          <div class="solve-bar">
            <label for="unknownVar">Variable a calcular</label>
            <select id="unknownVar" onchange="onUnknownChange()">
              <option value="Q" selected>Caudal (Q) — dado desnivel / presión en válvula</option>
              <option value="D">Diámetro interno (D) — dado caudal y carga disponible</option>
              <option value="L">Longitud del tramo (L) — dado caudal y pérdida admisible</option>
              <option value="P_valve">Presión / Carga en válvula de compuerta (P_v / z_v)</option>
              <option value="hf_eval">Evaluación directa de pérdidas (h_f, h_m, h_total) dado Q</option>
            </select>
          </div>

          <div class="param-grid">
            <div class="param-item">
              <label for="ztInput"><span>Cota del agua (<i>Z<sub>T</sub></i>)</span><span class="unit">m s.n.m.</span></label>
              <input type="number" id="ztInput" step="0.1" value="100.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="htInput"><span>Tirante del tanque (<i>h<sub>T</sub></i>)</span><span class="unit">m</span></label>
              <input type="number" id="htInput" step="0.1" value="4.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="zvInput"><span>Cota de la válvula (<i>Z<sub>V</sub></i>)</span><span class="unit">m s.n.m.</span></label>
              <input type="number" id="zvInput" step="0.1" value="82.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label id="lblPv" for="pvInput"><span>Presión en válvula (<i>P<sub>V</sub></i>/<i>γ</i>)</span><span class="unit">m c.a.</span></label>
              <input type="number" id="pvInput" step="0.1" value="5.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label id="lblL" for="lInput"><span>Longitud (<i>L</i>)</span><span class="unit">m</span></label>
              <input type="number" id="lInput" step="1" min="0.1" value="250.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label id="lblD" for="dInput"><span>Diámetro interno (<i>D</i>)</span><span class="unit">mm</span></label>
              <input type="number" id="dInput" step="5" min="10" value="200.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label id="lblQ" for="qInput"><span>Caudal (<i>Q</i>)</span><span class="unit">L/s</span></label>
              <input type="number" id="qInput" step="1" min="0.01" value="45.0" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="epsInput"><span>Rugosidad (<i>ε</i>)</span><span class="unit">mm</span></label>
              <input type="number" id="epsInput" step="0.01" min="0.0001" value="0.05" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="chwInput"><span>Hazen–Williams (<i>C<sub>HW</sub></i>)</span><span class="unit">adim.</span></label>
              <input type="number" id="chwInput" step="5" min="50" max="160" value="140" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="nInput"><span>Manning (<i>n</i>)</span><span class="unit">s/m¹/³</span></label>
              <input type="number" id="nInput" step="0.001" min="0.006" max="0.05" value="0.010" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="nuInput"><span>Viscosidad (<i>ν</i>)</span><span class="unit">×10⁻⁶ m²/s</span></label>
              <input type="number" id="nuInput" step="0.05" min="0.3" max="5.0" value="1.00" oninput="recalc()" />
            </div>

            <div class="param-item">
              <label for="gammaInput"><span>Peso específico (<i>γ</i>)</span><span class="unit">N/m³</span></label>
              <input type="number" id="gammaInput" step="10" min="9500" max="10500" value="9810" oninput="recalc()" />
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-title">
            <h2>Accesorios del tramo</h2>
            <button type="button" class="btn-sm" onclick="clearFittings()">Limpiar todo</button>
          </div>

          <div class="fitting-head"><span>Accesorio</span><span>Cant.</span><span><i>K</i> unitario</span></div>
          <div class="fittings-box" id="fittingsList"></div>

          <div class="k-summary">
            <span><i>K<sub>total</sub></i> = Σ <i>N<sub>i</sub></i> · <i>K<sub>i</sub></i></span>
            <span id="kTotalVal">0.00</span>
          </div>
        </div>
      </div>

      <!-- Columna derecha: comparación, perfil y resumen -->
      <div>
        <div class="card">
          <div class="card-title">
            <h2>Comparación de métodos</h2>
            <span class="badge is-key" id="varResultBadge">Resultado principal</span>
          </div>

          <div class="methods-grid">
            <div class="method-card dw">
              <div class="method-header">Darcy–Weisbach</div>
              <div class="method-sub">Factor <i>f</i> por Colebrook–White</div>
              <div id="cardDW"></div>
            </div>

            <div class="method-card hw">
              <div class="method-header">Hazen–Williams</div>
              <div class="method-sub">Fórmula empírica (<i>C<sub>HW</sub></i>) + <i>K<sub>total</sub></i></div>
              <div id="cardHW"></div>
            </div>

            <div class="method-card cm">
              <div class="method-header">Chézy–Manning</div>
              <div class="method-sub"><i>V</i> = (1/<i>n</i>) <i>R</i><sup>2/3</sup> <i>S<sub>f</sub></i><sup>1/2</sup> + <i>K<sub>total</sub></i></div>
              <div id="cardCM"></div>
            </div>

            <div class="method-card extra">
              <div class="method-header">Swamee–Jain (1976)</div>
              <div class="method-sub">Ecuación explícita del factor de fricción <i>f<sub>SJ</sub></i></div>
              <div id="cardSJ"></div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-title">
            <h2>Perfil hidráulico</h2>
            <span class="card-hint">Tanque de cabecera → válvula de compuerta</span>
          </div>
          <div class="svg-box">
            <svg id="profileSvg" viewBox="0 0 640 370" width="100%" style="height: auto; display: block;" font-family="Inter, Segoe UI, Arial, sans-serif" role="img" aria-label="Perfil hidráulico con línea de energía y líneas piezométricas por método">
              <rect x="0" y="0" width="640" height="370" fill="#ffffff" />

              <!-- Ejes / referencias -->
              <line x1="76" y1="308" x2="605" y2="308" stroke="#9ca3af" stroke-width="1" />
              <text x="340" y="338" font-size="11" font-weight="500" fill="#6b7280" text-anchor="middle">Distancia a lo largo del tramo (0 → L)</text>
              <text x="20" y="175" font-size="11" font-weight="500" fill="#6b7280" transform="rotate(-90 20 175)" text-anchor="middle">Cota / carga hidráulica (m)</text>

              <!-- Tanque de cabecera -->
              <rect id="svgTankBody" x="78" y="75" width="52" height="130" fill="#ffffff" stroke="#374151" stroke-width="1.6" />
              <rect id="svgTankWater" x="80" y="105" width="48" height="98" fill="rgba(47, 111, 159, 0.2)" />
              <text x="104" y="66" font-size="10.5" font-weight="600" fill="#374151" text-anchor="middle">Tanque</text>

              <!-- Tubería (cota geométrica Z) -->
              <line id="svgPipeLine" stroke="#374151" stroke-width="4" stroke-linecap="round" />

              <!-- Línea de energía total (EGL) -->
              <polyline id="svgEglPoly" fill="none" stroke="{EGL}" stroke-width="2.2" />

              <!-- Líneas piezométricas (HGL) por método -->
              <polyline id="svgHglPolyDW" fill="none" stroke="{DW}" stroke-width="2.2" />
              <polyline id="svgHglPolyHW" fill="none" stroke="{HW}" stroke-width="1.7" stroke-dasharray="6,3" />
              <polyline id="svgHglPolyCM" fill="none" stroke="{CM}" stroke-width="1.7" stroke-dasharray="3,3" />
              <polyline id="svgHglPolySJ" fill="none" stroke="{SJ}" stroke-width="1.5" stroke-dasharray="8,3,2,3" />

              <!-- Válvula de compuerta -->
              <polygon id="svgValveTri1" fill="#374151" />
              <polygon id="svgValveTri2" fill="#374151" />
              <text id="svgValveLabel" font-size="10.5" font-weight="600" fill="#374151" text-anchor="start"></text>

              <g id="svgProfileLabels"></g>
            </svg>
          </div>

          <div class="legend-bar">
            <span class="legend-item"><span class="swatch line" style="background: {EGL};"></span><span>Línea de energía D–W (EGL = <i>Z</i> + <i>P</i>/<i>γ</i> + <i>V</i>²/2<i>g</i>)</span></span>
            <span class="legend-item"><span class="swatch line" style="background: {DW};"></span><span>Piezométrica D–W (HGL = <i>Z</i> + <i>P</i>/<i>γ</i>)</span></span>
            <span class="legend-item"><span class="swatch line dash-hw"></span><span>HGL Hazen–Williams</span></span>
            <span class="legend-item"><span class="swatch line dash-cm"></span><span>HGL Chézy–Manning</span></span>
            <span class="legend-item"><span class="swatch line dash-sj"></span><span>HGL Swamee–Jain</span></span>
            <span class="legend-item"><span class="swatch" style="background: #374151; height: 4px;"></span><span>Eje de la tubería (<i>Z</i>)</span></span>
          </div>
        </div>

        <div class="card">
          <div class="card-title">
            <h2>Resumen por método</h2>
          </div>
          <div class="table-wrap">
            <table class="cmp-table">
              <thead>
                <tr>
                  <th>Parámetro</th>
                  <th><span class="mdot" style="background: {DW};"></span>D–W (C–W)</th>
                  <th><span class="mdot" style="background: {HW};"></span>H–W</th>
                  <th><span class="mdot" style="background: {CM};"></span>Manning</th>
                  <th><span class="mdot" style="background: {SJ};"></span>Swamee–J.</th>
                </tr>
              </thead>
              <tbody id="compMethodsBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- Fundamento (antes se descargaba como .TXT) -->
    <section class="card fund-card" aria-labelledby="fundTitle">
      <div class="card-title">
        <h2 id="fundTitle">Fundamento</h2>
        <span class="card-hint">Métodos de cálculo y relación entre EGL y HGL</span>
      </div>

      <div class="fund-grid">
        <article class="fund-item wide">
          <h3>Línea de energía, línea piezométrica y pérdida a la entrada</h3>
          <ul>
            <li>En el espejo del tanque (<i>V</i> ≈ 0): <i>EGL</i><sub>0</sub> = <i>HGL</i><sub>0</sub> = <i>Z<sub>T</sub></i> + <i>h<sub>T</sub></i>.</li>
            <li>Al ingresar a la tubería (diámetro constante <i>D</i>, flujo permanente) ocurre la pérdida de entrada <i>h</i><sub>ent</sub> = <i>K</i><sub>ent</sub> · <i>V</i>²/(2<i>g</i>) y la conversión de carga de presión en carga cinética <i>V</i>²/(2<i>g</i>), por lo que <i>HGL</i><sub>ent</sub> = <i>EGL</i><sub>0</sub> − <i>h</i><sub>ent</sub> − <i>V</i>²/(2<i>g</i>).</li>
            <li>A lo largo del tramo uniforme (<i>D</i> constante), EGL y HGL descienden paralelamente con pendiente de fricción <i>S<sub>f</sub></i>, separadas exactamente por la carga cinética <i>V</i>²/(2<i>g</i>).</li>
            <li>Cada accesorio intermedio produce un escalón vertical adicional Δ<i>h<sub>i</sub></i> = <i>K<sub>i</sub></i> · <i>V</i>²/(2<i>g</i>).</li>
          </ul>
        </article>

        <article class="fund-item">
          <h3>Darcy–Weisbach y Colebrook–White (1939)</h3>
          <p>Ecuación racional universal para tuberías a presión. El factor de fricción se obtiene de la ecuación implícita de Colebrook–White en régimen turbulento.</p>
          <div class="eq">
            <div><i>h<sub>f</sub></i> = <i>f</i> · (<i>L</i>/<i>D</i>) · <i>V</i>²/(2<i>g</i>)</div>
            <div>1/√<i>f</i> = −2 log<sub>10</sub>[ <i>ε</i>/(3.7<i>D</i>) + 2.51/(<i>Re</i> √<i>f</i>) ]</div>
            <div><i>Re</i> = <i>V D</i>/<i>ν</i></div>
          </div>
        </article>

        <article class="fund-item">
          <h3>Hazen–Williams (1905)</h3>
          <p>Ecuación empírica calibrada para agua fría en sistemas de abastecimiento.</p>
          <div class="eq">
            <div><i>Q</i> = 0.2785 · <i>C<sub>HW</sub></i> · <i>D</i><sup>2.63</sup> · <i>S<sub>f</sub></i><sup>0.54</sup> <small>(unidades SI)</small></div>
            <div><i>h<sub>f</sub></i> = <i>S<sub>f</sub></i> · <i>L</i></div>
          </div>
        </article>

        <article class="fund-item">
          <h3>Chézy–Manning</h3>
          <p>Relación semiempírica para la velocidad media, con radio hidráulico a sección llena.</p>
          <div class="eq">
            <div><i>V</i> = (1/<i>n</i>) · <i>R</i><sup>2/3</sup> · <i>S<sub>f</sub></i><sup>1/2</sup></div>
            <div><i>R</i> = <i>D</i>/4, &nbsp; <i>h<sub>f</sub></i> = <i>S<sub>f</sub></i> · <i>L</i></div>
          </div>
        </article>

        <article class="fund-item">
          <h3>Swamee–Jain (1976)</h3>
          <p>Formulación explícita, no iterativa, del factor de fricción en tubos circulares en régimen turbulento.</p>
          <div class="eq">
            <div><i>f<sub>SJ</sub></i> = 0.25 / [ log<sub>10</sub>( <i>ε</i>/(3.7<i>D</i>) + 5.74/<i>Re</i><sup>0.9</sup> ) ]²</div>
            <div><small>Validez típica: 10<sup>−6</sup> ≤ <i>ε</i>/<i>D</i> ≤ 10<sup>−2</sup> y 5×10³ ≤ <i>Re</i> ≤ 10<sup>8</sup></small></div>
          </div>
        </article>

        <article class="fund-item wide">
          <h3>Pérdidas locales por accesorios</h3>
          <div class="eq">
            <div><i>h<sub>m</sub></i> = <i>K</i><sub>total</sub> · <i>V</i>²/(2<i>g</i>), &nbsp; con &nbsp; <i>K</i><sub>total</sub> = Σ <i>N<sub>i</sub></i> · <i>K<sub>i</sub></i></div>
          </div>
        </article>
      </div>
    </section>

    <footer class="sh-foot">
      <span><strong>SIMHID</strong> · Simuladores de Hidráulica · Grupo de investigación Smart Water Network, UTPL</span>
      <span>Flujo permanente en diámetro constante. Pérdidas por fricción <i>h<sub>f</sub></i> y locales <i>h<sub>m</sub></i> = <i>K</i><sub>total</sub> <i>V</i>²/2<i>g</i>.</span>
    </footer>
  </div>
"""
rep_re(r"<body>.*?(?=\n  <script>)", BODY)

# ---------- <script>: solo presentación ----------
rep_re(r"\n    function downloadFoundationTxt\(\) \{.*?\n    \}\n", "\n")
rep_re(r"\n    function downloadHTML\(\) \{.*?\n    \}\n", "\n")

rep("// Línea de Energía Total (EGL en verde esmeralda)", "// Línea de energía total (EGL)")
rep('<div class="m-row"><span>Presión Válvula:</span>', '<div class="m-row"><span>Presión en válvula:</span>')
rep('<div class="m-total"><span>Pérdida Total:</span>', '<div class="m-total"><span>Pérdida total:</span>')

rep('font-size="10.5" font-weight="700" fill="#065f46">H_tanque', 'font-size="10.5" font-weight="600" fill="#24577d">H_tanque')
rep('font-size="10" font-weight="700" fill="#059669">EGL_v', f'font-size="10" font-weight="600" fill="{EGL}">EGL_v')
rep('font-size="10" font-weight="700" fill="#1d4ed8">HGL_v', f'font-size="10" font-weight="600" fill="{DW}">HGL_v')
rep('font-size="10" font-weight="700" fill="#334155">Z_valv', 'font-size="10" font-weight="600" fill="#374151">Z_valv')

# PNG exportado: misma identidad que el piloto
PNG_BODY = """ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.fillStyle = "#fbbd08";
        ctx.fillRect(26, 18, 48, 4);
        ctx.fillStyle = "#111827";
        ctx.font = "700 20px Inter, Segoe UI, sans-serif";
        ctx.fillText(`Pérdidas de carga — tanque a válvula de compuerta · K_total = ${getTotalK().toFixed(2)}`, 26, 48);

        ctx.drawImage(img, 20, 62, 660, 375);

        ctx.fillStyle = "#f9fafb";
        ctx.strokeStyle = "#e5e7eb";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.roundRect(700, 72, 490, 330, 12);
        ctx.fill();
        ctx.stroke();

        const cols = [
          { x: 880, label: "D–W", color: \"""" + DW + """\" },
          { x: 955, label: "H–W", color: \"""" + HW + """\" },
          { x: 1025, label: "Manning", color: \"""" + CM + """\" },
          { x: 1110, label: "S–J", color: \"""" + SJ + """\" }
        ];
        ctx.font = "600 13px Inter, Segoe UI, sans-serif";
        ctx.fillStyle = "#374151";
        ctx.fillText("Parámetro", 718, 102);
        cols.forEach(c => {
          ctx.fillStyle = c.color;
          ctx.beginPath();
          ctx.arc(c.x + 4, 97, 4, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "#374151";
          ctx.fillText(c.label, c.x + 12, 102);
        });

        const trs = Array.from(document.querySelectorAll("#compMethodsBody tr"));
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        trs.forEach((tr, idx) => {
          const cells = Array.from(tr.children).map(td => td.textContent.trim());
          const yPos = 138 + idx * 40;
          ctx.fillStyle = "#374151";
          ctx.fillText(cells[0], 718, yPos);
          ctx.fillStyle = "#111827";
          cols.forEach((c, i) => ctx.fillText(cells[i + 1], c.x + 12, yPos));
        });

        ctx.fillStyle = "#6b7280";
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        ctx.fillText("SIMHID · Grupo Smart Water Network, UTPL", 26, 540);

        canvas.toBlob("""
rep_re(r'ctx\.fillStyle = "#ffffff";\s*ctx\.fillRect\(0, 0, canvas\.width, canvas\.height\);.*?canvas\.toBlob\(', PNG_BODY)

# ---------- Comprobaciones ----------
emoji = re.compile("[\u2190-\u21FF\u2300-\u23FF\u2600-\u27BF\U0001F000-\U0001FAFF\u2B00-\u2BFF]")
allowed_arrows = {"→"}  # flecha usada en textos técnicos (0 → L, tanque → válvula)
bad_emoji = [c for c in set(emoji.findall(t)) if c not in allowed_arrows]
if bad_emoji:
    raise SystemExit(f"quedan emojis/símbolos: {bad_emoji}")
for bad in ["downloadHTML", "downloadFoundationTxt", "linear-gradient(135deg",
            "#7c3aed", "#1d4ed8", "#ea580c", "#0284c7", "#0f766e", "#059669", "#047857", "#b91c1c",
            "Descargar"]:
    if bad in t:
        raise SystemExit(f"quedó un resto: {bad!r}")

html_ids = set(re.findall(r'\sid="([^"]+)"', t))
js = re.search(r"<script>(.*)</script>", t, re.S).group(1)
js_ids = set(re.findall(r'getElementById\("([^"]+)"\)', js))
missing = js_ids - html_ids
if missing:
    raise SystemExit(f"getElementById sin id en el HTML: {sorted(missing)}")
handlers = set(re.findall(r'on(?:click|input|change)="([A-Za-z_]\w*)\(', t))
undefined = {h for h in handlers if not re.search(r"function\s+" + h + r"\s*\(", js)}
if undefined:
    raise SystemExit(f"manejadores sin función: {sorted(undefined)}")

with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(js)
    js_path = f.name
chk = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
pathlib.Path(js_path).unlink()
if chk.returncode != 0:
    raise SystemExit("node --check falló:\n" + chk.stderr)

dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(t, encoding="utf-8")
print("ok", dst, len(t), "| ids JS:", len(js_ids), "| manejadores:", sorted(handlers))
