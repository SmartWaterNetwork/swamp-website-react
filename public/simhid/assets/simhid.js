/*
 * SIMHID — funciones comunes de los cuatro simuladores.
 * Validación de entradas, ayudas, pestañas, formato numérico y exportación CSV/PNG.
 * No necesita internet ni bibliotecas externas.
 */
(function () {
  "use strict";

  // Datos de publicación. Se editan solo aquí y aparecen en el pie de todas las páginas.
  // autores, licencia y contacto se muestran únicamente cuando están completos.
  const META = {
    version: "1.0.0",
    fecha: "22 de diciembre de 2026",
    anio: "2026",
    grupo: "Grupo de investigación Smart Water Network, UTPL",
    autores: "",
    licencia: "",
    contacto: ""
  };

  const $ = (id) => document.getElementById(id);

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
    const range = `${el.dataset.lo || trim(lo)} a ${el.dataset.hi || trim(hi)}`;
    if (!isFinite(v)) {
      const t = `Dato vacío o no numérico. Escriba un valor de ${range}.`;
      setMsg(el, "bad", t);
      return { v: NaN, err: `${name}: ${t}` };
    }
    if (v < lo || v > hi) {
      const t = `Valor fuera del rango admitido (${range}). ${el.dataset.fix || "Corrija el dato."}`;
      setMsg(el, "bad", t);
      return { v, err: `${name}: ${t}` };
    }
    const wl = parseFloat(el.dataset.wmin), wh = parseFloat(el.dataset.wmax);
    if ((isFinite(wl) && v < wl) || (isFinite(wh) && v > wh)) setMsg(el, "warn", el.dataset.wmsg || "Valor posible, pero inusual. Verifíquelo.");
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
      ? `<strong>Sin resultados</strong><ul>${msgs.map((m) => `<li>${html(m)}</li>`).join("")}</ul>`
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
      const unit = el.dataset.unit ? `, en ${el.dataset.unit}` : "";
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
        r.textContent = `Rango: ${el.dataset.lo || trim(+el.min)} a ${el.dataset.hi || trim(+el.max)}`;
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
      b.setAttribute("aria-label", `Información sobre ${plain(h.n)}`);
      b.setAttribute("aria-expanded", "false");
      b.setAttribute("aria-controls", id);
      const box = document.createElement("div");
      box.className = "info-box";
      box.id = id;
      box.hidden = true;
      box.innerHTML = `<b>${html(h.n)}</b> ${html(h.d)}` +
        (h.u ? `<br><b>Unidad:</b> ${html(h.u)}.` : "") +
        (h.r ? ` <b>Rango:</b> ${html(h.r)}.` : "") +
        (h.f ? `<br><b>Fuente:</b> ${html(h.f)}` : "");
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
    r.setAttribute("aria-label", (n.dataset.name || "") + " (deslizador)");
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

  // CSV para Excel en español: UTF-8 con BOM, punto y coma, coma decimal.
  function cell(c) {
    let s = plain(c === null || c === undefined ? "" : c);
    const num = s.replace(/\u202f/g, "").replace(/\u2212/g, "-");
    if (/^[+-]?\d+(\.\d+)?( %| \([^)]*\))?$/.test(num)) return num.replace("+", "").replace(".", ",");
    s = s.replace(/\u2212/g, "-").replace(/\u202f/g, " ");
    if (/^[=+\-@]/.test(s)) s = " " + s;
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }
  function csv(file, tool, sections) {
    if (blocked) return "";
    const rows = [["SIMHID", tool], ["Versión", "v" + META.version], ["Fecha de exportación", stamp()]];
    sections.forEach((s) => { rows.push([], [s.t]); s.rows.forEach((r) => rows.push(r)); });
    const text = "\ufeff" + rows.map((r) => r.map(cell).join(";")).join("\r\n") + "\r\n";
    save(new Blob([text], { type: "text/csv;charset=utf-8" }), file);
    return text;
  }

  function svgImage(el) {
    return new Promise((ok, bad) => {
      const c = el.cloneNode(true);
      const vb = el.viewBox.baseVal;
      c.setAttribute("width", vb.width * 2);
      c.setAttribute("height", vb.height * 2);
      const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(c)], { type: "image/svg+xml;charset=utf-8" }));
      const img = new Image();
      img.onload = () => { URL.revokeObjectURL(url); ok({ img, w: vb.width, h: vb.height }); };
      img.onerror = bad;
      img.src = url;
    });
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

  // Lámina PNG común: figura(s) y leyenda a la izquierda, datos y resultados a la derecha.
  function png(o) {
    if (blocked) return null;
    const S = 1.5, W = 1400, colL = 690, x2 = 750, wR = W - x2 - 30;
    const cv = document.createElement("canvas");
    let ctx = cv.getContext("2d");
    const layout = (paint) => {
      const T = (s, x, y, w, z, c) => (paint ? drawRich(ctx, s, x, y, w, z, c) : 0);
      if (paint) {
        ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, 5000);
        ctx.fillStyle = "#fbbd08"; ctx.fillRect(30, 22, 48, 4);
      }
      T(o.title, 30, 56, 700, 22, "#111827");
      T(o.subtitle || "", 30, 80, 500, 14, "#6b7280");
      let yl = 100;
      o.figs.forEach((g) => {
        if (g.title) { T(g.title, 30, yl + 14, 600, 14, "#374151"); yl += 24; }
        const h = (colL * g.h) / g.w;
        if (paint) ctx.drawImage(g.img, 30, yl, colL, h);
        yl += h + 14;
      });
      let lx = 30;
      ctx.font = "500 13px Inter, Segoe UI, sans-serif";
      (o.legend || []).forEach((l) => {
        const w = ctx.measureText(l.label).width + 44;
        if (lx + w > 30 + colL) { lx = 30; yl += 20; }
        if (paint) {
          ctx.strokeStyle = l.color; ctx.lineWidth = l.w || 3; ctx.setLineDash(l.dash || []);
          ctx.beginPath(); ctx.moveTo(lx, yl + 6); ctx.lineTo(lx + 22, yl + 6); ctx.stroke(); ctx.setLineDash([]);
        }
        T(l.label, lx + 28, yl + 11, 500, 13, "#374151");
        ctx.font = "500 13px Inter, Segoe UI, sans-serif";
        lx += w;
      });
      yl += 30;

      let y = 112;
      T("Datos de entrada", x2, y, 700, 15, "#111827");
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
      T(`SIMHID · ${o.tool} · v${META.version} · ${stamp()} · Grupo Smart Water Network, UTPL`, 30, yb, 500, 12.5, "#6b7280");
      return yb + 20;
    };
    const H = Math.ceil(layout(false));
    cv.width = W * S;
    cv.height = H * S;
    ctx = cv.getContext("2d");
    ctx.scale(S, S);
    layout(true);
    return new Promise((ok) => cv.toBlob((b) => { save(b, o.file); ok(b); }));
  }

  // ---------- Pie común ----------
  function footer(tool, note) {
    const el = document.querySelector(".sh-foot");
    const cite = `${META.autores || "Smart Water Network"} (${META.anio}). ${tool ? "SIMHID: " + tool : "SIMHID: Simuladores de Hidráulica"} (versión ${META.version}) [Simulador en línea]. Universidad Técnica Particular de Loja.`;
    el.innerHTML = `<span><strong>SIMHID</strong> · Simuladores de Hidráulica · ${META.grupo}</span>
      <span>Versión ${META.version} · ${META.fecha}</span>
      ${note ? `<span class="wide">${note}</span>` : ""}
      ${META.autores ? `<span class="wide"><strong>Autores:</strong> ${esc(META.autores)}</span>` : ""}
      <span class="wide"><strong>Cómo citar:</strong> ${esc(cite)}</span>
      ${META.licencia ? `<span class="wide"><strong>Licencia:</strong> ${esc(META.licencia)}</span>` : ""}
      ${META.contacto ? `<span class="wide"><strong>Contacto:</strong> ${esc(META.contacto)}</span>` : ""}`;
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
    conv: { t: "Valores convencionales (ν = 1.00, γ = 9810)", nu: 1.0, g: 9810 },
    10: { t: "10 °C", nu: 1.31, g: 9804 },
    15: { t: "15 °C", nu: 1.14, g: 9798 },
    20: { t: "20 °C", nu: 1.0, g: 9789 },
    25: { t: "25 °C", nu: 0.89, g: 9777 }
  };
  // Taludes por terreno: [nombre, mínimo, máximo, propuesto]
  const SOILS_Z = {
    roca: ["Roca sana", 0, 0.25, 0.25],
    rocaest: ["Roca estratificada, ligeramente alterada", 0.25, 0.5, 0.5],
    arcilla: ["Arcilla densa", 0.5, 1, 1],
    limoarc: ["Limo arcilloso", 0.75, 1, 1],
    limogr: ["Suelo limo-arenoso con grava gruesa", 1, 1.5, 1.5],
    limoar: ["Limo arenoso", 1.5, 2, 2],
    arena: ["Arena y tierra arenosa", 2, 2, 2],
    arcsat: ["Arcilla saturada", 3, 3, 3]
  };

  window.SIMHID = { META, $, f, html, svg, plain, trim, drawRich, check, read, setMsg, clearMsg, block, notices, enhance, pair, setNum, lock, resetFields, tabs, howto, csv, png, svgImage, footer, bisect, niceStep, WATER, SOILS_Z, isBlocked: () => blocked };
})();
