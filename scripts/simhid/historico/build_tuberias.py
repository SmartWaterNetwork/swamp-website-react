"""Genera la página SIMHID "Tuberías parcialmente llenas" a partir del HTML original.
Solo toca presentación (estructura, textos, colores) y elimina la descarga HTML;
la lógica de cálculo queda intacta."""
import re, sys, pathlib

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
    t, n = re.subn(pattern, new, t, flags=flags)
    if n != count:
        raise SystemExit(f"regex esperaba {count}, hubo {n}: {pattern[:90]!r}")


# ---------- <head>: estilos comunes + solo lo propio de esta herramienta ----------
TOOL_CSS = """  <link rel="stylesheet" href="../assets/simhid.css" />
  <style>
    .main-grid { display: grid; grid-template-columns: 360px 1fr; gap: 20px; align-items: start; }
    .visual-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 20px; align-items: stretch; }
    .main-grid > div, .visual-grid > * { min-width: 0; }
    @media (max-width: 1080px) { .main-grid { grid-template-columns: 1fr; } }
    @media (max-width: 1240px) { .visual-grid { grid-template-columns: 1fr; } }

    .pipe-summary-strip {
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
      border-top: 1px solid var(--sw-line); padding-top: 12px; margin-top: 4px; text-align: center;
    }
    .pipe-summary-strip span { display: block; font-size: 12px; color: var(--sw-muted); }
    .pipe-summary-strip strong { font-size: 15px; font-weight: 600; color: var(--sw-ink); font-variant-numeric: tabular-nums; }

    .bottom-grid { grid-template-columns: minmax(0, 0.78fr) minmax(0, 1.22fr); }
    .bottom-grid th, .bottom-grid td { padding: 6px 8px; }
    @media (max-width: 1240px) { .bottom-grid { grid-template-columns: 1fr; } }
    .svg-box {
      border: 1px solid var(--sw-line); border-radius: var(--radius-sm); padding: 10px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
  </style>"""
rep_re(r"  <style>.*?</style>", TOOL_CSS)
rep("<title>Hidráulica en Tuberías Circulares Parcialmente Llenas — Manning y Tensión Tractiva (τ)</title>",
    "<title>Tuberías parcialmente llenas · SIMHID · Smart Water Network UTPL</title>")

# ---------- Barra superior + encabezado ----------
ICON_IMG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>'
ICON_TABLE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M9 4v16"/></svg>'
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

  <div class="container">
    <header class="sh-head">
      <div>
        <div class="sh-rule"></div>
        <p class="sh-eyebrow">SIMHID · Tuberías</p>
        <h1>Tuberías parcialmente llenas</h1>
        <p class="sh-lead">Geometría hidráulica de la sección circular (<i>A</i>, <i>P</i>, <i>R</i>, <i>T</i>, <i>θ</i>), caudal y velocidad por Manning y tensión tractiva media para cualquier relación de llenado <i>y</i>/<i>D<sub>i</sub></i>.</p>
      </div>
      <div class="sh-actions">
        <button type="button" class="btn btn-outline" onclick="exportPNG()">{ICON_IMG}Exportar PNG</button>
        <button type="button" class="btn btn-outline" onclick="exportCSV()">{ICON_TABLE}Exportar CSV</button>
      </div>
    </header>"""
rep_re(r"<body>\s*<div class=\"container\">\s*<header>.*?</header>", HEADER)

# ---------- Títulos de tarjetas (frase normal, sin etiquetas de relleno) ----------
rep("""<span>1. Geometría de la Tubería</span>
            <span class="badge">Dimensiones físicas</span>""",
    """<h2>Geometría de la tubería</h2>""")
rep("""<span>2. Tirante de Agua y Condición Hidráulica</span>
            <span class="badge" id="regimeBadge">y &lt; r (θ &lt; 180°)</span>""",
    """<h2>Tirante y llenado</h2>
            <span class="badge" id="regimeBadge">y &lt; r (θ &lt; 180°)</span>""")
rep("""<span>3. Esquema Geométrico de la Sección y Resultados Hidráulicos</span>
            <span class="badge" id="thetaHeaderBadge">""",
    """<h2>Sección y resultados</h2>
            <span class="badge" id="thetaHeaderBadge">""")
rep("""<span>4. Curvas Hidráulicas Adimensionales (vs. Sección Llena)</span>
              <span class="badge">y/D<sub>i</sub> de 0 a 1</span>""",
    """<h2>Curvas adimensionales</h2>
              <span class="card-hint">Respecto a la sección llena</span>""")
rep("""<span>5. Tabla de Relaciones de Llenado (clic para seleccionar)</span>
              <span class="badge">Valores clave</span>""",
    """<h2>Relaciones de llenado</h2>
              <span class="card-hint">Clic en una fila para aplicarla</span>""")

# ---------- Etiquetas en minúscula de oración ----------
for a, b in [
    ("Diámetro Interno (<i>D<sub>i</sub></i>)", "Diámetro interno (<i>D<sub>i</sub></i>)"),
    ("Espesor de Pared (<i>e</i>)", "Espesor de pared (<i>e</i>)"),
    ("Relación de Llenado (<i>y / D<sub>i</sub></i>)", "Relación de llenado (<i>y / D<sub>i</sub></i>)"),
    ("Tirante Hidráulico (<i>y</i>)", "Tirante (<i>y</i>)"),
    ("<span>Material Referencia</span>", "<span>Material de referencia</span>"),
    ("<span>Peso Esp. <i>γ</i></span>", "<span>Peso específico <i>γ</i></span>"),
    ("<span>Área Mojada (<i>A</i>)</span><span>m²</span>", "<span>Área mojada <i>A</i></span><span>m²</span>"),
    ("<span>Perímetro Mojado (<i>P</i>)</span><span>m</span>", "<span>Perímetro mojado <i>P</i></span><span>m</span>"),
    ("<span>Radio Hidráulico (<i>R</i> = <i>A/P</i>)</span><span>m</span>", "<span>Radio hidráulico <i>R</i></span><span>m</span>"),
    ("<span>Ángulo Interno (<i>θ</i>)</span><span>deg / rad</span>", "<span>Ángulo central <i>θ</i></span><span>° / rad</span>"),
    ("<span>Velocidad Manning (<i>V</i>)</span><span>m/s</span>", "<span>Velocidad <i>V</i></span><span>m/s</span>"),
    ("<span>Caudal Manning (<i>Q</i>)</span><span>L/s (m³/s)</span>", "<span>Caudal <i>Q</i></span><span>L/s</span>"),
    ("<span>Tensión Tractiva Media (<i>τ</i> = <i>γ · R · S<sub>0</sub></i>)</span>\n                    <span>Pascales (Pa = N/m²)</span>",
     "<span>Tensión tractiva media <i>τ</i> = <i>γ</i> · <i>R</i> · <i>S<sub>0</sub></i></span>\n                    <span>Pa</span>"),
    ("<h4>Ecuaciones Fundamentales Aplicadas</h4>", "<h3>Ecuaciones utilizadas</h3>"),
]:
    rep(a, b)

rep('<div class="kpi-card highlight-q">', '<div class="kpi-card">', 2)
rep('<div class="kpi-card highlight-tau" style="grid-column: span 2;">', '<div class="kpi-card kpi-key" style="grid-column: span 2;">')

# ---------- Aviso de autolimpieza (sin emojis ni bloques de color) ----------
rep("""<div id="tauBanner" class="status-banner status-ok">
                <span id="tauBannerText">✔ Tensión tractiva adecuada para arrastre de sedimentos (τ ≥ 1.5 Pa).</span>
                <span id="froudeText">Fr = 1.25</span>""",
    """<div id="tauBanner" class="status status-ok" role="status">
                <span class="dot" aria-hidden="true"></span>
                <span class="status-text" id="tauBannerText">Cumple el criterio de autolimpieza (τ ≥ 1.5 Pa).</span>
                <span class="status-aside" id="froudeText">Fr = 1.25</span>""")
rep('banner.className = "status-banner status-ok";\n        bannerTxt.textContent = `✔ Tensión tractiva (τ = ${cur.tau.toFixed(2)} Pa) cumple criterio de autolimpieza (≥ 1.5 Pa).`;',
    'banner.className = "status status-ok";\n        bannerTxt.textContent = `Cumple el criterio de autolimpieza: τ = ${cur.tau.toFixed(2)} Pa ≥ 1.5 Pa.`;')
rep('banner.className = "status-banner status-warn";\n        bannerTxt.textContent = `⚠ Tensión tractiva límite (τ = ${cur.tau.toFixed(2)} Pa): verificar arrastre de arenas finas (1.0–1.5 Pa).`;',
    'banner.className = "status status-warn";\n        bannerTxt.textContent = `Valor límite: τ = ${cur.tau.toFixed(2)} Pa (1.0–1.5 Pa). Verificar el arrastre de arenas finas.`;')
rep('banner.className = "status-banner status-bad";\n        bannerTxt.textContent = `✖ Tensión tractiva baja (τ = ${cur.tau.toFixed(2)} Pa < 1.0 Pa): riesgo de sedimentación.`;',
    'banner.className = "status status-bad";\n        bannerTxt.textContent = `Riesgo de sedimentación: τ = ${cur.tau.toFixed(2)} Pa < 1.0 Pa.`;')
rep('"A presión / Lleno"', '"Sección llena"')

# ---------- Etiqueta de régimen: clases en vez de colores en línea ----------
rep_re(r'regBadge\.textContent = "y = r \(θ = 180° • MEH\)";\s*regBadge\.style\.background = "#d1fae5";\s*regBadge\.style\.color = "#065f46";',
       'regBadge.textContent = "y = r (θ = 180°) · MEH";\n        regBadge.className = "badge is-key";')
for txt, bg, fg in [("y < r (θ < 180°)", "#dbeafe", "#1e3a8a"),
                    ("y > r (θ > 180°)", "#f3e8ff", "#581c87"),
                    ("Sección Llena (θ = 360°)", "#ffedd5", "#9a3412")]:
    rep_re(r'regBadge\.textContent = "' + re.escape(txt) + r'";\s*regBadge\.style\.background = "' + bg +
           r'";\s*regBadge\.style\.color = "' + fg + '";',
           f'regBadge.textContent = "{txt.replace("Sección Llena", "Sección llena")}";\n        regBadge.className = "badge";')

# ---------- Esquema SVG: una paleta técnica sobria ----------
rep('<svg id="pipeSvg" viewBox="0 0 520 460" width="100%" style="max-width: 520px; height: auto;">',
    '<svg id="pipeSvg" viewBox="0 0 520 460" width="100%" style="max-width: 520px; height: auto;" font-family="Inter, Segoe UI, Arial, sans-serif" role="img" aria-label="Esquema de la sección circular parcialmente llena">')
for a, b, c in [
    ('stroke="#94a3b8" stroke-width="1.5" />\n                  </pattern>', 'stroke="#9ca3af" stroke-width="1.2" />\n                  </pattern>', 1),
    ('<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1d4ed8" />', '<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#374151" />', 1),
    ('<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#047857" />', '<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#374151" />', 1),
    ('<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#334155" />', '<path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#374151" />', 1),
    ('<rect x="0" y="0" width="520" height="460" fill="#ffffff" rx="10" />', '<rect x="0" y="0" width="520" height="460" fill="#ffffff" />', 1),
    ('<path id="pipeWallPath" fill="#e2e8f0" fill-rule="evenodd" stroke="#334155" stroke-width="2" />',
     '<path id="pipeWallPath" fill="#e5e7eb" fill-rule="evenodd" stroke="#374151" stroke-width="1.6" />', 1),
    ('fill="#f8fafc" stroke="#64748b" stroke-width="1.2" />', 'fill="#ffffff" stroke="#6b7280" stroke-width="1" />', 1),
    ('<path id="waterAreaPath" fill="rgba(14, 165, 233, 0.28)" />', '<path id="waterAreaPath" fill="rgba(47, 111, 159, 0.2)" />', 1),
    ('fill="rgba(124, 58, 237, 0.10)" stroke="#7c3aed" stroke-width="1.2" stroke-dasharray="4,3" />',
     'fill="rgba(55, 65, 81, 0.05)" stroke="#9ca3af" stroke-width="1" stroke-dasharray="4,3" />', 1),
    ('<path id="thetaArcPath" fill="none" stroke="#7c3aed" stroke-width="2.6" />', '<path id="thetaArcPath" fill="none" stroke="#374151" stroke-width="1.8" />', 1),
    ('stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="5,3" />', 'stroke="#6b7280" stroke-width="1.2" stroke-dasharray="5,3" />', 2),
    ('stroke="#ea580c" stroke-width="5.2" stroke-linecap="round" />', 'stroke="#d99a00" stroke-width="5" stroke-linecap="round" />', 1),
    ('<line id="waterSurfaceLine" stroke="#0284c7" stroke-width="3" />', '<line id="waterSurfaceLine" stroke="#2f6f9f" stroke-width="2.4" />', 1),
    ('<polygon id="waterTriangle" fill="#0284c7" />', '<polygon id="waterTriangle" fill="#2f6f9f" />', 1),
    ('stroke="#0f172a" stroke-width="1.5" />', 'stroke="#111827" stroke-width="1.2" />', 2),
    ('<circle cx="250" cy="225" r="3.5" fill="#0f172a" />', '<circle cx="250" cy="225" r="3" fill="#111827" />', 1),
    ('font-size="12" font-weight="700" fill="#0f172a">O</text>', 'font-size="12" font-weight="600" fill="#111827">O</text>', 1),
    ('<line id="midLine" stroke="#94a3b8"', '<line id="midLine" stroke="#9ca3af"', 1),
    ('<text id="midText" font-size="10.5" fill="#64748b" font-weight="600">', '<text id="midText" font-size="10.5" fill="#6b7280" font-weight="500">', 1),
    ('stroke="#1d4ed8" stroke-width="1" stroke-dasharray="3,2" />', 'stroke="#9ca3af" stroke-width="1" stroke-dasharray="3,2" />', 2),
    ('stroke="#047857" stroke-width="1" stroke-dasharray="3,2" />', 'stroke="#9ca3af" stroke-width="1" stroke-dasharray="3,2" />', 2),
    ('stroke="#334155" stroke-width="1" stroke-dasharray="3,2" />', 'stroke="#9ca3af" stroke-width="1" stroke-dasharray="3,2" />', 2),
    ('<line id="dimYLine" stroke="#1d4ed8" stroke-width="1.8"', '<line id="dimYLine" stroke="#374151" stroke-width="1.2"', 1),
    ('<line id="dimDiLine" stroke="#047857" stroke-width="1.8"', '<line id="dimDiLine" stroke="#374151" stroke-width="1.2"', 1),
    ('<line id="dimDeLine" stroke="#334155" stroke-width="1.6"', '<line id="dimDeLine" stroke="#374151" stroke-width="1.2"', 1),
    ('<rect id="dimYBg" rx="4" fill="#eff6ff" stroke="#93c5fd" stroke-width="1" />', '<rect id="dimYBg" rx="3" fill="#ffffff" stroke="#d1d5db" stroke-width="1" />', 1),
    ('<rect id="dimDiBg" rx="4" fill="#ecfdf5" stroke="#6ee7b7" stroke-width="1" />', '<rect id="dimDiBg" rx="3" fill="#ffffff" stroke="#d1d5db" stroke-width="1" />', 1),
    ('<rect id="dimDeBg" rx="4" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1" />', '<rect id="dimDeBg" rx="3" fill="#ffffff" stroke="#d1d5db" stroke-width="1" />', 1),
    ('<text id="dimYText" font-size="11.5" font-weight="700" fill="#1e3a8a"', '<text id="dimYText" font-size="11.5" font-weight="600" fill="#111827"', 1),
    ('<text id="dimDiText" font-size="11.5" font-weight="700" fill="#065f46"', '<text id="dimDiText" font-size="11.5" font-weight="600" fill="#111827"', 1),
    ('<text id="dimDeText" font-size="11" font-weight="700" fill="#1e293b"', '<text id="dimDeText" font-size="11" font-weight="600" fill="#111827"', 1),
    ('<rect id="labelTBg" rx="4" fill="#e0f2fe" stroke="#7dd3fc" stroke-width="1" />', '<rect id="labelTBg" rx="3" fill="#ffffff" stroke="#2f6f9f" stroke-width="1" />', 1),
    ('<text id="labelTText" font-size="11" font-weight="700" fill="#0369a1"', '<text id="labelTText" font-size="11" font-weight="600" fill="#24577d"', 1),
    ('<rect id="labelThetaBg" rx="5" fill="#f3e8ff" stroke="#c084fc" stroke-width="1.2" />', '<rect id="labelThetaBg" rx="3" fill="#ffffff" stroke="#9ca3af" stroke-width="1" />', 1),
    ('<text id="labelThetaText" font-size="11.5" font-weight="800" fill="#581c87"', '<text id="labelThetaText" font-size="11.5" font-weight="600" fill="#111827"', 1),
    ('<text id="labelWallText" font-size="10.5" font-weight="700" fill="#334155"', '<text id="labelWallText" font-size="11" font-weight="500" fill="#6b7280"', 1),
]:
    rep(a, b, c)
rep('wallTxt.textContent = `Sección Circular • Relación y/Di = ${cur.ratio.toFixed(3)} (${(cur.ratio * 100).toFixed(1)}%)`;',
    'wallTxt.textContent = `y/Di = ${cur.ratio.toFixed(3)} (${(cur.ratio * 100).toFixed(1)} %)`;')

LEGEND_SECTION = """<div class="legend-bar">
                <span class="legend-item"><span class="swatch" style="background: rgba(47,111,159,0.25); border: 1px solid #2f6f9f;"></span><span>Área mojada <i>A</i></span></span>
                <span class="legend-item"><span class="swatch line" style="background: #d99a00;"></span><span>Perímetro mojado <i>P</i></span></span>
                <span class="legend-item"><span class="swatch line" style="background: #2f6f9f;"></span><span>Espejo de agua <i>T</i></span></span>
                <span class="legend-item"><span class="swatch line" style="background: #374151;"></span><span>Ángulo central <i>θ</i></span></span>
                <span class="legend-item"><span class="swatch" style="background: #e5e7eb; border: 1px solid #374151;"></span><span>Pared <i>e</i></span></span>
              </div>"""
rep_re(r'<div class="legend-bar">\s*<span class="legend-item"><span class="swatch" style="background: rgba\(14,165,233,0\.35\).*?</div>', LEGEND_SECTION)

# ---------- Gráfico de curvas ----------
CURVES = {"#0284c7": "#2f6f9f", "#ea580c": "#d99a00", "#7c3aed": "#111827", "#047857": "#3f8f6b", "#1d4ed8": "#b5523b"}
rep('<svg id="chartSvg" viewBox="0 0 480 275" width="100%" style="height: auto;">',
    '<svg id="chartSvg" viewBox="0 0 480 275" width="100%" style="height: auto;" role="img" aria-label="Curvas adimensionales A, P, R, V y Q en función de y/Di">')
rep('<rect x="0" y="0" width="480" height="275" fill="#ffffff" rx="8" />', '<rect x="0" y="0" width="480" height="275" fill="#ffffff" />')
for cid, old in [("curveA", "#0284c7"), ("curveP", "#ea580c"), ("curveR", "#7c3aed"), ("curveV", "#047857"), ("curveQ", "#1d4ed8")]:
    rep_re(r'(<path id="' + cid + r'" fill="none" stroke=")' + old, r'\g<1>' + CURVES[old])
rep('<line id="chartCurrentLine" stroke="#0f172a" stroke-width="1.6" stroke-dasharray="4,3" />',
    '<line id="chartCurrentLine" stroke="#9ca3af" stroke-width="1.2" stroke-dasharray="4,3" />')
CHART_LEGEND = """<div class="legend-bar" style="margin-top: 6px;">
              <span class="legend-item"><span class="swatch line" style="background:#2f6f9f;"></span><span>A/A<sub>0</sub></span></span>
              <span class="legend-item"><span class="swatch line" style="background:#d99a00;"></span><span>P/P<sub>0</sub></span></span>
              <span class="legend-item"><span class="swatch line" style="background:#111827;"></span><span>R/R<sub>0</sub> = τ/τ<sub>0</sub></span></span>
              <span class="legend-item"><span class="swatch line" style="background:repeating-linear-gradient(90deg,#3f8f6b 0 5px,transparent 5px 8px);"></span><span>V/V<sub>0</sub></span></span>
              <span class="legend-item"><span class="swatch line" style="background:#b5523b;"></span><span>Q/Q<sub>0</sub></span></span>
            </div>"""
rep_re(r'<div class="legend-bar" style="margin-top: 6px;">.*?</div>', CHART_LEGEND)
for old, new in CURVES.items():
    rep(f'color: "{old}" }}', f'color: "{new}" }}')
rep('stroke="#e2e8f0" stroke-width="1" />`;', 'stroke="#f3f4f6" stroke-width="1" />`;', 2)
rep('font-size="10" fill="#64748b"', 'font-size="10" fill="#6b7280"', 2)
rep('stroke="#94a3b8" stroke-width="1.3" />`;', 'stroke="#9ca3af" stroke-width="1" />`;', 2)
rep('font-size="10.5" font-weight="700" fill="#334155"', 'font-size="10.5" font-weight="500" fill="#374151"', 2)
rep('Relación Hidráulica (X / X₀ respecto a tubo lleno)', 'Relación X / X₀ (respecto a sección llena)')
rep('table-wrap" style="max-height: 295px;"', 'table-wrap" style="max-height: 300px;"')
rep('<table>\n                <thead>', '<table class="is-clickable">\n                <thead>')
rep('<div class="visual-grid" style="margin-top: 16px;">', '<div class="visual-grid bottom-grid" style="margin-top: 16px;">')

# ---------- Pie de página ----------
rep_re(r'<div class="note-footer">.*?</div>',
       """<footer class="sh-foot">
      <span><strong>SIMHID</strong> · Simuladores de Hidráulica · Grupo de investigación Smart Water Network, UTPL</span>
      <span>Flujo uniforme y permanente (Manning). Tensión tractiva media <i>τ</i> = <i>γ R S<sub>0</sub></i>.</span>
    </footer>""")

# ---------- Sin descarga de HTML ----------
rep_re(r"\n    function downloadHTML\(\) \{.*?\n    \}\n", "\n")

# ---------- PNG exportado con la misma identidad ----------
rep('ctx.fillStyle = "#0f172a";\n        ctx.font = "bold 22px Segoe UI, sans-serif";\n        ctx.fillText("Hidráulica en Tuberías Circulares — Manning y Tensión Tractiva (τ)", 28, 38);',
    'ctx.fillStyle = "#fbbd08";\n        ctx.fillRect(28, 18, 48, 4);\n        ctx.fillStyle = "#111827";\n        ctx.font = "700 22px Inter, Segoe UI, sans-serif";\n        ctx.fillText("Tuberías parcialmente llenas — Manning y tensión tractiva", 28, 50);')
rep('ctx.fillStyle = "#f8fafc";\n        ctx.strokeStyle = "#cbd5e1";\n        ctx.lineWidth = 2;',
    'ctx.fillStyle = "#f9fafb";\n        ctx.strokeStyle = "#e5e7eb";\n        ctx.lineWidth = 1.5;')
rep('ctx.fillStyle = "#1e3a8a";\n        ctx.font = "bold 18px Segoe UI, sans-serif";\n        ctx.fillText("Parámetros y Resultados Hidráulicos", 674, 102);',
    'ctx.fillStyle = "#111827";\n        ctx.font = "700 18px Inter, Segoe UI, sans-serif";\n        ctx.fillText("Datos y resultados", 674, 102);')
rep('"--------------------------------------------------",', '"",')
rep('ctx.fillStyle = "#0f172a";\n        ctx.font = "600 15px Segoe UI, sans-serif";\n        lines.forEach',
    'ctx.fillStyle = "#111827";\n        ctx.font = "500 15px Inter, Segoe UI, sans-serif";\n        lines.forEach')
rep('ctx.fillStyle = "#581c87";\n            ctx.font = "bold 17px Segoe UI, sans-serif";',
    'ctx.fillStyle = "#111827";\n            ctx.font = "700 17px Inter, Segoe UI, sans-serif";')
rep('ctx.fillStyle = "#1e3a8a";\n            ctx.font = "bold 15.5px Segoe UI, sans-serif";',
    'ctx.fillStyle = "#24577d";\n            ctx.font = "600 15px Inter, Segoe UI, sans-serif";')
rep('ctx.fillStyle = "#1e293b";\n            ctx.font = "600 15px Segoe UI, sans-serif";',
    'ctx.fillStyle = "#374151";\n            ctx.font = "500 15px Inter, Segoe UI, sans-serif";')
rep("""        canvas.toBlob(function (pngBlob) {""",
    """        ctx.fillStyle = "#6b7280";
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        ctx.fillText("SIMHID · Grupo Smart Water Network, UTPL", 28, 640);

        canvas.toBlob(function (pngBlob) {""")

# ---------- Comprobaciones finales ----------
for bad in ["downloadHTML", "⬇", "🖼", "📊", "✔", "⚠", "✖", "linear-gradient(135deg", "#7c3aed", "#1d4ed8", "#ea580c", "#0284c7"]:
    if bad in t:
        raise SystemExit(f"quedó un resto: {bad!r}")

dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(t, encoding="utf-8")
print("ok", dst, len(t))
