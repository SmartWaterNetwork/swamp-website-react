/*
 * SIMHID — funciones comunes de los cinco simuladores.
 * Validación de entradas, ayudas, pestañas, formato numérico y exportación CSV/PNG.
 * Los textos entre $t(...) se traducen con assets/i18n.js y el i18n.js de cada simulador.
 * No necesita internet ni bibliotecas externas.
 */
(function () {
  "use strict";

  // Datos de publicación. Se editan solo aquí y aparecen en el pie de todas las páginas.
  // autores, licencia y contacto se muestran únicamente cuando están completos.
  const META = {
    version: "1.2.0",
    fecha: $t("23 de diciembre de 2026"),
    anio: "2026",
    autores: "Benavides-Muñoz, H.M., Benavides-Ortega, L.M., Quiñones-Cuenca, L.S.",
    autoresCorto: "Benavides-Muñoz et al.",
    licencia: "",
    contacto: ""
  };

  const $ = (id) => document.getElementById(id);

  // Separador de los rangos: «0 a 200», «0 to 200»
  const TO = window.SIMHID_I18N.lang === "en" ? " to " : " a ";

  // ---------- Formato ----------
  // Punto decimal, espacio fino para los miles y signo menos tipográfico. Nunca devuelve «-0».
  function f(x, d = 2) {
    if (x === null || x === undefined || !isFinite(x)) return "—";
    x = Number(x.toPrecision(12)); // evita que el ruido de cálculo cambie el redondeo
    let s = Math.abs(x).toFixed(d);
    const neg = x < 0 && Number(s) !== 0;
    let [i, dec] = s.split(".");
    if (i.length > 4) i = i.replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f");
    return (neg ? "\u2212" : "") + i + (dec ? "." + dec : "");
  }

  // Textos con subíndices «_{x}» y superíndices «^{x}», para HTML, SVG, lienzo y CSV.
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const parts = (s) => String(s).split(/([_^]\{[^}]*\})/).filter(Boolean).map((t) => {
    const m = t.match(/^([_^])\{([^}]*)\}$/);
    return m ? { k: m[1], t: m[2] } : { k: "", t };
  });
  const html = (s) => parts(s).map((p) => p.k === "_" ? `<sub>${esc(p.t)}</sub>` : p.k === "^" ? `<sup>${esc(p.t)}</sup>` : esc(p.t)).join("");
  const plain = (s) => parts(s).map((p) => (p.k ? p.k : "") + p.t).join("");
  function svg(s, size = 11) {
    let back = 0;
    return parts(s).map((p) => {
      const dy = p.k === "_" ? 3 : p.k === "^" ? -4 : 0;
      const move = dy - back;
      back = dy;
      return `<tspan${move ? ` dy="${move}"` : ""}${p.k ? ` font-size="${(size * 0.75).toFixed(1)}"` : ""}>${esc(p.t)}</tspan>`;
    }).join("");
  }
  function drawRich(ctx, s, x, y, weight, size, color) {
    ctx.fillStyle = color;
    ctx.textAlign = "left";
    let cx = x;
    parts(s).forEach((p) => {
      ctx.font = `${weight} ${p.k ? size * 0.75 : size}px Inter, Segoe UI, sans-serif`;
      ctx.fillText(p.t, cx, y + (p.k === "_" ? size * 0.25 : p.k === "^" ? -size * 0.35 : 0));
      cx += ctx.measureText(p.t).width;
    });
    return cx - x;
  }

  // ---------- Validación ----------
  // Cada casilla declara min, max, data-name y, si hace falta, data-fix (qué hacer) y
  // data-wmin / data-wmax / data-wmsg (posible pero inusual: se calcula y se advierte).
  function setMsg(el, kind, text) {
    const m = $(el.id + "-msg");
    el.classList.toggle("is-bad", kind === "bad");
    if (kind === "bad") el.setAttribute("aria-invalid", "true");
    else el.removeAttribute("aria-invalid");
    if (m && (m.textContent !== text || m.dataset.kind !== kind)) {
      m.textContent = text;
      m.dataset.kind = kind;
    }
  }

  function check(id) {
    const el = $(id);
    const name = el.dataset.name || id;
    const lo = parseFloat(el.min), hi = parseFloat(el.max);
    const v = el.value.trim() === "" ? NaN : Number(el.value);
    const range = `${el.dataset.lo || trim(lo)}${TO}${el.dataset.hi || trim(hi)}`;
    if (!isFinite(v)) {
      const t = $t("Dato vacío o no numérico. Escriba un valor de {0}.", range);
      setMsg(el, "bad", t);
      return { v: NaN, err: `${name}: ${t}` };
    }
    if (v < lo || v > hi) {
      const t = $t("Valor fuera del rango admitido ({0}). {1}", range, el.dataset.fix || $t("Corrija el dato."));
      setMsg(el, "bad", t);
      return { v, err: `${name}: ${t}` };
    }
    const wl = parseFloat(el.dataset.wmin), wh = parseFloat(el.dataset.wmax);
    if ((isFinite(wl) && v < wl) || (isFinite(wh) && v > wh)) setMsg(el, "warn", el.dataset.wmsg || $t("Valor posible, pero inusual. Verifíquelo."));
    else setMsg(el, "", "");
    return { v, err: null };
  }

  // Lee varias casillas: { v: {id: número}, errors: [textos] }
  function read(ids) {
    const v = {}, errors = [];
    ids.forEach((id) => {
      const r = check(id);
      v[id] = r.v;
      if (r.err) errors.push(r.err);
    });
    return { v, errors };
  }
  function clearMsg(ids) { ids.forEach((id) => setMsg($(id), "", "")); }

  // Hasta 6 decimales sin ceros sobrantes, para mostrar rangos
  function trim(x) {
    const [i, d] = String(+x.toFixed(6)).split(".");
    const g = Math.abs(x) >= 10000 ? i.replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f") : i;
    return (g + (d ? "." + d : "")).replace("-", "\u2212");
  }

  // Oculta los resultados y desactiva las exportaciones mientras haya datos inválidos.
  let blocked = false;
  function block(msgs) {
    const box = $("results"), no = $("noResult");
    blocked = !!(msgs && msgs.length);
    box.classList.toggle("is-empty", blocked);
    no.hidden = !blocked;
    const h = blocked
      ? $t("<strong>Sin resultados</strong><ul>{0}</ul>", msgs.map((m) => `<li>${html(m)}</li>`).join(""))
      : "";
    if (no.innerHTML !== h) no.innerHTML = h;
    document.querySelectorAll("[data-export]").forEach((b) => { b.disabled = blocked; });
  }

  // Lista de avisos que no bloquean el cálculo
  function notices(id, list) {
    const el = $(id);
    const h = list.map((w) => `<li>${html(w)}</li>`).join("");
    if (el.dataset.h !== h) {
      el.dataset.h = h;
      el.querySelector("ul").innerHTML = h;
      el.hidden = list.length === 0;
    }
  }

  // ---------- Preparación de los controles ----------
  // Agrega a cada casilla su nombre accesible, su rango visible, su mensaje y su botón de ayuda.
  function enhance(root, help) {
    root.querySelectorAll("input[type=number][data-name]").forEach((el) => {
      if (el.dataset.ready) return;
      el.dataset.ready = "1";
      const unit = el.dataset.unit ? $t(", en {0}", el.dataset.unit) : "";
      el.setAttribute("aria-label", el.dataset.name + unit);
      const host = el.closest(".input-row, .input-pair") || el;
      const msg = document.createElement("p");
      msg.className = "field-msg";
      msg.id = el.id + "-msg";
      msg.setAttribute("role", "status");
      host.after(msg);
      if (!el.dataset.norange) {
        const r = document.createElement("small");
        r.className = "field-rng";
        r.id = el.id + "-rng";
        r.textContent = $t("Rango: {0} a {1}", el.dataset.lo || trim(+el.min), el.dataset.hi || trim(+el.max));
        host.after(r);
      }
      el.setAttribute("aria-describedby", (el.dataset.norange ? "" : el.id + "-rng ") + msg.id);
    });
    root.querySelectorAll("[data-help]").forEach((lab) => {
      if (lab.dataset.ready) return;
      const h = help[lab.dataset.help];
      if (!h) return;
      lab.dataset.ready = "1";
      const id = "help-" + lab.dataset.help;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "info-btn";
      b.textContent = "i";
      b.setAttribute("aria-label", $t("Información sobre {0}", plain(h.n)));
      b.setAttribute("aria-expanded", "false");
      b.setAttribute("aria-controls", id);
      const box = document.createElement("div");
      box.className = "info-box";
      box.id = id;
      box.hidden = true;
      box.innerHTML = `<b>${html(h.n)}</b> ${html(h.d)}` +
        (h.u ? $t("<br><b>Unidad:</b> {0}.", html(h.u)) : "") +
        (h.r ? $t(" <b>Rango:</b> {0}.", html(h.r.replace(" a ", TO))) : "") +
        (h.f ? $t("<br><b>Fuente:</b> {0}", html(h.f)) : "");
      b.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        box.hidden = !box.hidden;
        b.setAttribute("aria-expanded", String(!box.hidden));
      });
      b.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !box.hidden) { box.hidden = true; b.setAttribute("aria-expanded", "false"); }
      });
      const first = lab.firstElementChild || lab;
      first.appendChild(b);
      lab.after(box);
    });
  }

  // Une un deslizador con su casilla. La casilla que tiene el foco nunca se reescribe.
  function pair(rangeId, numId, cb, dec) {
    const r = $(rangeId), n = $(numId);
    r.setAttribute("aria-label", (n.dataset.name || "") + $t(" (deslizador)"));
    r.addEventListener("input", () => {
      n.value = dec === undefined ? r.value : parseFloat(r.value).toFixed(dec);
      cb();
    });
    n.addEventListener("input", () => {
      const v = parseFloat(n.value);
      if (isFinite(v)) r.value = v;
      cb();
    });
  }
  function setNum(id, v, d) {
    const el = $(id);
    if (document.activeElement !== el) el.value = v.toFixed(d);
  }
  function lock(id, on) {
    const el = $(id);
    el.readOnly = on;
    el.classList.toggle("from-list", on);
  }
  function resetFields(root) {
    root.querySelectorAll("input").forEach((el) => {
      if (el.type === "checkbox") el.checked = el.defaultChecked;
      else el.value = el.defaultValue;
    });
    root.querySelectorAll("select").forEach((s) => {
      const i = Array.from(s.options).findIndex((o) => o.defaultSelected);
      s.selectedIndex = Math.max(0, i);
    });
  }

  // ---------- Pestañas accesibles ----------
  function tabs(list, cb) {
    const btns = Array.from(list.querySelectorAll("[role=tab]"));
    const select = (b, focus) => {
      btns.forEach((x) => {
        const on = x === b;
        x.classList.toggle("active", on);
        x.setAttribute("aria-selected", String(on));
        x.tabIndex = on ? 0 : -1;
      });
      if (focus) b.focus();
      cb(b.dataset.section);
    };
    btns.forEach((b, i) => {
      b.addEventListener("click", () => select(b));
      b.addEventListener("keydown", (e) => {
        const n = btns.length;
        const j = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: n - 1 }[e.key];
        if (j === undefined) return;
        e.preventDefault();
        select(btns[(j + n) % n], true);
      });
    });
    return (sec) => select(btns.find((b) => b.dataset.section === sec));
  }

  // Panel «Cómo usar»: abierto en la primera visita; después recuerda si se cerró.
  function howto(key) {
    const d = $("howto");
    if (!d) return;
    const k = "simhid-howto-" + key;
    try { if (localStorage.getItem(k) === "0") d.open = false; } catch (e) { /* almacenamiento no disponible */ }
    d.addEventListener("toggle", () => {
      try { localStorage.setItem(k, d.open ? "1" : "0"); } catch (e) { /* almacenamiento no disponible */ }
    });
  }

  // ---------- Exportación ----------
  function save(blob, name) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const stamp = () => {
    const d = new Date(), p = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
  };

  // CSV para Excel: UTF-8 con BOM. En español y portugués, punto y coma y coma decimal;
  // en inglés, coma y punto decimal.
  const EN = window.SIMHID_I18N.lang === "en", SEP = EN ? "," : ";";
  function cell(c) {
    let s = plain(c === null || c === undefined ? "" : c);
    const num = s.replace(/\u202f/g, "").replace(/\u2212/g, "-");
    if (/^[+-]?\d+(\.\d+)?( %| \([^)]*\))?$/.test(num)) return EN ? num.replace("+", "") : num.replace("+", "").replace(".", ",");
    s = s.replace(/\u2212/g, "-").replace(/\u202f/g, " ");
    if (/^[=+\-@]/.test(s)) s = " " + s;
    return /[;,"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }
  function csv(file, tool, sections) {
    if (blocked) return "";
    const rows = [["SIMHID", tool], [$t("Versión"), "v" + META.version], [$t("Fecha de exportación"), stamp()], [$t("Cómo citar"), cite(tool)]];
    sections.forEach((s) => { rows.push([], [s.t]); s.rows.forEach((r) => rows.push(r)); });
    const text = "\ufeff" + rows.map((r) => r.map(cell).join(SEP)).join("\r\n") + "\r\n";
    save(new Blob([text], { type: "text/csv;charset=utf-8" }), file);
    return text;
  }

  // Prepara un SVG de la página para exportarlo. El dibujo se convierte en imagen a alta
  // resolución y los textos se escriben aparte, en la misma posición y con la misma fuente
  // que en pantalla (dentro de una imagen, el navegador no carga la fuente Inter).
  function svgImage(el) {
    const vb = el.viewBox.baseVal;
    const texts = svgTexts(el);
    const c = el.cloneNode(true);
    c.querySelectorAll("text").forEach((t) => t.remove());
    const k = 5000 / Math.max(vb.width, vb.height);
    c.setAttribute("width", Math.round(vb.width * k));
    c.setAttribute("height", Math.round(vb.height * k));
    return new Promise((ok, bad) => {
      const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(c)], { type: "image/svg+xml;charset=utf-8" }));
      const img = new Image();
      img.onload = () => { URL.revokeObjectURL(url); ok({ img, w: vb.width, h: vb.height, texts }); };
      img.onerror = bad;
      img.src = url;
    });
  }
  function svgTexts(el) {
    const out = [], vb = el.viewBox.baseVal, base = el.getScreenCTM().inverse();
    el.querySelectorAll("text").forEach((t) => {
      const cs = getComputedStyle(t);
      if (cs.visibility === "hidden" || cs.display === "none" || !t.textContent.trim()) return;
      const m = base.multiply(t.getScreenCTM());
      const nodes = t.children.length ? Array.from(t.children) : [t];
      nodes.forEach((n) => {
        const s = n.textContent.replace(/\s+/g, " ");
        if (!s.trim() || !n.getNumberOfChars()) return;
        const p = n.getStartPositionOfChar(0), c = getComputedStyle(n);
        out.push({ s: n === t ? s.trim() : s, x: p.x, y: p.y, m: [m.a, m.b, m.c, m.d, m.e - vb.x, m.f - vb.y], font: `${c.fontStyle} ${c.fontWeight} ${c.fontSize} ${c.fontFamily}`, fill: c.fill });
      });
    });
    return out;
  }
  function drawFig(ctx, g, x, y, w) {
    const k = w / g.w;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(g.img, x, y, w, g.h * k);
    if (!g.texts) return;
    ctx.save();
    ctx.beginPath(); ctx.rect(x, y, w, g.h * k); ctx.clip();
    ctx.translate(x, y); ctx.scale(k, k);
    ctx.textAlign = "left";
    g.texts.forEach((t) => { ctx.save(); ctx.transform(...t.m); ctx.font = t.font; ctx.fillStyle = t.fill; ctx.fillText(t.s, t.x, t.y); ctx.restore(); });
    ctx.restore();
  }

  // ---------- Imagen a 600 ppp ----------
  // Escribe la resolución dentro del archivo PNG (bloque pHYs), para que Word, LaTeX o el
  // programa de edición lo abran a su tamaño físico real.
  const PPP = 600;
  function crc32(b) {
    let c = 0xffffffff;
    for (let i = 0; i < b.length; i++) { c ^= b[i]; for (let k = 0; k < 8; k++) c = c & 1 ? (c >>> 1) ^ 0xedb88320 : c >>> 1; }
    return (c ^ 0xffffffff) >>> 0;
  }
  async function withPpp(blob, ppp) {
    const src = new Uint8Array(await blob.arrayBuffer()), chunk = new Uint8Array(21), dv = new DataView(chunk.buffer);
    dv.setUint32(0, 9);
    chunk.set([0x70, 0x48, 0x59, 0x73], 4);
    dv.setUint32(8, Math.round(ppp / 0.0254)); dv.setUint32(12, Math.round(ppp / 0.0254));
    chunk[16] = 1; // píxeles por metro
    dv.setUint32(17, crc32(chunk.subarray(4, 17)));
    return new Blob([src.subarray(0, 33), chunk, src.subarray(33)], { type: "image/png" }); // después de IHDR
  }
  // layout(ctx, paint) dibuja en unidades propias y devuelve la altura; W unidades ocupan «cm» centímetros.
  async function render(layout, W, cm, file) {
    const btns = Array.from(document.querySelectorAll("[data-export]"));
    btns.forEach((b) => { b.disabled = true; });
    try {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      const cv = document.createElement("canvas");
      const H = Math.ceil(layout(cv.getContext("2d"), false));
      for (const ppp of [PPP, 300]) {
        const S = (cm / 2.54) * ppp / W;
        cv.width = Math.round(W * S);
        cv.height = Math.round(H * S);
        const ctx = cv.getContext("2d");
        if (!ctx) continue;
        ctx.scale(S, S);
        layout(ctx, true);
        const b = await new Promise((ok) => cv.toBlob(ok, "image/png"));
        if (!b) continue; // sin memoria: algunos teléfonos no admiten una imagen tan grande
        const out = await withPpp(b, ppp);
        save(out, file);
        if (ppp !== PPP) alert($t("Este dispositivo no tiene memoria para una imagen de {0} ppp. Se descargó a {1} ppp; use un computador para obtener {2} ppp.", PPP, ppp, PPP));
        return out;
      }
      alert($t("No se pudo crear la imagen en este dispositivo. Inténtelo en un computador."));
      return null;
    } finally {
      btns.forEach((b) => { b.disabled = blocked; });
    }
  }
  const credit = (tool) => `SIMHID · ${tool} · v${META.version} · ${stamp()} · ${META.autoresCorto} (${META.anio}), UTPL`;
  function drawLegend(ctx, paint, T, list, x0, y, w, size) {
    let lx = x0;
    (list || []).forEach((l) => {
      ctx.font = `500 ${size}px Inter, Segoe UI, sans-serif`;
      const wl = ctx.measureText(plain(l.label)).width + 44;
      if (lx > x0 && lx + wl > x0 + w) { lx = x0; y += size + 7; }
      if (paint) {
        ctx.strokeStyle = ctx.fillStyle = l.color; ctx.lineWidth = l.w || 3; ctx.setLineDash(l.dash || []);
        ctx.beginPath();
        if (l.dot) { ctx.arc(lx + 11, y + 6, 5, 0, 7); ctx.fill(); } else { ctx.moveTo(lx, y + 6); ctx.lineTo(lx + 22, y + 6); ctx.stroke(); }
        ctx.setLineDash([]);
      }
      T(l.label, lx + 28, y + 11, 500, size, "#374151");
      lx += wl;
    });
    return y;
  }

  // Una sola figura, a 17 cm de ancho y 600 ppp, para informes y artículos.
  function figure(o) {
    if (blocked) return null;
    const W = 900;
    return render((ctx, paint) => {
      const T = (s, x, y, w, z, c) => (paint ? drawRich(ctx, s, x, y, w, z, c) : 0);
      if (paint) { ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, 9000); }
      T(o.title, 24, 32, 700, 18, "#111827");
      let y = 46;
      const w = o.width || W - 48;
      if (paint) drawFig(ctx, o.fig, (W - w) / 2, y, w);
      y += (w * o.fig.h) / o.fig.w + 12;
      if ((o.legend || []).length) y = drawLegend(ctx, paint, T, o.legend, 24, y, W - 48, 13.5) + 32;
      (o.notes || []).forEach((n) => {
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        wrap(ctx, n, W - 48).forEach((l) => { T(l, 24, y + 8, 500, 13, "#374151"); y += 18; });
      });
      T(credit(o.tool), 24, y + 12, 500, 11.5, "#6b7280");
      return y + 28;
    }, W, 17, o.file);
  }
  // Botón que descarga una figura suelta. «host» es el encabezado de la tarjeta.
  function figButton(host, name, fn) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "btn-fig";
    b.dataset.export = "";
    b.textContent = $t("Figura PNG · 600 ppp");
    b.setAttribute("aria-label", $t("Descargar la figura «{0}» en PNG a 600 ppp", name));
    b.addEventListener("click", fn);
    host.appendChild(b);
    return b;
  }

  function wrap(ctx, text, max) {
    const out = [];
    let line = "";
    text.split(" ").forEach((w) => {
      const t = line ? line + " " + w : w;
      if (ctx.measureText(t).width > max && line) { out.push(line); line = w; }
      else line = t;
    });
    if (line) out.push(line);
    return out;
  }

  // Lámina PNG común, a 25.4 cm de ancho y 600 ppp: figura(s) y leyenda a la izquierda, datos y resultados a la derecha.
  function png(o) {
    if (blocked) return null;
    const W = 1400, colL = 690, x2 = 750, wR = W - x2 - 30;
    return render((ctx, paint) => {
      const T = (s, x, y, w, z, c) => (paint ? drawRich(ctx, s, x, y, w, z, c) : 0);
      if (paint) {
        ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, 9000);
        ctx.fillStyle = "#fbbd08"; ctx.fillRect(30, 22, 48, 4);
      }
      T(o.title, 30, 56, 700, 22, "#111827");
      T(o.subtitle || "", 30, 80, 500, 14, "#6b7280");
      let yl = 100;
      o.figs.forEach((g) => {
        if (g.title) { T(g.title, 30, yl + 14, 600, 14, "#374151"); yl += 24; }
        const h = (colL * g.h) / g.w;
        if (paint) drawFig(ctx, g, 30, yl, colL);
        yl += h + 14;
        if (g.legend) yl = drawLegend(ctx, paint, T, g.legend, 30, yl, colL, 13) + 34;
      });
      yl = drawLegend(ctx, paint, T, o.legend, 30, yl, colL, 13);
      yl += 30;

      let y = 112;
      T($t("Datos de entrada"), x2, y, 700, 15, "#111827");
      y += 24;
      o.inputs.forEach((r, i) => {
        const wide = o.wideInputs;
        const cx = wide || i % 2 === 0 ? x2 : x2 + wR / 2;
        const used = T(`${r[0]}: `, cx, y, 500, 13, "#6b7280");
        T(r[1], cx + used, y, 600, 13, "#111827");
        if (wide || i % 2 === 1 || i === o.inputs.length - 1) y += 21;
      });
      y += 16;
      (o.tables || []).forEach((t) => {
        const first = t.first || 0.34, cw = (wR * (1 - first)) / (t.head.length - 1);
        T(t.title, x2, y, 700, 15, "#111827");
        y += 24;
        t.head.forEach((h, i) => {
          const cx = i ? x2 + wR * first + (i - 1) * cw : x2;
          (Array.isArray(h) ? h : [h]).forEach((s, k) => T(s, cx, y + k * 15, 600, 12.5, (t.colors && t.colors[i]) || "#374151"));
        });
        y += t.head.some((h) => Array.isArray(h)) ? 22 : 8;
        t.rows.forEach((r) => {
          if (paint) { ctx.strokeStyle = "#e5e7eb"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x2, y); ctx.lineTo(x2 + wR, y); ctx.stroke(); }
          y += 17;
          r.forEach((c, i) => T(String(c), i ? x2 + wR * first + (i - 1) * cw : x2, y, i ? 600 : 500, 13, i ? "#111827" : "#374151"));
          y += 7;
        });
        y += 22;
      });
      let yb = Math.max(yl, y) + 4;
      ctx.font = "500 12.5px Inter, Segoe UI, sans-serif";
      (o.notes || []).forEach((n) => {
        ctx.font = "500 12.5px Inter, Segoe UI, sans-serif";
        wrap(ctx, plain(n) === n ? n : n, W - 60).forEach((l) => { T(l, 30, yb, 500, 12.5, "#374151"); yb += 18; ctx.font = "500 12.5px Inter, Segoe UI, sans-serif"; });
        yb += 3;
      });
      yb += 14;
      T(credit(o.tool), 30, yb, 500, 12.5, "#6b7280");
      return yb + 20;
    }, W, 25.4, o.file);
  }

  // ---------- Pie común ----------
  // El nombre del departamento y el de la universidad van siempre en español, en todos los idiomas.
  const DEPTO = "Departamento de Ingeniería Civil, Arquitectura y Geociencias. Universidad Técnica Particular de Loja - UTPL";
  const cite = (tool) => `${META.autores} (${META.anio}). ${tool}. ${$t("Laboratorio virtual de fluidos, hidráulica y Eficiencia Energética. Simulaciones Hidráulicas - SIMHID. Grupo de Investigación Innovación y desarrollo para la sostenibilidad del ciclo urbano y rural del agua")} - ${DEPTO}. Loja-Ecuador.`;
  function footer(tool, note) {
    const el = document.querySelector(".sh-foot");
    el.innerHTML = `<span><strong>SIMHID</strong> · ${$t("Simulaciones Hidráulicas")} · UTPL</span>
      <span>${$t("Versión")} ${META.version} · ${META.fecha}</span>
      ${note ? `<span class="wide">${note}</span>` : ""}
      ${META.autores ? `<span class="wide"><strong>${$t("Autores")}:</strong> ${esc(META.autores)}</span>` : ""}
      <span class="wide"><strong>${$t("Cómo citar")}:</strong> <span class="sh-cite">${esc(cite(tool))}</span></span>
      ${META.licencia ? `<span class="wide"><strong>${$t("Licencia")}:</strong> ${esc(META.licencia)}</span>` : ""}
      ${META.contacto ? `<span class="wide"><strong>${$t("Contacto")}:</strong> ${esc(META.contacto)}</span>` : ""}`;
  }

  // Bisección de una función creciente. Devuelve la raíz sin comprobar; el residuo lo verifica quien llama.
  function bisect(fn, target, lo, hi) {
    for (let i = 0; i < 200; i++) {
      const m = 0.5 * (lo + hi);
      if (fn(m) < target) lo = m; else hi = m;
    }
    return 0.5 * (lo + hi);
  }
  function niceStep(span, n) {
    const raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), q = raw / p;
    return (q <= 1 ? 1 : q <= 2 ? 2 : q <= 2.5 ? 2.5 : q <= 5 ? 5 : 10) * p;
  }

  // Propiedades del agua. «conv» son los valores convencionales de cálculo.
  const WATER = {
    conv: { t: $t("Valores convencionales (ν = 1.00, γ = 9810)"), nu: 1.0, g: 9810 },
    10: { t: "10 °C", nu: 1.31, g: 9804 },
    15: { t: "15 °C", nu: 1.14, g: 9798 },
    20: { t: "20 °C", nu: 1.0, g: 9789 },
    25: { t: "25 °C", nu: 0.89, g: 9777 }
  };
  // Taludes por terreno: [nombre, mínimo, máximo, propuesto]
  const SOILS_Z = {
    roca: [$t("Roca sana"), 0, 0.25, 0.25],
    rocaest: [$t("Roca estratificada, ligeramente alterada"), 0.25, 0.5, 0.5],
    arcilla: [$t("Arcilla densa"), 0.5, 1, 1],
    limoarc: [$t("Limo arcilloso"), 0.75, 1, 1],
    limogr: [$t("Suelo limo-arenoso con grava gruesa"), 1, 1.5, 1.5],
    limoar: [$t("Limo arenoso"), 1.5, 2, 2],
    arena: [$t("Arena y tierra arenosa"), 2, 2, 2],
    arcsat: [$t("Arcilla saturada"), 3, 3, 3]
  };

  window.SIMHID = { META, cite, $, f, html, svg, plain, trim, drawRich, check, read, setMsg, clearMsg, block, notices, enhance, pair, setNum, lock, resetFields, tabs, howto, csv, png, figure, figButton, svgImage, footer, bisect, niceStep, WATER, SOILS_Z, isBlocked: () => blocked, TO };
})();
