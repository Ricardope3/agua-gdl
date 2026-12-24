"""El viaducto de la Línea 3, dónde se espera el camión y dónde se junta la gente, para /guadalajara-3d.
python3 tren_y_gente.py GTFS.zip [CARPETA] [SALIDA]     CARPETA: ~/Movies/agua-gdl/ciudad-3d/osm-vida (consultas en vida_baja.sh); SALIDA: web/capas-3d. No baja nada. Un minuto.

tren.json: «eje» del viaducto (x, y y metros del riel sobre la calle), estaciones elevadas y túneles de las tres líneas. OpenStreetMap dice qué tramo va en puente o en túnel y dibuja cada estación;
las alturas NO vienen de ninguna medición: son nuestras, a ojo de fotos (RIEL), y más altas donde el viaducto brinca otro puente.
gente.gz, varint: 1) paradas: x, y en decímetros (diferencia con la anterior), rumbo a la calle en grados / 2, viajes por día en el archivo de SETRAN, por tamaño (0 a 3). 2) lugares: x, y (igual), tipo (LUGAR), más 4 si alrededor cabe quien da vueltas."""
import collections, csv, gzip, hashlib, io, json, math, sys, zipfile
import numpy as np
from scipy.spatial import cKDTree
GTFS = sys.argv.pop(1)   # lo demás lo lee vida.py
import vida as V
from vida import osm, linea, pts, largo, densa, dentro, simple
from acera import A, B, W, I, CP, CT, calle, edificios, libre
from campo_akron import S as LOSAS, losa
RIEL, BRINCO, DAR = 9.6, 15.2, np.random.default_rng(3)
LUGAR = ['plaza', 'parque', 'mercado', 'universidad']
# en la página un grupo o un carrito llega a 1.9 m de su lugar, y quien pasea le da la vuelta a 2 a 5.6 m (`da` en guadalajara-3d-vida.js)
JUNTO, VUELTA = 1.9, 5.9
def orilla(P, polis, R):   # metros de cada punto al polígono más cercano, negativos adentro; los que quedan a más de R salen en 1e9
    D = np.full(len(P), 1e9); T = cKDTree(P); ce = np.array([(q.min(0) + q.max(0)) / 2 for q in polis]); r = np.array([np.hypot(*(q.max(0) - q.min(0))) / 2 for q in polis])
    for q, k in zip(polis, T.query_ball_point(ce, r + R)):
        if not k: continue
        d = np.roll(q, -1, 0) - q; p = P[k][:, None]; u = np.clip(((p - q) * d).sum(2) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); e = np.hypot(*np.moveaxis(p - q - u[..., None] * d, 2, 0)).min(1)
        m = (q[:, 1] > p[..., 1]) != (q[:, 1] + d[:, 1] > p[..., 1]); x = q[:, 0] + d[:, 0] * (p[..., 1] - q[:, 1]) / np.where(d[:, 1] == 0, 1, d[:, 1]); D[k] = np.minimum(D[k], np.where((m & (p[..., 0] < x)).sum(1) & 1, -e, e))
    return D

# ---- el eje del viaducto: a la mitad entre las dos vías ----
riel = osm('riel'); de = lambda *ids: [linea(q) for q in riel if q['id'] in ids]
def cadena(ps):   # une los tramos por sus puntas
    ps = [p for p in ps]; r = ps.pop(0)
    while ps:
        d = [(np.hypot(*(a - b)), i, k) for i, p in enumerate(ps) for k, (a, b) in enumerate([(r[-1], p[0]), (r[-1], p[-1]), (r[0], p[-1]), (r[0], p[0])])]; e, i, k = min(d); p = ps.pop(i)
        if e > 6: raise SystemExit(f'hueco de {e:.0f} m en la vía')
        r = [np.r_[r, p[1:]], np.r_[r, p[::-1][1:]], np.r_[p[:-1], r], np.r_[p[::-1][:-1], r]][k]
    return r
def eje(a, b):
    p = densa(a, 6); q = densa(b, .5); return np.c_[(p + q[cKDTree(q).query(p)[1]]) / 2]
NORTE = eje(cadena(de(577815173, 688422708, 577829258, 688995683, 688995685, 1386294207)), cadena(de(577829259, 688422707, 577828524, 688995682, 688995684, 1386294208)))
SUR = eje(cadena(de(847910232, 577808267, 1386294840)), cadena(de(577821369, 577821368, 1386294841)))
nombres = {q['tags'].get('name'): q for q in osm('estaciones') if q['type'] == 'way' and q['tags'].get('location') == 'overhead' or q['tags'].get('name') == 'Central de Autobuses'}
brinca = [linea(q) for q in osm('puentes_vial') if 'Jorge Álvarez del Castillo' in q['tags'].get('name', '')]
def alturas(p, baja0, baja1):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; h = np.full(len(p), RIEL); T = cKDTree(np.concatenate([densa(b, 3) for b in brinca])); d = T.query(p)[0]
    h = np.maximum(h, BRINCO - np.maximum(0, d - 45) * .035)
    if baja0: h = np.minimum(h, .4 + s * baja0)
    if baja1: h = np.minimum(h, .4 + (s[-1] - s) * baja1)
    k = np.ones(7) / 7; return np.convolve(np.pad(h, 3, 'edge'), k, 'valid')
# hacia el centro baja al túnel; en las otras puntas llega a cocheras
ejes = []
for p, sube in ((NORTE, .045), (SUR, .045)):
    centro = np.array([1000., -300.]); 
    if np.hypot(*(p[0] - centro)) < np.hypot(*(p[-1] - centro)): p = p[::-1]
    ejes.append(np.c_[p, alturas(p, 0, sube)])
est = []
for n, q in nombres.items():
    if not n: continue
    p = linea(q); d = [cKDTree(e[:, :2]).query(p.mean(0)) for e in ejes]; e = min((0, 1), key=lambda i: d[i][0]); i = d[e][1]
    if d[e][0] > 60: print('lejos del viaducto:', n, d[e][0]); continue
    u = ejes[e][min(i + 3, len(ejes[e]) - 1), :2] - ejes[e][max(i - 3, 0), :2]; u /= np.hypot(*u); w = np.array([-u[1], u[0]]); c = ejes[e][i]; a, b = (p - c[:2]) @ u, (p - c[:2]) @ w
    est.append([n, *np.round(c, 1).tolist(), round(math.degrees(math.atan2(u[1], u[0]))), *(round(float(v), 1) for v in (a.min(), a.max(), b.min(), b.max()))])
tun = []
for q in riel:
    t = q['tags']; m = [i for i, k in enumerate(('1', '2', '3')) if f'ínea {k} ' in t.get('name', '') or f'inea {k} ' in t.get('name', '')]
    if m and (t.get('tunnel') == 'yes' or str(t.get('layer', '0')).startswith('-')) and not t.get('service'): tun.append([m[0], *np.round(simple(linea(q), 1)).astype(int).ravel().tolist()])

# ---- las columnas del viaducto: cada 32 m más o menos, corridas hasta 9 m para no caer en una calle que cruza ----
def columnas(e):
    p = e[:, :2]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.arange(0, s[-1], 1.); P = np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]; U = np.gradient(P, axis=0); U /= np.hypot(*U.T)[:, None]; h = np.interp(q, s, e[:, 2])
    j = I[CT.query(P, 30, distance_upper_bound=40)[1].clip(max=len(CP) - 1)]; D = (B - A)[j]; l = np.hypot(D[..., 0], D[..., 1]) + 1e-9; cruza = abs((D * U[:, None]).sum(2)) / l < .82; u = np.clip(((P[:, None] - A[j]) * D).sum(2) / l ** 2, 0, 1); z = A[j] + D * u[..., None]
    libra = np.where(cruza, np.hypot(*np.moveaxis(P[:, None] - z, 2, 0)) - W[j], 99).min(1); r, s0 = [], -16
    while s0 + 32 < len(q) - 6:
        a = s0 + 23; v = np.arange(a, min(a + 19, len(q) - 4)); g = np.minimum(libra[v], 2.2) * 6 - abs(v - s0 - 32); s0 = int(v[g.argmax()])
        if h[s0] > 3.6: r.append([s0, round(float(libra[s0]), 1)])
    print('columnas', len(r), 'en un cruce', sum(k < 1 for _, k in r)); return [k for k, _ in r]
col = [columnas(e) for e in ejes]

# ---- paradas ----
z = zipfile.ZipFile(GTFS); viajes = {k: int(n) for k, n in csv.reader(open(V.ORI / 'viajes_por_parada.csv'))}
F = [(viajes.get(r['stop_id'], 0), float(r['stop_lat']), float(r['stop_lon'])) for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt'), 'utf-8-sig')) if not r['stop_id'].startswith('MT_')]
P = pts([f[2] for f in F], [f[1] for f in F]); N = np.array([f[0] for f in F]); ok = dentro(P) & (N > 0); P, N = P[ok], N[ok]
q, e, w = calle(P); ok = (e < w + 14) & (e > .3); P, N, q, e, w = P[ok], N[ok], q[ok], e[ok], w[ok]; u = (P - q) / e[:, None]; P = q + u * (w + 1.9)[:, None]; g = np.degrees(np.arctan2(-u[:, 1], -u[:, 0])) % 360
# en un cruce, el punto recorrido puede caer en la otra calle
q, e, w = calle(P); ok = (e > w + .8) & libre(P); print('paradas en el arroyo o en una casa:', int((~ok).sum())); P, N, g = P[ok], N[ok], g[ok]
o = np.argsort(-N, kind='stable'); T = cKDTree(P); fuera = np.zeros(len(P), bool)
for i in o:
    if fuera[i]: continue
    for j in T.query_ball_point(P[i], 22):
        if j != i: fuera[j] = True; N[i] += N[j] if N[j] < N[i] else 0
P, N, g = P[~fuera], N[~fuera], g[~fuera]; nivel = np.digitize(N, np.quantile(N, [.5, .8, .95])); paradas = np.c_[np.round(P * 10), np.round(g / 2), nivel].astype(int)

# ---- plazas, parques, mercados y universidades: puntos sueltos, más donde hay menos terreno por repartir ----
lug, cuantos, vistos = [], [], set()
for q in osm('plazas') + osm('plazas_rel'):
    t = q['tags']
    if q['type'] == 'node' or q['type'] == 'relation' and 'members' not in q or (q['type'], q['id']) in vistos: continue
    vistos.add((q['type'], q['id'])); nombre = t.get('name', ''); anillos = [linea(m) for m in ([q] if q['type'] == 'way' else q['members']) if len(m.get('geometry') or []) > 1]
    if t.get('highway') in ('secondary', 'tertiary', 'primary', 'residential') or t.get('amenity') in ('kindergarten', 'school', 'parking') or t.get('landuse') in ('commercial', 'retail') or t.get('access') in ('private', 'permit', 'no') or not anillos or not all(dentro(p).all() for p in anillos): continue
    k = 0 if t.get('place') == 'square' or t.get('highway') or nombre.startswith(('Plaza', 'Explanada', 'Paseo')) else 2 if t.get('amenity') == 'marketplace' else 3 if t.get('amenity') == 'university' else 1
    if q['type'] == 'way' and (len(anillos[0]) < 4 or np.hypot(*(anillos[0][0] - anillos[0][-1])) > 1): continue
    # adentro del contorno y afuera de sus huecos (fuentes, quioscos)
    lo, hi = np.concatenate(anillos).min(0), np.concatenate(anillos).max(0); c = lo + DAR.random((3000, 2)) * (hi - lo); den = np.zeros(len(c), bool)
    for p in anillos:
        for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]): den ^= ((y0 > c[:, 1]) != (y1 > c[:, 1])) & (c[:, 0] < (x1 - x0) * (c[:, 1] - y0) / (y1 - y0 + 1e-12) + x0)
    a = np.prod(hi - lo) * den.mean(); n = int(min([a / 26, a / 380, a / 40, a / 420][k], [340, 70, 90, 160][k])) + 2; c = c[den]
    if not len(c): continue
    _, e, w = calle(c, 6); c = c[e > w + 1.2][:n * 2]; lug += [(len(cuantos), k, *r) for r in np.round(c * 10).astype(int).tolist()]; cuantos.append(n)
# el agua que dibujan las losas (estanques, fuentes y albercas) y los edificios de por ahí: junto a ellos no se para nadie, y quien pasea da la vuelta entera en seco
AGUA = [p for a in sorted(LOSAS.W.glob('c*-*.gz')) for c, p in losa(*map(int, a.stem[1:].split('-')))[1] if c in (8, 9)]; E, s, lo, hi = edificios()
sitio = np.array([(x / 10, y / 10) for *_, x, y in lug]); ok = libre(sitio); clave = lambda q: q[:, 0] * 100003 + q[:, 1]
cu = (np.unique(np.floor(sitio / 60).astype(int), axis=0)[:, None] + np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])).reshape(-1, 2); van = np.isin(clave(np.floor((lo + hi) / 120).astype(int)), clave(cu)) | (np.hypot(*(hi - lo).T) > 110)
moja, topa = orilla(sitio, AGUA, VUELTA), orilla(sitio, [E[s[k]:s[k + 1]] for k in np.flatnonzero(van)], VUELTA); e = np.minimum(moja, topa); print('en el agua', int((ok & (moja < JUNTO)).sum()), 'pegados a un muro', int((ok & (topa < JUNTO)).sum()), 'de', int(ok.sum())); ok &= e > JUNTO; van, sale = collections.Counter(), []
for si, h, (i, *r) in zip(ok, (e > VUELTA).tolist(), lug):
    if si and van[i] < cuantos[i]: van[i] += 1; sale.append((*r, h))
lug = np.array(sorted(set(sale), key=lambda r: (r[1] // 5000, r[2] // 5000, r)))
Q = lug[:, 1:3] / 10; _, e, w = calle(Q, 6); amplio = e > w + 6.2; i = np.flatnonzero(amplio); amplio[i] = libre(np.concatenate([Q[i] + 6 * np.array([math.cos(g), math.sin(g)]) for g in np.arange(6) * math.pi / 3])).reshape(6, -1).all(0); amplio &= lug[:, 3] > 0

b = bytearray()
def v(n):
    n = int(n)
    while n > 127: b.append(n & 127 | 128); n >>= 7
    b.append(n)
zz = lambda n: v(2 * n if n >= 0 else -2 * n - 1)
paradas = paradas[np.lexsort((paradas[:, 1], paradas[:, 1] // 5000, paradas[:, 0] // 5000))]; v(len(paradas)); a = c = 0
for x, y, r, n in paradas: zz(x - a); zz(y - c); v(r * 4 + n); a, c = x, y
v(len(lug)); a = c = 0
for (k, x, y, _), f in zip(lug, amplio): zz(x - a); zz(y - c); v(k + 4 * f); a, c = x, y
(V.SAL / 'gente.gz').write_bytes(gzip.compress(bytes(b), 9, mtime=0))
J = dict(columnas=col, eje=[np.round(e, 1).tolist() for e in ejes], estaciones=est, tuneles=tun); J['version'] = hashlib.sha1(bytes(b) + json.dumps(J).encode()).hexdigest()[:10]; (V.SAL / 'tren.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
print('viaducto, km:', [round(largo(e[:, :2]) / 1000, 2) for e in ejes], 'alto', [(float(e[:, 2].min()), float(e[:, 2].max())) for e in ejes]); print(*est, sep='\n'); print('túneles', collections.Counter(t[0] for t in tun))
print('paradas', len(paradas), collections.Counter(nivel.tolist()), 'lugares', collections.Counter(LUGAR[k] for k in lug[:, 0]), 'con espacio', int(amplio.sum())); print({f: (V.SAL / f).stat().st_size for f in ('gente.gz', 'tren.json')})
