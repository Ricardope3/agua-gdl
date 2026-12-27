// node luces-tren.mjs [guadalajara-3d-cables.js]: las luces que estaban bajo la Línea 3 y pasaron a la otra banqueta. Sin navegador, con una calle inventada.
// Si la obra se corta a medias y empieza otra, la losa que ya movió sus luces todavía tiene que subirlas; y una luz ya quitada no le estorba a la que se mueve.
import { readFileSync } from "node:fs";
const archivo = process.argv[2] || new URL("../../../../web/guadalajara-3d-cables.js", import.meta.url).pathname, codigo = readFileSync(archivo, "utf8");
const corre = ({ corta = -1, estorba = false }) => {
  const subidas = new Map(); let atado = null;
  const gl = new Proxy({ createBuffer: () => ({}), createVertexArray: () => ({}), bindBuffer: (_, b) => { atado = b; }, bufferSubData: (_, __, F) => subidas.set(atado, F.slice()) }, { get: (o, k) => o[k] ?? (/^[A-Z_0-9]+$/.test(k) ? k : () => {}) });
  // cada luz va a 1.8 m de su poste; el brazo apunta al oriente
  const losa = (P) => { const F = new Int16Array(P.flatMap(([x, y]) => [Math.round((x + 1.8) * 16), y * 16])); return { x: -1000, y: 1000, c: { nf: P.length, faros: F.slice(), brazos: new Int8Array(P.flatMap(() => [127, 0])), lin: { F, F0: F.slice(), f: {} } } }; };
  const A = losa(estorba ? [[20, 0], [0, 0]] : [0, 1, 2, 3, 4].map((i) => [0, i * 20])), B = losa(Array.from({ length: 60 }, (_, i) => [100, i * 5 - 150]));
  const C = { gl, altura: () => 0, compila: () => ({}), cam: { x: 0, y: 0 }, losas: [A, B], ANCHO: [0, 5], V: { fijo: [], proyecta: [] }, solidos: [], sucia() {}, alumbra() {}, tren: { pega: (x, y) => Math.abs(x) < 4 ? [0, y, 10] : null } };
  const window = {}; new Function("window", "document", codigo)(window, { createElement: () => ({ getContext: () => ({}) }) });
  const V = { C, FIG: {}, chico: false, monton: () => ({ n: 0 }), mete: (m) => m.n++, sube() {}, borra() {}, tapa: (x, y) => estorba && x > 19 && x < 21 && Math.abs(y) < 1, hoja() {} }, F = { vias: [], tareas: [], dentro: () => false, cercaDe: (x, y, r, f) => f({ niv: 0, D: 1, cl: 1, w: 0, n: [0, 0] }), proyecta: (q, x) => [Math.abs(x - 10)] };
  const o = window.__cables(V, F, {}); o.rehaz([], []); let n = 0; for (let i = 0; i < corta; i++) o.sigue(); if (corta > 0) o.rehaz([], []); while (o.sigue() && ++n < 99);
  const s = subidas.get(A.c.lin.f); return { pasos: n, movidas: A.c.movidas?.size || 0, quitadas: A.c.sinPoste?.size || 0, alDia: !!s && s.every((v, i) => v === A.c.faros[i]) };
};
let mal = 0; const di = (si, que) => { console.log(si ? "✓" : "✗", que); if (!si) mal++; };
const base = corre({}); di(base.movidas === 5 && base.alDia, `de corrido, en ${base.pasos} pedazos: ${base.movidas} de 5 luces cruzan y se suben`); di(base.pasos > 2, "la obra sí se detiene a medio camino");
for (let k = 1; k <= base.pasos; k++) { const r = corre({ corta: k }); di(r.movidas === 5 && r.alDia, `cortada tras el pedazo ${k}: ${r.movidas} movidas, ${r.alDia ? "subidas" : "sin subir"}`); }
const e = corre({ estorba: true }); di(e.movidas === 1 && e.quitadas === 1, `junto a una luz ya quitada: ${e.movidas} movida, ${e.quitadas} quitada`); process.exit(mal ? 1 : 0);
