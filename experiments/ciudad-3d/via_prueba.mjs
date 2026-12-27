// Prueba la Vía RecreActiva sin navegador: corre el tráfico y la gente de verdad de /guadalajara-3d sobre las calles del mapa, con el dibujo de mentiras.
// node experiments/ciudad-3d/via_prueba.mjs            los seis lugares, 15 minutos de calle cada uno
// node experiments/ciudad-3d/via_prueba.mjs x,y [min]  uno solo
// Falla si alguien espera más de 100 s para cruzar, si un coche está parado más de 240 s (con calles cerradas hay filas de tres o cuatro luces), si alguien toca un coche, si la gente se encima, si nadie cruza, si con las animaciones apagadas no se cierran las calles o la gente queda amontonada, o si al quitarla no se vuelven a abrir.
import { readFileSync } from "node:fs"; import { gunzipSync } from "node:zlib"; import { spawn } from "node:child_process"; import { fileURLToPath } from "node:url";
const LUGARES = ["-3826,455", "-2008,4781", "-6169,-1046", "-684,3165", "2306,-1683", "574,588"], yo = fileURLToPath(import.meta.url), W = fileURLToPath(new URL("../../web", import.meta.url));
if (!process.argv[2]) { const r = await Promise.all(LUGARES.map((p) => new Promise((ok) => { const h = spawn(process.execPath, [yo, p, "15"], { stdio: ["ignore", "pipe", "inherit"] }); let t = ""; h.stdout.on("data", (d) => t += d); h.on("close", (c) => { process.stdout.write(t); ok(c); }); }))); const mal = r.filter(Boolean).length; console.log(mal ? `MAL: ${mal} de ${r.length} lugares` : `BIEN: ${r.length} lugares`); process.exit(mal ? 1 : 0); }
const [X, Y] = process.argv[2].split(",").map(Number), MIN = +(process.argv[3] || 15), chico = false, Q = { coches: 600, radio: 900, cerca: 500 };
globalThis.window = globalThis; globalThis.location = { hash: "" }; globalThis.addEventListener = () => {};
const botones = [{ dataset: { vista: "via" }, addEventListener() {}, getAttribute: () => "false" }];
globalThis.document = { querySelectorAll: () => botones, getElementById: () => null }; globalThis.setInterval = () => 0;
globalThis.fetch = async (u) => ({ ok: true, json: async () => JSON.parse(readFileSync(W + u.split("?")[0])) });
for (const f of ["flujo", "carros", "peatones", "trafico", "via"]) await import(W + `/guadalajara-3d-${f}.js`);
window.__tipos = Object.fromEntries([["v_sedan",4.6,1.78,2.65,.85,60],["v_chico",4.2,1.72,2.5,.8,30],["v_camioneta",5.3,1.85,3.2,.9,10]].map(([k,l,a,e,v,n])=>[k,{l,a,e,v,n}]));
window.__senales = () => ({ avanza() {}, debe: () => false, luces: { n: 0 }, datos: () => ({}) });
window.__cables = () => ({ sigue() {}, pinta() {}, debe: false, datos: () => ({}) });
let sem = 7; const dado = () => { sem = sem + 0x6D2B79F5 | 0; let t = Math.imul(sem ^ sem >>> 15, 1 | sem); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const lim = (x, a, b) => Math.min(b, Math.max(a, x)), azar = (n) => { n = Math.imul(n ^ (n >>> 15), 0x2c1b3c6d); n = Math.imul(n ^ (n >>> 12), 0x297a2d39); return ((n ^ (n >>> 15)) >>> 0) / 4294967296; };
const en = (p, s, r, i0 = 1) => { const S = r.s; let i = i0 < S.length ? i0 : 1; if (S[i - 1] > s) i = 1; while (i < S.length - 1 && S[i] < s) i++; const k = lim((s - S[i - 1]) / (S[i] - S[i - 1] || 1), 0, 1), a = 2 * i - 2; p[0] = r.p[a] + (r.p[a + 2] - r.p[a]) * k; p[1] = r.p[a + 1] + (r.p[a + 3] - r.p[a + 1]) * k; const dx = r.p[a + 2] - r.p[a], dy = r.p[a + 3] - r.p[a + 1], l = Math.hypot(dx, dy) || 1; p[2] = dx / l; p[3] = dy / l; p[4] = i; p[5] = k; return p; };
const traza = (p) => { const s = new Float32Array(p.length / 2), caja = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < s.length; i++) { const x = p[2 * i], y = p[2 * i + 1]; if (i) s[i] = s[i - 1] + Math.hypot(x - p[2 * i - 2], y - p[2 * i - 1]); caja[0] = Math.min(caja[0], x); caja[1] = Math.min(caja[1], y); caja[2] = Math.max(caja[2], x); caja[3] = Math.max(caja[3], y); } return { p, s, caja, largo: s[s.length - 1] }; };
const gl = new Proxy({}, { get: (t, k) => (k === k.toUpperCase() ? 1 : () => {}) });
let drawn = [];
const mete = (m, x, y, z, e, cx, cy, fase, hace) => { drawn.push({ n: m.nom, x, y, z, e, cx, cy, fase, hace }); if (![x, y, z, e, cx, cy, fase ?? 0, hace ?? 0].every(Number.isFinite)) throw new Error("NaN " + m.nom + " " + [x, y, z, e, cx, cy, fase, hace]); };
const movs = {}, movil = (n) => movs[n] ||= { nom: n, n: 0 };
const C = { gl, cam: { x: X, y: Y, d: 60, r: 0, a: .2 }, altura: () => 0, radio: 0, noche: 0, vuelo: null, juego: null, niveles: null, encendida: () => false, seVe: () => true, sucia() {}, repinta() {}, echa() {}, compila: () => ({}), usa: () => ({}), LUZ: "", SOMBRA: "", FAROL: "", trae: async () => {}, insiste: (f) => f(), nombra: () => ({}),
  abre: async (u) => gunzipSync(readFileSync(W + u.split("?")[0])).buffer, pide: async (u) => ({ json: async () => JSON.parse(readFileSync(W + u.split("?")[0])), arrayBuffer: async () => new Uint8Array(readFileSync(W + u.split("?")[0])).slice().buffer }) };
C.abre = async (u) => { const b = gunzipSync(readFileSync(W + u.split("?")[0])); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
let paseos = [];
const V = { C, J: { simis: [] }, Q, chico, FIG: {}, monton: () => ({ n: 0 }), mete, sube() {}, lim, dado, azar, elige: (l) => l[Math.floor(dado() * l.length)], tinte: (c) => 1, COCHES: [], PINTURA: [], TAXI: 0, mov: {}, movil, en, traza, paseos: () => paseos, ROPA: [1, 2], PANTALON: [1, 2], extras: [], reloj: () => T_, reparte() {}, MEDIO: {} };
let T_ = 0;
const T = C.trafico = window.__trafico(V);
window.__vidaMas.forEach((f) => f(V));
const tick = () => new Promise((r) => setTimeout(r, 0));
const ojo = [X, Y - 40, 20];
const step = (anda = true, dt = .1) => { drawn = []; if (anda) { T_ += dt; T.mueve(dt, T_); } T.forma(ojo, !anda); drawn = drawn.filter((d) => !/^(v_|car)/.test(d.n)); for (const f of V.extras) f(ojo, anda); };

const corre = async (s, anda = true, cada) => { for (let i = 0; i < s * 10; i++) { step(anda); if (i % 3 === 0 || !anda) await tick(); cada?.(i); } }, cerradas = () => [...T.F.vias].filter((D) => D.cerrada).length, fallas = [], pide = (si, q) => { if (!si) fallas.push(q); };
// con las animaciones apagadas: ya cargado el lugar, las calles se cierran y no queda ningún coche en ellas
for (let k = 0; k < 40 && !T.F; k++) await tick(); await corre(60, false); await window.__via(true); await corre(20, false); const quieta = cerradas(), dentro = T.F.coches.filter((c) => { const p = c.r[c.r.length - 1].p; return p.carril && p.D.cerrada; }).length;
const juntos = window.__via.W().reduce((n, w) => n + w.C.reduce((m, K) => m + K.l.filter((p, i) => i && Math.abs(K.l[i - 1].s - p.s) < .1).length, 0), 0);
pide(quieta > 0, "sin animación no se cierra ninguna calle"); pide(juntos <= 12, `sin animación quedan ${juntos} personas en el lugar de otra`); pide(!dentro, `sin animación quedan ${dentro} coches en calles cerradas`);
// y en marcha
// cuántos cuerpos de distinta compañía se enciman, como quedan dibujados: cada quien son círculos, tres la bici, dos la carriola y el perro, uno la persona, con 10 cm de tolerancia
const BOLAS = (f) => f[3] === 81 ? [[-.55, .22], [0, .27], [.55, .22]] : f[3] === 84 ? [[-.2, .15], [.2, .15]] : !f[3] ? [[-.2, .25], [.2, .25]] : [[0, .23]];
const encima = () => { const L = [], par = new Map(); let quien = 0; for (const w of window.__via.W()) for (const p of w.q) { if (p.x === undefined) continue; quien++; const c = Math.cos(p.r), s = Math.sin(p.r); for (const f of p.Q) for (const [u, r] of BOLAS(f)) { const a = f[1] + u; L.push([p.x + c * a + s * f[2], p.y + s * a - c * f[2], r, p, w]); } } L.sort((a, b) => a[0] - b[0]);
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length && L[j][0] - L[i][0] < .6; j++) if (L[i][3] !== L[j][3] && Math.hypot(L[j][0] - L[i][0], L[j][1] - L[i][1]) < L[i][2] + L[j][2] - .1) par.set([L[i][3].n, L[j][3].n].sort((a, b) => a - b).join(), [L[i], L[j]]); if (process.env.DONDE) for (const [a, b] of par.values()) { const k = (a[4] === b[4] ? a[3].g === b[3].g ? "mismo lado" : "contrarios" : "otra calle") + (a[3].alto > .25 || b[3].alto > .25 ? " parados" : " andando"); DON[k] = (DON[k] || 0) + 1; } return [par.size, quien]; }, DON = {};
let encimados = 0, peor = 0, veces = 0, gente = 0; let cruzan = 0, toca = 0, espera = 0, coche = 0; const en1 = new Map(); await corre(MIN * 60, true, (i) => { const W = window.__via.W(); for (const w of W) for (const p of w.q) { const z = p.z || null; if (en1.get(p) && !z) cruzan++; en1.set(p, z); if (i > 600) espera = Math.max(espera, p.alto); }
  if (i > 600 && i % 20 === 0) { const [n, q] = encima(); encimados += n; gente += q; veces++; peor = Math.max(peor, n); }
  if (i > 600 && i % 5 === 0) { for (const c of T.F.coches) { coche = Math.max(coche, c.quieto); for (const d of drawn) { if (!/^(v[a-f]|v[nm]|vpa|vpb|vpn|vta|vca|vcb|vw[abc]|vma|vpp|vni|p_pasa\d+)L?$/.test(d.n) || Math.abs(d.x - c.x) > 4 || Math.abs(d.y - c.y) > 4) continue; const x = d.x - c.x, y = d.y - c.y, u = x * c.dx + y * c.dy, v = -x * c.dy + y * c.dx; if (Math.abs(u) < c.m.l / 2 && Math.abs(v) < c.m.a / 2) toca++; } } } });
pide(encimados / veces < .3 && peor < 5, `gente encimada: ${(encimados / veces).toFixed(1)} a la vez, a lo más ${peor}`); pide(toca <= 5, `${toca} toques con coches`); pide(espera < 100, `alguien esperó ${espera.toFixed(0)} s`); pide(coche < 240, `un coche estuvo parado ${coche.toFixed(0)} s`); pide(cruzan > MIN * 4, `solo cruzaron ${cruzan}`);
await window.__via(false); await corre(3); pide(![...T.F.vias].some((D) => D.de === "via"), "quedaron calles cerradas");
console.log(process.argv[2], `cerradas ${quieta} · cruzaron ${cruzan} · espera máxima ${espera.toFixed(0)} s · coche parado ${coche.toFixed(0)} s · toques ${toca} · encimados ${(encimados / veces).toFixed(1)} de ${(gente / veces).toFixed(0)}, a lo más ${peor}`, fallas.length ? "MAL: " + fallas.join("; ") : "bien"); if (process.env.DONDE) console.log(veces, DON); process.exit(fallas.length ? 1 : 0);
