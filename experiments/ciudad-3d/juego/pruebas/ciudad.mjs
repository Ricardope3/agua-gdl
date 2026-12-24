// La ciudad de /guadalajara-3d sin navegador: relieve, casas, trazos y recorridos, para probar en Node las partes del juego (web/juego/*.js) tal como se publican.
//   import { ciudad, corre, WEB } from "./ciudad.mjs"; const { C, V } = await ciudad({ guarda, losas });
//   guarda: cuántas losas de 2 km quedan en memoria; losas: otra carpeta con e*.gz y c*.gz, para probar un horneado antes de publicarlo.
// Los decodificadores son los de web/guadalajara-3d.js («lee», «leeTrazos», «malla»): si allá cambia un formato, aquí también.
import { readFileSync, existsSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { runInThisContext } from "node:vm";
import { fileURLToPath } from "node:url";
export const RAIZ = fileURLToPath(new URL("../../../../", import.meta.url)), WEB = RAIZ + "web/";
export const abre = (f) => { const b = gunzipSync(readFileSync(f)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
globalThis.window ??= globalThis;
export const corre = (f) => runInThisContext(readFileSync(WEB + f, "utf8"), { filename: f });

export const LADO = 2000, ANCHO = [1.1, .9, 1.2, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7, 1.6, 1.2, 3, 7], MEDIO = { 7: 3.6, 8: 5.25, 9: 5.4, 10: 5.55, 11: 5.7 };
const lim = (x, a, b) => Math.min(b, Math.max(a, x)), mez = (a, b, t) => a + (b - a) * t, azar = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };

// lo que la página quita al leer una losa: los polígonos de SOBRAN, sacados del mismo archivo para que no haya dos listas
const SOBRAN = (() => { const t = readFileSync(WEB + "guadalajara-3d.js", "utf8"), a = t.indexOf("const SOBRAN = ["), b = t.indexOf("\n  const sobra = ", a); if (a < 0 || b < 0) throw new Error("SOBRAN ya no está en guadalajara-3d.js como antes"); return new Function(t.slice(a, b) + "\nreturn SOBRAN;")().map((q) => ({ q, a: Math.min(...q.filter((_, i) => !(i & 1))), b: Math.max(...q.filter((_, i) => !(i & 1))), c: Math.min(...q.filter((_, i) => i & 1)), d: Math.max(...q.filter((_, i) => i & 1)) })); })();
const sobra = (x, y) => SOBRAN.some(({ q, a, b, c, d }) => { if (x < a || x > b || y < c || y > d) return false; let si = false; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) if ((q[i + 1] > y) !== (q[j + 1] > y) && x < q[i] + (y - q[i + 1]) * (q[j] - q[i]) / (q[j + 1] - q[i + 1])) si = !si; return si; });

// casas, contornos y árboles de una losa
const lee = (L, b) => { const [nc, np, nv, na] = new Uint32Array(b, 0, 4), g = { nc, np }; let o = 16; const u16 = (n) => { const r = new Uint16Array(b, o, n); o += 2 * n; return r; }, u8 = (n) => { const r = new Uint8Array(b, o, n); o += n; return r; };
  const cx = u16(nc), cy = u16(nc), l = u16(nc), w = u16(nc), an = u8(nc), h = u8(nc), t = u8(nc); if (o & 1) o++; for (let i = 0; i < nc; i++) if (sobra(L.x + cx[i] / 32, L.y - cy[i] / 32)) l[i] = w[i] = h[i] = 0; if (nc) g.datos = { cx, cy, l, w, an, h, t };
  if (np) { const pn = u16(np), ph = u8(np), pt = u8(np), xy = new Int16Array(b, o, 2 * nv); o += 4 * nv; g.planos = { pn, ph, pt, xy }; for (let e = 0, s = 0; e < np; s += pn[e++]) { let mx = 0, my = 0; for (let k = s; k < s + pn[e]; k++) { mx += xy[2 * k]; my += xy[2 * k + 1]; } if (sobra(L.x + 1000 + mx / pn[e] / 16, L.y - 1000 - my / pn[e] / 16)) ph[e] = 0; } }
  const a = u8(3 * na); g.na = na; g.arboles = new Float32Array(3 * na);
  for (let i = 0; i < na; i++) { const m = a[3 * i + 2]; g.arboles[3 * i] = L.x + a[3 * i] * 10 + ((m & 3) + .5) * 2.5 + azar(i, 1) * 1.6 - .8; g.arboles[3 * i + 1] = L.y - (a[3 * i + 1] * 10 + ((m >> 2 & 3) + .5) * 2.5) + azar(i, 2) * 1.6 - .8; g.arboles[3 * i + 2] = 4.2 + (m >> 4) * 2 + 1.6 * azar(i, 3); }
  return g; };
// calles, veredas, parques y agua de una losa: líneas y anillos en metros de la escena
export const leeTrazos = (L, b) => { const [nl, np, nr, nq] = new Uint32Array(b, 0, 4), D = new Uint8Array(b); let o = 16; const u8 = (n) => D.subarray(o, o += n), par = (n, T, suma) => { const r = new T(n); let s = 0; for (let i = 0; i < n; i++) { const v = D[o + i] | D[o + n + i] << 8; r[i] = suma ? s += v : v; } o += 2 * n; return r; };
  const cl = u8(nl), us = u8(nr), cu = par(nl + nr, Uint16Array), x = par(np, Int16Array, true), y = par(np, Int16Array, true), X = par(nq, Int16Array, true), Y = par(nq, Int16Array, true), es = u8(np), lineas = [], anillos = []; let p = 0, q = 0;
  const pts = (x, y, a, n) => { const r = new Float32Array(2 * n); for (let i = 0; i < n; i++) { r[2 * i] = L.x + 1000 + x[a + i] / 16; r[2 * i + 1] = L.y - 1000 + y[a + i] / 16; } return r; };
  for (let i = 0; i < nl; i++) { lineas.push({ clase: cl[i], p: pts(x, y, p, cu[i]), es: es.subarray(p, p + cu[i]) }); p += cu[i]; } for (let i = 0; i < nr; i++) { anillos.push({ uso: us[i], p: pts(X, Y, q, cu[nl + i]) }); q += cu[nl + i]; }
  return { lineas, anillos }; };

// las alturas del suelo, en decímetros: el mismo lector que «malla» de guadalajara-3d.js (las empaca empaca.py)
const alturas = (b, { w, h }) => { const c = new Uint32Array(b, 0, 13), B = new Uint8Array(b), z = new Uint16Array(w * h), R = w + 4, D = new Uint8Array((h + 2) * R), I = [], X = []; let e = 52, o = 52 + 2 * c[0]; for (let k = 3; k < 13; k += 2) { I.push(2 * o); X.push(o += c[k] + 1 >> 1); o += c[k + 1]; }
  for (let j = 0, q = 0; j < h; j++) for (let i = 0, a = (j + 2) * R + 2, s = 0; i < w; i++, q++, a++) { const n = a - R, t = 2 * D[n] + D[n - 1] + D[n + 1] + D[n - 2] + D[n + 2] + D[n - R], k = t < 11 ? t < 5 ? t < 2 ? 0 : 1 : 2 : t < 24 ? 3 : 4, m = I[k]++; let d = B[m >> 1] >> 4 * (m & 1) & 15;
    if (d > 14) d = B[X[k]++]; D[a] = d; if (d > 254) { d = B[e] | B[e + 1] << 8; e += 2; } s += d & 1 ? -(d + 1 >> 1) : d >> 1; z[q] = 10 * s + (j ? z[q - w] : 0); }
  for (let q = c[1] * w, n = q + c[2] * w; q < n; q++) z[q] += B[o++] - 5; return z; };

export const ciudad = async ({ guarda = 80, losas: DE = WEB + "ciudad/" } = {}) => {
  const idx = JSON.parse(readFileSync(DE + "indice.json")), d = idx.denso, Zd = Float32Array.from(alturas(abre(WEB + "ciudad/alturas.gz"), d), (z) => z / 10);
  const cota = (x, y) => { let c = lim((x - d.x) / d.c, 0, d.w - 1.001), r = lim((d.y - y) / d.c, 0, d.h - 1.001); const i = c | 0, j = r | 0; c -= i; r -= j; const k = j * d.w + i; return mez(mez(Zd[k], Zd[k + 1], c), mez(Zd[k + d.w], Zd[k + d.w + 1], c), r); };
  // el suelo que se dibuja: los triángulos de la malla, no el relieve
  const x0 = 645000 - idx.origen[0], y1 = 2303000 - idx.origen[1], altura = (x, y) => { const u = x - x0, v = y1 - y; if (u < 0 || v < 0 || u >= 49000 || v >= 48000) return cota(x, y);
    const w = (u < 48000 ? LADO : 1000) / 64, h = LADO / 64, a = Math.floor(u / w), b = Math.floor(v / h), i = u / w - a, j = v / h - b, X = x0 + a * w, Y = y1 - b * h, p = cota(X + w, Y), q = cota(X, Y - h);
    if (i + j < 1) { const o = cota(X, Y); return o + (p - o) * i + (q - o) * j; } const o = cota(X + w, Y - h); return o + (q - o) * (1 - i) + (p - o) * (1 - j); };
  const hay = new Map(idx.losas.map((l) => [l[0] + "-" + l[1], l])), losas = []; for (let j = 0; j < 24; j++) for (let i = 0; i < 25; i++) { const l = hay.get(i + "-" + j); losas.push({ i, j, x: 645000 + i * LADO - idx.origen[0], y: 2303000 - j * LADO - idx.origen[1], n: l ? l[2] : 0, conC: l ? l[4] : 0, g: null, c: null }); }
  const C = { LADO, ANCHO, altura, losas, solidos: [], hitos: [], idx, pide: async (f) => ({ json: async () => JSON.parse(readFileSync(WEB + f.split("?")[0])) }), abre: async (f) => abre(WEB + f.split("?")[0]) };
  // las losas se leen cuando alguien se acerca y se sueltan las que llevan más tiempo sin usarse
  const vivas = new Set(), en = (x, y) => { const i = Math.floor((x - losas[0].x) / LADO), j = Math.floor((losas[0].y - y) / LADO); return i < 0 || j < 0 || i > 24 || j > 23 ? null : losas[j * 25 + i]; };
  C.trae1 = (L) => { if (!L) return L; if (vivas.delete(L)) { vivas.add(L); return L; } const f = `${DE}e${L.i}-${L.j}.gz`, c = `${DE}c${L.i}-${L.j}.gz`; L.g = L.n && existsSync(f) ? lee(L, abre(f)) : null; L.c = L.conC && existsSync(c) ? leeTrazos(L, abre(c)) : null; vivas.add(L); for (const q of vivas) { if (vivas.size <= guarda) break; q.g = q.c = q.trazo = null; vivas.delete(q); } return L; };
  C.junto = (x, y, m = 130) => { for (const [a, b] of [[-m, -m], [m, -m], [-m, m], [m, m]]) C.trae1(en(x + a, y + b)); return en(x, y); }; C.en = en;
  corre("guadalajara-3d-avenidas.js"); const { J, rutas, franjas } = await window.__calles(C);
  return { C, V: { C, J, rutas, franjas, MEDIO, extras: [], mov: {}, PINTURA: [[.5, .5, .5]] }, idx }; };

// los puentes y los túneles de la página, leídos con un gl de mentiras; quedan en C.niveles
export const niveles = async (C) => { const gl = new Proxy({}, { get: (t, k) => typeof k === "string" && /^[A-Z_0-9]+$/.test(k) ? 1 : () => ({}) }); corre("guadalajara-3d-niveles.js"); return C.niveles = await window.__niveles({ gl, altura: C.altura, abre: C.abre, chico: false, LUZ: "", SOMBRA: "", FAROL: "", GRIS: [.468, .464, .455], compila: () => ({ p: 1, u: {} }), usa: () => ({}), seVe: () => true, echa: () => {}, trae: async () => {}, calles: C.calles, siembran: [], libres: [] }); };

// los carriles de un recorrido, angostados a lo que mide el asfalto que se dibuja: [metros a la derecha del eje, sentido]
export const carriles = (r) => { const n = r.carriles; if (r.uno) { const l = Math.min(3.2, (2 * MEDIO[r.clase] - .6) / n); return Array.from({ length: n }, (_, i) => [(i - (n - 1) / 2) * l, 1]); } const m = Math.max(1, Math.round(n / 2)), l = Math.min(3.2, (MEDIO[r.clase] - .1) / m); return [1, -1].flatMap((s) => Array.from({ length: m }, (_, i) => [(i + .5) * l, s])); };
