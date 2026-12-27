"""Calles, parques y agua en trazos, por losa de 2 km, para dibujar el suelo de cerca en web/guadalajara-3d.js.  python3 calles.py CARPETA SALIDA [trazos.bin]
CARPETA es mapa-pintado/ciudad (calles.parquet, uso.parquet y agua.parquet, de Overture Maps); correcciones.txt, lo que ahí viene mal. Lo corre hornea.py; escribe c{i}-{j}.gz.
Archivo: u32 líneas, puntos, anillos, puntos de anillo; luego columnas: clase u8, cuenta u16; x e y en 1/16 m desde el centro de la losa (diferencias, bytes bajos y luego altos);
y, por punto de línea, la clase más ancha que lo cruza (255: no es esquina)."""
import gzip, json, struct, sys
from pathlib import Path
import duckdb, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'animacion/terreno-pintado'))
_v = sys.argv; sys.argv = _v[:1] + ['.']   # capas.py lee su carpeta de los argumentos al importarse
from capas import utm
sys.argv = _v
# de la más angosta a la más ancha: se pintan en este orden, y el visor tiene los anchos («ANCHO»)
CLASE = {'path': 0, 'track': 0, 'bridleway': 0, 'footway': 1, 'steps': 1, 'cycleway': 2, 'pedestrian': 3, 'service': 4, 'unknown': 4, 'living_street': 5, 'residential': 6, 'unclassified': 6, 'tertiary': 7, 'secondary': 8, 'primary': 9, 'trunk': 10, 'motorway': 11, 'standard_gauge': 12, 'light_rail': 12, 'stream': 13, 'drain': 13, 'ditch': 13, 'canal': 14, 'river': 15}
USO = {'farmland': 0, 'meadow': 1, 'golf_course': 1, 'cemetery': 1, 'park': 2, 'grass': 2, 'garden': 2, 'village_green': 2, 'recreation_ground': 2, 'rough': 2, 'plant_nursery': 2, 'fairway': 3, 'green': 3, 'tee': 3, 'bunker': 4, 'playground': 4, 'construction': 4, 'brownfield': 4, 'quarry': 4, 'plaza': 5, 'pedestrian': 5, 'pitch': 6, 'track': 7}   # 8 agua, 9 alberca

def partes(b):
    """(tipo, [arreglos de lon y lat]) de una geometría WKB: tipo 2 son líneas y 3 anillos, con [exterior, huecos…] por polígono."""
    t = struct.unpack_from('<I', b, 1)[0]
    if t == 2: n = struct.unpack_from('<I', b, 5)[0]; return 2, [np.frombuffer(b, '<f8', 2 * n, 9).reshape(-1, 2)]
    if t == 3: return 3, [poli(b, 0)[0]]
    if t in (5, 6):
        n, i, s = struct.unpack_from('<I', b, 5)[0], 9, []
        for _ in range(n):
            if t == 5: k = struct.unpack_from('<I', b, i + 5)[0]; s.append(np.frombuffer(b, '<f8', 2 * k, i + 9).reshape(-1, 2)); i += 9 + 16 * k
            else: r, i = poli(b, i); s.append(r)
        return t - 3, s
    return 0, []
def poli(b, i):
    n = struct.unpack_from('<I', b, i + 5)[0]; i += 9; r = []
    for _ in range(n): k = struct.unpack_from('<I', b, i)[0]; r.append(np.frombuffer(b, '<f8', 2 * k, i + 4).reshape(-1, 2)); i += 4 + 16 * k
    return r, i
def simple(p, fijo, tol):
    """Douglas-Peucker que respeta los puntos fijos (las esquinas)."""
    n = len(p)
    if n < 3: return np.ones(n, bool)
    q = fijo.copy(); q[0] = q[-1] = True; f = np.flatnonzero(q); pila = list(zip(f[:-1], f[1:]))
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; L = np.hypot(*d); e = p[a + 1:b] - p[a]; h = np.abs(e[:, 0] * d[1] - e[:, 1] * d[0]) / L if L > .01 else np.hypot(e[:, 0], e[:, 1]); k = int(h.argmax())
        if h[k] > tol: k += a + 1; q[k] = True; pila += [(a, k), (k, b)]
    return q
def recorta(r, x0, y0, x1, y1):
    """Sutherland-Hodgman: el anillo dentro de un cuadro. Las orillas repetidas no estorban, porque el visor rellena con plantilla."""
    for eje, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        if len(r) < 3: return r
        d = (r[:, eje] - v) * s; a, b = d, np.roll(d, -1); q = np.roll(r, -1, 0); sal = []
        for i in range(len(r)):
            if a[i] >= 0: sal.append(r[i])
            if (a[i] >= 0) != (b[i] >= 0): sal.append(r[i] + (q[i] - r[i]) * (a[i] / (a[i] - b[i])))
        r = np.array(sal).reshape(-1, 2)
    return r
def area(r): x, y = r[:, 0] - r[0, 0], r[:, 1] - r[0, 1]; return (np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)) / 2
def columna(v): d = np.diff(np.asarray(v, np.int64), prepend=0).astype('<i2').tobytes(); return d[::2] + d[1::2]

def sin_plazas(lin, cla, pol, uso):
    """Las veredas que cruzan una plaza pintada se cortan en su orilla: ahí el piso ya es la plaza, y encima se veían como tiras cafés."""
    M = 9.2e-6; q, de = [], []
    for i, p in enumerate(lin):
        if cla[i] > 1: continue
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.unique(np.r_[t, np.arange(0, t[-1], 2 * M)]); q.append(np.c_[np.interp(s, t, p[:, 0]), np.interp(s, t, p[:, 1])]); de.append(i)
    n = np.r_[0, np.cumsum([len(a) for a in q])]; Q = np.concatenate(q); o = np.argsort(Q[:, 0]); x = Q[o, 0]; en = np.zeros(len(Q), bool)
    for u, r in zip(uso, pol):
        if u != 5: continue
        lo, hi = r[0].min(0), r[0].max(0); k = o[np.searchsorted(x, lo[0]):np.searchsorted(x, hi[0])]; k = k[(Q[k, 1] >= lo[1]) & (Q[k, 1] <= hi[1])]; c = np.zeros(len(k), int)
        for a in r if len(k) else []: b = np.roll(a, -1, 0); d = np.where(b[:, 1] == a[:, 1], 1e-12, b[:, 1] - a[:, 1]); y = Q[k, 1][:, None]; c += (((a[:, 1] > y) != (b[:, 1] > y)) & (Q[k, 0][:, None] < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0])).sum(1)
        en[k[c % 2 == 1]] = True
    L, C, fuera = [], [], set()
    for i, a, b in zip(de, n[:-1], n[1:]):
        e = en[a:b]
        if not e.any(): continue
        fuera.add(i); z = np.flatnonzero(np.diff(np.r_[True, e, True].astype(int)))
        for s, t in zip(z[::2], z[1::2]):
            if t - s > 2: L.append(Q[a + s:a + t]); C.append(cla[i])
    print('veredas cortadas en una plaza', len(fuera)); return [p for i, p in enumerate(lin) if i not in fuera] + L, [c for i, c in enumerate(cla) if i not in fuera] + C
def rectas(ws):
    """Las rectas de unas calles en grados por 1e7: principio, fin, largo y dirección, en metros."""
    A, B = [], []
    for w in ws: u = np.array(w) / 1e7; u = utm(u[:, 1], u[:, 0]); k = np.hypot(*np.diff(u, axis=0).T) > .1; A.append(u[:-1][k]); B.append(u[1:][k])
    A, B = np.concatenate(A), np.concatenate(B); L = np.hypot(*(B - A).T); return A, B, L, (B - A) / L[:, None]
def corrige(pol, uso):
    """correcciones.txt: lo que OpenStreetMap trae mal, visto desde arriba. Overture no da el número de OSM, así que cada contorno se busca por su clase, su centro y su área; si no sale uno y solo uno, se detiene."""
    C = utm(*np.array([(r[0].min(0) + r[0].max(0)) / 2 for r in pol])[:, ::-1].T) - (672000, 2286500)
    for l in (Path(__file__).resolve().parent / 'correcciones.txt').read_text(encoding='utf-8').splitlines():
        if not l.strip() or l[0] == '#': continue
        osm, era, es, c, m2, *otro = l.split('#')[0].split(); c = [float(v) for v in c.split(',')]
        k = [i for i in np.flatnonzero(np.hypot(*(C - c).T) < 3) if uso[i] == int(era) and abs(abs(area(utm(pol[i][0][:, 1], pol[i][0][:, 0]))) - float(m2)) < .05 * float(m2)]
        if len(k) != 1: sys.exit(f'correcciones.txt: {osm} sale {len(k)} veces en {c}')
        uso[k[0]] = int(es)
        if otro:   # su contorno bueno, llevado a grados con los puntos del que trae
            g = pol[k[0]][0]; u = utm(g[:, 1], g[:, 0]) - (672000, 2286500) - c; q = np.array([v.split(',') for v in otro], float) - c; q = np.vstack([q, q[:1]])
            pol[k[0]] = [np.c_[q, np.ones(len(q))] @ np.linalg.lstsq(np.c_[u, np.ones(len(u))], g, rcond=None)[0]]

def bajo_tierra():
    """De niveles.json (niveles.py): los tramos en túnel como pares de puntos en grados por 1e7, que casi siempre son los mismos de Overture porque los dos vienen de OpenStreetMap, y las rectas de los túneles y de las calles que corren junto a ellos."""
    N = json.load(open(Path(__file__).resolve().parent / 'niveles.json')); s = set()
    for w in N['tuneles']: q = list(map(tuple, w)); s |= {(a, b) if a < b else (b, a) for a, b in zip(q, q[1:])}
    return s, rectas([w for w in N['tuneles'] if rectas([w])[2].sum() > 12]), rectas(N['arriba'])   # quitar los de ocho o diez metros, un paso bajo otra calle, solo partiría la calle en dos
def lejos(x, d, R):
    """De cada punto de x, qué tan lejos queda la recta de R que va en la dirección d."""
    A, B, L, D = R; j = np.flatnonzero((np.minimum(A, B) < x.max(0) + 9).all(1) & (np.maximum(A, B) > x.min(0) - 9).all(1)); j = j[abs(D[j, 0] * d[0] + D[j, 1] * d[1]) > .985]
    if not len(j): return np.full(len(x), 99.)
    w = x[:, None] - A[j]; t = (w * D[j]).sum(2); q = abs(w[..., 0] * D[j, 1] - w[..., 1] * D[j, 0]); q[(t < -.5) | (t > L[j] + .5)] = 99; return q.min(1)
def en_tunel(u, ya, T, U):
    """De la línea u, qué pedazos de cada recta (de 0 a 1) son un túnel que Overture trae con otros puntos: el túnel queda a menos de cuatro metros y más cerca que cualquier calle a nivel. La misma calle se aparta hasta 2.9 m; la que de verdad corre encima (Hidalgo, junto a la Catedral) está a .6 m del túnel, pero a cero de sí misma. ya: las rectas que ya se sabe que son túnel."""
    M, F, G, I, Z = [], [], [], [], []
    for i, (a, b) in enumerate(zip(u, u[1:])):
        l = np.hypot(*(b - a)); n = max(1, int(l)); x = a + (b - a) * ((np.arange(n) + .5) / n)[:, None]; I.append(np.full(n, i)); Z.append(n)
        if ya[i] or l < 1: M.append(np.zeros(n, bool)); F.append(np.full(n, 99.)); G.append(np.full(n, 99.)); continue
        d = (b - a) / l; t = lejos(x, d, T); g = lejos(x, d, U); M.append((t < 4) & (t < g)); F.append(t); G.append(g)
    M, F, G, I = map(np.concatenate, (M, F, G, I)); o = np.flatnonzero(np.diff(np.r_[0, M, 0])).reshape(-1, 2)
    for s, e in o:   # si antes y después la línea va sobre una calle a nivel y el túnel sigue al lado, no es su boca: es la calle de arriba, que lo cruza al sesgo (López Mateos Norte y Capri)
        if s > 4 and e + 4 < len(M) and all(F[k] < 9 and G[k] < 2 for k in (s - 5, e + 4)): M[s:e] = False   # a cinco metros, porque en la boca misma las dos se tocan
    r = []
    for i, n in enumerate(Z): m = np.r_[0, M[I == i], 0]; r.append([(s / n, e / n) for s, e in np.flatnonzero(np.diff(m)).reshape(-1, 2) if e - s > 2 or e - s == n])
    return r
def corre_puntos(P):
    """calles_corridas.txt: puntos de una calle que Overture trae en otro lado que la foto. El mismo punto se mueve en todas las calles que lo comparten; si alguno ya no está, se detiene."""
    for l in (Path(__file__).resolve().parent / 'calles_corridas.txt').read_text(encoding='utf-8').splitlines():
        if not l.strip() or l[0] == '#': continue
        a, b = ([float(v) for v in q.split(',')] for q in l.split('#')[0].split()); k = np.hypot(*(P - (672000, 2286500) - a).T) < .1
        if not k.any(): sys.exit(f'calles_corridas.txt: no hay ningún punto en {a}')
        P[k] = np.array(b) + (672000, 2286500)
def main(D, S, R=None):
    """R: dónde dejar trazos.bin, el eje de cada calle, para que losas.c le quite a las casas lo que se mete en ella."""
    con = duckdb.connect(); X0, Y1, LS = 645000., 2303000., 2000.; tun, TU, UP = bajo_tierra(); enterrados = 0; metros = 0.
    fil = con.execute(f"select class, g from '{D}/calles.parquet'").fetchall(); lin, cla = [], []
    for c, g in fil:
        k = CLASE.get(c)
        if k is None: continue
        for p in partes(bytes(g))[1]:
            if 4 <= k <= 11:   # lo que va en túnel no se pinta en la superficie: se parte la línea
                q = list(map(tuple, np.round(p * 1e7).astype(np.int64).tolist())); v = [((a, b) if a < b else (b, a)) in tun for a, b in zip(q, q[1:])]
                u = utm(p[:, 1], p[:, 0]); cerca = ((np.minimum(TU[0], TU[1]) < u.max(0) + 4) & (np.maximum(TU[0], TU[1]) > u.min(0) - 4)).all(1).any()
                if k > 4 and cerca and not all(v):   # la línea se corta donde entra al túnel y donde sale; las de servicio que pasan junto a uno son otra calle
                    pp, vv, cortes = [p[:1]], [], en_tunel(u, v, TU, UP)
                    for i, ya in enumerate(v):
                        t = 0.
                        for s, e in cortes[i]:
                            if s > t: pp.append(p[i:i + 1] + (p[i + 1] - p[i]) * s); vv.append(False)
                            pp.append(p[i:i + 1] + (p[i + 1] - p[i]) * e); vv.append(True); t = e; metros += (e - s) * np.hypot(*(u[i + 1] - u[i]))
                        if t < 1: pp.append(p[i + 1:i + 2]); vv.append(ya)
                    p, v = np.concatenate(pp), vv
                if any(v):
                    enterrados += sum(v); a = 0
                    while a < len(v):
                        if v[a]: a += 1; continue
                        b = a
                        while b < len(v) and not v[b]: b += 1
                        lin.append(p[a:b + 1]); cla.append(k); a = b
                    continue
            lin.append(p); cla.append(k)
    pol, uso = [], []
    for c, g in con.execute(f"select class, g from '{D}/uso.parquet'").fetchall():
        k = USO.get(c); t, ps = partes(bytes(g))
        if k is not None and t == 3: pol += ps; uso += [k] * len(ps)
    for s, c, tg, g in con.execute(f"select subtype, class, tags, g from '{D}/agua.parquet'").fetchall():
        t, ps = partes(bytes(g)); bajo = 'tunnel' in (tg or '') or 'level=-' in (tg or '')
        if t == 3: pol += ps; uso += [9 if c == 'swimming_pool' else 8] * len(ps)
        elif t == 2 and c in CLASE and not bajo: lin += ps; cla += [CLASE[c]] * len(ps)
    corrige(pol, uso)
    lin, cla = sin_plazas(lin, cla, pol, uso); n = np.array([len(p) for p in lin]); P = np.concatenate(lin); P = utm(P[:, 1], P[:, 0]); ini = np.r_[0, np.cumsum(n)]; corre_puntos(P)
    # las esquinas: puntos donde se juntan tres o más brazos de calle (no cuentan las veredas ni el agua)
    cla = np.array(cla); de = np.repeat(np.arange(len(n)), n); calle = (cla[de] >= 4) & (cla[de] <= 11); brazo = np.full(len(P), 2); brazo[ini[:-1]] = 1; brazo[ini[1:] - 1] = 1; brazo[~calle] = 0
    cod = np.round(P * 20).astype(np.int64); cod = (cod[:, 0] << 32) ^ cod[:, 1]; _, w = np.unique(cod, return_inverse=True); w = w.ravel(); grado = np.bincount(w, brazo); esq = (grado[w] >= 3) & calle
    # en cada esquina, la calle más ancha de las otras: si la propia es la más ancha y solo pasa ella, la que le sigue
    nodo = np.full(len(grado), -1); nodo[grado >= 3] = np.arange((grado >= 3).sum()); e = np.flatnonzero(esq); m, k = nodo[w[e]], cla[de][e]
    A = np.bincount(m * 16 + k, brazo[e], minlength=16 * (m.max() + 1)).reshape(-1, 16); r = np.arange(len(A)); mayor = lambda A: np.where(A.max(1) > 0, 15 - (A[:, ::-1] > 0).argmax(1), 255); m1 = mayor(A); c1 = A[r, m1]; A[r, m1] = 0; m2 = mayor(A)
    q = np.full(len(P), 255); q[e] = np.where((k < m1[m]) | (c1[m] >= 3), m1[m], m2[m])
    T, ejes = {}, []
    for i in np.argsort(cla, kind='stable'):
        a, b = ini[i], ini[i + 1]; p, e = P[a:b], q[a:b]; s = simple(p, e < 255, .3); p, e = p[s], e[s]; L = np.hypot(*np.diff(p, axis=0).T)
        if len(p) < 2 or L.sum() < 1: continue
        if 4 <= cla[i] <= 11: ejes.append(struct.pack('<3i', cla[i], len(p), 0) + p.astype('<f8').tobytes())
        if L.max() > 400:   # tramos muy largos: se parten para que quepan en 1/16 m
            pp, ee = [p[:1]], [e[:1]]
            for k in range(len(L)): m = int(L[k] // 400) + 1; t = np.arange(1, m + 1)[:, None] / m; pp.append(p[k] + (p[k + 1] - p[k]) * t); ee.append(np.r_[np.full(m - 1, 255), e[k + 1]])
            p, e = np.concatenate(pp), np.concatenate(ee)
        lo, hi = p.min(0) - 14, p.max(0) + 14
        for ti in range(max(0, int((lo[0] - X0) // LS)), min(24, int((hi[0] - X0) // LS)) + 1):
            for tj in range(max(0, int((Y1 - hi[1]) // LS)), min(23, int((Y1 - lo[1]) // LS)) + 1):
                cx, cy = X0 + ti * LS + 1000, Y1 - tj * LS - 1000; m = 1014; r = p - (cx, cy); dentro = ~((np.maximum(r[:-1, 0], r[1:, 0]) < -m) | (np.minimum(r[:-1, 0], r[1:, 0]) > m) | (np.maximum(r[:-1, 1], r[1:, 1]) < -m) | (np.minimum(r[:-1, 1], r[1:, 1]) > m))
                k = 0
                while k < len(dentro):
                    if not dentro[k]: k += 1; continue
                    z = k
                    while z < len(dentro) and dentro[z]: z += 1
                    T.setdefault((ti, tj), ([], []))[0].append((cla[i], np.round(r[k:z + 1] * 16), e[k:z + 1])); k = z
    anillos = [(k, [utm(r[:, 1], r[:, 0]) for r in rs]) for k, rs in zip(uso, pol)]
    for l in ''.join((Path(__file__).resolve().parent / f).read_text(encoding='utf-8') for f in ('jardines.txt', 'pastos.txt')).splitlines():   # los que medimos nosotros, uno por uno y con pastos.py
        if l.strip() and l[0] != '#': k, *q = l.split(); r = np.array([v.split(',') for v in q], float) + (672000, 2286500); anillos.append((int(k), [np.vstack([r, r[:1]])]))
    for k, rs in sorted(anillos, key=lambda x: x[0]):
        for h, r in enumerate(rs):
            r = r[:-1]
            if len(r) < 3: continue
            r = r[simple(np.vstack([r, r[:1]]), np.zeros(len(r) + 1, bool) | (np.arange(len(r) + 1) == len(r) // 2), .3)[:-1]]; A = area(r) if len(r) > 2 else 0
            if abs(A) < 4: continue
            if (A > 0) != (h == 0): r = r[::-1]   # el exterior en un sentido y los huecos en el otro
            lo, hi = r.min(0), r.max(0)
            for ti in range(max(0, int((lo[0] - X0) // LS)), min(24, int((hi[0] - X0) // LS)) + 1):
                for tj in range(max(0, int((Y1 - hi[1]) // LS)), min(23, int((Y1 - lo[1]) // LS)) + 1):
                    c = np.array([X0 + ti * LS + 1000, Y1 - tj * LS - 1000]); z = r - c
                    if abs(z).max() > 1000: z = recorta(z, -1000, -1000, 1000, 1000)
                    if len(z) > 2: T.setdefault((ti, tj), ([], []))[1].append((k, np.round(z * 16)))
    if R: Path(R).write_bytes(b''.join(ejes))
    tot = 0
    for (i, j), (ls, rs) in T.items():
        a = np.concatenate([l[1] for l in ls]) if ls else np.zeros((0, 2)); g = np.concatenate([r[1] for r in rs]) if rs else np.zeros((0, 2))
        b = struct.pack('<4I', len(ls), len(a), len(rs), len(g)) + bytes(int(l[0]) for l in ls) + bytes(r[0] for r in rs)
        cu = np.array([len(l[1]) for l in ls] + [len(r[1]) for r in rs], '<u2').tobytes(); b += cu[::2] + cu[1::2]
        for m in (a, g): b += columna(m[:, 0]) + columna(m[:, 1])
        b += b''.join(l[2].astype(np.uint8).tobytes() for l in ls); z = gzip.compress(b, 9, mtime=0); tot += len(z); (S / f'c{i}-{j}.gz').write_bytes(z)
    print(enterrados, 'tramos en túnel, sin pintar, y de ellos', round(metros), 'm hallados por su lugar;', len(T), 'losas con trazos,', sum(len(t[0]) for t in T.values()), 'líneas,', sum(len(l[1]) for t in T.values() for l in t[0]), 'puntos,', sum(len(t[1]) for t in T.values()), 'anillos,', round(tot / 1e6, 1), 'MB'); return set(T)
if __name__ == '__main__': S = Path(sys.argv[2]); S.mkdir(parents=True, exist_ok=True); main(Path(sys.argv[1]).expanduser(), S, *sys.argv[3:4])
