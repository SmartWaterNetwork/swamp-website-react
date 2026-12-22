"""Genera SIMHID 'Máxima eficiencia hidráulica' a partir del HTML original del simulador MEH.
1) Quita los scripts inyectados por Gemini Canvas y la descarga HTML.
2) Aplica el sistema visual SIMHID (simhid.css + estilos propios de esta herramienta).
La lógica de cálculo no se toca (solo colores, textos, fuentes y el bug de exportación PNG)."""
import re, sys, pathlib, subprocess, tempfile, os

src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
t = src.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"esperaba {count} ocurrencia(s), hay {n}: {old[:100]!r}")
    t = t.replace(old, new)


def rep_re(pattern, new, count=1, flags=re.S):
    global t
    t, n = re.subn(pattern, new, t, flags=flags)
    if n != count:
        raise SystemExit(f"regex esperaba {count}, hubo {n}: {pattern[:100]!r}")


# ---------------------------------------------------------------- 1. Limpieza
t, n1 = re.subn(r'<script data-bard-client-injected="true">.*?</script>', '', t, flags=re.S)
t, n2 = re.subn(r'<script ws-interception-config=.*?</script>', '', t, flags=re.S)
if n1 < 1 or n2 < 1:
    raise SystemExit(f"no se encontraron los scripts de Gemini ({n1}, {n2})")
rep_re(r'\s*const btnDownloadHtml = document\.getElementById\("btnDownloadHtml"\);', '')
rep_re(r'\s*// Descargar archivo HTML completo y autocontenido\s*btnDownloadHtml\.addEventListener\("click", \(\) => \{.*?\n      \}\);', '')

# ---------------------------------------------------------------- 2. <head>
TOOL_CSS = """  <link rel="stylesheet" href="../assets/simhid.css" />
  <style>
    /* Pestañas de sección: mismo patrón que el menú del sitio */
    .tabs-bar { display: grid; grid-template-columns: repeat(4, 1fr); border-bottom: 1px solid var(--sw-line); margin-bottom: 24px; }
    .tab-btn {
      display: flex; align-items: center; gap: 12px; padding: 12px 14px 14px;
      background: transparent; border: 0; border-bottom: 3px solid transparent; margin-bottom: -1px;
      font-family: var(--font); color: var(--sw-muted); text-align: left; cursor: pointer;
      transition: color 0.15s, border-color 0.15s;
    }
    .tab-btn:hover { color: var(--sw-ink); }
    .tab-btn.active { color: var(--sw-ink); border-bottom-color: var(--sw-yellow); }
    .tab-btn:focus-visible { outline: 2px solid var(--sw-yellow-hover); outline-offset: -2px; }
    .tab-btn svg { width: 34px; height: 26px; flex: none; opacity: 0.5; transition: opacity 0.15s; }
    .tab-btn:hover svg, .tab-btn.active svg { opacity: 1; }
    .tab-title { display: block; font-size: 12.5px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
    .tab-sub { display: block; margin-top: 2px; font-size: 12px; color: var(--sw-muted); font-variant-numeric: tabular-nums; }
    @media (max-width: 768px) { .tabs-bar { grid-template-columns: repeat(2, 1fr); } }

    /* Distribución en tres columnas */
    .workspace { display: grid; grid-template-columns: 330px minmax(0, 1fr) 360px; gap: 20px; align-items: start; }
    .results-column { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
    @media (max-width: 1200px) {
      .workspace { grid-template-columns: 330px minmax(0, 1fr); }
      .results-column { grid-column: 1 / -1; display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: start; }
    }
    @media (max-width: 820px) {
      .workspace { grid-template-columns: 1fr; }
      .results-column { grid-template-columns: 1fr; }
    }

    /* Tarjetas con encabezado y cuerpo */
    .workspace .card { padding: 0; overflow: hidden; min-width: 0; }
    .workspace .card + .card, .results-column .card + .card { margin-top: 0; }
    .card-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 18px 20px 0; }
    .card-header h2 { font-size: 16px; font-weight: 700; color: var(--sw-ink); letter-spacing: -0.005em; }
    .card-body { padding: 16px 20px 20px; }
    .btn-sm { padding: 5px 10px; font-size: 12.5px; }

    /* Interruptor de área constante */
    .mode-box { margin-bottom: 18px; padding: 12px 14px; border: 1px solid var(--sw-line); border-radius: var(--radius-sm); background: var(--sw-bg); }
    .mode-box.active-cte { border-color: var(--sw-line-strong); }
    .switch-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; cursor: pointer; }
    .switch-label { font-size: 13.5px; font-weight: 600; color: var(--sw-ink); }
    .switch-desc { margin-top: 6px; font-size: 12.5px; color: var(--sw-muted); }
    .switch-desc strong { font-weight: 600; color: var(--sw-text); }
    .toggle-switch { position: relative; width: 40px; height: 22px; flex: none; }
    .toggle-switch input { position: absolute; opacity: 0; width: 0; height: 0; }
    .toggle-slider { position: absolute; inset: 0; border-radius: 999px; background: var(--sw-line-strong); transition: background 0.2s; }
    .toggle-slider::before {
      content: ""; position: absolute; left: 3px; top: 3px; width: 16px; height: 16px; border-radius: 50%;
      background: #fff; box-shadow: 0 1px 2px rgba(17, 24, 39, 0.25); transition: transform 0.2s;
    }
    .toggle-switch input:checked + .toggle-slider { background: var(--sw-yellow); }
    .toggle-switch input:checked + .toggle-slider::before { transform: translateX(18px); }
    .toggle-switch input:focus-visible + .toggle-slider { box-shadow: 0 0 0 3px rgba(251, 189, 8, 0.35); }

    /* Controles que genera el script */
    .control-group { margin-bottom: 16px; }
    .control-top { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
    .control-top label { font-size: 13.5px; font-weight: 600; color: var(--sw-ink); }
    .control-badge { font-size: 12px; font-weight: 500; color: var(--sw-muted); white-space: nowrap; }
    .control-badge.locked { padding: 1px 7px; border-radius: 6px; background: var(--sw-yellow-light); color: #7a5a00; }
    .input-pair { display: flex; align-items: center; gap: 12px; }
    .input-pair input[type="range"] { flex: 1; min-width: 0; }
    input[type="range"]:disabled { opacity: 0.45; cursor: not-allowed; }
    .num-wrap {
      display: flex; align-items: center; flex: none; width: 104px; padding: 0 10px;
      border: 1px solid var(--sw-line-strong); border-radius: 8px; background: #fff;
    }
    .num-wrap:focus-within { border-color: var(--sw-yellow-hover); box-shadow: 0 0 0 3px rgba(251, 189, 8, 0.25); }
    .num-wrap:has(input:disabled) { background: var(--sw-bg); }
    .num-wrap input[type="number"] { min-width: 0; padding: 7px 0; border: 0; background: transparent; text-align: right; }
    .num-wrap input[type="number"]:focus { box-shadow: none; }
    .num-wrap input:disabled { color: var(--sw-muted); }
    .num-unit { margin-left: 6px; font-size: 12px; color: var(--sw-muted); }

    .opt-actions { display: flex; flex-direction: column; gap: 10px; margin-top: 6px; }
    .opt-actions .btn-primary { width: 100%; justify-content: center; padding: 11px 14px; }
    .check-inline { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--sw-text); cursor: pointer; user-select: none; }
    .check-inline input { width: 15px; height: 15px; accent-color: var(--sw-dark); }

    /* Lienzo de la sección */
    .canvas-stage { display: flex; flex-direction: column; margin-top: 14px; }
    .canvas-wrapper { position: relative; width: 100%; height: 440px; border-top: 1px solid var(--sw-line); }
    @media (max-width: 640px) { .canvas-wrapper { height: 360px; } }
    canvas#channelCanvas { display: block; width: 100%; height: 100%; }
    .canvas-stage .legend-bar { margin: 0; padding: 12px 20px 16px; border-top: 1px solid var(--sw-line); }

    /* Estado de la condición MEH */
    .status { margin: 0 0 14px; align-items: flex-start; }
    .status .dot { margin-top: 6px; background: var(--warn); }
    .status.is-optimal .dot { background: var(--ok); }
    .status-text strong { display: block; font-weight: 600; color: var(--sw-ink); }
    .status-text span { font-size: 12.5px; color: var(--sw-muted); }

    .kpi-grid { margin-bottom: 14px; }
    .kpi-value { font-size: 19px; }

    /* Deducción analítica */
    .theory-box { margin-top: 0; color: var(--sw-text); }
    .theory-box > div { margin-top: 4px; }
    .formula-pill {
      display: block; margin: 8px 0; padding: 8px 10px; overflow-x: auto;
      border: 1px solid var(--sw-line); border-radius: 6px; background: #fff;
      font-family: var(--font-math); font-size: 15px; color: var(--sw-ink);
    }
    .pedagogical-note {
      margin-top: 10px; padding: 10px 12px; border-left: 3px solid var(--sw-yellow);
      border-radius: 0 6px 6px 0; background: #fff; font-size: 12.5px; color: var(--sw-text);
    }

    /* Gráfica P(y) y R(y) */
    .chart-wrapper { position: relative; width: 100%; height: 235px; }
    canvas#chartCanvas { display: block; width: 100%; height: 100%; }
    .chart-caption { margin-top: 8px; font-size: 12.5px; color: var(--sw-muted); }

    /* Aviso flotante */
    .toast {
      position: fixed; right: 20px; bottom: 20px; z-index: 100; padding: 10px 14px;
      border-radius: 8px; background: var(--sw-dark); color: #fff; font-size: 13px;
      box-shadow: 0 8px 20px rgba(17, 24, 39, 0.18);
      opacity: 0; transform: translateY(8px); pointer-events: none; transition: opacity 0.2s, transform 0.2s;
    }
    .toast.show { opacity: 1; transform: translateY(0); }
  </style>"""
rep_re(r"  <style>.*?</style>", TOOL_CSS)
rep("<title>Máxima Eficiencia Hidráulica (MEH) en Canales Abiertos</title>",
    "<title>Máxima eficiencia hidráulica · SIMHID · Smart Water Network UTPL</title>")

# ---------------------------------------------------------------- 3. Barra, encabezado y pestañas
ICON_IMG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>'
WALL, WATER, WET, SURF = "#9ca3af", "rgba(47,111,159,0.25)", "#d99a00", "#2f6f9f"
HEADER = f"""<body>
  <nav class="sh-topbar" aria-label="Navegación SIMHID">
    <div class="sh-topbar-in">
      <a class="sh-brand" href="/" title="Smart Water Network — UTPL"><img src="/assets/swam-logo-full.png" alt="UTPL Smart Water Network" /></a>
      <a class="sh-back" href="/#simhid">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
        Volver a SIMHID
      </a>
    </div>
  </nav>

  <main class="container">
    <header class="sh-head">
      <div>
        <div class="sh-rule"></div>
        <p class="sh-eyebrow">SIMHID · Canales abiertos</p>
        <h1>Máxima eficiencia hidráulica</h1>
        <p class="sh-lead">Secciones rectangular, trapezoidal, triangular y circular. Para un área hidráulica <i>A</i> constante, la condición <i>dP</i>/<i>dy</i> = 0 da el perímetro mojado mínimo y el radio hidráulico máximo.</p>
      </div>
      <div class="sh-actions">
        <button type="button" class="btn btn-outline" id="btnExportPng">{ICON_IMG}Exportar PNG</button>
      </div>
    </header>

    <nav class="tabs-bar" aria-label="Tipo de sección transversal">
      <button type="button" class="tab-btn active" data-section="rectangular">
        <svg viewBox="0 0 40 30" fill="none" aria-hidden="true">
          <path d="M6 4v22h28V4" stroke="{WALL}" stroke-width="2.5"></path>
          <rect x="7" y="12" width="26" height="13" fill="{WATER}"></rect>
          <path d="M6 12v14h28V12" stroke="{WET}" stroke-width="2.5"></path>
          <line x1="6" y1="12" x2="34" y2="12" stroke="{SURF}" stroke-width="2"></line>
        </svg>
        <div>
          <span class="tab-title">Rectangular</span>
          <span class="tab-sub">MEH: b = 2y · R = y/2</span>
        </div>
      </button>

      <button type="button" class="tab-btn" data-section="trapezoidal">
        <svg viewBox="0 0 40 30" fill="none" aria-hidden="true">
          <path d="M3 4l8 22h18l8-22" stroke="{WALL}" stroke-width="2.5"></path>
          <polygon points="6,12 11,25 29,25 34,12" fill="{WATER}"></polygon>
          <path d="M6 12l5 14h18l5-14" stroke="{WET}" stroke-width="2.5"></path>
          <line x1="6" y1="12" x2="34" y2="12" stroke="{SURF}" stroke-width="2"></line>
        </svg>
        <div>
          <span class="tab-title">Trapezoidal</span>
          <span class="tab-sub">MEH: b = 2y(√(1+z²) − z)</span>
        </div>
      </button>

      <button type="button" class="tab-btn" data-section="triangular">
        <svg viewBox="0 0 40 30" fill="none" aria-hidden="true">
          <path d="M4 4l16 22L36 4" stroke="{WALL}" stroke-width="2.5"></path>
          <polygon points="10,12 20,25 30,12" fill="{WATER}"></polygon>
          <path d="M10 12l10 14 10-14" stroke="{WET}" stroke-width="2.5"></path>
          <line x1="10" y1="12" x2="30" y2="12" stroke="{SURF}" stroke-width="2"></line>
        </svg>
        <div>
          <span class="tab-title">Triangular</span>
          <span class="tab-sub">MEH: z = 1 (vértice de 90°)</span>
        </div>
      </button>

      <button type="button" class="tab-btn" data-section="circular">
        <svg viewBox="0 0 40 30" fill="none" aria-hidden="true">
          <circle cx="20" cy="15" r="12" stroke="{WALL}" stroke-width="2.2"></circle>
          <path d="M8 15a12 12 0 0 0 24 0Z" fill="{WATER}"></path>
          <path d="M8 15a12 12 0 0 0 24 0" stroke="{WET}" stroke-width="2.6"></path>
          <line x1="8" y1="15" x2="32" y2="15" stroke="{SURF}" stroke-width="2"></line>
        </svg>
        <div>
          <span class="tab-title">Circular</span>
          <span class="tab-sub">MEH: y = D/2 (θ = 180°)</span>
        </div>
      </button>
    </nav>"""
rep_re(r"<body>.*?</nav>", HEADER)

# ---------------------------------------------------------------- 4. Tarjeta de parámetros
rep_re(r"<h2>\s*<svg[^>]*>.*?</svg>\s*Parámetros Geométricos\s*</h2>", "<h2>Parámetros geométricos</h2>")
rep('<button type="button" class="btn btn-secondary" id="btnReset" style="padding: 0.25rem 0.55rem; font-size: 0.75rem;">Reiniciar</button>',
    '<button type="button" class="btn btn-outline btn-sm" id="btnReset">Reiniciar</button>')
rep('<span class="switch-label">Modo Área Constante (A = cte)</span>', '<span class="switch-label">Modo área constante (A = cte)</span>')
rep("Activo: Al variar", "Activo: al variar", 5)
rep("Desactivado (Modo Libre):", "Desactivado (modo libre):")
rep_re(r'<button type="button" class="btn btn-optimal" id="btnApplyMEH">\s*<svg[^>]*>.*?</svg>\s*Ajustar a Máxima Eficiencia Hidráulica \(MEH\)\s*</button>',
       '<button type="button" class="btn btn-primary" id="btnApplyMEH">Ajustar a máxima eficiencia (MEH)</button>')

# ---------------------------------------------------------------- 5. Tarjeta del lienzo
rep("Sección Transversal Rectangular", "Sección transversal rectangular", 2)
rep("Sección Transversal Trapezoidal", "Sección transversal trapezoidal")
rep("Sección Transversal Triangular", "Sección transversal triangular")
rep("Sección Transversal Circular", "Sección transversal circular")
rep_re(r'<span style="font-size: 0\.78rem; color: var\(--text-muted\); font-family: var\(--font-mono\);" id="canvasRatioBadge">',
       '<span class="badge" id="canvasRatioBadge">')
LEGEND = """<div class="legend-bar">
            <span class="legend-item"><span class="swatch" style="background: rgba(47,111,159,0.25); border: 1px solid #2f6f9f;"></span><span>Área hidráulica <i>A</i></span></span>
            <span class="legend-item"><span class="swatch line" style="background: #d99a00;"></span><span>Perímetro mojado <i>P</i></span></span>
            <span class="legend-item"><span class="swatch line" style="background: #2f6f9f;"></span><span>Espejo de agua <i>T</i></span></span>
            <span class="legend-item"><span class="swatch line" style="background: #9ca3af;"></span><span>Borde libre</span></span>
            <span class="legend-item" id="legendExtraItem" style="display: flex;"><span class="swatch line" style="background: repeating-linear-gradient(90deg, #3f8f6b 0 5px, transparent 5px 8px);"></span><span>Semicírculo inscrito (MEH)</span></span>
          </div>"""
rep_re(r'<div class="legend-bar">(?:\s*<div class="legend-item".*?</div>)+\s*</div>', LEGEND)

# ---------------------------------------------------------------- 6. Propiedades hidráulicas
rep_re(r"<h2>\s*<svg[^>]*>.*?</svg>\s*Propiedades Hidráulicas\s*</h2>", "<h2>Propiedades hidráulicas</h2>")
rep_re(r'<div class="meh-banner is-optimal" id="mehBanner">.*?</div>\s*</div>',
       """<div class="status is-optimal" id="mehBanner" role="status">
              <span class="dot" aria-hidden="true"></span>
              <div class="status-text">
                <strong id="mehStatusTitle">Máxima eficiencia hidráulica alcanzada</strong>
                <span id="mehStatusSub">dP/dy ≈ 0: perímetro mojado mínimo y radio hidráulico máximo.</span>
              </div>
            </div>""")
rep_re(r'<div class="metrics-grid">.*?(?=\s*<!-- Fundamento Analítico -->)',
       """<div class="kpi-grid">
              <div class="kpi-card">
                <div class="kpi-title"><span>Área hidráulica <i>A</i></span><span>m²</span></div>
                <div class="kpi-value" id="valA">2.0000 m²</div>
                <div class="kpi-sub" id="subA">Sección mojada</div>
              </div>
              <div class="kpi-card">
                <div class="kpi-title"><span>Perímetro mojado <i>P</i></span><span>m</span></div>
                <div class="kpi-value" id="valP">4.0000 m</div>
                <div class="kpi-sub" id="subP">Fricción de contorno</div>
              </div>
              <div class="kpi-card kpi-key">
                <div class="kpi-title"><span>Radio hidráulico <i>R</i></span><span>m</span></div>
                <div class="kpi-value" id="valR">0.5000 m</div>
                <div class="kpi-sub" id="subR">MEH (y/2): 0.5000 m</div>
              </div>
              <div class="kpi-card">
                <div class="kpi-title"><span>Espejo de agua <i>T</i></span><span>m</span></div>
                <div class="kpi-value" id="valT">2.0000 m</div>
                <div class="kpi-sub" id="subT">Ancho superficial</div>
              </div>
              <div class="kpi-card" id="tileTheta" style="display: none; grid-column: 1 / -1;">
                <div class="kpi-title"><span>Ángulo central <i>θ</i></span><span class="badge" id="badgeThetaRegime">y &gt; r (θ &gt; 180°)</span></div>
                <div class="kpi-value" id="valTheta">242.5857° · 4.2339 rad</div>
                <div class="kpi-sub" id="subTheta">y/D = 0.7597 · θ = 2·arccos(1 − 2y/D)</div>
              </div>
            </div>""")
rep('<div class="theory-box" id="theoryBox">', '<div class="formulas-box theory-box" id="theoryBox">')
rep("Deducción Analítica (Sección Rectangular)", "Deducción analítica (sección rectangular)", 2)
rep("Deducción Analítica (Sección Trapezoidal)", "Deducción analítica (sección trapezoidal)")
rep("Deducción Analítica (Sección Triangular)", "Deducción analítica (sección triangular)")
rep("Geometría y Eficiencia en Sección Circular", "Geometría y eficiencia en sección circular")
rep("Máxima Eficiencia Hidráulica pura", "Máxima eficiencia hidráulica pura")

# ---------------------------------------------------------------- 7. Gráfica P(y) y R(y)
rep('<section class="card" style="margin-top: 1.25rem;" aria-label="Curvas de optimización dP/dy = 0">',
    '<section class="card" aria-label="Curvas de optimización dP/dy = 0">')
rep_re(r"<h2>\s*<svg[^>]*>.*?</svg>\s*Curva P\(y\) y R\(y\) para A = cte\s*</h2>", "<h2>Curvas P(y) y R(y) con A constante</h2>")
rep_re(r'<p style="margin: 0\.55rem 0 0;[^"]*" id="chartCaption">.*?</p>',
       """<div class="legend-bar">
              <span class="legend-item"><span class="swatch line" style="background: #d99a00;"></span><span>Perímetro <i>P</i>(<i>y</i>)</span></span>
              <span class="legend-item"><span class="swatch line" style="background: #111827;"></span><span>Radio hidráulico <i>R</i>(<i>y</i>)</span></span>
              <span class="legend-item"><span class="swatch line" style="background: repeating-linear-gradient(90deg, #3f8f6b 0 4px, transparent 4px 8px);"></span><span>MEH (<i>dP</i>/<i>dy</i> = 0)</span></span>
            </div>
            <p class="chart-caption" id="chartCaption">Con área <strong>A</strong> constante, el mínimo de <strong>P(y)</strong> coincide con el máximo de <strong>R(y) = A/P</strong>, justo donde <strong>dP/dy = 0</strong>.</p>""")

# ---------------------------------------------------------------- 8. Pie y cierre
rep_re(r"\n  </main>\n",
       """
    <footer class="sh-foot">
      <span><strong>SIMHID</strong> · Simuladores de Hidráulica · Grupo de investigación Smart Water Network, UTPL</span>
      <span>Geometría de la sección con área hidráulica constante; MEH: perímetro mojado mínimo (<i>dP</i>/<i>dy</i> = 0).</span>
    </footer>
  </main>
""")

# ---------------------------------------------------------------- 9. Textos del script
rep('mehStatusTitle.textContent = "¡MÁXIMA EFICIENCIA HIDRÁULICA ALCANZADA!";',
    'mehStatusTitle.textContent = "Máxima eficiencia hidráulica alcanzada";')
rep('mehStatusSub.textContent = `Condición cumplida: dP/dy ≈ 0 (${res.dPdy.toFixed(4)}) → Perímetro mínimo P y Radio Hidráulico máximo R.`;',
    'mehStatusSub.textContent = `dP/dy ≈ 0 (${res.dPdy.toFixed(4)}): perímetro mojado mínimo y radio hidráulico máximo.`;')
rep('mehStatusTitle.textContent = "Sección fuera del óptimo de eficiencia";', 'mehStatusTitle.textContent = "Sección fuera del óptimo";')
rep('const dir = res.dPdy > 0 ? "Disminuye y (o aumenta b)" : "Aumenta y (o disminuye b)";',
    'const dir = res.dPdy > 0 ? "disminuir y (o aumentar b)" : "aumentar y (o disminuir b)";')
rep('mehStatusSub.textContent = `Derivada actual dP/dy = ${res.dPdy.toFixed(4)} ≠ 0. Sugerencia: ${dir}.`;',
    'mehStatusSub.textContent = `dP/dy = ${res.dPdy.toFixed(4)} ≠ 0. Para acercarse al óptimo: ${dir}.`;')
rep('"y = r (Semicírculo exacto, θ = 180°)"', '"y = r (semicírculo, θ = 180°)"')
rep('"y < r (Ángulo central θ < 180°)"', '"y < r (θ < 180°)"')
rep('"y > r (Ángulo central reflejo θ > 180°)"', '"y > r (θ > 180°)"')
rep('valTheta.textContent = `${res.thetaDeg.toFixed(4)}°  |  ${res.theta.toFixed(4)} rad`;',
    'valTheta.textContent = `${res.thetaDeg.toFixed(4)}° · ${res.theta.toFixed(4)} rad`;')
rep('subTheta.textContent = `Relación y/D = ${res.ratioYD.toFixed(4)} • θ = 2·arccos(1 - 2y/D)`;',
    'subTheta.textContent = `y/D = ${res.ratioYD.toFixed(4)} · θ = 2·arccos(1 − 2y/D)`;')
rep('showToast("Sección ajustada a Máxima Eficiencia Hidráulica (dP/dy = 0)");', 'showToast("Sección ajustada a máxima eficiencia hidráulica (dP/dy = 0)");')
rep('showToast("Valores reiniciados a condiciones iniciales");', 'showToast("Valores iniciales restablecidos");')
rep('showToast("Figura PNG exportada correctamente");', 'showToast("Figura exportada en PNG");')

# ---------------------------------------------------------------- 10. Dibujo en canvas (reemplazos puntuales)
rep('function drawLabelPill(ctx, text, x, y, bg = "#ffffff", fg = "#0f172a", border = "#cbd5e1") {',
    'function drawLabelPill(ctx, text, x, y, bg = "#ffffff", fg = "#111827", border = "#d1d5db") {')
rep('ctx.font = "600 12px system-ui, -apple-system, sans-serif";', 'ctx.font = "500 12px Inter, Segoe UI, sans-serif";')
rep("ctx.lineWidth = 1.2;\n        ctx.beginPath();\n        ctx.roundRect(rx, ry, w, h, 5);",
    "ctx.lineWidth = 1;\n        ctx.beginPath();\n        ctx.roundRect(rx, ry, w, h, 3);")
# Error previo: la exportación PNG usa un canvas sin padre y parentElement era null.
rep("const rect = targetCanvas.parentElement.getBoundingClientRect();",
    "const rect = targetCanvas.parentElement ? targetCanvas.parentElement.getBoundingClientRect() : { width: 0, height: 0 };")
rep('"rgba(255,255,255,0.88)", "#0369a1", "#7dd3fc"', '"rgba(255,255,255,0.9)", "#24577d", "#2f6f9f"', 3)
rep('"rgba(255,255,255,0.9)", "#0369a1", "#7dd3fc"', '"rgba(255,255,255,0.9)", "#24577d", "#2f6f9f"')
rep('"#f0f9ff", "#0369a1", "#7dd3fc"', '"#ffffff", "#111827", "#d1d5db"', 4)
rep('"#f0f9ff", "#0284c7", "#bae6fd"', '"#ffffff", "#24577d", "#2f6f9f"', 4)
rep('"#ffffff", "#0f172a", "#94a3b8"', '"#ffffff", "#111827", "#d1d5db"', 3)
rep('"#ffffff", "#334155", "#cbd5e1"', '"#ffffff", "#374151", "#d1d5db"')
rep('"#f5f3ff", "#6d28d9", "#c4b5fd"', '"#ffffff", "#111827", "#9ca3af"', 2)
rep_re(r'"#f5f3ff",\s*"#6d28d9",\s*"#a78bfa"', '"#ffffff",\n            "#111827",\n            "#9ca3af"')
rep('"#ecfdf5", "#047857", "#6ee7b7"', '"#ffffff", "#111827", "#9ca3af"')
rep('ctx.strokeStyle = "#059669";\n          ctx.lineWidth = 2;\n          ctx.beginPath();\n          ctx.arc(cx, bottomY, Math.min(36',
    'ctx.strokeStyle = "#374151";\n          ctx.lineWidth = 1.6;\n          ctx.beginPath();\n          ctx.arc(cx, bottomY, Math.min(36')
rep('ctx.strokeStyle = "#64748b";\n          ctx.lineWidth = 5;', 'ctx.strokeStyle = "#9ca3af";\n          ctx.lineWidth = 4;', 3)
rep('y > r ? "rgba(124, 58, 237, 0.14)" : "rgba(124, 58, 237, 0.16)"', 'y > r ? "rgba(55, 65, 81, 0.06)" : "rgba(55, 65, 81, 0.06)"')
rep('ctx.strokeStyle = "#7c3aed";\n          ctx.lineWidth = 2.4;', 'ctx.strokeStyle = "#374151";\n          ctx.lineWidth = 1.8;')
rep('ctx.strokeStyle = "#7c3aed";\n          ctx.lineWidth = 1.8;\n          ctx.setLineDash([5, 4]);',
    'ctx.strokeStyle = "#6b7280";\n          ctx.lineWidth = 1.2;\n          ctx.setLineDash([5, 4]);')
rep('ctx.strokeStyle = "#7c3aed";\n            ctx.lineWidth = 1.6;', 'ctx.strokeStyle = "#374151";\n            ctx.lineWidth = 1.2;', 2)
rep("// 4. Perímetro Mojado P (naranja intenso)", "// 4. Perímetro mojado P (amarillo)")
rep("// 4. Perímetro Mojado P (naranja intenso sobre el arco mojado)", "// 4. Perímetro mojado P (amarillo, sobre el arco mojado)")
rep('drawArrow(ctx, dimDX, topY, dimDX, bottomY, "#475569");', 'drawArrow(ctx, dimDX, topY, dimDX, bottomY, "#374151");')

# ---------------------------------------------------------------- 11. Gráfica (reemplazos puntuales)
rep('ctx.fillStyle = "#047857";\n          ctx.font = "700 10px system-ui, sans-serif";\n          ctx.textAlign = "center";\n          ctx.fillText("MEH (dP/dy=0)", xOptPx, padT - 7);',
    'ctx.fillStyle = "#2f6b52";\n          ctx.font = "600 10px Inter, Segoe UI, sans-serif";\n          ctx.textAlign = "center";\n          ctx.fillText("MEH (dP/dy = 0)", xOptPx, padT - 7);')
rep('// Curva P(y) - Naranja\n        ctx.strokeStyle = "#ea580c";', '// Curva P(y): amarillo (mismo color que el perímetro mojado)\n        ctx.strokeStyle = "#d99a00";')
rep('// Curva R(y) = A/P - Verde\n        ctx.strokeStyle = "#059669";', '// Curva R(y) = A/P: gris oscuro\n        ctx.strokeStyle = "#111827";')
rep('ctx.fillStyle = "#059669";\n        ctx.beginPath();\n        ctx.arc(xCur, yCurR', 'ctx.fillStyle = "#111827";\n        ctx.beginPath();\n        ctx.arc(xCur, yCurR')
rep('ctx.font = "600 10px system-ui, sans-serif";\n        ctx.fillStyle = "#ea580c";\n        ctx.textAlign = "left";',
    'ctx.font = "500 10px Inter, Segoe UI, sans-serif";\n        ctx.fillStyle = "#8a6200";\n        ctx.textAlign = "left";')
rep('ctx.fillStyle = "#059669";\n        ctx.textAlign = "right";', 'ctx.fillStyle = "#111827";\n        ctx.textAlign = "right";')
rep('ctx.fillText(`Tirante y (m)  [Actual: ${yCurrent.toFixed(2)} m]`, padL + plotW / 2, H - 8);',
    'ctx.fillText(`Tirante y (m) · actual: ${yCurrent.toFixed(2)} m`, padL + plotW / 2, H - 8);')

# ---------------------------------------------------------------- 12. Exportación PNG
rep('''        ctx.fillStyle = "#0f172a";
        ctx.fillRect(0, 0, exportW, 54);
        ctx.fillStyle = "#ffffff";
        ctx.font = "bold 18px system-ui, sans-serif";
        ctx.fillText(`Máxima Eficiencia Hidráulica — ${canvasTitle.textContent}`, 24, 34);''',
    '''        ctx.fillStyle = "#fbbd08";
        ctx.fillRect(24, 12, 48, 4);
        ctx.fillStyle = "#111827";
        ctx.font = "700 18px Inter, Segoe UI, sans-serif";
        ctx.fillText(`Máxima eficiencia hidráulica — ${canvasTitle.textContent}`, 24, 40);''')
rep('ctx.fillStyle = "#f8fafc";\n        ctx.fillRect(0, 574, exportW, 106);\n        ctx.strokeStyle = "#cbd5e1";',
    'ctx.fillStyle = "#f9fafb";\n        ctx.fillRect(0, 574, exportW, 106);\n        ctx.strokeStyle = "#e5e7eb";')
rep('ctx.fillStyle = "#0f172a";\n        ctx.font = "bold 15px monospace";', 'ctx.fillStyle = "#111827";\n        ctx.font = "600 15px Inter, Segoe UI, sans-serif";')
rep('ctx.font = "14px system-ui, sans-serif";\n        ctx.fillStyle = res.isOptimal ? "#047857" : "#334155";',
    'ctx.font = "500 14px Inter, Segoe UI, sans-serif";\n        ctx.fillStyle = res.isOptimal ? "#2f6b52" : "#374151";')
rep('"CONDICIÓN DE MÁXIMA EFICIENCIA HIDRÁULICA (dP/dy ≈ 0)"', '"Condición de máxima eficiencia hidráulica (dP/dy ≈ 0)"')
rep('''        ctx.font = "12px system-ui, sans-serif";
        ctx.fillStyle = "#64748b";
        ctx.fillText("Leyenda: Azul = Espejo de agua (T) y Área (A) | Naranja = Perímetro mojado (P) | Gris = Borde libre", 24, 660);''',
    '''        ctx.font = "500 12px Inter, Segoe UI, sans-serif";
        ctx.fillStyle = "#6b7280";
        ctx.fillText("Azul: espejo de agua T y área A · Amarillo: perímetro mojado P · Gris: borde libre", 24, 660);
        ctx.textAlign = "right";
        ctx.fillText("SIMHID · Grupo Smart Water Network, UTPL", exportW - 24, 660);
        ctx.textAlign = "left";''')

# Redibujar cuando Inter termine de cargar (el canvas no espera a la fuente web)
rep('''      window.addEventListener("load", () => {
        syncTargetAreaFromCurrent();
        buildControls();
        renderAll();
      });''',
    '''      window.addEventListener("load", () => {
        syncTargetAreaFromCurrent();
        buildControls();
        renderAll();
        if (document.fonts && document.fonts.ready) {
          document.fonts.ready.then(() => {
            drawChannelCanvas(channelCanvas);
            drawOptimizationChart();
          });
        }
      });''')

# ---------------------------------------------------------------- 13. Mapeo global de colores y fuentes (solo dentro del script)
head, sep, script = t.partition("  <script>")
if not sep:
    raise SystemExit("no se encontró el script principal")
GLOBAL = [
    ("rgba(14, 165, 233, 0.22)", "rgba(47, 111, 159, 0.2)"),
    ("rgba(14, 165, 233, 0.24)", "rgba(47, 111, 159, 0.2)"),
    ('"#ea580c"', '"#d99a00"'),   # perímetro mojado P
    ('"#0284c7"', '"#2f6f9f"'),   # espejo de agua T
    ('"#0369a1"', '"#374151"'),   # cota y
    ('"#059669"', '"#3f8f6b"'),   # semicírculo inscrito y línea MEH
    ('"#7c3aed"', '"#374151"'),
    ('"#64748b"', '"#6b7280"'),
    ('"#475569"', '"#6b7280"'),
    ('"#94a3b8"', '"#9ca3af"'),   # contorno seco de la tubería
    ('"#334155"', '"#374151"'),   # cotas
    ('"#0f172a"', '"#111827"'),
    ('"#f1f5f9"', '"#f3f4f6"'),   # cuadrícula
    ('"#cbd5e1"', '"#d1d5db"'),
    ('"#f8fafc"', '"#f9fafb"'),
    ('"#047857"', '"#2f6b52"'),
    ("system-ui, -apple-system, sans-serif", "Inter, Segoe UI, sans-serif"),
    ("system-ui, sans-serif", "Inter, Segoe UI, sans-serif"),
]
for a, b in GLOBAL:
    script = script.replace(a, b)
t = head + sep + script


# ---------------------------------------------------------------- 13b. Ajustes tras revisión visual
# Texto del checkbox en un <span> (antes el flex separaba "(radio" de "y)").
for _txt in ['Mostrar semicírculo inscrito de referencia (radio <em>y</em>)',
             'Fijar también talud óptimo (<em>z = 1/√3 ≈ 0.5774</em>, semisexágono)']:
    _n = t.count(_txt)
    if _n != 1:
        raise SystemExit(f"checkbox: esperaba 1, hay {_n}: {_txt}")
    t = t.replace(_txt, f'<span>{_txt}</span>')

# La gráfica P(y)/R(y) pasa a la columna central, bajo el esquema, para equilibrar las alturas.
_m = re.search(r'\n\s*<!-- Gráfica P\(y\) y R\(y\) a Área Constante -->\s*<section class="card" aria-label="Curvas de optimización dP/dy = 0">.*?</section>', t, flags=re.S)
if not _m:
    raise SystemExit("no encontré la sección de la gráfica")
_chart = _m.group(0).strip()
t = t[:_m.start()] + t[_m.end():]
_canvas_open = '<section class="card" aria-label="Visualización geométrica del canal">'
if t.count(_canvas_open) != 1:
    raise SystemExit("no encontré la sección del lienzo")
_i = t.index(_canvas_open)
_j = t.index('</section>', _i) + len('</section>')
t = t[:_i] + '<div class="center-column">\n      ' + t[_i:_j] + '\n\n      ' + _chart + '\n      </div>' + t[_j:]
_css_anchor = '.results-column { display: flex; flex-direction: column; gap: 16px; min-width: 0; }'
if t.count(_css_anchor) != 1:
    raise SystemExit("no encontré la regla .results-column")
t = t.replace(_css_anchor, _css_anchor + '\n    .center-column { display: flex; flex-direction: column; gap: 16px; min-width: 0; }\n    .center-column .chart-wrapper { height: 260px; }')

# ---------------------------------------------------------------- 14. Verificaciones
low = t.lower()
for bad in ["bard", "firebase", "gemini", "generativelanguage", "postmessage", "btndownloadhtml", "downloadhtml",
            "linear-gradient(135deg", "#0284c7", "#0369a1", "#ea580c", "#7c3aed", "#059669", "#0f172a",
            "rgba(14, 165, 233", "rgba(124, 58, 237", "¡", "system-ui", "monospace", "btn-optimal", "btn-secondary",
            "meh-banner", "metric-tile", "naranja", "--font-mono"]:
    if bad in low:
        raise SystemExit(f"quedó un resto: {bad!r}")
emoji = re.findall(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u2B50\u2705\u274C]", t)
if emoji:
    raise SystemExit(f"quedan emojis: {set(emoji)!r}")

scripts = re.findall(r"<script>(.*?)</script>", t, flags=re.S)
if len(scripts) != 1:
    raise SystemExit(f"se esperaba 1 <script>, hay {len(scripts)}")
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
    fh.write(scripts[0])
    js_path = fh.name
chk = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
os.unlink(js_path)
if chk.returncode != 0:
    raise SystemExit("node --check falló:\n" + chk.stderr)

ids_js = set(re.findall(r'getElementById\("([^"]+)"\)', scripts[0]))
ids_js |= set(re.findall(r'bindPair\("([^"]+)", "([^"]+)"', scripts[0]) and
              [x for pair in re.findall(r'bindPair\("([^"]+)", "([^"]+)"', scripts[0]) for x in pair])
ids_doc = set(re.findall(r'\bid="([^"]+)"', t))
missing = sorted(i for i in ids_js if i not in ids_doc)
if missing:
    raise SystemExit(f"ids usados en el JS sin elemento: {missing}")
for cls in ["tab-btn", "control-badge", "is-optimal", "active-cte"]:
    if cls not in t:
        raise SystemExit(f"falta clase usada por el JS: {cls}")

dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(t, encoding="utf-8")
print("ok", dst, len(t), "| node --check ok | ids verificados:", len(ids_js))
