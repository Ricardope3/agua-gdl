"""Las líneas de ríos, arroyos y canales de la leyenda «Ríos» de /guadalajara-3d.  python3 aguas.py [SALIDA] [MAPA]
SALIDA: web/capas-3d; MAPA: ~/Movies/agua-gdl/mapa-pintado (preparar_ciudad.sh). Escribe rios.gz y rios.json. No baja nada. Unos segundos.

Son los mismos cauces que pinta el mapa (terreno-pintado/ciudad_campos.py): INEGI, Red Hidrográfica 1:50 000 (web/capas/rios.json), sin
«flujos virtuales» ni lo que OpenStreetMap marca entubado, y de OpenStreetMap los cauces abiertos que INEGI no trae a menos de 120 m.
Clases: 0 todo el año, 1 de temporada, 2 canal, 3 entubado (solo OSM: waterway con tunnel), 4 con nombre (OSM; solo para resaltarlo).
Lo que solo trae OSM va por su tipo: river a 0 y stream a 1, salvo que OSM diga intermittent.
rios.gz, varint: líneas; por línea clase, ancho (centésimas), nombre + 1 (0: sin nombre), puntos y (dx, dy) en zigzag, metros."""
import collections, gzip, hashlib, json, sys
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
AQUI = Path(__file__).resolve().parent; REPO = AQUI.parents[1]; sys.path[:0] = [str(AQUI), str(REPO / 'experiments/animacion/terreno-pintado')]
from calles import partes, utm
a = sys.argv[1:]; SAL = Path(a[0]) if a else REPO / 'web/capas-3d'; MAPA = Path(a[1] if len(a) > 1 else '~/Movies/agua-gdl/mapa-pintado').expanduser()
IDX = json.load(open(REPO / 'web/ciudad/indice.json')); O = np.array(IDX['origen']); d = IDX['denso']; X0, X1, Y0, Y1 = d['x'] + 40, d['x'] + d['w'] * d['c'] - 40, d['y'] - d['h'] * d['c'] + 40, d['y'] - 40
# nombre en la leyenda: cómo lo escribe OpenStreetMap
NOMBRES = {'Río Santiago': ['Río Grande de Santiago', 'Rio Grande de Santiago', 'Rio Grandre de Santiago'], 'Río Atemajac': ['Río Atemajac', 'Ro Atemajac'], 'Río San Juan de Dios': ['San Juan de Dios', 'San Juan de Diós'],
    'Río Blanco': ['Río Blanco', 'Rio Blanco'], 'Río Caliente': ['Río Caliente'], 'Río Verde': ['Río Verde'], 'Río Toluquilla': ['Río Toluquilla'], 'Canal Las Pintas': ['Canal Las Pintas'], 'Arroyo de Osorio': ['Arroyo de Osorio'], 'Arroyo Seco': ['Arroyo Seco'],
    'Arroyo de San Andrés': ['Arroyo de San Andrés'], 'Arroyo de San Gaspar': ['Arroyo de San Gaspar'], 'Arroyo de la Campana': ['Arroyo De La Campana'], 'Arroyo del Guayabo': ['Arroyo del Guayabo'], 'El Ahogado': ['El Ahogado'], 'Barranca La Experiencia': ['Barranca La Experiencia']}
DE = {v: i for i, k in enumerate(NOMBRES) for v in NOMBRES[k]}
puntos = lambda l: np.asarray(utm(np.asarray(l)[:, 1], np.asarray(l)[:, 0])) - O
km = lambda p: np.hypot(*np.diff(p, axis=0).T).sum() / 1000
def densa(p, paso=20.):
    o = [a + (b - a) * np.arange(n)[:, None] / n for a, b in zip(p[:-1], p[1:]) for n in [max(1, int(np.hypot(*(b - a)) // paso))]]
    return np.concatenate(o + [p[-1:]])
def tramos(p, si, minimo=5):
    return [p[i] for i in np.split(np.arange(len(p)), np.flatnonzero(np.diff(si.astype(int))) + 1) if si[i[0]] and len(i) > minimo]
def simple(p, tol):
    if len(p) < 3: return p
    u = p[-1] - p[0]; L = np.hypot(*u); q = p - p[0]; e = np.abs(q[:, 0] * u[1] - q[:, 1] * u[0]) / L if L > .1 else np.hypot(*q.T); i = int(e.argmax())
    return np.r_[simple(p[:i + 1], tol)[:-1], simple(p[i:], tol)] if e[i] > tol else np.r_[p[:1], p[-1:]]
con = duckdb.connect(); osm = []
for cl, n, inter, nivel, tg, g in con.execute(f"select class, nombre, is_intermittent, level, tags, g from '{MAPA}/ciudad/agua.parquet' where class in ('river','stream','canal','drain','ditch')").fetchall():
    tipo, ps = partes(bytes(g))
    for p in ps if tipo == 2 else []: osm.append((cl, n or '', inter, 'tunnel' in (tg or '') and 'tunnel=no' not in tg, (nivel or 0) < 0, densa(puntos(p))))
arbol = lambda f: cKDTree(np.concatenate([p for *q, p in osm if f(*q)]))
abierto, tubo, santiago = arbol(lambda c, n, i, t, b: not t and not b), arbol(lambda c, n, i, t, b: t or b), arbol(lambda c, n, i, t, b: 'Santiago' in n)
def ancho(k, o, p): return 1. if k == 0 and (santiago.query(p)[0] < 250).mean() > .6 else o
lin, cuenta, inegi = [], collections.Counter(), []
for f in json.load(open(REPO / 'web/capas/rios.json'))['features']:
    t, o, g = f['properties']['t'], f['properties']['o'], f['geometry']
    if t == 'virtual': continue
    k = {'perenne': 0, 'intermitente': 1, 'canal': 2}[t]; an = [.62 if o >= 5 else .5 if o == 4 else .38, .4 if o >= 5 else .3 if o >= 3 else .2, .42 if o >= 3 else .3][k]
    for l in [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']:
        p = densa(puntos(l)); inegi.append(p); ent = (tubo.query(p)[0] < 60) & (abierto.query(p)[0] > 60)
        for q in tramos(p, ~ent) if ent.any() else [p]: lin.append((k, ancho(k, an, q), 0, q, 'INEGI'))
cerca = cKDTree(np.concatenate(inegi))
for cl, n, inter, tun, bajo, p in osm:
    if n in DE: lin.append((4, 1., DE[n] + 1, p, 'nombre'))
    if tun: lin.append((3, .4, 0, p, 'OSM')); continue
    if bajo or cl in ('drain', 'ditch'): continue
    k = 2 if cl == 'canal' else 1 if inter or (cl == 'stream' and inter is None) else 0; an = {'river': .5, 'stream': .26, 'canal': .36}[cl]
    for q in tramos(p, cerca.query(p)[0] > 120): lin.append((k, ancho(k, an, q), 0, q, 'OSM' if inter is None else 'OSM, con dato'))
def v(n, o):
    while n > 127: o.append(n & 127 | 128); n >>= 7
    o.append(n)
o, n, tam = bytearray(), 0, [[] for _ in NOMBRES]
for k, an, nom, p, de in lin:
    for q in tramos(p, (p[:, 0] > X0) & (p[:, 0] < X1) & (p[:, 1] > Y0) & (p[:, 1] < Y1), 1):
        q = np.rint(simple(q, 4.)).astype(int); cuenta[k, de] += km(q.astype(float)); n += 1
        if nom: tam[nom - 1].append(q)
        for x in (k, round(an * 100), nom, len(q)): v(x, o)
        for c in np.diff(np.r_[np.zeros((1, 2), int), q], axis=0):
            for e in c: v(int(e) * 2 if e >= 0 else -int(e) * 2 - 1, o)
cab = bytearray(); v(n, cab); b = bytes(cab + o); SAL.mkdir(parents=True, exist_ok=True); gz = gzip.compress(b, 9, mtime=0); (SAL / 'rios.gz').write_bytes(gz)
nom = []
for k, t in zip(NOMBRES, tam):
    if not t: sys.exit(f'{k}: sin líneas en OpenStreetMap')
    p = np.concatenate(t); a, z = p.min(0), p.max(0); m = (a + z) / 2; c = p[np.hypot(*(p - m).T).argmin()]; nom.append([k, int(c[0]), int(c[1]), int(max(z - a))])
json.dump({'nombres': nom, 'version': hashlib.sha256(gz).hexdigest()[:10]}, open(SAL / 'rios.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('%d líneas, %d KB' % (n, len(gz) / 1024)); [print(' ', ['todo el año', 'de temporada', 'canal', 'entubado', 'con nombre'][k], de, '%.1f km' % x) for (k, de), x in sorted(cuenta.items())]; print(nom)
