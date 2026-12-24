/*
 * SIMHID — idiomas: español (es), inglés (en) y portugués (pt).
 * El texto en español es la clave. Si falta una traducción, se muestra el español.
 * Para corregir una, busque el texto en este archivo o en el i18n.js del simulador:
 *   "Texto en español": ["English text", "Texto em português"]
 * Los {0}, {1}… son datos que el programa coloca: deben conservarse en las traducciones.
 * Idioma inicial: ?lang=en o ?lang=pt en la dirección; si no, el último elegido; si no, español.
 */
(function () {
  "use strict";
  const LANGS = { es: "Español", en: "English", pt: "Português" };
  const KEY = "simhid-idioma", TAG = "simhid-estado:";
  const dict = new Map(), norm = (s) => String(s).replace(/\s+/g, " ").trim();
  const root = document.documentElement;

  let stored = null;
  try { stored = localStorage.getItem(KEY); } catch (e) { /* almacenamiento no disponible */ }
  const asked = (location.search.match(/[?&]lang=([a-z]{2})/i) || [])[1];
  // Al cambiar de idioma los datos viajan en window.name: sirve también sin almacenamiento y sin conexión.
  let kept = null;
  if (window.name.startsWith(TAG)) {
    try { kept = JSON.parse(window.name.slice(TAG.length)); } catch (e) { kept = null; }
    window.name = "";
    if (kept && kept.path !== location.pathname) kept = null;
  }
  const lang = [asked && asked.toLowerCase(), kept && kept.lang, stored].find((l) => l && LANGS[l]) || "es";
  const col = { en: 0, pt: 1 }[lang];
  try { localStorage.setItem(KEY, lang); } catch (e) { /* almacenamiento no disponible */ }
  root.lang = lang;
  if (lang !== "es") { // evita que se vea el español antes de traducir
    root.style.visibility = "hidden";
    document.addEventListener("DOMContentLoaded", () => { root.style.visibility = ""; });
  }

  // Traduce un texto y coloca sus datos. Conserva los espacios de los extremos.
  // Un {n} precedido de «_» o «^» es un subíndice o superíndice, no un dato.
  function t(s, ...args) {
    let out = String(s);
    if (lang !== "es") {
      const tr = dict.get(norm(out));
      if (tr !== undefined) out = out.match(/^\s*/)[0] + tr + out.match(/\s*$/)[0];
    }
    return args.length ? out.replace(/([_^]?)\{(\d+)\}/g, (m, pre, i) => {
      if (pre || +i >= args.length) return m;
      const a = args[+i];
      return typeof a === "string" ? t(a) : String(a);
    }) : out;
  }
  const add = (entries) => { if (lang !== "es") Object.keys(entries).forEach((k) => dict.set(norm(k), entries[k][col])); };

  // Traduce el HTML fijo de la página. Se ejecuta antes que los simuladores.
  const ATTRS = ["aria-label", "title", "placeholder", "alt", "data-name", "data-unit", "data-fix", "data-wmsg", "content"];
  function walk(el) {
    if (/^(SCRIPT|STYLE)$/i.test(el.tagName)) return;
    ATTRS.forEach((a) => { if (el.hasAttribute(a)) { const v = el.getAttribute(a), n = t(v); if (n !== v) el.setAttribute(a, n); } });
    const direct = Array.from(el.childNodes).filter((c) => c.nodeType === 3 && c.data.trim());
    if (direct.length && !el.querySelector("svg")) {
      const k = norm(el.innerHTML);
      if (dict.has(k)) { el.innerHTML = dict.get(k); return; }
    }
    direct.forEach((c) => { if (dict.has(norm(c.data))) c.data = t(c.data); });
    Array.from(el.children).forEach(walk);
  }
  function apply() {
    const sel = document.getElementById("langSel");
    if (sel) { sel.value = lang; sel.addEventListener("change", () => change(sel.value)); }
    if (lang === "es") return;
    walk(root);
    root.style.visibility = "";
  }

  // ---------- Cambio de idioma sin perder los datos escritos ----------
  let extra = null;
  const fields = () => Array.from(document.querySelectorAll("input[id], select[id]")).filter((e) => e.id !== "langSel");
  function change(to) {
    if (!LANGS[to]) return;
    const f = {};
    fields().forEach((e) => { f[e.id] = e.type === "checkbox" ? e.checked : e.value; });
    window.name = TAG + JSON.stringify({ path: location.pathname, lang: to, y: window.scrollY, f, x: extra ? extra() : null, d: Array.from(document.querySelectorAll("details")).map((d) => d.open) });
    try { localStorage.setItem(KEY, to); } catch (e) { /* almacenamiento no disponible */ }
    const url = location.href.replace(/#.*$/, "").replace(/([?&])lang=[^&]*&?/i, "$1").replace(/[?&]$/, "");
    location.replace(url + (url.includes("?") ? "&" : "?") + "lang=" + to);
  }
  // Cada simulador declara qué guarda además de sus casillas (get) y cómo lo repone (set).
  // «put» devuelve a las casillas los valores guardados, sin disparar eventos.
  function keep(get, set) {
    extra = get;
    if (!kept) return;
    const k = kept, put = () => fields().forEach((e) => {
      if (!(e.id in k.f)) return;
      if (e.type === "checkbox") e.checked = k.f[e.id]; else e.value = k.f[e.id];
    });
    kept = null;
    try {
      set(k.x, put);
      document.querySelectorAll("details").forEach((d, i) => { if (i in k.d) d.open = k.d[i]; });
      window.scrollTo(0, k.y);
    } catch (e) { console.warn("SIMHID: no se repusieron los datos", e); }
  }

  window.SIMHID_I18N = { lang, t, add, apply, change, keep };
  window.$t = t;
})();

// ---------- Textos comunes ----------
SIMHID_I18N.add({
  "23 de diciembre de 2026": ["23 December 2026", "23 de dezembro de 2026"],
  "Dato vacío o no numérico. Escriba un valor de {0}.": ["Empty or non-numeric value. Enter a value from {0}.", "Valor vazio ou não numérico. Digite um valor de {0}."],
  "Valor fuera del rango admitido ({0}). {1}": ["Value outside the allowed range ({0}). {1}", "Valor fora da faixa admitida ({0}). {1}"],
  "Corrija el dato.": ["Correct the value.", "Corrija o dado."],
  "Valor posible, pero inusual. Verifíquelo.": ["Possible but unusual value. Please check it.", "Valor possível, mas incomum. Verifique-o."],
  "<strong>Sin resultados</strong><ul>{0}</ul>": ["<strong>No results</strong><ul>{0}</ul>", "<strong>Sem resultados</strong><ul>{0}</ul>"],
  "Rango: {0} a {1}": ["Range: {0} to {1}", "Faixa: {0} a {1}"],
  "Información sobre {0}": ["Information about {0}", "Informação sobre {0}"],
  "<br><b>Unidad:</b> {0}.": ["<br><b>Unit:</b> {0}.", "<br><b>Unidade:</b> {0}."],
  "<b>Rango:</b> {0}.": ["<b>Range:</b> {0}.", "<b>Faixa:</b> {0}."],
  "<br><b>Fuente:</b> {0}": ["<br><b>Source:</b> {0}", "<br><b>Fonte:</b> {0}"],
  "(deslizador)": ["(slider)", "(controle deslizante)"],
  "Versión": ["Version", "Versão"],
  "Fecha de exportación": ["Export date", "Data de exportação"],
  "Este dispositivo no tiene memoria para una imagen de {0} ppp. Se descargó a {1} ppp; use un computador para obtener {2} ppp.": ["This device does not have enough memory for a {0} dpi image. It was downloaded at {1} dpi; use a computer to obtain {2} dpi.", "Este dispositivo não tem memória para uma imagem de {0} ppp. Ela foi baixada em {1} ppp; use um computador para obter {2} ppp."],
  "No se pudo crear la imagen en este dispositivo. Inténtelo en un computador.": ["The image could not be created on this device. Try it on a computer.", "Não foi possível criar a imagem neste dispositivo. Tente em um computador."],
  "Figura PNG · 600 ppp": ["PNG figure · 600 dpi", "Figura PNG · 600 ppp"],
  "Descargar la figura «{0}» en PNG a 600 ppp": ["Download the figure “{0}” as a 600 dpi PNG", "Baixar a figura «{0}» em PNG a 600 ppp"],
  "Datos de entrada": ["Input data", "Dados de entrada"],
  "Valores convencionales (ν = 1.00, γ = 9810)": ["Conventional values (ν = 1.00, γ = 9810)", "Valores convencionais (ν = 1.00, γ = 9810)"],
  "Roca sana": ["Sound rock", "Rocha sã"],
  "Roca estratificada, ligeramente alterada": ["Stratified rock, slightly weathered", "Rocha estratificada, levemente alterada"],
  "Arcilla densa": ["Dense clay", "Argila densa"],
  "Limo arcilloso": ["Clayey silt", "Silte argiloso"],
  "Limo arenoso": ["Sandy silt", "Silte arenoso"],
  "Arena y tierra arenosa": ["Sand and sandy soil", "Areia e solo arenoso"],
  "Arcilla saturada": ["Saturated clay", "Argila saturada"],
  "Área hidráulica (A).": ["Flow area (A).", "Área hidráulica (A)."],
  "Tirante (y).": ["Flow depth (y).", "Tirante (y)."],
  "Ancho de solera (b).": ["Bottom width (b).", "Largura de fundo (b)."],
  "Ancho del fondo del canal.": ["Width of the channel bed.", "Largura do fundo do canal."],
  "Talud (z : 1, H:V).": ["Side slope (z : 1, H:V).", "Talude (z : 1, H:V)."],
  "Relación de llenado (y/D).": ["Fill ratio (y/D).", "Relação de enchimento (y/D)."],
  "Diámetro interno (D).": ["Inside diameter (D).", "Diâmetro interno (D)."],
  "Tirante": ["Flow depth", "Tirante"],
  "Ancho de solera": ["Bottom width", "Largura de fundo"],
  "Talud z": ["Side slope z", "Talude z"],
  "Relación de llenado y/D": ["Fill ratio y/D", "Relação de enchimento y/D"],
  "Diámetro interno": ["Inside diameter", "Diâmetro interno"],
  "Resultado": ["Result", "Resultado"],
  "Tirante y (m)": ["Flow depth y (m)", "Tirante y (m)"],
  "Se mantiene constante": ["Remains constant", "Mantém-se constante"],
  "y talud": ["and side slope", "e talude"],
  "constante": ["constant", "constante"],
  "Sección": ["Section", "Seção"],
  "Área hidráulica A (m²)": ["Flow area A (m²)", "Área hidráulica A (m²)"],
  "Diámetro interno D (m)": ["Inside diameter D (m)", "Diâmetro interno D (m)"],
  "Terreno": ["Ground", "Terreno"],
  "Talud z (H:V)": ["Side slope z (H:V)", "Talude z (H:V)"],
  "Ancho de solera b (m)": ["Bottom width b (m)", "Largura de fundo b (m)"],
  "Ángulo central θ (°)": ["Central angle θ (°)", "Ângulo central θ (°)"],
  "Perímetro mojado P (m)": ["Wetted perimeter P (m)", "Perímetro molhado P (m)"],
  "Radio hidráulico R (m)": ["Hydraulic radius R (m)", "Raio hidráulico R (m)"],
  "Espejo de agua T (m)": ["Top width T (m)", "Largura superficial T (m)"],
  "Resultados": ["Results", "Resultados"],
  "Perímetro mojado P": ["Wetted perimeter P", "Perímetro molhado P"],
  "Espejo de agua T": ["Top width T", "Largura superficial T"],
  "Variable": ["Variable", "Variável"],
  "Valor": ["Value", "Valor"],
  "<option value=\"otro\" selected>Otro valor</option>": ["<option value=\"otro\" selected>Other value</option>", "<option value=\"otro\" selected>Outro valor</option>"],
  "Caudal de diseño (Q).": ["Design discharge (Q).", "Vazão de projeto (Q)."],
  "Pendiente de fondo (S_{0}).": ["Bed slope (S_{0}).", "Declividade de fundo (S_{0})."],
  "Rugosidad de Manning (n).": ["Manning roughness (n).", "Rugosidade de Manning (n)."],
  "Rectangular": ["Rectangular", "Retangular"],
  "Diámetro interno <i>D</i>": ["Inside diameter <i>D</i>", "Diâmetro interno <i>D</i>"],
  "Ángulo central <i>θ</i>": ["Central angle <i>θ</i>", "Ângulo central <i>θ</i>"],
  "Espejo de agua <i>T</i>": ["Top width <i>T</i>", "Largura superficial <i>T</i>"],
  "Ancho de solera <i>b</i>": ["Bottom width <i>b</i>", "Largura de fundo <i>b</i>"],
  "Área hidráulica <i>A</i>": ["Flow area <i>A</i>", "Área hidráulica <i>A</i>"],
  "Perímetro mojado <i>P</i>": ["Wetted perimeter <i>P</i>", "Perímetro molhado <i>P</i>"],
  "Radio hidráulico <i>R</i>": ["Hydraulic radius <i>R</i>", "Raio hidráulico <i>R</i>"],
  "Velocidad media <i>V</i>": ["Mean velocity <i>V</i>", "Velocidade média <i>V</i>"],
  "Caudal <i>Q</i>": ["Discharge <i>Q</i>", "Vazão <i>Q</i>"],
  "Velocidad media V (m/s)": ["Mean velocity V (m/s)", "Velocidade média V (m/s)"],
  "Caudal Q (m³/s)": ["Discharge Q (m³/s)", "Vazão Q (m³/s)"],
  "<option value=\"otro\">Otro valor</option>": ["<option value=\"otro\">Other value</option>", "<option value=\"otro\">Outro valor</option>"],
  "Pendiente de fondo S_{0} (m/m)": ["Bed slope S_{0} (m/m)", "Declividade de fundo S_{0} (m/m)"],
  "Rugosidad de Manning n (s/m^{1/3})": ["Manning roughness n (s/m^{1/3})", "Rugosidade de Manning n (s/m^{1/3})"],
  "Notas y avisos": ["Notes and warnings", "Notas e avisos"],
  "Otro valor": ["Other value", "Outro valor"],
  "Dato conocido.": ["Known value.", "Dado conhecido."],
  "Material.": ["Material.", "Material."],
  "Temperatura del agua.": ["Water temperature.", "Temperatura da água."],
  "Peso específico (γ).": ["Specific weight (γ).", "Peso específico (γ)."],
  "Diámetro interno D (mm)": ["Inside diameter D (mm)", "Diâmetro interno D (mm)"],
  "Dato conocido": ["Known value", "Dado conhecido"],
  "Material": ["Material", "Material"],
  "Peso específico γ (N/m³)": ["Specific weight γ (N/m³)", "Peso específico γ (N/m³)"],
  "Caudal Q (L/s)": ["Discharge Q (L/s)", "Vazão Q (L/s)"],
  "Número de Froude Fr": ["Froude number Fr", "Número de Froude Fr"],
  "Área hidráulica A": ["Flow area A", "Área hidráulica A"],
  "Caudal (Q).": ["Discharge (Q).", "Vazão (Q)."],
  "Temperatura del agua": ["Water temperature", "Temperatura da água"],
  "Parámetro": ["Parameter", "Parâmetro"],
  "Avisos": ["Warnings", "Avisos"],
  "Navegación SIMHID": ["SIMHID navigation", "Navegação SIMHID"],
  "Volver a SIMHID": ["Back to SIMHID", "Voltar ao SIMHID"],
  "SIMHID · Canales abiertos": ["SIMHID · Open channels", "SIMHID · Canais abertos"],
  "Exportar PNG": ["Export PNG", "Exportar PNG"],
  "Exportar CSV": ["Export CSV", "Exportar CSV"],
  "Cómo usar esta herramienta": ["How to use this tool", "Como usar esta ferramenta"],
  "Qué calcula": ["What it calculates", "O que calcula"],
  "Antes de calcular, prediga": ["Before calculating, predict", "Antes de calcular, faça uma previsão"],
  "Pasos": ["Steps", "Passos"],
  "Elija la forma de la sección en las pestañas.": ["Choose the shape of the section in the tabs.", "Escolha a forma da seção nas abas."],
  "En la trapezoidal, elija el talud según el terreno.": ["For the trapezoidal section, choose the side slope according to the ground.", "Na trapezoidal, escolha o talude conforme o terreno."],
  "Cómo leer el resultado": ["How to read the result", "Como ler o resultado"],
  "Tipo de sección transversal": ["Cross-section type", "Tipo de seção transversal"],
  "Reiniciar": ["Reset", "Reiniciar"],
  "Área hidráulica": ["Flow area", "Área hidráulica"],
  "adim.": ["–", "adim."],
  "Supuestos, alcance y bibliografía": ["Assumptions, scope and bibliography", "Hipóteses, alcance e bibliografia"],
  "Supuestos": ["Assumptions", "Hipóteses"],
  "Para interpretar": ["For discussion", "Para interpretar"],
  "Referencias": ["References", "Referências"],
  "Cuándo no se aplica": ["When it does not apply", "Quando não se aplica"],
  "Caudal de diseño (<i>Q</i>)": ["Design discharge (<i>Q</i>)", "Vazão de projeto (<i>Q</i>)"],
  "Caudal de diseño": ["Design discharge", "Vazão de projeto"],
  "Pendiente de fondo (<i>S</i><sub>0</sub>)": ["Bed slope (<i>S</i><sub>0</sub>)", "Declividade de fundo (<i>S</i><sub>0</sub>)"],
  "Pendiente de fondo": ["Bed slope", "Declividade de fundo"],
  "Rugosidad de Manning (<i>n</i>)": ["Manning roughness (<i>n</i>)", "Rugosidade de Manning (<i>n</i>)"],
  "Elija un material de la lista o corrija el dato.": ["Choose a material from the list or correct the value.", "Escolha um material da lista ou corrija o dado."],
  "SIMHID · Tuberías": ["SIMHID · Pipes", "SIMHID · Tubulações"],
  "Diámetro interno (<i>D</i>)": ["Inside diameter (<i>D</i>)", "Diâmetro interno (<i>D</i>)"],
  "Rugosidad de Manning": ["Manning roughness", "Rugosidade de Manning"],
  "Peso específico (<i>γ</i>)": ["Specific weight (<i>γ</i>)", "Peso específico (<i>γ</i>)"],
  "Peso específico": ["Specific weight", "Peso específico"],
  "Agua sin aire incorporado.": ["Water without entrained air.", "Água sem ar incorporado."],
  "Caudal (<i>Q</i>)": ["Discharge (<i>Q</i>)", "Vazão (<i>Q</i>)"],
  "Caudal": ["Discharge", "Vazão"],
  "Idioma": ["Language", "Idioma"],
  "Simulaciones Hidráulicas": ["Hydraulic Simulations", "Simulações Hidráulicas"],
  "Autores": ["Authors", "Autores"],
  "Laboratorio virtual de fluidos, hidráulica y Eficiencia Energética. Simulaciones Hidráulicas - SIMHID. Grupo de Investigación Innovación y desarrollo para la sostenibilidad del ciclo urbano y rural del agua": ["Virtual Laboratory of Fluids, Hydraulics and Energy Efficiency. Hydraulic Simulations - SIMHID. Research Group on Innovation and Development for the Sustainability of the Urban and Rural Water Cycle", "Laboratório Virtual de Fluidos, Hidráulica e Eficiência Energética. Simulações Hidráulicas - SIMHID. Grupo de Pesquisa Inovação e Desenvolvimento para a Sustentabilidade do Ciclo Urbano e Rural da Água"],
  "Cómo citar": ["How to cite", "Como citar"],
  "Licencia": ["Licence", "Licença"],
  "Contacto": ["Contact", "Contato"],
  ", en {0}": [", in {0}", ", em {0}"],
  "Suelo limo-arenoso con grava gruesa": ["Silty-sandy soil with coarse gravel", "Solo silto-arenoso com cascalho grosso"],
  "rectangular": ["rectangular", "retangular"]
});
