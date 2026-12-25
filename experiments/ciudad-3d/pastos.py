"""Las áreas verdes chicas que OpenStreetMap no trae: manchas sin casas entre calles, que el satélite ve verdes en secas y en diciembre. Escribe pastos.txt, un anillo por renglón, y calles.py lo pinta junto con jardines.txt.
python3 pastos.py CALLES NDVI SALIDA.txt [i-j …]      python3 pastos.py --revisa CALLES SALIDA.txt
CALLES: los c{i}-{j}.gz de calles.py, sin estos pastos. NDVI: carpeta para el verdor de Sentinel-2 cada 10 m; si está vacía lo baja (170 MB, con el gdal_translate de Postgres.app) de las dos fechas de ESCENAS. Contiene datos modificados de Copernicus Sentinel 2026.
Una mancha es lo que queda encerrado entre arroyos, vías, agua, plazas y estacionamientos, de 80 m² a una hectárea. No vale si adentro hay un edificio de más de 40 m² (los de web/ciudad, como los dibuja la página, también los que no traen contorno), un monumento (libres.txt) o un campo o parque ya pintado. Que se vea verde no dice que sea un parque.
--revisa mide aparte, anillo por anillo, cuántos m² de pasto caen sobre un edificio de más de 40 m², un arroyo, una plaza, un estacionamiento, un monumento o un parque ya pintado (de esto se permite hasta 30 %)."""
import gzip, json, shutil, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as ni
K = Path(__file__).resolve().parent; sys.path.insert(0, str(K))
import simis as SI
from capas import utm
ANCHO = [0, 0, 0, 2.5, 1.8, 2, 4.4, 3.6, 5.25, 5.4, 5.55, 5.7, 1.6, 1.2, 3, 7]   # los de guadalajara-3d.js; las veredas no encierran nada
X0, Y1, M, VERDE, MIN, MAX, CASETA = 645000, 2303000, 160, .38, 80, 10000, 40
ANGOSTO = 3.   # metros del centro a la orilla
ESCENAS = {'abr': '4/S2C_T13QFC_20260416T173226_L2A', 'dic': '12/S2B_T13QFC_20261207T173254_L2A'}   # secas, y sin nubes en diciembre
def verdor(N, t):
    """NDVI de la ciudad en una fecha: 4500×4800 cuadros de 10 m desde (645000, 2300040), en UTM 13N."""
    f = N / f'{t}.npy'
    if not f.exists():
        g = shutil.which('gdal_translate') or '/Applications/Postgres.app/Contents/Versions/latest/bin/gdal_translate'; B = []
        for b in ('B04', 'B08'): subprocess.run([g, '-q', '-projwin', '645000', '2300040', '693000', '2255040', '-of', 'ENVI', f'/vsicurl/https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/13/Q/FC/2026/{ESCENAS[t]}/{b}.tif', N / f'{t}-{b}.bin'], check=True); B.append(np.clip(np.fromfile(N / f'{t}-{b}.bin', '<u2').reshape(4500, 4800).astype('f4') * 1e-4 - .1, .001, 1))
        np.save(f, (B[1] - B[0]) / (B[1] + B[0]))
    return np.load(f)
def lee(D, i, j):
    f = D / f'c{i}-{j}.gz'
    if not f.exists(): return [], []
    b = gzip.decompress(f.read_bytes()); nl, na, nr, ng = struct.unpack_from('<4I', b); k = 16; cl = b[k:k + nl]; cr = b[k + nl:k + nl + nr]; k += nl + nr; t = nl + nr
    cu = np.frombuffer(b, 'u1', t, k).astype(int) + 256 * np.frombuffer(b, 'u1', t, k + t).astype(int); k += 2 * t; col = []
    for n in (na, na, ng, ng): d = np.frombuffer(b, 'u1', n, k).astype(np.int64) | np.frombuffer(b, 'u1', n, k + n).astype(np.int64) << 8; k += 2 * n; col.append(np.cumsum(d).astype(np.uint16).astype(np.int16) / 16)
    c = np.array([X0 + i * 2000 + 1000, Y1 - j * 2000 - 1000.]); z = lambda x, y, n: np.split(np.c_[x, y] + c, np.cumsum(n)[:-1]) if len(n) else []
    return list(zip(cl, z(col[0], col[1], cu[:nl]))), list(zip(cr, z(col[2], col[3], cu[nl:])))
def puntos(p, paso):
    d = np.diff(p, axis=0); n = np.maximum(1, np.ceil(np.hypot(*d.T) / paso)).astype(int); r = np.repeat(np.arange(len(d)), n); t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / n[r]; return np.vstack([p[r - 0] + d[r] * t[:, None], p[-1:]])
def dentro(a, w):
    """Los puntos de una cuadrícula de w×w dentro de unos anillos, como los rellena la página: los huecos giran al revés y dos parques encimados no se anulan."""
    m = np.zeros((w, w + 1), np.int32)
    for r in a:
        q = np.roll(r, -1, 0)
        for (x1, y1), (x2, y2) in zip(r, q):
            if y1 == y2: continue
            lo, hi = max(0, int(np.ceil(min(y1, y2) - .5))), min(w, int(np.ceil(max(y1, y2) - .5)))
            if hi <= lo: continue
            y = np.arange(lo, hi); x = x1 + (y + .5 - y1) * (x2 - x1) / (y2 - y1); m[y, np.clip(np.ceil(x - .5), 0, w).astype(int)] += 1 if y2 > y1 else -1
    return np.cumsum(m, 1)[:, :w] != 0
def orilla(m):
    """El contorno exterior de una mancha, por las esquinas de sus cuadros."""
    m = np.pad(m, 1); e = {}
    for (dy, dx), (a, b) in (((-1, 0), ((0, 0), (0, 1))), ((0, 1), ((0, 1), (1, 1))), ((1, 0), ((1, 1), (1, 0))), ((0, -1), ((1, 0), (0, 0)))):
        for y, x in np.argwhere(m & ~np.roll(m, (-dy, -dx), (0, 1))): e.setdefault((y + a[0], x + a[1]), []).append((y + b[0], x + b[1]))
    mejor = []
    while e:
        s = p = next(iter(e)); r = []
        while True:
            r.append(p); o = e[p]; q = o.pop()
            if not o: del e[p]
            p = q
            if p == s: break
        if len(r) > len(mejor): mejor = r
    return np.array(mejor, float)[:, ::-1] - 1
def simple(p, tol):
    n = len(p); q = np.zeros(n + 1, bool); q[[0, n // 2, n]] = True; p = np.vstack([p, p[:1]]); pila = [(0, n // 2), (n // 2, n)]
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; L = np.hypot(*d); e = p[a + 1:b] - p[a]; h = np.abs(e[:, 0] * d[1] - e[:, 1] * d[0]) / L if L > .01 else np.hypot(*e.T); k = int(h.argmax())
        if h[k] > tol: k += a + 1; q[k] = True; pila += [(a, k), (k, b)]
    return p[q][:-1]
O = np.array([672000., 2286500.])
def estacionamientos():
    """Los contornos que dibuja la página (autos.gz) y los de OpenStreetMap a cielo abierto, en UTM."""
    sal = [np.array(l[4][0], float).reshape(-1, 2) / 10 + l[:2] + O for l in json.loads(gzip.decompress((K.parents[1] / 'web/capas-3d/autos.gz').read_bytes()))['lotes']]
    for e in json.load(open(Path('~/Movies/agua-gdl/ciudad-3d/osm-vida/estacionamientos.json').expanduser()))['elements']:
        t = e.get('tags', {})
        if t.get('amenity') != 'parking' or t.get('parking') == 'underground': continue
        for g in [e.get('geometry')] + [m.get('geometry') for m in e.get('members', []) if m.get('role') != 'inner']:
            if g and len(g) > 3: q = np.array(utm(np.array([p['lat'] for p in g]), np.array([p['lon'] for p in g]))); sal.append(q if q.shape[-1] == 2 else q.T)
    return sal
def monumentos(): return [np.array([v.split(',') for v in l.split()], float) + O for l in (K / 'libres.txt').read_text(encoding='utf-8').splitlines() if l.strip() and l[0] != '#']
def mapas(D, i, j, aparte, mas=0.):
    """De una losa con su margen, a un metro: origen, arroyos (con mas metros de cada lado), plazas y agua, lo ya pintado, edificios de más de CASETA y estacionamientos con monumentos."""
    w = 2000 + 2 * M; o = np.array([X0 + i * 2000 - M, Y1 - (j + 1) * 2000 - M], float); cal = np.zeros((w, w), bool); justo = np.zeros((w, w), bool); serv = np.zeros((w, w), bool); V = [[], [], []]; casa = np.zeros((w, w), bool)
    toca = lambda p: (p.max(0) > o - 8).all() and (p.min(0) < o + w + 8).all()
    def pon(m, p):   # rellena un anillo en su recuadro
        a = np.maximum(np.floor(p.min(0) - o).astype(int), 0); b = np.minimum(np.ceil(p.max(0) - o).astype(int) + 1, w)
        if (b > a).all(): n = int((b - a).max()); q = dentro([p - o - a], n); m[a[1]:b[1], a[0]:b[0]] |= q[:b[1] - a[1], :b[0] - a[0]]
    for a_ in range(i - 1, i + 2):
        for b_ in range(j - 1, j + 2):
            L, R = lee(D, a_, b_)
            for k, p in L:
                if not ANCHO[k] or len(p) < 2 or not toca(p): continue
                q = puntos(p - o, .7); r = ANCHO[k] + mas; e = int(r) + 1; y, x = np.mgrid[-e:e + 1, -e:e + 1]; h = np.hypot(x, y); u = h <= r; q = q[(q > -9).all(1) & (q < w + 9).all(1)]; q = np.unique(np.floor(q).astype(int), axis=0)
                for dx, dy, c in zip(x[u], y[u], h[u] <= ANCHO[k]): xx, yy = q[:, 0] + dx, q[:, 1] + dy; z = (xx >= 0) & (yy >= 0) & (xx < w) & (yy < w); cal[yy[z], xx[z]] = True; justo[yy[z] if c else [], xx[z] if c else []] = True; serv[yy[z] if k == 4 else [], xx[z] if k == 4 else []] = True
            for k, r in R:
                if toca(r): V[1 if k in (5, 8, 9) else 0 if k in (0, 1) else 2].append(r - o)
            for p, *_ in SI.edificios(a_, b_):
                p = np.asarray(p, float) + O
                if len(p) > 2 and toca(p) and SI_area(p) > CASETA: pon(casa, p)
    otro = np.zeros((w, w), bool)
    for p in aparte:
        if toca(p): pon(otro, p)
    campo, piso, verde = (dentro(v, w) if v else np.zeros((w, w), bool) for v in V)
    return o, w, cal, piso, campo, verde, casa, otro, justo, serv
def suave(p, s):   # quita los escalones de la cuadrícula: un punto cada metro y promedio con sus vecinos
    d = np.hypot(*(np.roll(p, -1, 0) - p).T); t = np.r_[0, np.cumsum(d)]; q = np.vstack([p, p[:1]]); u = np.arange(0, t[-1], 1.); return np.stack([ni.gaussian_filter1d(np.interp(u, t, q[:, k]), s, mode='wrap') for k in (0, 1)], 1)
def SI_area(p): x, y = (p - p[0]).T; return abs((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()) / 2
def losa(a):
    D, i, j, aparte, N = a; o, w, cal, piso, campo, ver, casa, otro, justo, serv = mapas(D, i, j, aparte, .5)
    serv &= ~ni.binary_dilation(cal & ~serv)
    et, n = ni.label(~(cal | piso | otro)); f = et.ravel(); tam = np.bincount(f, minlength=n + 1); cuenta = lambda m: np.bincount(f, m.ravel(), n + 1)
    mal = (tam < MIN) | (tam > MAX) | (cuenta(casa) > 0) | (cuenta(campo) > .05 * tam) | (cuenta(ver) > .3 * tam); mal[0] = True; mal[np.unique(np.r_[et[0], et[-1], et[:, 0], et[:, -1]])] = True
    sal = []; caja = ni.find_objects(et); no = justo | piso | otro | casa
    def traza(c):   # lo más suave que no se salga
        for s in (2.5, 1.2, .6, 0):
            r = np.round(simple(suave(c, s) if s else c, .2), 1); p = r + O - o; a = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0); q = dentro([p - a], int((p.max(0) - a).max()) + 2); z = no[a[1]:a[1] + len(q), a[0]:a[0] + len(q)]
            if not (q[:z.shape[0], :z.shape[1]] & z).any(): break
        return r
    for q in np.flatnonzero(~mal):
        s = caja[q - 1]; m = et[s] == q; y, x = np.nonzero(m); x = x + s[1].start; y = y + s[0].start; cx, cy = x.mean(), y.mean()
        if not (M <= cx < M + 2000 and M <= cy < M + 2000): continue
        if ni.binary_fill_holes(m).sum() > m.sum(): continue   # rodea una plaza, una glorieta o un estacionamiento
        if ni.distance_transform_edt(np.pad(m, 1)).max() < ANGOSTO: continue   # el visor ya pinta de verde los camellones angostos, o los tapa con su arroyo
        z = tuple(slice(max(t.start - 3, 0), t.stop + 3) for t in s); junto = ni.binary_dilation(et[z] == q, iterations=2) & cal[z]
        if (junto & serv[z]).sum() > .5 * junto.sum(): continue   # entre calles de servicio: casi siempre, árboles de un estacionamiento
        a, b = ((x + .5 + o[0] - 645000) / 10).astype(int), ((2300040 - (y + .5 + o[1])) / 10).astype(int)
        if a.min() < 0 or b.min() < 0 or a.max() >= 4800 or b.max() >= 4500: continue
        v = [float(np.median(t[b, a])) for t in N]
        if min(v) < VERDE: continue
        k = np.argmin(np.hypot(x - cx, y - cy)); r = traza(orilla(m) + (s[1].start, s[0].start) + o - O)
        if SI_area(r) < MIN: continue
        sal.append((round(x[k] + o[0] - O[0]), round(y[k] + o[1] - O[1]), int(tam[q]), *[round(t, 2) for t in v], r))
    return sal
def anillos(f): return [np.array([v.split(',') for v in l.split()[1:]], float) for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#']
def revisa_losa(a):
    D, i, j, aparte, R = a; o, w, cal, piso, campo, ver, casa, otro, *_ = mapas(D, i, j, aparte); sal = []
    for q, r in R:
        p = r + O - o; a = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0); b = np.minimum(np.ceil(p.max(0)).astype(int) + 1, w); m = dentro([p - a], int((b - a).max()))[:b[1] - a[1], :b[0] - a[0]]; z = np.s_[a[1]:b[1], a[0]:b[0]]; sal.append((q, int(m.sum()), *[int((m & t[z]).sum()) for t in (casa, cal, piso, otro, ver)]))
    return sal
def de_losa(p): return int((p[0] + O[0] - X0) // 2000), int((Y1 - p[1] - O[1]) // 2000)
def main():
    if sys.argv[1] == '--revisa':
        D, f = Path(sys.argv[2]), sys.argv[3]; R = anillos(f); L = {}; aparte = estacionamientos() + monumentos()
        for q, r in enumerate(R): L.setdefault(de_losa((r.min(0) + r.max(0)) / 2), []).append((q, r))
        with ProcessPoolExecutor(3) as ex: T = np.array(sorted(r for s in ex.map(revisa_losa, [(D, *l, aparte, v) for l, v in L.items()]) for r in s))
        print(len(T), 'pastos de', len(R), '·', T[:, 1].sum(), 'm²')
        for k, t in enumerate(('edificio', 'arroyo', 'plaza o agua', 'estacionamiento o monumento', 'parque ya pintado'), 2): c = T[:, k]; g = np.argsort(-c)[:4]; print(f'  sobre {t}: {(c > 0).sum()} pastos, {c.sum()} m²; los peores', [(R[T[q, 0]][0].tolist(), int(c[q])) for q in g if c[q]])
        return
    D, NN, SAL, *solo = sys.argv[1:]; D = Path(D); N = [verdor(Path(NN), t) for t in ESCENAS]; aparte = estacionamientos() + monumentos()
    losas = [(q[0], q[1]) for q in json.load(open(K.parents[1] / 'web/ciudad/indice.json'))['losas'] if q[2] >= 150 and q[4]]
    if solo: losas = [l for l in losas if f'{l[0]}-{l[1]}' in solo]
    with ProcessPoolExecutor(3) as ex: R = sorted((r for s in ex.map(losa, [(D, i, j, aparte, N) for i, j in losas]) for r in s), key=lambda r: r[:2])
    with open(SAL, 'w', encoding='utf-8') as f:
        f.write('# Pastos entre calles que OpenStreetMap no trae: los escribe pastos.py y calles.py los pinta. Clase 2 y x,y de cada punto, en metros del visor. Contiene datos modificados de Copernicus Sentinel 2026.\n')
        for *_, r in R: f.write('2 ' + ' '.join(f'{x:g},{y:g}' for x, y in r) + '\n')
    json.dump([r[:5] for r in R], open(Path(NN) / 'pastos.json', 'w')); print(len(losas), 'losas,', len(R), 'pastos,', round(sum(r[2] for r in R) / 1e4, 1), 'ha')
if __name__ == '__main__': main()
