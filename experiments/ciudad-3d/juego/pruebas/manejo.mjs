// Prueba los coches del juego (web/juego/manejo.js) sin navegador, sobre un piso inventado: node experiments/ciudad-3d/juego/pruebas/manejo.mjs [tipo …]
// Falla si un coche se va de lado con las manos fuera del volante, si cambia con los cuadros por segundo, si atraviesa una pared o a otro coche, o si un número se dispara.
import { readFileSync } from "node:fs";
const CODIGO = readFileSync(new URL("../../../../web/juego/manejo.js", import.meta.url), "utf8"), f = (x, n = 1) => +x.toFixed(n), KMH = 3.6;

const pista = (tipo, { piso = () => 0, contra = () => {} } = {}) => {
  globalThis.window = { __partes: {} }; (0, eval)(CODIGO);
  const J = { C: { trae: async () => {}, noche: 0 }, V: { PINTURA: [[1, 1, 1], 0, 0, 0, [1, 1, 1]], extras: [], cerca2: () => false }, yo: { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, r: 0, w: 0, auto: null }, entrada: { gira: 0, acelera: 0, frena: 0, mano: 0 }, autos: [], cuerpos: [], avisa: () => {}, oye: () => {}, marcha: true, flota: { raya: () => {} } };
  J.mundo = { piso, contra, calle: () => null }; J.manejo = window.__partes.manejo(J); const A = J.A = J.manejo.nuevo(tipo, 0, 0, 0); J.manejo.sube(A);
  // cada cuadro da los pasos de 1/120 s que le tocan, como el juego
  J.corre = (s, pide = {}, cada, cps = 60) => { Object.assign(J.entrada, pide); let debe = 0; for (let k = Math.round(s * cps); k > 0; k--) { for (debe += 1 / cps; debe > 1 / 240; debe -= 1 / 120) J.manejo.paso(1 / 120); J.manejo.cuadro(1 / cps); if (cada && cada(J) === false) break; } for (const k in pide) J.entrada[k] = 0; return J; };
  J.pon = (v) => { Object.assign(J.yo, { x: 1e-3, y: 0, r: 0, w: 0, z: piso(0, 0), vx: 0, vy: v / KMH, vz: 0 }); return J; }; J.v = () => Math.hypot(J.yo.vx, J.yo.vy) * KMH; return J; };

let malas = 0, vistas = 0; const pide = (bien, texto) => { vistas++; if (!bien) { malas++; console.log("  FALLA:", texto); } };
const TODOS = Object.keys(pista("viejo").manejo.TIPOS), tipos = process.argv.length > 2 ? process.argv.slice(2) : TODOS;
for (const tipo of tipos) {
  const J = pista(tipo), T = J.manejo.TIPOS[tipo]; let t = 0, cien = 0, ay = 0; J.corre(45, { acelera: 1 }, () => { t += 1 / 60; if (!cien && J.v() >= 100) cien = t; }); const tope = J.v();
  const de = Math.min(100, tope * .8), K = pista(tipo).pon(de); K.corre(12, { frena: 1 }, () => K.v() > .5); const frena = K.yo.y;
  const L = pista(tipo).pon(Math.min(60, tope * .7)); L.corre(3, { gira: 1, acelera: .6 }, () => { ay = Math.max(ay, Math.abs(L.yo.w) * L.v() / KMH / 9.81); });
  // doscientos metros sin tocar el volante
  const D = pista(tipo).pon(Math.min(60, tope * .7)); D.corre(40, { acelera: .35 }, () => D.yo.y < 200); const lado = Math.abs(D.yo.x) * 100;
  pide(D.yo.y >= 200 && lado < 10, `${tipo}: en ${f(D.yo.y, 0)} m se fue ${f(lado)} cm de lado (menos de 10)`);
  // la misma vuelta a 30, 60 y 144 cuadros por segundo
  const donde = [30, 60, 144].map((cps) => { const Q = pista(tipo).pon(Math.min(50, tope * .6)); Q.corre(1, { acelera: .8 }, 0, cps); Q.corre(1.5, { gira: 1, acelera: .3 }, 0, cps); Q.corre(1, { frena: .6 }, 0, cps); return [Q.yo.x, Q.yo.y]; }), aparta = Math.max(...donde.map(([x, y]) => Math.hypot(x - donde[1][0], y - donde[1][1])));
  pide(aparta < .5, `${tipo}: a 30, 60 y 144 cuadros termina a ${f(aparta, 2)} m de sí mismo (menos de .5)`);
  // parado se queda parado
  const P = pista(tipo); P.corre(8); pide(Math.hypot(P.yo.x, P.yo.y) < .05 && [P.yo.z, P.A.f.p[2]].every(Number.isFinite), `${tipo}: parado se movió ${f(Math.hypot(P.yo.x, P.yo.y) * 100)} cm en 8 s (menos de 5)`);
  // contra una pared a cien: ni la cruza ni se dispara
  const muro = Math.max(6, de * .6), M = pista(tipo, { contra: (x, y, R, z0, z1, fn) => { if (y + R > muro) fn({ nx: 0, ny: -1, hondo: y + R - muro, que: 0, alto: 6, cosa: null }); } }).pon(de); M.corre(4, { acelera: 1 }); pide(M.yo.y < muro + .3 && [M.yo.x, M.yo.y, M.yo.z, M.yo.r].every(Number.isFinite) && M.A.golpes > 3, `${tipo}: contra la pared quedó en ${f(M.yo.y)} m de ${f(muro, 0)}, golpes ${f(M.A.golpes)}`);
  // una banqueta de 15 cm y, un metro después, una barda de 60: el brinco no la salva
  const Q = pista(tipo, { piso: (x, y) => y > muro - 1 ? .15 : 0, contra: (x, y, R, z0, z1, fn) => { if (z0 < .75 && y + R > muro) fn({ nx: 0, ny: -1, hondo: y + R - muro, que: 0, alto: .75, cosa: null }); } }).pon(de); Q.corre(4, { acelera: 1 }); pide(Q.yo.y < muro + .3 && Q.A.golpes > 3, `${tipo}: brincó la barda de 60 cm, quedó en ${f(Q.yo.y)} m de ${f(muro, 0)}`);
  console.log(`${tipo}: 0–100 en ${cien ? f(cien) + " s" : "no llega"}, tope ${f(tope, 0)} km/h, de ${f(de, 0)} a 0 en ${f(frena)} m, de lado ${f(ay, 2)} g; ${f(lado)} cm en 200 m; 30/60/144: ${f(aparta, 2)} m`); }

// coche contra coche: se reparten el golpe, no se enciman y no sale velocidad de la nada
for (const [uno, otro, v, lado] of [["viejo", "nuevo", 60, 0], ["pipa", "vocho", 50, .5], ["chico", "camion", 70, .3], ["moto", "nuevo", 40, .2]]) {
  const J = pista(uno).pon(v), A = J.A, B = J.manejo.nuevo(otro, lado, 14, 0), m = [A.t.m, B.t.m]; B.f.duerme = 0; let u = 0, antes = 0, gana = 0; J.corre(4, { acelera: .3 }, () => { const p = m[0] * Math.hypot(A.f.v[0], A.f.v[1]) ** 2 + m[1] * Math.hypot(B.f.v[0], B.f.v[1]) ** 2; if (A.golpes && !u) u = A.golpes; if (antes && u && p > antes * 1.06 + 2e4) gana = Math.max(gana, p / antes); antes = p; });
  const s = Math.sin(A.r), c = Math.cos(A.r), d = (B.x - A.x) * s + (B.y - A.y) * c, sumido = [A, B].reduce((h, O) => h + Math.max(0, ...O.abolladuras.map((q) => q[7])), 0), juntos = A.t.l + B.t.l - Math.abs(d) - sumido;
  pide(u > 1.5 && B.golpes > 1.5, `${uno} contra ${otro}: no hubo golpe`); pide(Math.abs(Math.atan2(Math.sin(A.r - B.r), Math.cos(A.r - B.r))) > .35 || juntos < .25 || Math.abs((B.x - A.x) * c - (B.y - A.y) * s) > A.t.w + B.t.w - .25, `${uno} contra ${otro}: quedaron encimados ${f(juntos, 2)} m`); pide(!gana, `${uno} contra ${otro}: la energía creció ${f(gana, 2)} veces`);
  console.log(`${uno} a ${v} km/h contra ${otro} parado: golpe de ${f(u)} m/s, abolladuras ${A.abolladuras.length} y ${B.abolladuras.length}`); }

// dos que aparecen encimados se separan sin salir volando
{ const J = pista("viejo"), A = J.A, B = J.manejo.nuevo("van", .4, A.t.l * 2 - .8, .1); B.f.duerme = 0; let v = 0; J.corre(2, { mano: 1 }, () => { v = Math.max(v, Math.hypot(A.f.v[0], A.f.v[1]), Math.hypot(B.f.v[0], B.f.v[1])); }); const d = Math.hypot(B.x - A.x, B.y - A.y); pide(d > A.t.l + B.t.l - .15 && v < 2, `encimados: quedaron a ${f(d, 2)} m entre centros (${f(A.t.l + B.t.l, 2)} si apenas se tocan), a ${f(v, 1)} m/s`); }

{ const J = pista("viejo").pon(40); J.corre(1); J.A.f.v[0] = NaN; J.corre(1, { acelera: 1 }); pide([J.yo.x, J.yo.y, J.yo.z, J.yo.r].every(Number.isFinite), "un número que se dispara dejó el coche en la nada"); }
console.log(malas ? `FALLA: ${malas} de ${vistas} pruebas` : `BIEN: ${vistas} pruebas, ${tipos.length} de ${TODOS.length} vehículos`); process.exit(malas || !vistas ? 1 : 0);
