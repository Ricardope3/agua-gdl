// node losa-suelta.mjs [guadalajara-3d-cables.js]: los postes de luz se plantan por pedazos, y a medio plantar la cámara puede brincar y la ciudad soltar una calle.
// Aquí se fuerza ese orden, sin navegador: la obra se detiene, se suelta la losa y la obra sigue. Nadie puede escribir en un búfer ya borrado, y las losas que se quedan sí reciben sus cambios.
import { readFileSync } from "node:fs";
const archivo = process.argv[2] || new URL("../../../../web/guadalajara-3d-cables.js", import.meta.url).pathname, codigo = readFileSync(archivo, "utf8"), LUCES = 30;
const corre = (momento) => {
  const borrados = new Set(), escritos = new Set(), males = []; let atado = null, n = 0;
  const gl = new Proxy({ createBuffer: () => ({ n: n++ }), createVertexArray: () => ({}), deleteBuffer: (b) => borrados.add(b), bindBuffer: (_, b) => { if (borrados.has(b)) males.push("se usó un búfer ya borrado"); atado = b; }, bufferSubData: () => escritos.add(atado) }, { get: (o, k) => o[k] ?? (/^[A-Z_0-9]+$/.test(k) ? k : () => {}) });
  const losa = (x) => { const F = new Int16Array(2 * LUCES); for (let i = 0; i < LUCES; i++) { F[2 * i] = (x < 0 ? 990 : -990) * 16; F[2 * i + 1] = (i * 6 - 990) * 16; } return { x, y: 1000, c: { nf: LUCES, faros: F.slice(), brazos: new Int8Array(2 * LUCES).fill(1), lin: { F, F0: F.slice(), f: gl.createBuffer() } } }; };
  const A = losa(-2000), B = losa(0), C = { gl, altura: () => 0, compila: () => ({}), cam: { x: 0, y: -900 }, losas: [A, B], ANCHO: [], V: { fijo: [], proyecta: [] }, solidos: [], sucia() {}, alumbra() {}, tren: null };
  const window = {}, lienzo = { getContext: () => ({}) }; new Function("window", "document", codigo)(window, { createElement: () => lienzo });
  const V = { C, FIG: {}, chico: true, monton: () => ({ n: 0 }), mete: (m) => { m.n++; }, sube() {}, borra() {}, tapa: () => true, hoja() {} }, F = { vias: [], tareas: [], dentro: () => false, cercaDe() {} };
  const o = window.__cables(V, F, {}); o.rehaz([], []); const a = A.c, b = B.c, suelta = () => { borrados.add(a.lin.f); A.c = null; };
  let pasos = 0; do { if (pasos === momento) suelta(); pasos++; } while (o.sigue() && pasos < 99);
  return { pasos, males, a: escritos.has(a.lin.f), b: escritos.has(b.lin.f), apagadas: a.sinPoste?.size || 0 };
};
let mal = 0; const di = (si, que) => { console.log(si ? "✓" : "✗", que); if (!si) mal++; };
const base = corre(-1); di(base.a && base.b && !base.males.length, `sin brincos: se escriben las dos losas, en ${base.pasos} pedazos`);
di(base.pasos > 2, "la obra sí se detiene a medio camino"); let conLuces = 0;
for (let k = 1; k < base.pasos; k++) { const r = corre(k); if (r.apagadas) conLuces++; di(!r.males.length && r.b, `la losa se suelta tras el pedazo ${k}: ${r.males[0] || "nadie la toca"}; la otra ${r.b ? "sí" : "no"} se escribe`); }
di(conLuces > 0, `en ${conLuces} de esos momentos la losa ya tenía luces por apagar`); process.exit(mal ? 1 : 0);
