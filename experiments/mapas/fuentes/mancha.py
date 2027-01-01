"""Pinta el mapa de fuentes en acuarela: python3 mancha.py CARPETA (con dem.npz y lago.json dentro; ver README) -> fondo.png"""
import heapq, json, math, struct, sys, zlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
M = Path('~/Movies/agua-gdl/mapa-pintado').expanduser(); SAL = Path(sys.argv[1])
W, H = 2160, 2700; LON0, GRADOS, LATC, YC = -103.85, 1.2, 20.67, 1060  # el lienzo: longitud izquierda, ancho en grados, y Guadalajara a esta altura
PIG = {'acueducto': '#1d62b0', 'antiguo': '#d9483b', 'calderon': '#179178', 'pozos': '#e6a417', 'manantiales': '#7a3fa3'}
PARTE = {'acueducto': 44, 'antiguo': 19, 'calderon': 17, 'pozos': 19, 'manantiales': 1}; K = 1.12
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
az = np.random.default_rng(5)
D = np.load(SAL / 'dem.npz'); Z = D['z']; N = 2048 * 256
tx = lambda lo: (np.asarray(lo) + 180) / 360 * N - int(D['x0']) * 256
ty = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * N - int(D['y0']) * 256
ES = W / (GRADOS / 360 * N); TX0, TY0 = float(tx(LON0)), float(ty(LATC)) - YC / ES
P = lambda lo, la: (float((tx(lo) - TX0) * ES), float((ty(la) - TY0) * ES))
def utm(lo, la):  # WGS84, zona 13
    a, e2 = 6378137., .00669438; p = np.radians(la); l = np.radians(np.asarray(lo) + 105); s, c, t = np.sin(p), np.cos(p), np.tan(p); e = e2 / (1 - e2)
    n = a / np.sqrt(1 - e2 * s * s); T, C, A = t * t, e * c * c, l * c
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32) * np.sin(2 * p) + 15 * e2 ** 2 / 256 * np.sin(4 * p))
    return 500000 + .9996 * n * (A + (1 - T + C) * A ** 3 / 6), .9996 * (m + n * t * (A * A / 2 + (5 - T + 9 * C) * A ** 4 / 24))
def geo(x, y):
    lo, la = -103.3, 20.6
    for _ in range(8): u, v = utm(lo, la); lo += (x - u) / 104000; la += (y - v) / 110700
    return float(lo), float(la)
PU = lambda x, y: P(*geo(x, y))

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def ruido(s): n = nd.zoom(az.standard_normal((int(H / s) + 5, int(W / s) + 5)).astype(np.float32), s, order=3)[:H, :W]; return n / n.std()
nube = .6 * ruido(150) + .4 * ruido(55) + .22 * ruido(18); nube /= nube.std()
grano = .5 * nd.gaussian_filter(az.standard_normal((H, W)).astype(np.float32), 1.5) / .19 + .5 * ruido(7) + .4 * ruido(3.4); grano /= grano.std()
wx, wy = 1.6 * ruido(24) + .8 * ruido(8), 1.6 * ruido(24) + .8 * ruido(8)
def toma(a, paso=1, orden=1, w=1): return nd.map_coordinates(a.astype(np.float32), [((yy + w * wy) / ES + TY0) / paso - .5, ((xx + w * wx) / ES + TX0) / paso - .5], order=orden, mode='nearest')
def poligono(aros):  # relleno par-impar en el lienzo
    m = np.zeros((H, W), bool)
    for y in range(H):
        c = np.concatenate([a[0][s] + (y - a[1][s]) * a[2][s] for a in aros for s in [((a[1] <= y) != (a[3] <= y))]]) if aros else []
        for i, j in zip(*[iter(np.sort(c))] * 2): m[y, max(0, int(i)):max(0, int(j))] = True
    return m
seg = [g for r in json.load(open(SAL / 'lago.json'))['elements'] for w_ in r['members'] if w_.get('geometry') for g in [np.array([P(p['lon'], p['lat']) for p in w_['geometry']])]]
def aristas(c): a, b = c[:-1], c[1:]; dy = np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]); return a[:, 0], a[:, 1], (b[:, 0] - a[:, 0]) / dy, b[:, 1]
lago = poligono([aristas(c) for c in seg]); print('lago', lago.sum() * 1., 'px')

# --- escurrimiento: inundación con prioridad en celdas de 2 x 2 teselas (~143 m)
F = 2; B = Z[:Z.shape[0] // F * F, :Z.shape[1] // F * F].reshape(Z.shape[0] // F, F, -1, F).min((1, 3)); h_, w_ = B.shape
cel = lambda lo, la: (int(ty(la) // F), int(tx(lo) // F)); celu = lambda x, y: cel(*geo(x, y))
iy, ix = np.mgrid[0:h_, 0:w_]; cx, cy = np.clip(((ix + .5) * F - TX0) * ES, 0, W - 1).astype(int), np.clip(((iy + .5) * F - TY0) * ES, 0, H - 1).astype(int)
lagoc = lago[cy, cx] & (((ix + .5) * F - TX0) * ES < W - 1) & (((ix + .5) * F - TX0) * ES > 0)
d = (B + az.random(B.shape) * .02).tolist(); vis = lagoc.copy(); padre = np.full(h_ * w_, -1); orden = []; q = []
borde = np.ones((h_, w_), bool); borde[1:-1, 1:-1] = False
for r, c in zip(*np.nonzero(lagoc | borde)): vis[r, c] = True; heapq.heappush(q, (d[r][c], int(r), int(c)))
vis = vis.tolist()
while q:
    a, r, c = heapq.heappop(q); orden.append(r * w_ + c)
    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        y, x = r + dr, c + dc
        if 0 <= y < h_ and 0 <= x < w_ and not vis[y][x]: vis[y][x] = True; padre[y * w_ + x] = r * w_ + c; heapq.heappush(q, (max(a, d[y][x] ), y, x))
acum = np.ones(h_ * w_)
for i in orden[::-1]:
    if padre[i] >= 0: acum[padre[i]] += acum[i]
def arriba(sem):
    m = sem.ravel().copy()
    for i in orden:
        if padre[i] >= 0 and m[padre[i]]: m[i] = True
    return m.reshape(h_, w_)
def cerca(c, r=3, hondo=True):  # el cauce mayor cerca del punto
    a, b = c; v = np.zeros((h_, w_), bool); s = acum.reshape(h_, w_)[a - r:a + r + 1, b - r:b + r + 1]; k = np.unravel_index(s.argmax(), s.shape); v[a - r + k[0], b - r + k[1]] = True; return v
def disco(c, r): v = np.hypot(iy - c[0], ix - c[1]) < r; return v
C = {'acueducto': arriba(lagoc), 'calderon': arriba(disco(celu(714293, 2288930), 9)), 'tesistan': arriba(disco(celu(663236, 2298953), 5)), 'toluquilla': arriba(disco(celu(681120, 2270541), 6)),
     'antiguo': arriba(disco(celu(699361, 2256865), 5)), 'resto': arriba(cerca(cel(-103.285, 20.735), 12))}
_q = nd.binary_opening(C['acueducto'], iterations=2) | lagoc; C['acueducto'] = _q  # sin flecos de una o dos celdas
C['antiguo'] &= ~C['acueducto']; C['pozos'] = (C['tesistan'] | C['toluquilla']) & ~C['antiguo']
km = (143 * 143 / 1e6); print({k: f'{v.sum() * km * .985:.0f} km2' for k, v in C.items()})
for a, b in (('calderon', 'antiguo'), ('calderon', 'pozos')): C[b] &= ~C[a]
C['resto'] |= C['pozos'] | C['antiguo'] | C['calderon'] | C['acueducto']

# --- corrientes: de confluencia a confluencia, suavizadas
A = acum * km; rio = (A > 3.2) & ~lagoc.ravel() & C['resto'].ravel(); hijos = np.zeros(h_ * w_, int); np.add.at(hijos, padre[rio & (padre >= 0)], 1); px, pw, pk = [], [], []
for i in np.nonzero(rio & (hijos != 1))[0]:
    t = [i]; 
    while padre[t[-1]] >= 0 and len(t) < 4000:
        j = padre[t[-1]]; t.append(j)
        if hijos[j] != 1 or lagoc.ravel()[j]: break
    if len(t) < 4: continue
    t = np.array(t); c = np.c_[(t % w_ + .5) * F, (t // w_ + .5) * F]; e = c[[0, -1]].copy(); c = nd.gaussian_filter1d(c, 1.6, axis=0, mode='nearest'); c[0], c[-1] = e
    u = np.linspace(0, len(c) - 1, len(c) * 4); c = np.c_[np.interp(u, np.arange(len(c)), c[:, 0]), np.interp(u, np.arange(len(c)), c[:, 1])]
    px.append((c - [TX0, TY0]) * ES); pw.append(np.interp(u, np.arange(len(t)), np.clip(.42 * np.maximum(A[t], .1) ** .27, .5, 2.6)))
px, pw = np.vstack(px), np.concatenate(pw); print(len(px), 'puntos de corriente')
dd, ii = cKDTree(px).query(np.c_[(xx + .5 * wx).ravel(), (yy + .5 * wy).ravel()], distance_upper_bound=9, workers=4); ok = np.isfinite(dd); wi = pw[np.minimum(ii, len(pw) - 1)]
hilo = (np.clip(wi - dd + .6, 0, 1) * ok * np.clip(.35 + wi * .35, 0, 1)).reshape(H, W).astype(np.float32); halo = (np.exp(-np.where(ok, dd, 99) / 3.2) * ok).reshape(H, W).astype(np.float32)

# --- lavados
tinta = np.zeros((H, W, 3), np.float32); logc = lambda c: -np.log(np.clip(rgb(c), .015, .995)).astype(np.float32)
def pinta(d, color): global tinta; tinta += np.clip(d, 0, 3)[..., None] * logc(color)
alt = toma(Z, 1, 1, .4); s1 = nd.gaussian_filter(alt, 1.3); gy, gx = np.gradient(s1, 65); som = np.clip(-(gx + gy) * 2.6, -1, 1)
hondo = np.clip((nd.gaussian_filter(alt, 12) - alt) / 55, -1, 1.3); rel = np.clip(.60 + .30 * hondo + .52 * som, .06, 1.9)
aire = np.clip(.5 + .5 * ruido(210), 0, 1)
def lavado(m, color, f, corr, orilla=.35, difuso=None):
    s = nd.gaussian_filter(toma(nd.gaussian_filter(m.astype(np.float32), 1.1), F), 1.6); q = np.clip((s - .3) / .4, 0, 1); dist = nd.distance_transform_edt(q > .5); w = 4 + 95 * aire ** 2 if difuso is None else difuso
    ent = np.clip(dist / w + .12 * nube * (w > 20), 0, 1); ent = ent * ent * (3 - 2 * ent); g = np.clip((w - 6) / 40, 0, 1); q = q * (1 - g * .90 * (1 - ent)); filo = np.exp(-dist / 5) * q * (1 - g)
    pinta(q * (f * (rel * (.86 + .30 * nube)) + .02 * grano + orilla * f * filo + corr * (hilo * 1.0 + halo * .16)), color); return q
fin = np.clip((W - 20 - xx + 60 * ruido(120)) / 300, 0, 1); norte = np.clip((yy - 560 + 70 * ruido(130)) / 260, 0, 1); norte = norte * norte * (3 - 2 * norte)
arena = C['resto'] & ~(C['pozos'] | C['antiguo'] | C['calderon'] | C['acueducto'])
qs = lavado(arena, '#c9b48f', .34, .85, .3)
tinta0 = tinta; tinta = np.zeros_like(tinta0)
lavado(C['acueducto'] & ~lagoc, PIG['acueducto'], .46, .75); lavado(C['antiguo'], PIG['antiguo'], .56, .80); lavado(C['pozos'], PIG['pozos'], .85, .6, .35, 6 + 0 * xx); lavado(C['calderon'], PIG['calderon'], .74, .75, .3, 5 + 0 * xx)
v = nd.gaussian_filter(lago.astype(np.float32), 1.2); dl = nd.distance_transform_edt(lago)
pinta(v * (.52 + .13 * nube + .02 * grano + .5 * np.exp(-dl / 7) + .25 * np.exp(-dl / 60)), PIG['acueducto'])
lo_, la_ = (xx / ES + TX0 + int(D['x0']) * 256) / N * 360 - 180, np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (yy / ES + TY0 + int(D['y0']) * 256) / N)))); ux, uy = utm(lo_, la_)
def capa(n): return nd.map_coordinates(np.fromfile(M / n, np.uint8).reshape(3800, 2800).astype(np.float32), [(2326000 - uy) / 30 - .5, (ux - 636000) / 30 - .5], order=1, cval=0)
ag = nd.label(np.fromfile(M / 'agua.u8', np.uint8).reshape(3800, 2800))[0]; pr = (ag == ag[int((2326000 - 2288930) // 30), int((714293 - 636000) // 30)]).astype(np.float32)
pr = nd.map_coordinates(pr, [(2326000 - uy) / 30 - .5, (ux - 636000) / 30 - .5], order=1, cval=0); pinta(pr * 1.5, PIG['calderon'])
tinta = (tinta + tinta0 * norte[..., None]) * fin[..., None]
_c = nd.label(nd.binary_opening(np.fromfile(M / 'ciudad.u8', np.uint8).reshape(3800, 2800) > 0, iterations=9))[0]; mancha = _c == np.bincount(_c[_c > 0]).argmax()
urbe = nd.gaussian_filter(nd.map_coordinates(nd.gaussian_filter(mancha.astype(np.float32), 9), [(2326000 - uy) / 30, (ux - 636000) / 30], order=1, cval=0), 2)
urbe = np.clip((urbe - .45) / .3, 0, 1); pz = nd.gaussian_filter(toma(C['pozos'], F), 5); pinta(urbe * (1 - np.clip(pz * 1.6, 0, 1)) * (.23 + .035 * nube) + .22 * urbe * (1 - np.clip(pz * 3, 0, 1)) * np.exp(-nd.distance_transform_edt(urbe > .5) / 4), '#4a4560')

# --- franjas
def curva(Q, paso=2.):
    o = []
    for i in range(len(Q) - 1):
        a, b, c, e = (np.array(Q[max(0, min(len(Q) - 1, j))], float) for j in (i - 1, i, i + 1, i + 2)); n = max(2, int(np.hypot(*(c - b)) / paso)); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t ** 2 + (3 * b - a - 3 * c + e) * t ** 3))
    return np.vstack(o + [np.array(Q[-1:], float)])
def alisa(c, s):
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; u = np.arange(0, l[-1], 2.); c = np.c_[np.interp(u, l, c[:, 0]), np.interp(u, l, c[:, 1])]
    e = c[[0, -1]].copy(); g = nd.gaussian_filter1d(np.vstack([2 * c[0] - c[200:0:-1], c, 2 * c[-1] - c[-2:-202:-1]]), s / 2, axis=0)[200:200 + len(c)]; return g
def normal(c): g = np.gradient(c, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9; return np.c_[-g[:, 1], g[:, 0]]
def bez(a, b, dx): t = np.linspace(0, 1, 120)[:, None]; p, r = a + [dx, 0], b - [dx, 0]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * p + 3 * (1 - t) * t ** 2 * r + t ** 3 * b
cubre = np.zeros((H, W), np.float32); capas = []
def brocha(c, ancho, color, nace=0, seca=70):
    """c: puntos cada 2 px. nace: px en que crece de hilo a su ancho. seca: px finales de pincel seco."""
    x0, y0 = np.maximum(c.min(0) - ancho - 12, 0).astype(int); x1, y1 = np.minimum(c.max(0) + ancho + 12, [W, H]).astype(int); s_ = np.s_[y0:y1, x0:x1]
    sx, sy = (xx[s_] + .55 * wx[s_]).ravel(), (yy[s_] + .55 * wy[s_]).ravel(); d, i = cKDTree(c).query(np.c_[sx, sy], distance_upper_bound=ancho / 2 + 8, workers=4); ok = np.isfinite(d); i = np.minimum(i, len(c) - 1)
    s = i * 2.; L = len(c) * 2.; an = ancho * (np.clip(.12 + .88 * s / nace, 0, 1) if nace else 1.); n = normal(c)[i]; u = ((sx - c[i, 0]) * n[:, 0] + (sy - c[i, 1]) * n[:, 1]) / (ancho / 2)
    m = np.clip((an / 2 - d) / 3.2 + .5, 0, 1) * ok
    cer = nd.gaussian_filter(az.standard_normal((int(L / 70) + 8, 60)).astype(np.float32), (.8, 1.3)); cer /= cer.std(); b = nd.map_coordinates(cer, [s / 70 + 1, np.clip((u + 1.1) * min(26, ancho * .7), 0, 59)], order=1)
    t = (s - (L - seca)) / seca; m = m * np.where(t > 0, np.clip((1.05 - t * 1.0 + .42 * b - .25) * 3.2, 0, 1), 1)
    m = m.reshape(xx[s_].shape).astype(np.float32); cubre[s_] = np.maximum(cubre[s_], m); capas.append((s_, m * (.94 + .10 * nube[s_] + .045 * grano[s_]), color))
city = np.array(P(-103.375, 20.665))
EJE = [tuple(city + [95, -8]), tuple(city + [0, 10]), tuple(city + [-130, 95]), (city[0] - 325, city[1] + 330), (city[0] - 510, city[1] + 620), (225, 1960), (182, 2110), (215, 2235), (320, 2290), (410, 2280)]
eje = alisa(curva(EJE), 60); ne = normal(eje); FILAS = dict(zip(PARTE, (2160, 2228, 2284, 2340, 2388)))
ac = lambda x, y: PU(645000 + x * 34.722, 2316000 - y * 34.722)  # puntos medidos en el primer boceto
PROPIO = {'acueducto': [ac(1372, 2018), ac(1345, 1940), ac(1262, 1840), ac(1135, 1725), ac(1035, 1590), ac(930, 1505), ac(845, 1390), ac(805, 1240)],
 'antiguo': [P(-102.785, 20.345), P(-102.86, 20.385), P(-102.95, 20.405), ac(2060, 1712), ac(1930, 1712), ac(1800, 1692), ac(1680, 1732), ac(1565, 1703), ac(1440, 1722), ac(1335, 1672), ac(1262, 1590), ac(1180, 1500), ac(1050, 1455), ac(950, 1375), ac(900, 1240)],
 'calderon': [ac(1938, 783), ac(1700, 800), ac(1480, 765), ac(1290, 800), ac(1102, 805)], 'pozos': [PU(662500, 2299500), PU(666500, 2293500)], 'manantiales': [tuple(city + [150, -130])]}
JUNTA = {'acueducto': 95, 'antiguo': 80, 'calderon': 55, 'pozos': 130, 'manantiales': 95}
a0 = sum(PARTE.values()) * K / 2; tr = []
for k, p in PARTE.items():
    w = p * K; o = -(a0 - w / 2); a0 -= w; e = eje + ne * (o + 2.5 * (p == 1)); j = JUNTA[k]; cuerpo = alisa(np.vstack([curva(PROPIO[k] + [tuple(e[j])]), e[j + 1:]]), 46)
    tr.append((k, w, alisa(np.vstack([cuerpo, bez(cuerpo[-1], np.array([610., FILAS[k]]), 95)]), 14)))
for k, w, c in tr: brocha(c, max(w, 3), PIG[k], {'pozos': 260, 'manantiales': 60, 'antiguo': 200}.get(k, 0), 75 if w > 5 else 30)
tinta *= (1 - .95 * cubre)[..., None]
for s_, d_, c_ in capas: tinta[s_] += d_[..., None] * logc(c_)

papel = rgb('#fcfaf4') * (1 + .005 * grano + .005 * nube)[..., None]; img = (np.clip(papel * np.exp(-tinta * (1 + .04 * grano[..., None])), 0, 1) * 255 + .5).astype(np.uint8)
def png(p, a):
    h, w, _ = a.shape; c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    p.write_bytes(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(), 4)) + c(b'IEND', b''))
png(SAL / 'fondo.png', img); print({k: [round(v) for v in P(*c)] for k, c in {'gdl': (-103.35, 20.67), 'ocotlan': (-102.77, 20.35), 'cald': geo(714293, 2288930)}.items()})
