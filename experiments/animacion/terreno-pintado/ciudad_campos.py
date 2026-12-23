"""Campos en mallas gruesas para pintar la ciudad de lejos: ríos, avenidas y terreno construido.
Uso: python3 ciudad_campos.py CARPETA
  rios_d.f32       metros al cauce más cercano, divididos entre su ancho relativo (15 m, todo el relieve)
  rios_c.u8        1 perenne, 2 intermitente, 3 canal
  avenidas_d.f32   lo mismo para autopistas y avenidas principales de OpenStreetMap
  construido.f32   parte del suelo con edificios a unos 250 m a la redonda (30 m, el recuadro de la ciudad)
Ríos: INEGI, Red Hidrográfica 1:50 000 (web/capas/rios.json), sin los «flujos virtuales» ni los tramos que OpenStreetMap marca entubados;
de OpenStreetMap, además, los cauces abiertos que INEGI no trae a menos de 120 m. El ancho dibujado sigue el orden del cauce, no mide el río."""
import collections, json, sys
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
REPO = Path(__file__).resolve().parents[3]; D = Path(sys.argv[1]); sys.path.insert(0, str(Path(__file__).parent))
from capas import utm
X0, Y1, C, W, H = 636000., 2326000., 15., 5600, 7600
def lista(j): return [j['coordinates']] if j['type'] == 'LineString' else j['coordinates'] if j['type'] == 'MultiLineString' else []
def pts(l): a = np.array(l); return utm(a[:, 1], a[:, 0])
km = lambda p: np.hypot(*np.diff(p, axis=0).T).sum() / 1000
def densa(p, paso=20.):
    o = [a + (b - a) * np.arange(n)[:, None] / n for a, b in zip(p[:-1], p[1:]) for n in [max(1, int(np.hypot(*(b - a)) // paso))]]
    return np.concatenate(o + [p[-1:]])
def tramos(p, si):
    """Los pedazos seguidos de p donde si es cierto, de más de 100 m."""
    return [p[i] for i in np.split(np.arange(len(p)), np.flatnonzero(np.diff(si.astype(int))) + 1) if si[i[0]] and len(i) > 5]
c = duckdb.connect(); c.execute(f"set home_directory='{D}'"); c.execute('load spatial')
osm = [(cl, n or '', (lv or 0) < 0, densa(pts(l))) for cl, n, lv, g in c.execute(f"select class,nombre,level,st_asgeojson(g) from '{D}/agua.parquet' where class in ('river','stream','canal','drain','ditch')").fetchall() for l in lista(json.loads(g))]
arbol = lambda f: cKDTree(np.concatenate([p for *q, p in osm if f(*q)]))
abierto, tubo, santiago = arbol(lambda cl, n, t: not t), arbol(lambda cl, n, t: t), arbol(lambda cl, n, t: 'Santiago' in n)
es_santiago = lambda p: (santiago.query(p)[0] < 250).mean() > .6
lineas, cuenta, inegi = [], collections.Counter(), []   # (clase, ancho relativo, puntos)
for f in json.load(open(REPO / 'web/capas/rios.json'))['features']:
    t, o = f['properties']['t'], f['properties']['o']
    if t == 'virtual': continue
    an = {'perenne': .62 if o >= 5 else .5 if o == 4 else .38, 'intermitente': .4 if o >= 5 else .3 if o >= 3 else .2, 'canal': .42 if o >= 3 else .3}[t]; k = {'perenne': 1, 'intermitente': 2, 'canal': 3}[t]
    for l in lista(f['geometry']):
        p = densa(pts(l)); inegi.append(p); ent = (tubo.query(p)[0] < 60) & (abierto.query(p)[0] > 60); cuenta['INEGI, quitado por entubado', 0] += km(p)
        for q in (tramos(p, ~ent) if ent.any() else [p]): lineas.append((k, 1. if k == 1 and es_santiago(q) else an, q)); cuenta['INEGI', k] += km(q); cuenta['INEGI, quitado por entubado', 0] -= km(q)
cerca = cKDTree(np.concatenate(inegi))
for cl, n, t, p in osm:
    if t or cl in ('drain', 'ditch'): continue
    k, an = {'river': (1, .5), 'stream': (2, .26), 'canal': (3, .36)}[cl]
    for q in tramos(p, cerca.query(p)[0] > 120): lineas.append((k, 1. if k == 1 and es_santiago(q) else an, q)); cuenta['OSM', k] += km(q)
def campo(lineas, tope):
    d = np.full((H, W), 9999, np.float32); cls = np.zeros((H, W), np.uint8)
    for k, an, p in lineas:
        p = p[::4] if len(p) > 12 and (len(p) - 1) % 4 == 0 else np.r_[p[::4], p[-1:]] if len(p) > 12 else p   # segmentos de unos 80 m
        for a, b in zip(p[:-1], p[1:]):
            L = np.hypot(*(b - a))
            if L == 0: continue
            r = tope * an + 45; c0 = max(0, int((min(a[0], b[0]) - r - X0) // C)); c1 = min(W, int((max(a[0], b[0]) + r - X0) // C) + 1); r0 = max(0, int((Y1 - max(a[1], b[1]) - r) // C)); r1 = min(H, int((Y1 - min(a[1], b[1]) + r) // C) + 1)
            if c1 <= c0 or r1 <= r0: continue
            x = X0 + (np.arange(c0, c1) + .5) * C - a[0]; y = (Y1 - (np.arange(r0, r1) + .5) * C - a[1])[:, None]; u = (b - a) / L
            t = np.clip(x * u[0] + y * u[1], 0, L); q = np.hypot(x - t * u[0], y - t * u[1]) / an; S = np.s_[r0:r1, c0:c1]; m = q < d[S]; d[S] = np.where(m, q, d[S]); cls[S] = np.where(m, k, cls[S])
    return d, cls
d, cls = campo(lineas, 300.); d.tofile(D / 'rios_d.f32'); cls.tofile(D / 'rios_c.u8')
VIA = {'motorway': 1., 'trunk': 1., 'primary': .8, 'secondary': .5}
vias = [(1, VIA[cl], pts(l)) for cl, g in c.execute(f"select class,st_asgeojson(g) from '{D}/calles.parquet' where subtype='road' and class in ('motorway','trunk','primary','secondary')").fetchall() for l in lista(json.loads(g))]
campo(vias, 90.)[0].tofile(D / 'avenidas_d.f32')
S = np.memmap(D / 'suelo.u8', np.uint8, 'r', shape=(19200, 19600)); b = np.stack([(S[j * 12:j * 12 + 12, :19596] >= 16).reshape(12, 1633, 12).mean((0, 2)) for j in range(1600)]).astype(np.float32); nada = float((b == 0).mean())
for _ in range(3):
    for e in (0, 1): q = np.cumsum(np.pad(b, [(6, 5) if e == i else (0, 0) for i in (0, 1)], mode='edge'), e); z = np.zeros_like(np.take(q, [0], e)); q = np.concatenate([z, q], e); n = b.shape[e]; b = ((np.take(q, np.arange(11, n + 11), e) - np.take(q, np.arange(n), e)) / 11).astype(np.float32)
b.tofile(D / 'construido.f32')
for (a, k), v in sorted(cuenta.items()): print('  %s %s: %.0f km' % (a, ['', 'perenne', 'intermitente', 'canal'][k], v))
print('avenidas %.0f km; celdas de 30 m sin edificios %.0f%%; construido, máx %.2f' % (sum(km(p) for *_, p in vias), 100 * nada, b.max()))
