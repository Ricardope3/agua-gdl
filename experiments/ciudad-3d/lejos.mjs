// La ciudad vista de lejos: la red de calles, las torres más altas, cuánto árbol hay y qué techos abundan en cada rumbo, en un solo archivo.  node lejos.mjs   (escribe web/capas-3d/lejos.gz)
// Lee las losas ya horneadas de web/ciudad/ (c*.gz, calles de Overture Maps; e*.gz, edificios): hay que correrlo otra vez después de hornea.py.
// Archivo: u32 líneas, puntos, torres y líneas de cada clase (5 a 11); luego, en números de 7 bits por byte, los puntos de cada línea menos uno, dónde empieza (x, y, diferencia con el
// punto anterior) y cómo sigue (x, y); en cuadros de 6 m desde la esquina noroeste del mapa base y hacia el sur. Después, por columnas, las torres: x, y u16 en metros; largo, ancho, ángulo, alto y semilla u8.
// Al final, la sombra de los árboles: 1024 × 1003 cuadros de 48 m, dos por byte, de 0 a NIVEL (la raíz de lo que cubren las copas entre .6). Y los techos: 408 × 400 cuadros de 120 m, de 0 a 15, qué tanto abundan los de teja, los blancos y los grises, uno tras otro.
import { readdirSync, readFileSync, writeFileSync, statSync } from "node:fs"; import { gunzipSync, gzipSync } from "node:zlib"; import { fileURLToPath } from "node:url";
const WEB = fileURLToPath(new URL("../../web/", import.meta.url)), D = WEB + "ciudad/", TOL = 8, PASO = 6, T = 60, TORRES = 500, NIVEL = 6;
const abre = (f) => { const B = gunzipSync(readFileSync(D + f)); return new Uint8Array(B.buffer.slice(B.byteOffset, B.byteOffset + B.length)); };

// ---- calles: de colonia para arriba, en metros ----
const L = [];
for (const f of readdirSync(D)) { const m = /^c(\d+)-(\d+)\.gz$/.exec(f); if (!m) continue; const B = abre(f), [nl, np, nr] = new Uint32Array(B.buffer, 0, 4); let o = 16; const cl = B.subarray(o, o += nl); o += nr;
  const par = (n, suma) => { const r = new Int32Array(n); let s = 0; for (let i = 0; i < n; i++) { const v = B[o + i] | B[o + n + i] << 8; if (suma) { s = s + v & 65535; r[i] = s > 32767 ? s - 65536 : s; } else r[i] = v; } o += 2 * n; return r; };
  const cu = par(nl + nr), x = par(np, 1), y = par(np, 1), cx = m[1] * 2000 + 1000, cy = m[2] * 2000 + 1000; let p = 0;
  for (let i = 0; i < nl; i++) { if (cl[i] > 4 && cl[i] < 12 && cu[i] > 1) { const q = []; for (let j = p; j < p + cu[i]; j++) q.push([cx + x[j] / 16, cy - y[j] / 16]); L.push({ c: cl[i], q }); } p += cu[i]; } }
// se unen las que se siguen casi derecho
const fin = (l, f) => f ? l.q[l.q.length - 1] : l.q[0], nodo = new Map(), sig = L.map(() => [null, null]);
const hacia = (l, f) => { const q = f ? [...l.q].reverse() : l.q, a = q[0], b = q.find((p) => Math.hypot(p[0] - a[0], p[1] - a[1]) > 12) || q[q.length - 1], h = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / h, (b[1] - a[1]) / h]; };
L.forEach((l, i) => { for (const f of [0, 1]) { const p = fin(l, f), k = `${Math.round(p[0])},${Math.round(p[1])},${l.c}`; if (!nodo.has(k)) nodo.set(k, []); nodo.get(k).push([i, f, hacia(l, f)]); } });
for (const e of nodo.values()) { const pares = []; e.forEach((a, i) => e.slice(i + 1).forEach((b) => { const c = -(a[2][0] * b[2][0] + a[2][1] * b[2][1]); if (a[0] !== b[0] && c > .92) pares.push([c, a, b]); })); pares.sort((a, b) => b[0] - a[0]);
  for (const [, a, b] of pares) if (!sig[a[0]][a[1]] && !sig[b[0]][b[1]]) { sig[a[0]][a[1]] = [b[0], b[1]]; sig[b[0]][b[1]] = [a[0], a[1]]; } }
const visto = new Uint8Array(L.length), cadenas = [];
const camina = (i, sale) => { const q = []; for (;;) { visto[i] = 1; const p = sale ? L[i].q : [...L[i].q].reverse(); q.push(...(q.length ? p.slice(1) : p)); const s = sig[i][sale]; if (!s || visto[s[0]]) return q; i = s[0]; sale = 1 - s[1]; } };
for (const suelta of [0, 1]) L.forEach((l, i) => { for (const f of [0, 1]) if (!visto[i] && (suelta || !sig[i][f])) cadenas.push({ c: l.c, q: camina(i, 1 - f) }); });
// Douglas-Peucker, y a la cuadrícula
const simple = (p) => { const n = p.length, k = new Uint8Array(n), pila = [[0, n - 1]]; k[0] = k[n - 1] = 1;
  while (pila.length) { const [a, b] = pila.pop(), dx = p[b][0] - p[a][0], dy = p[b][1] - p[a][1], l = Math.hypot(dx, dy); let m = 0, h = TOL; for (let i = a + 1; i < b; i++) { const ex = p[i][0] - p[a][0], ey = p[i][1] - p[a][1], e = l > .5 ? Math.abs(ex * dy - ey * dx) / l : Math.hypot(ex, ey); if (e > h) { h = e; m = i; } } if (m) { k[m] = 1; pila.push([a, m], [m, b]); } }
  const q = p.filter((_, i) => k[i]).map((v) => v.map((w) => Math.max(0, Math.round(w / PASO)))); return q.filter((v, i) => !i || v[0] !== q[i - 1][0] || v[1] !== q[i - 1][1]); };
const largo = (q) => PASO * q.reduce((s, p, i) => i ? s + Math.hypot(p[0] - q[i - 1][0], p[1] - q[i - 1][1]) : 0, 0);
const R = cadenas.map(({ c, q }) => ({ c, q: simple(q) })).filter((l) => l.q.length > 1 && (l.c > 6 || largo(l.q) > 45));
// cada una empieza cerca de donde acabó la anterior: así las diferencias son chicas
const red = [], clases = [];
for (let c = 5; c < 12; c++) { const ls = R.filter((l) => l.c === c), M = new Map(), k = (a, b) => a + 1000 * b, hecho = new Uint8Array(ls.length); let u = ls[0].q[0], sigue = 0; clases.push(ls.length);
  ls.forEach((l, i) => { for (const f of [0, 1]) { const p = fin(l, f), q = k(Math.floor(p[0] / T), Math.floor(p[1] / T)); if (!M.has(q)) M.set(q, []); M.get(q).push([i, f]); } });
  for (let n = ls.length; n--;) { let m = null, d = 1e18; const a = Math.floor(u[0] / T), b = Math.floor(u[1] / T);
    for (let r = 0; r < 6 && !(m && d < ((r - 1) * T) ** 2); r++) for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) if (Math.max(Math.abs(i), Math.abs(j)) === r) { const e = M.get(k(a + i, b + j)) || []; for (let z = e.length; z--;) { const [l, f] = e[z]; if (hecho[l]) { e.splice(z, 1); continue; } const p = fin(ls[l], f), h = (p[0] - u[0]) ** 2 + (p[1] - u[1]) ** 2; if (h < d) { d = h; m = [l, f]; } } }
    if (!m) { while (hecho[sigue]) sigue++; m = [sigue, 0]; } hecho[m[0]] = 1; const q = m[1] ? [...ls[m[0]].q].reverse() : ls[m[0]].q; red.push(q); u = q[q.length - 1]; } }

// ---- torres: las más altas, con su caja; y las copas de los árboles, sumadas por cuadro ----
const torres = [], AW = 1024, AH = 1003, AP = 49000 / AW, copas = new Float32Array(AW * AH); let nArboles = 0;
const TW = 408, TH = 400, TP = 120, capa = () => new Float32Array(TW * TH), techo = capa(), nave = capa(), chico = capa(), cuantos = capa(), alto = capa(), copa = capa(), en = (x, y) => Math.min(TW - 1, Math.floor(x / TP)) + TW * Math.min(TH - 1, Math.floor(y / TP));
const suma = (x, y, A, h) => { const k = en(x, y); techo[k] += A; alto[k] += A * h; if (A > 700) nave[k] += A; else { chico[k] += A; cuantos[k]++; } };
for (const f of readdirSync(D)) { const m = /^e(\d+)-(\d+)\.gz$/.exec(f); if (!m) continue; const B = abre(f), [nc, np, nv, na] = new Uint32Array(B.buffer, 0, 4), x0 = m[1] * 2000, y0 = m[2] * 2000; let o = 16; const u16 = (n) => { const a = new Uint16Array(B.buffer, o, n); o += 2 * n; return a; }, u8 = (n) => { const a = B.subarray(o, o += n); return a; };
  const cx = u16(nc), cy = u16(nc), l = u16(nc), w = u16(nc), an = u8(nc), h = u8(nc), t = u8(nc); o += o & 1; const pn = u16(np), ph = u8(np), pt = u8(np), xy = new Int16Array(B.buffer, o, 2 * nv); o += 4 * nv; nArboles += na;
  for (let i = 0; i < na; i++, o += 3) { const x = x0 + B[o] * 10 + 5, y = y0 + B[o + 1] * 10 + 5, A = Math.PI * (.36 * (4.2 + 2 * (B[o + 2] >> 4))) ** 2; copas[Math.floor(x / AP) + AW * Math.floor(y / AP)] += A / AP ** 2; copa[en(x, y)] += A; }
  for (let i = 0; i < nc; i++) { suma(x0 + cx[i] / 32, y0 + cy[i] / 32, l[i] * w[i] / 100, h[i] * h[i] / 256); if (h[i] > 80) torres.push([x0 + cx[i] / 32, y0 + cy[i] / 32, l[i] / 10, w[i] / 10, an[i], h[i] * h[i] / 256, t[i]]); }
  // un contorno, por la caja más chica que lo encierra
  for (let i = 0, p = 0; i < np; p += pn[i++]) { let A = 0, X = 0, Y = 0; for (let j = 0; j < pn[i]; j++) { const a = 2 * (p + j), b = 2 * (p + (j + 1) % pn[i]); A += xy[a] * xy[b + 1] - xy[b] * xy[a + 1]; X += xy[a]; Y += xy[a + 1]; } suma(x0 + 1000 + X / 16 / pn[i], y0 + 1000 + Y / 16 / pn[i], Math.abs(A) / 512, ph[i] * ph[i] / 256);
    if (ph[i] > 80) { let mejor = null; for (let a = 0; a < 256; a++) { const c = Math.cos(a * Math.PI / 256), s = Math.sin(a * Math.PI / 256); let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (let j = p; j < p + pn[i]; j++) { const x = xy[2 * j] / 16, y = -xy[2 * j + 1] / 16, u = x * c + y * s, v = y * c - x * s; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); } const A = (u1 - u0) * (v1 - v0); if (!mejor || A < mejor[0]) { const u = (u0 + u1) / 2, v = (v0 + v1) / 2; mejor = [A, u * c - v * s, u * s + v * c, u1 - u0, v1 - v0, a]; } }
    torres.push([x0 + 1000 + mejor[1], y0 + 1000 - mejor[2], mejor[3], mejor[4], mejor[5], ph[i] * ph[i] / 256, pt[i]]); } } }
torres.sort((a, b) => b[5] - a[5]); torres.length = TORRES;
// ---- los techos de cada rumbo, por lo que hay (es un adorno: nadie ha contado sus colores): bodegas claras, barrios viejos de teja y cantera, colonias de concreto, casas nuevas color crema, y las arboladas ----
const sube = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, junta = (a, i, j) => { let s = 0; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) s += a[Math.max(0, Math.min(TW - 1, i + u)) + TW * Math.max(0, Math.min(TH - 1, j + v))]; return s; };
const VIEJOS = [[150, 780, 2600], [-4594, 5638, 900], [3886, -3316, 1000], [11081, -4946, 800]], tono = new Uint8Array(3 * TW * TH).fill(6);
for (let j = 0; j < TH; j++) for (let i = 0; i < TW; i++) { const A = junta(techo, i, j), k = i + TW * j; if (A < 1500) continue; const q = A / (9 * TP * TP), nv = junta(nave, i, j) / A, ch = junta(chico, i, j) / (junta(cuantos, i, j) || 1), al = junta(alto, i, j) / A, co = junta(copa, i, j) / (9 * TP * TP), x = (i + .5) * TP - 27000, y = 16500 - (j + .5) * TP;
  const vi = Math.max(...VIEJOS.map(([a, b, r]) => sube(r, r * .55, Math.hypot(x - a, y - b)))) * (1 - .5 * sube(.6, .9, nv)), na = sube(.32, .72, nv) * (1 - sube(9, 16, al)) * (1 - vi), po = sube(5.7, 4.5, al) * sube(.2, .32, q) * (1 - na) * (1 - vi), cr = sube(96, 74, ch) * (1 - na) * (1 - vi) * (1 - .6 * po), ar = sube(5.4, 7.4, al) * sube(.02, .06, co) * (1 - na) * (1 - vi);
  const w = [na, vi, po, cr, ar], s = Math.max(1, w.reduce((a, b) => a + b)), TBG = [[.25, .95, .50], [.70, .30, .62], [.42, .28, .92], [.55, .68, .15], [.72, .45, .22]]; for (let z = 0; z < 3; z++) tono[k + z * TW * TH] = Math.round(15 * w.reduce((a, v, m) => a + v / s * (TBG[m][z] - [.45, .42, .38][z]), [.45, .42, .38][z])); }

const zz = (v) => v < 0 ? -2 * v - 1 : 2 * v, siete = (a) => { const s = []; for (let v of a) { while (v > 127) { s.push(v & 127 | 128); v >>= 7; } s.push(v); } return Buffer.from(s); }, col = [[], [], [], [], []]; let u = [0, 0], puntos = 0;
for (const q of red) { col[0].push(q.length - 1); puntos += q.length; q.forEach((p, i) => { col[i ? 3 : 1].push(zz(p[0] - u[0])); col[i ? 4 : 2].push(zz(p[1] - u[1])); u = p; }); }
const c16 = (k) => { const a = torres.map((t) => Math.round(t[k])); return Buffer.from([...a.map((v) => v & 255), ...a.map((v) => v >> 8)]); }, c8 = (f) => Buffer.from(torres.map((t) => Math.min(255, Math.round(f(t))))), nv = Uint8Array.from(copas, (v) => Math.round(NIVEL * Math.min(1, Math.sqrt(v / .6))));
writeFileSync(WEB + "capas-3d/lejos.gz", gzipSync(Buffer.concat([Buffer.from(new Uint32Array([red.length, puntos, torres.length, ...clases]).buffer), ...col.map(siete), c16(0), c16(1), c8((t) => t[2]), c8((t) => t[3]), c8((t) => t[4]), c8((t) => t[5]), c8((t) => t[6]), Buffer.from(Uint8Array.from({ length: AW * AH / 2 }, (_, i) => nv[2 * i] | nv[2 * i + 1] << 4)), Buffer.from(Uint8Array.from({ length: tono.length / 2 }, (_, i) => tono[2 * i] | tono[2 * i + 1] << 4))]), { level: 9 }));
console.log(`${red.length} calles (${Math.round(red.reduce((s, q) => s + largo(q), 0) / 1000)} km, ${puntos} puntos) y ${torres.length} torres, de ${torres[0][5].toFixed(0)} a ${torres.at(-1)[5].toFixed(1)} m, ${nArboles} árboles; ${(statSync(WEB + "capas-3d/lejos.gz").size / 1000).toFixed(0)} KB`);
