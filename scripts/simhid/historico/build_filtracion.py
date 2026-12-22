"""Genera SIMHID 'Filtración y sección óptima' a partir del HTML original.
Solo presentación (estructura, textos, colores) + eliminación de la descarga HTML;
la lógica de cálculo queda intacta."""
import re, sys, pathlib, subprocess, tempfile, os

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


# Series de la comparativa
MF, MEH, OPT = "#b5523b", "#2f6f9f", "#111827"

# ---------- <head> ----------
TOOL_CSS = """  <link rel="stylesheet" href="../assets/simhid.css" />
  <style>
    .hidden { display: none !important; }

    /* Pestañas de sección: mismo lenguaje que el menú del sitio */
    .section-tabs {
      display: flex; flex-wrap: wrap; gap: 0 32px;
      border-bottom: 1px solid var(--sw-line); margin-bottom: 20px;
    }
    .tab-btn {
      background: none; border: 0; border-bottom: 3px solid transparent; margin-bottom: -1px;
      padding: 10px 0 12px; text-align: left; cursor: pointer; font-family: inherit;
    }
    .tab-btn strong {
      display: block; font-size: 12.5px; font-weight: 700; letter-spacing: 0.06em;
      text-transform: uppercase; color: var(--sw-muted); transition: color 0.15s;
    }
    .tab-btn span { display: block; margin-top: 2px; font-size: 12.5px; color: var(--sw-faint); }
    .tab-btn:hover strong, .tab-btn.active strong { color: var(--sw-ink); }
    .tab-btn.active { border-bottom-color: var(--sw-yellow); }
    .tab-btn:focus-visible { outline: 2px solid var(--sw-yellow-hover); outline-offset: 2px; }

    .main-grid { display: grid; grid-template-columns: 360px 1fr; gap: 20px; align-items: start; }
    .main-grid > div { min-width: 0; }
    @media (max-width: 1120px) { .main-grid { grid-template-columns: 1fr; } }

    .card-subtitle { border-top: 1px solid var(--sw-line); padding-top: 18px; margin-top: 6px; }

    /* Tarjetas MF / MEH / Óptima: blancas con filete del color de la serie */
    .criterios-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px; }
    @media (max-width: 980px) { .criterios-grid { grid-template-columns: 1fr; } }
    .criterio-card {
      --serie: var(--sw-faint);
      background: #fff; border: 1px solid var(--sw-line); border-top: 3px solid var(--serie);
      border-radius: var(--radius-sm); padding: 12px 14px;
    }
    .criterio-card.mf { --serie: """ + MF + """; }
    .criterio-card.meh { --serie: """ + MEH + """; }
    .criterio-card.opt { --serie: """ + OPT + """; }
    .criterio-header {
      display: flex; justify-content: space-between; align-items: baseline; gap: 8px;
      margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid var(--sw-line);
    }
    .criterio-header strong { font-size: 14px; font-weight: 700; color: var(--sw-ink); }
    .criterio-tag { font-size: 12px; color: var(--sw-muted); text-align: right; }
    .metric-row {
      display: flex; justify-content: space-between; align-items: baseline; gap: 8px;
      font-size: 13px; padding: 2.5px 0; font-variant-numeric: tabular-nums;
    }
    .metric-row span.lbl { color: var(--sw-muted); }
    .metric-row strong.val { color: var(--sw-ink); font-weight: 600; }

    .visual-row { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 20px; align-items: stretch; }
    .visual-row > * { min-width: 0; }
    @media (max-width: 1260px) { .visual-row { grid-template-columns: 1fr; } }
    .svg-box {
      border: 1px solid var(--sw-line); border-radius: var(--radius-sm); padding: 10px;
      display: flex; flex-direction: column; align-items: center;
    }

    .comp-table th:first-child, .comp-table td:first-child { text-align: left; }
    .comp-table td:first-child { color: var(--sw-ink); font-weight: 500; }
    .comp-table tbody tr { cursor: default; }
    .mk { display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 6px; vertical-align: 1px; }

    .note-box {
      margin-top: 12px; padding: 10px 12px; background: var(--sw-bg);
      border: 1px solid var(--sw-line); border-radius: var(--radius-sm);
      font-size: 13px; color: var(--sw-text);
    }
  </style>"""
rep_re(r"  <style>.*?</style>", TOOL_CSS)
rep("<title>Mínima Filtración, Máxima Eficiencia Hidráulica y Sección Óptima — 4 Secciones</title>",
    "<title>Filtración y sección óptima · SIMHID · Smart Water Network UTPL</title>")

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
        <p class="sh-eyebrow">SIMHID · Canales abiertos</p>
        <h1>Filtración y sección óptima</h1>
        <p class="sh-lead">Compara la sección de mínima filtración, la de máxima eficiencia hidráulica y una sección óptima intermedia en canales rectangulares, trapezoidales, triangulares y circulares.</p>
      </div>
      <div class="sh-actions">
        <button type="button" class="btn btn-outline" onclick="exportPNG()">{ICON_IMG}Exportar PNG</button>
        <button type="button" class="btn btn-outline" onclick="exportCSV()">{ICON_TABLE}Exportar CSV</button>
      </div>
    </header>"""
rep_re(r"<body>\s*<div class=\"container\">\s*<header>.*?</header>", HEADER)

# ---------- Pestañas ----------
rep('<div class="section-tabs">', '<div class="section-tabs" role="tablist" aria-label="Tipo de sección">')
for old, new in [("1. Canal Rectangular", "Rectangular"), ("2. Canal Trapezoidal", "Trapezoidal"),
                 ("3. Canal Triangular", "Triangular"), ("4. Sección Circular", "Circular")]:
    rep(f"<strong>{old}</strong>", f"<strong>{new}</strong>")
rep('<span>Talud <i>z</i> (<i>z</i> H : 1 V), <i>b</i> y <i>y</i></span>', '<span>Talud <i>z</i>, ancho <i>b</i> y tirante <i>y</i></span>')
rep('<span>Talud <i>z</i> (<i>z</i> H : 1 V) y tirante <i>y</i></span>', '<span>Talud <i>z</i> y tirante <i>y</i></span>')
rep('<span>Diámetro <i>D</i> (o <i>D<sub>i</sub></i>) y ángulo central <i>θ</i></span>', '<span>Diámetro <i>D</i> y ángulo central <i>θ</i></span>')

# ---------- Títulos de tarjetas ----------
rep("""<div class="card-title">
            <span>1. Criterio de Diseño y Datos de Entrada</span>
            <span class="badge" id="secBadge">Rectangular</span>""",
    """<div class="card-title">
            <h2>Datos de diseño</h2>
            <span class="badge" id="secBadge">Rectangular</span>""")
rep("""<div class="card-title" style="margin-top: 14px; font-size: 0.92rem;">
            <span>2. Parámetros de Mínima Filtración (MF)</span>
            <span class="badge" style="background: var(--mf-light); color: #92400e;">Filtro / Talud</span>""",
    """<div class="card-title card-subtitle">
            <h2>Criterio de mínima filtración</h2>""")
rep("""<span>3. Comparativa: Mínima Filtración (MF), Máxima Eficiencia (MEH) y Sección Óptima</span>
            <span class="badge" id="summaryHeaderBadge">Promedio Geométrico / Paramétrico</span>""",
    """<h2>Comparación de criterios</h2>
            <span class="card-hint">Mínima filtración, máxima eficiencia y sección óptima</span>""")

# ---------- Etiquetas y opciones en minúscula de oración ----------
for a, b in [
    ("<span>Modo de Especificación del Usuario</span>", "<span>Modo de cálculo</span>"),
    ('<option value="Q" selected>A partir de Caudal de Diseño (Q) y Pendiente (S₀)</option>', '<option value="Q" selected>Caudal de diseño Q y pendiente S₀</option>'),
    ('<option value="A">A partir de Área Hidráulica Fija (A)</option>', '<option value="A">Área hidráulica fija A</option>'),
    ('<option value="Y">A partir de Tirante Base / Referencia (y_ref)</option>', '<option value="Y">Tirante de referencia</option>'),
    ("<span>Caudal de Diseño (<i>Q</i>)</span>", "<span>Caudal de diseño (<i>Q</i>)</span>"),
    ("<span>Área Hidráulica (<i>A</i>)</span>", "<span>Área hidráulica (<i>A</i>)</span>"),
    ("<span>Tirante de Referencia (<i>y<sub>ref</sub></i>)</span>", "<span>Tirante de referencia (<i>y<sub>ref</sub></i>)</span>"),
    ("<span>Talud Lateral (<i>z</i> = H : 1 V)</span>", "<span>Talud lateral <i>z</i> (H : 1 V)</span>"),
    ("<span>Relación o Ancho MF</span>\n              <span class=\"sub\">Criterio de filtración</span>", "<span>Definición del ancho</span>"),
    ('<option value="ratio_by" selected>Relación b/y de Mínima Filtración (b_MF / y_MF)</option>', '<option value="ratio_by" selected>Relación b/y fija</option>'),
    ('<option value="fixed_b">Ancho de plantilla fijo b_MF (m)</option>', '<option value="fixed_b">Ancho de plantilla fijo</option>'),
    ("<span>Ancho de Fondo Fijo (<i>b<sub>MF</sub></i>)</span>", "<span>Ancho de fondo (<i>b<sub>MF</sub></i>)</span>"),
    ("<span>Talud Mínima Filtración (<i>z<sub>MF</sub></i>)</span>", "<span>Talud (<i>z<sub>MF</sub></i>)</span>"),
    ("<span>Relación de Llenado MF (<i>y/D</i>)<sub>MF</sub></span>", "<span>Relación de llenado (<i>y/D</i>)<sub>MF</sub></span>"),
    ('<span class="sub">Ej. 0.30–0.45</span>', '<span class="sub">usual 0.30–0.45</span>'),
    ("<span>Ponderación Sección Óptima</span>", "<span>Peso de MF en la sección óptima</span>"),
]:
    rep(a, b)
rep('<div class="preset-pills">', '<div class="preset-bar">', 2)
rep('<button class="pill-btn"', '<button type="button" class="btn-preset"', 8)

# ---------- Tarjetas de criterios ----------
rep("""<strong>Mínima Filtración (MF)</strong>
                <span class="criterio-tag">Menor P / Filtración</span>""",
    """<strong>Mínima filtración</strong>
                <span class="criterio-tag">MF</span>""")
rep("""<strong>Máx. Eficiencia (MEH)</strong>
                <span class="criterio-tag">dP/dy = 0 • R máx</span>""",
    """<strong>Máxima eficiencia</strong>
                <span class="criterio-tag">MEH · R máximo</span>""")
rep("""<strong>Sección Óptima (Prom.)</strong>
                <span class="criterio-tag" id="optTag">Promedio MF–MEH</span>""",
    """<strong>Sección óptima</strong>
                <span class="criterio-tag" id="optTag">Promedio MF–MEH</span>""")

# ---------- Esquema SVG ----------
rep('<svg id="compSvg" viewBox="0 0 540 370" width="100%" style="max-width: 540px; height: auto;">',
    '<svg id="compSvg" viewBox="0 0 540 370" width="100%" style="max-width: 540px; height: auto;" font-family="Inter, Segoe UI, Arial, sans-serif" role="img" aria-label="Superposición de las secciones de mínima filtración, máxima eficiencia y óptima">')
rep('<rect x="0" y="0" width="540" height="370" fill="#ffffff" rx="10" />', '<rect x="0" y="0" width="540" height="370" fill="#ffffff" />')
rep('font-size="13" font-weight="700" fill="#0f172a" text-anchor="middle" id="svgTitleText">Superposición Geométrica Comparativa</text>',
    'font-size="12" font-weight="500" fill="#6b7280" text-anchor="middle" id="svgTitleText">Superposición de las tres secciones (misma escala)</text>')
for a, b in [
    ('<polygon id="svgMFArea" fill="rgba(217, 119, 6, 0.16)" stroke="#d97706" stroke-width="2.2" stroke-dasharray="6,3" />',
     f'<polygon id="svgMFArea" fill="rgba(181, 82, 59, 0.08)" stroke="{MF}" stroke-width="1.4" stroke-dasharray="6,3" />'),
    ('<polyline id="svgMFPerim" fill="none" stroke="#d97706" stroke-width="3.2" />',
     f'<polyline id="svgMFPerim" fill="none" stroke="{MF}" stroke-width="2.6" stroke-dasharray="7,3" />'),
    ('<polygon id="svgMEHArea" fill="rgba(4, 120, 87, 0.16)" stroke="#047857" stroke-width="2.2" />',
     f'<polygon id="svgMEHArea" fill="rgba(47, 111, 159, 0.14)" stroke="{MEH}" stroke-width="1.4" />'),
    ('<polyline id="svgMEHPerim" fill="none" stroke="#047857" stroke-width="3.2" />',
     f'<polyline id="svgMEHPerim" fill="none" stroke="{MEH}" stroke-width="2.6" />'),
    ('<polygon id="svgOptArea" fill="rgba(124, 58, 237, 0.22)" stroke="#7c3aed" stroke-width="2.6" />',
     f'<polygon id="svgOptArea" fill="rgba(17, 24, 39, 0.06)" stroke="{OPT}" stroke-width="1.6" />'),
    ('<polyline id="svgOptPerim" fill="none" stroke="#7c3aed" stroke-width="4.2" />',
     f'<polyline id="svgOptPerim" fill="none" stroke="{OPT}" stroke-width="3" />'),
    ('<line id="svgMFTop" stroke="#d97706" stroke-width="1.6" stroke-dasharray="3,2" />',
     f'<line id="svgMFTop" stroke="{MF}" stroke-width="1.4" stroke-dasharray="3,2" />'),
    ('<line id="svgMEHTop" stroke="#047857" stroke-width="1.8" />', f'<line id="svgMEHTop" stroke="{MEH}" stroke-width="1.6" />'),
    ('<line id="svgOptTop" stroke="#7c3aed" stroke-width="2.2" />', f'<line id="svgOptTop" stroke="{OPT}" stroke-width="1.8" />'),
]:
    rep(a, b)
rep_re(r'<div class="legend-bar">\s*<span class="legend-item"><span class="swatch" style="background: #d97706;">.*?</div>',
       f"""<div class="legend-bar">
                <span class="legend-item"><span class="swatch line" style="background: repeating-linear-gradient(90deg,{MF} 0 6px,transparent 6px 9px);"></span><span>Mínima filtración (MF)</span></span>
                <span class="legend-item"><span class="swatch line" style="background: {MEH};"></span><span>Máxima eficiencia (MEH)</span></span>
                <span class="legend-item"><span class="swatch line" style="background: {OPT};"></span><span>Sección óptima</span></span>
              </div>""")

# Etiquetas dinámicas del SVG
rep('font-size="11.5" font-weight="700" fill="#92400e">MF:', f'font-size="11.5" font-weight="600" fill="{MF}">MF:')
rep('font-size="11.5" font-weight="700" fill="#065f46">MEH:', f'font-size="11.5" font-weight="600" fill="{MEH}">MEH:')
rep('font-size="11.5" font-weight="700" fill="#5b21b6">Óptima:', f'font-size="11.5" font-weight="600" fill="{OPT}">Óptima:')
rep('font-size="11.5" font-weight="700" fill="#1e293b">Q (MF / MEH / Ópt):', 'font-size="11.5" font-weight="500" fill="#374151">Q (MF / MEH / Ópt):')

# ---------- Tabla comparativa ----------
rep("""<div class="table-wrap">
                <table>""", """<div class="table-wrap">
                <table class="comp-table">""")
rep('<th style="color:#92400e;">MF</th>', f'<th><span class="mk" style="background:{MF};"></span>MF</th>')
rep('<th style="color:#065f46;">MEH</th>', f'<th><span class="mk" style="background:{MEH};"></span>MEH</th>')
rep('<th style="color:#5b21b6;">Óptima</th>', f'<th><span class="mk" style="background:{OPT};"></span>Óptima</th>')

# Nota del método (texto dinámico)
rep("La Sección Óptima promedia <i>y</i> y <i>b</i> (", "La sección óptima promedia <i>y</i> y <i>b</i> (")
rep("La Sección Óptima promedia <i>y</i> y <i>b</i>.`", "La sección óptima promedia <i>y</i> y <i>b</i>.`")
rep("La Sección Óptima promedia el tirante", "La sección óptima promedia el tirante")
rep("La Sección Óptima promedia <i>D</i>", "La sección óptima promedia <i>D</i>")

# ---------- Pie ----------
rep_re(r'<div class="footer-note">.*?</div>',
       """<footer class="sh-foot">
      <span><strong>SIMHID</strong> · Simuladores de Hidráulica · Grupo de investigación Smart Water Network, UTPL</span>
      <span>Flujo uniforme (Manning). La sección óptima es el promedio ponderado de las dimensiones de MF y MEH.</span>
    </footer>""")

# ---------- Sin descarga de HTML ----------
rep_re(r"\n    function downloadHTML\(\) \{.*?\n    \}\n", "\n")

# ---------- PNG exportado ----------
rep("""ctx.fillStyle = "#0f172a";
        ctx.font = "bold 20px Segoe UI, sans-serif";
        ctx.fillText(`Comparativa MF vs. MEH vs. Sección Óptima — Canal ${currentSection.toUpperCase()}`, 26, 36);

        ctx.drawImage(img, 20, 52, 620, 425);

        ctx.fillStyle = "#f8fafc";
        ctx.strokeStyle = "#cbd5e1";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(660, 62, 455, 415, 12);""",
    """const secName = { rectangular: "rectangular", trapezoidal: "trapezoidal", triangular: "triangular", circular: "circular" }[currentSection];
        ctx.fillStyle = "#fbbd08";
        ctx.fillRect(26, 18, 48, 4);
        ctx.fillStyle = "#111827";
        ctx.font = "700 20px Inter, Segoe UI, sans-serif";
        ctx.fillText(`Filtración y sección óptima — sección ${secName}`, 26, 50);

        ctx.drawImage(img, 20, 66, 620, 425);

        ctx.fillStyle = "#f9fafb";
        ctx.strokeStyle = "#e5e7eb";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.roundRect(660, 76, 455, 415, 12);""")
rep("""ctx.font = "bold 14px Segoe UI, sans-serif";
        ctx.fillStyle = "#1e3a8a";
        ctx.fillText("Variable", 680, 95);
        ctx.fillStyle = "#92400e";
        ctx.fillText("MF", 845, 95);
        ctx.fillStyle = "#065f46";
        ctx.fillText("MEH", 930, 95);
        ctx.fillStyle = "#5b21b6";
        ctx.fillText("Óptima", 1015, 95);

        ctx.font = "600 13.5px Segoe UI, sans-serif";""",
    f"""ctx.font = "700 14px Inter, Segoe UI, sans-serif";
        ctx.fillStyle = "#111827";
        ctx.fillText("Variable", 680, 109);
        ctx.fillStyle = "{MF}";
        ctx.fillText("MF", 845, 109);
        ctx.fillStyle = "{MEH}";
        ctx.fillText("MEH", 930, 109);
        ctx.fillStyle = "{OPT}";
        ctx.fillText("Óptima", 1015, 109);

        ctx.font = "500 13.5px Inter, Segoe UI, sans-serif";""")
rep("""const yPos = 124 + idx * 28;
          ctx.fillStyle = "#0f172a";
          ctx.fillText(cells[0], 680, yPos);
          ctx.fillStyle = "#92400e";
          ctx.fillText(cells[1], 845, yPos);
          ctx.fillStyle = "#065f46";
          ctx.fillText(cells[2], 930, yPos);
          ctx.fillStyle = "#5b21b6";
          ctx.fillText(cells[3], 1015, yPos);
        });
""",
    """const yPos = 138 + idx * 28;
          ctx.fillStyle = "#374151";
          ctx.fillText(cells[0], 680, yPos);
          ctx.fillStyle = "#111827";
          ctx.fillText(cells[1], 845, yPos);
          ctx.fillText(cells[2], 930, yPos);
          ctx.fillText(cells[3], 1015, yPos);
        });

        ctx.fillStyle = "#6b7280";
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        ctx.fillText("SIMHID · Grupo Smart Water Network, UTPL", 26, 580);
""")

# ---------- Comprobaciones ----------
emoji = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
m = emoji.search(t)
if m:
    raise SystemExit(f"quedó un emoji: {m.group()!r}")
# ---------- Corrección de un error del original: la sección circular no se dibujaba ----------
# applyShape asignaba "d" a elementos <polygon>; se cambia el elemento a <path> (y de vuelta) según la forma.
rep("""      function applyShape(polyEl, perimEl, topEl, g) {
        if (g.isPath) {""",
"""      function swapTag(el, tag) {
        if (el.tagName.toLowerCase() === tag) return el;
        const ns = "http://www.w3.org/2000/svg";
        const nu = document.createElementNS(ns, tag);
        for (const a of Array.from(el.attributes)) {
          if (a.name !== "points" && a.name !== "d") nu.setAttribute(a.name, a.value);
        }
        el.replaceWith(nu);
        return nu;
      }

      function applyShape(polyEl, perimEl, topEl, g) {
        polyEl = swapTag(polyEl, g.isPath ? "path" : "polygon");
        perimEl = swapTag(perimEl, g.isPath ? "path" : "polyline");
        if (g.isPath) {""")

# ---------- Etiquetas del esquema legibles: una por línea y a mayor tamaño ----------
rep('<svg id="compSvg" viewBox="0 0 540 370"', '<svg id="compSvg" viewBox="0 0 540 420"')
rep('<rect x="0" y="0" width="540" height="370" fill="#ffffff" />', '<rect x="0" y="0" width="540" height="420" fill="#ffffff" />')
rep_re(r'<text x="24" y="342" font-size="11\.5" font-weight="600" fill="#b5523b">',
       '<text x="24" y="346" font-size="14" font-weight="600" fill="#b5523b">')
rep_re(r'<text x="24" y="358" font-size="11\.5" font-weight="600" fill="#2f6f9f">',
       '<text x="24" y="364" font-size="14" font-weight="600" fill="#2f6f9f">')
rep_re(r'<text x="295" y="342" font-size="11\.5" font-weight="600" fill="#111827">',
       '<text x="24" y="382" font-size="14" font-weight="600" fill="#111827">')
rep_re(r'<text x="295" y="358" font-size="11\.5" font-weight="500" fill="#374151">',
       '<text x="24" y="404" font-size="14" font-weight="500" fill="#374151">')

for bad in ["downloadHTML", "linear-gradient(135deg", "pill-btn", "--mf-light",
            "#7c3aed", "#1d4ed8", "#ea580c", "#0284c7", "#5b21b6", "#047857", "#065f46", "#d97706", "#92400e"]:
    if bad.lower() in t.lower():
        raise SystemExit(f"quedó un resto: {bad!r}")

scripts = re.findall(r"<script>(.*?)</script>", t, flags=re.S)
if len(scripts) != 1:
    raise SystemExit(f"esperaba 1 <script>, hay {len(scripts)}")
js = scripts[0]
fd, jsfile = tempfile.mkstemp(suffix=".js")
with os.fdopen(fd, "w", encoding="utf-8") as fh:
    fh.write(js)
r = subprocess.run(["node", "--check", jsfile], capture_output=True, text=True)
os.remove(jsfile)
if r.returncode != 0:
    raise SystemExit("node --check falló:\n" + r.stderr)

html_ids = set(re.findall(r'\bid="([^"]+)"', t))
js_ids = set(re.findall(r'getElementById\("([^"]+)"\)', js))
js_ids |= {"tab-" + s for s in ["rectangular", "trapezoidal", "triangular", "circular"]}
js_ids |= set(re.findall(r'renderMetricCard\("([^"]+)"', js))
missing = sorted(js_ids - html_ids)
if missing:
    raise SystemExit(f"ids usados en JS que no existen en el HTML: {missing}")

dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(t, encoding="utf-8")
print(f"ok {dst} {len(t)} bytes · node --check OK · {len(js_ids)} ids verificados")
