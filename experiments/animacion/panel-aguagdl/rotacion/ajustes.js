/* ajustes.js: el panel de ajustes-2.html (build.py). Mueve los números del mapa de la variante 2 (window.P2, escena.js) y vuelve a dibujar
   el cuadro. El fondo (los anillos de b09) y el texto no se tocan. «Copiar valores» da el JSON que va en rotacion/ajustes-2.json;
   build.py lo pone en film-2.html, que es la que se rueda. Los cambios se guardan en este navegador hasta «Volver a los de inicio».
   Con lámina (P2.antes) los tiempos del mapa van en su propio reloj, que empieza en t0 de la película; las pistas los ponen en la película. */
(() => {
const P = window.P2, CLAVE = "rotacion-ajustes-2", ANCHO = 390, BARRA = 64;
const copia = o => JSON.parse(JSON.stringify(o));
const vierte = (dst, src) => { for (const k in src) { if (!(k in dst)) continue;
  if (src[k] && typeof src[k] === "object" && dst[k] && typeof dst[k] === "object") vierte(dst[k], src[k]); else dst[k] = src[k]; } };
const INICIO = copia(P);   // escena.js + ajustes-2.json, lo mismo que tiene film-2.html
try { const g = JSON.parse(localStorage.getItem(CLAVE)); if (g) vierte(P, g); } catch (e) { /* nada guardado */ }

/* ---------- estilos y armazón ---------- */
const css = document.createElement("style");
css.textContent = `
  #aj { position: fixed; right: 0; top: 0; bottom: 0; width: ${ANCHO}px; overflow-y: auto; background: #131313; border-left: 1px solid #2b2b2b;
        color: #d8d8e0; font: 13px/1.35 system-ui, -apple-system, sans-serif; padding: 14px 16px 40px; box-sizing: border-box; z-index: 10 }
  #aj h1 { font-size: 15px; margin: 0 0 4px; color: #fff }
  #aj .nota { color: #8a8a99; font-size: 12px; margin: 0 0 12px }
  #aj fieldset { border: 0; border-top: 1px solid #2b2b2b; margin: 0; padding: 10px 0 8px }
  #aj legend { padding: 0; font-weight: 700; color: #fff; display: flex; gap: 8px; align-items: baseline }
  #aj legend small { font-weight: 400; color: #8a8a99 }
  #aj .fila { display: grid; grid-template-columns: 74px 1fr 66px; gap: 8px; align-items: center; margin: 4px 0 }
  #aj .fila label { color: #b9b9c6; cursor: default; user-select: none }
  #aj .fila label:hover { color: #fff }
  #aj input[type=range] { width: 100%; accent-color: #a0a0f4; margin: 0 }
  #aj input[type=number], #aj select { width: 100%; box-sizing: border-box; background: #1d1d22; color: #fff; border: 1px solid #34343d; border-radius: 4px; padding: 3px 5px; font: inherit }
  #aj select { grid-column: 2 / 4 }
  #aj .pista { position: relative; height: 6px; background: #24242b; border-radius: 3px; margin: 6px 0 4px }
  #aj .pista i { position: absolute; top: 0; bottom: 0; background: #a0a0f4; border-radius: 3px; opacity: .55 }
  #aj .pista b { position: absolute; top: -3px; bottom: -3px; width: 2px; background: #fff; margin-left: -1px }
  #aj button { background: #a0a0f4; color: #111; border: 0; border-radius: 5px; padding: 7px 10px; font: 600 13px system-ui; cursor: pointer }
  #aj button.otro { background: #2a2a33; color: #ddd }
  #aj textarea { width: 100%; height: 230px; box-sizing: border-box; background: #0d0d10; color: #cfd; border: 1px solid #2b2b2b; border-radius: 4px; font: 11px/1.4 ui-monospace, Menlo, monospace; margin-top: 8px }
  #aj .botones { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px }
  #reloj { position: fixed; left: 0; bottom: 0; height: ${BARRA}px; right: ${ANCHO}px; display: flex; gap: 12px; align-items: center; padding: 0 16px; box-sizing: border-box;
           background: #0b0b0b; color: #d8d8e0; font: 13px system-ui, -apple-system, sans-serif; z-index: 10 }
  #reloj input[type=range] { flex: 1; accent-color: #a0a0f4 }
  #reloj button { background: #2a2a33; color: #fff; border: 0; border-radius: 5px; padding: 6px 10px; font: 600 13px system-ui; cursor: pointer; min-width: 40px }
  #reloj select, #reloj input[type=number] { background: #1d1d22; color: #fff; border: 1px solid #34343d; border-radius: 4px; padding: 3px 4px; font: inherit }
  #reloj input[type=number] { width: 58px }
  #reloj .t { font-variant-numeric: tabular-nums; min-width: 250px }`;
document.head.appendChild(css);
const el = (padre, tag, attrs = {}, html) => { const n = document.createElement(tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (html != null) n.innerHTML = html; padre.appendChild(n); return n; };
const panel = el(document.body, "div", { id: "aj" });
const t0 = () => P.antes ? P.antes.ini + P.antes.dur - P.antes.entra : 0;
el(panel, "h1", {}, P.antes ? "Variante 2 · la lámina y el mapa" : "Variante 2 · el mapa");
el(panel, "p", { class: "nota" }, "El fondo y el texto quedan como en la película. Doble clic en un nombre lo regresa a su valor de inicio. Barra espaciadora: reproducir; ← →: un cuadro." +
  (P.antes ? " Los segundos del mapa cuentan desde su propio cero, que cae en «lámina: empieza + dura − entra» de la película; las barras los muestran en la película. El largo de la película se fija al reconstruir (build.py): si mueves la lámina, copia los valores y reconstruye." : ""));

/* ---------- filas ---------- */
const refresca = [], cambios = [];
const num = v => +(+v).toFixed(4);
function fila(padre, nombre, obj, k, [min, max, paso], ruta) {
  const f = el(padre, "div", { class: "fila" }), lab = el(f, "label", { title: "doble clic: valor de inicio" }, nombre);
  const r = el(f, "input", { type: "range", min, max, step: paso }), n = el(f, "input", { type: "number", step: paso });
  const pon = v => { obj[k] = num(v); r.value = obj[k]; n.value = obj[k]; cambio(); };
  r.addEventListener("input", () => pon(r.value));
  n.addEventListener("change", () => { if (n.value !== "" && isFinite(+n.value)) pon(n.value); });
  lab.addEventListener("dblclick", () => pon(ruta.reduce((o, q) => o[q], INICIO)));
  refresca.push(() => { r.value = obj[k]; n.value = obj[k]; });
}
const CURVAS = [["vaiven", "entra y sale suave"], ["vaiven2", "entra y sale muy suave"], ["ioC", "entra y sale fuerte"], ["outC", "arranca rápido y frena"], ["inC", "arranca lento"], ["lineal", "lineal"]];
const TIEMPO = [0, DUR, .01];
const pistas = [];
function pista(padre, M, cine = false) { const p = el(padre, "div", { class: "pista" }), i = el(p, "i"), b = el(p, "b");
  pistas.push({ i, b, M, cine }); }   // cine: sus segundos son de la película; si no, del mapa
const GRUPOS = [
  ["inclina", "Inclinación", "grados desde la vista de arriba", [0, 85, 1]],
  ["giro", "Giro", "grados; + gira a la derecha", [-180, 180, 1]],
  ["zoom", "Zoom", "× el encuadre que cabe", [.3, 3, .01]],
  ["panX", "Paneo horizontal", "px; + a la derecha", [-1000, 1000, 1]],
  ["panY", "Paneo vertical", "px; + hacia abajo", [-700, 700, 1]],
  ["relieve", "Relieve", "km de alto por metro sobre la base", [0, .15, .001], [["base", "Base (m)", [1300, 1700, 5]]]],
  ["altura", "Tono por altura", "debajo del calor: 0 suelo oscuro, 1 tono por altura", [0, 1, .01]],
  ["columnas", "Columnas", "alto por número de reportes; parte de su alto", [0, 1, .01], [["alto", "Alto", [0, 15, .1]], ["ancho", "Ancho (km)", [.05, 1.5, .01]], ["tope", "Tope", [.2, 3, .05]]]],
];
if (P.antes) { const fs = el(panel, "fieldset"); el(fs, "legend", {}, "Lámina <small>la de «Dos Zapopan»; sus dos mapas vuelan y se juntan en este</small>");
  pista(fs, P.antes, true);
  fila(fs, "Vuela en (s)", P.antes, "ini", [4.7, 15, .01], ["antes", "ini"]); fila(fs, "Dura (s)", P.antes, "dur", [.1, 4, .01], ["antes", "dur"]);
  fila(fs, "Llega al (s)", P.antes, "entra", [0, 10, .01], ["antes", "entra"]);
  el(fs, "p", { class: "nota" }, "«Vuela en» y «Dura», en segundos de la película. «Llega al»: el segundo del mapa en que acaba el vuelo, así que lo de abajo arranca en su lugar."); }
for (const [k, titulo, nota, rango, extra] of GRUPOS) {
  const fs = el(panel, "fieldset"); el(fs, "legend", {}, `${titulo} <small>${nota}</small>`);
  const M = P[k]; pista(fs, M);
  fila(fs, "De", M, "de", rango, [k, "de"]); fila(fs, "A", M, "a", rango, [k, "a"]);
  fila(fs, "Inicio (s)", M, "ini", TIEMPO, [k, "ini"]); fila(fs, "Dura (s)", M, "dur", TIEMPO, [k, "dur"]);
  const f = el(fs, "div", { class: "fila" }); el(f, "label", {}, "Curva");
  const sel = el(f, "select"); for (const [v, t] of CURVAS) el(sel, "option", { value: v }, t);
  sel.addEventListener("change", () => { M.curva = sel.value; cambio(); }); refresca.push(() => { sel.value = M.curva; });
  for (const [kk, nombre, r] of extra || []) fila(fs, nombre, P, kk, r, [kk]);
}
{ const fs = el(panel, "fieldset"); el(fs, "legend", {}, P.antes ? "Entrada <small>«Aparece» y «Calor» solo cuentan sin lámina; los nombres, siempre</small>" : "Entrada <small>el mapa aparece, luego su calor y los nombres</small>");
  pista(fs, P.aparece); fila(fs, "Aparece", P.aparece, "ini", TIEMPO, ["aparece", "ini"]); fila(fs, "Dura (s)", P.aparece, "dur", TIEMPO, ["aparece", "dur"]);
  pista(fs, P.calor); fila(fs, "Calor", P.calor, "ini", TIEMPO, ["calor", "ini"]); fila(fs, "Dura (s)", P.calor, "dur", TIEMPO, ["calor", "dur"]);
  pista(fs, P.nombres); fila(fs, "Nombres", P.nombres, "ini", TIEMPO, ["nombres", "ini"]); fila(fs, "Dura (s)", P.nombres, "dur", TIEMPO, ["nombres", "dur"]);
  fila(fs, "Entre (s)", P.nombres, "paso", [0, 1.5, .01], ["nombres", "paso"]); }
{ const fs = el(panel, "fieldset"); el(fs, "legend", {}, "Recorte <small>px del cuadro; el mapa se desvanece fuera</small>");
  for (const [k, nombre, r] of [["izq", "Izquierda", [0, 1920, 5]], ["der", "Derecha", [0, 1920, 5]], ["arriba", "Arriba", [0, 1080, 5]], ["abajo", "Abajo", [0, 1080, 5]]])
    fila(fs, nombre, P.recorte, k, r, ["recorte", k]); }

/* ---------- valores ---------- */
const fs = el(panel, "fieldset"); el(fs, "legend", {}, "Valores <small>para ajustes-2.json</small>");
const bot = el(fs, "div", { class: "botones" });
const bCopia = el(bot, "button", {}, "Copiar valores"), bInicio = el(bot, "button", { class: "otro" }, "Volver a los de inicio");
const caja = el(fs, "textarea", { readonly: "", spellcheck: "false" });
const json = () => "{\n" + Object.keys(P).map(k => `  "${k}": ${JSON.stringify(P[k])}`).join(",\n") + "\n}";
bCopia.addEventListener("click", async () => { caja.value = json(); try { await navigator.clipboard.writeText(caja.value); } catch (e) { caja.select(); document.execCommand("copy"); }
  bCopia.textContent = "Copiado"; setTimeout(() => { bCopia.textContent = "Copiar valores"; }, 1400); });
bInicio.addEventListener("click", () => { vierte(P, copia(INICIO)); localStorage.removeItem(CLAVE); refresca.forEach(f => f()); cambio(); });

/* ---------- el reloj: el bucle de wrapped.js queda mudo y este decide el tiempo ---------- */
const pinta = window.renderAt; window.renderAt = () => {};
const barra = el(document.body, "div", { id: "reloj" });
const bJuega = el(barra, "button", { title: "barra espaciadora" }, "❚❚"), bCero = el(barra, "button", { title: "al inicio del tramo" }, "⏮");
const linea = el(barra, "input", { type: "range", min: 0, max: (DUR - 1 / FPS).toFixed(4), step: (1 / FPS).toFixed(5), value: 0 });
const lee = el(barra, "span", { class: "t" });
el(barra, "span", {}, "repetir desde");
const desde = el(barra, "input", { type: "number", min: 0, max: +(DUR - .1).toFixed(1), step: .1, value: 0, title: "el bucle vuelve a este segundo" });
const vel = el(barra, "select"); for (const [v, t] of [[1, "1×"], [.5, "½×"], [.25, "¼×"]]) el(vel, "option", { value: v }, t);
let t = 0, juega = true, antes = performance.now(), sucio = true;
const pon = x => { t = clamp(x, 0, DUR - 1 / FPS); sucio = true; };
bJuega.addEventListener("click", () => { juega = !juega; });
bCero.addEventListener("click", () => pon(+desde.value || 0));
linea.addEventListener("input", () => { juega = false; pon(+linea.value); });
function cambio() { sucio = true; caja.value = json(); const v = JSON.stringify(P);   // se guarda solo lo que difiere del inicio: un ajustes-2.json nuevo manda
  try { if (v === JSON.stringify(INICIO)) localStorage.removeItem(CLAVE); else localStorage.setItem(CLAVE, v); } catch (e) { /* sin almacenamiento */ } }
addEventListener("keydown", e => {
  const a = document.activeElement; if (a && (a.tagName === "TEXTAREA" || (a.tagName === "INPUT" && a.type === "number") || a.tagName === "SELECT")) return;
  if (e.code === "Space") { e.preventDefault(); juega = !juega; }
  else if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); juega = false; pon(t + (e.key === "ArrowRight" ? 1 : -1) * (e.shiftKey ? 1 : 1 / FPS)); }
});
function paso(ms) {
  const dt = Math.min(.1, (ms - antes) / 1000); antes = ms;
  if (juega) { t += dt * +vel.value; const d0 = clamp(+desde.value || 0, 0, DUR - .5); if (t >= DUR - 1 / FPS) t = d0; if (t < d0) t = d0; sucio = true; }
  if (sucio) { pinta(t); sucio = false;
    linea.value = t; lee.textContent = `${t.toFixed(2)} s · cuadro ${Math.round(t * FPS)}` + (P.antes ? ` · mapa ${(t - t0()).toFixed(2)} s` : ""); bJuega.textContent = juega ? "❚❚" : "▶";
    for (const { i, b, M, cine } of pistas) { const o = cine ? 0 : t0(); i.style.left = `${100 * (o + M.ini) / DUR}%`; i.style.width = `${100 * Math.max(M.dur, .02) / DUR}%`; b.style.left = `${100 * t / DUR}%`; } }
  requestAnimationFrame(paso);
}

/* ---------- el cuadro cabe a la izquierda del panel, sobre la barra ---------- */
const lz = document.getElementById("lienzo");
function encaja() { const w = innerWidth - ANCHO, h = innerHeight - BARRA, s = Math.min(w / 1920, h / 1080);
  lz.style.transform = `translate(${((w - 1920 * s) / 2).toFixed(1)}px, ${((h - 1080 * s) / 2).toFixed(1)}px) scale(${s.toFixed(4)})`; }
addEventListener("resize", encaja); encaja();
refresca.forEach(f => f()); caja.value = json();
requestAnimationFrame(paso);
})();
