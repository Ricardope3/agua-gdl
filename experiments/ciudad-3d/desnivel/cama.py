"""La cama de una calle de ladera: cuánto suben o bajan los puntos de 30 m del terreno para que la calle no quede de lado ni a brincos, sin mover casas, otras calles ni arroyos.
Cada quien construye su calle cortando el cerro; el terreno de 30 m no ve ese corte y el visor la acuesta sobre la ladera. Aquí la altura de la calle sale de los 5 m de INEGI, con una cuesta de TOPE cuando más
(una suposición: nadie midió la calle), y se busca el menor cambio de la malla que la deja pareja a lo ancho. Escribe camas.json (columna, renglón, decímetros), que hornea.py suma al final.
    python3 cama.py            # rehace camas.json; quita antes del terreno publicado lo que camas.json y cauces.json ya le habían sumado, así que se hornea entre una corrida y otra"""
import gzip, json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import sparse as sp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import linprog
from scipy.sparse.linalg import lsqr
from scipy.spatial import cKDTree
AQUI = Path(__file__).resolve().parent; REPO = AQUI.parents[2]; CIUDAD = REPO / 'web/ciudad'; HOJAS = Path('~/Movies/agua-gdl/ciudad-3d/relieve-5m/hojas').expanduser(); sys.path.insert(0, str(AQUI.parent))
from empaca import lee
CALLES = {'Camino a Matatlán': (11500, 18000, -2500, 1000)}   # la calle y la caja, en metros de la escena, donde se busca lo que tiene alrededor
TOPE, CURVA = .12, .004                # cuesta máxima y cuánto puede cambiar por metro
ANCHO, ORILLA = 120, 2.8               # hasta dónde se mueve el terreno, y a qué distancia del centro va parejo
CASAS, OTRAS, ARROYOS, POCO, LISO = .7, 4, .3, .02, .03   # cuánto pesa no mover cada cosa, cambiar poco y cambiar sin picos
OX, OY = 672000, 2286500
idx = json.loads((CIUDAD / 'indice.json').read_text()); Q = idx['denso']; NX, NY = Q['w'], Q['h']
def filas(x, y):
    """La altura que dibuja el visor en cada punto (la de C.altura, por triángulos de 31.25 m), como suma de puntos de la malla de 30 m."""
    c = 31.25; u, w = np.asarray(x) + 27000, 16500 - np.asarray(y); a, e = np.floor(u / c), np.floor(w / c); i, j = u / c - a, w / c - e; X, Y = -27000 + a * c, 16500 - e * c; m = i + j < 1; n = len(u); F, K, V = [], [], []
    for X_, Y_, p in ((X + c, Y, np.where(m, i, 1 - j)), (X, Y - c, np.where(m, j, 1 - i)), (X, Y, np.where(m, 1 - i - j, 0)), (X + c, Y - c, np.where(m, 0, i + j - 1))):
        s, t = (X_ - Q['x']) / 30, (Q['y'] - Y_) / 30; I, J = np.floor(s).astype(int), np.floor(t).astype(int); a_, b_ = s - I, t - J
        for di, dj, k in ((0, 0, (1 - a_) * (1 - b_)), (1, 0, a_ * (1 - b_)), (0, 1, (1 - a_) * b_), (1, 1, a_ * b_)): F.append(np.arange(n)); K.append((J + dj) * NX + I + di); V.append(k * p)
    return sp.csr_matrix((np.concatenate(V), (np.concatenate(F), np.concatenate(K))), shape=(n, NX * NY))
def pasos(p, d):
    q = np.asarray(p, float).reshape(-1, 2); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, s[-1], d); return np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])
def cinco(caja):
    """Las hojas de 5 m de INEGI en la caja, como función de (x, y)."""
    x0, x1, y0, y1 = caja; gx, gy = np.arange(x0, x1, 5.), np.arange(y1, y0, -5.); G, K = np.meshgrid(gx, gy); s, p = np.zeros(G.shape), np.zeros(G.shape)
    for h in sorted(HOJAS.rglob('*_mt.hdr')):
        k = {a[0].upper(): a[1] for a in (l.split() for l in h.read_text('latin1').splitlines()) if len(a) > 1}; w, m = int(k['NCOLS']), int(k['NROWS']); ux, uy = float(k['ULXMAP']) - OX, float(k['ULYMAP']) - OY
        if ux > x1 or ux + 5 * w < x0 or uy < y0 or uy - 5 * m > y1: continue
        z = np.fromfile(h.with_suffix('.bil'), '<f4').reshape(m, w); en = [(uy - K) / 5, (G - ux) / 5]; r = map_coordinates(z, en, order=1, cval=-1, prefilter=False); v = map_coordinates(((z > 0) & (z < 6000)).astype(float), en, order=1, cval=0) > .99; s[v] += r[v]; p[v] += 1
    if not p.all(): sys.exit(f'Faltan datos de 5 m en {(p == 0).sum()} puntos de la caja')
    return lambda x, y: map_coordinates(s / p, [(gy[0] - y) / 5, (x - gx[0]) / 5], order=1)
def perfil(h, d=4.):
    """La altura más parecida a h que no pasa de TOPE ni se quiebra."""
    n = len(h); I = sp.identity(n); D = sp.diags([-np.ones(n - 1), np.ones(n - 1)], [0, 1], shape=(n - 1, n)); E = sp.diags([np.ones(n - 2), -2 * np.ones(n - 2), np.ones(n - 2)], [0, 1, 2], shape=(n - 2, n)); O = lambda m: sp.csr_matrix((m, n))
    A = sp.vstack([sp.hstack([I, -I]), sp.hstack([-I, -I])] + [sp.hstack([g * M, O(M.shape[0])]) for M in (D, E) for g in (1, -1)]).tocsr()
    return linprog(np.r_[np.zeros(n), np.ones(n)], A_ub=A, b_ub=np.r_[h, -h, np.full(2 * (n - 1), TOPE * d), np.full(2 * (n - 2), CURVA * d * d)], bounds=[(None, None)] * n + [(0, None)] * n, method='highs').x[:n]
def arroyos(clases=False):
    b = gzip.decompress((REPO / 'web/capas-3d/rios.gz').read_bytes()); o = 0; L = []
    def r():
        nonlocal o; n, m = 0, 1
        while True:
            c = b[o]; o += 1; n += (c & 127) * m; m *= 128
            if c < 128: return n
    z = lambda n: -(n + 1) // 2 if n & 1 else n // 2
    for _ in range(r()):
        c_ = r(); r(), r(); x = y = 0; p = []
        for _ in range(r()): x += z(r()); y += z(r()); p += [x, y]
        L.append((c_, p) if clases else p)
    return L
def casas(caja):
    P = []
    for i, j, n, *_ in idx['losas']:
        x, y = -27000 + i * 2000, 16500 - j * 2000
        if n and caja[0] - 2000 < x < caja[1] and caja[2] < y < caja[3] + 2000: b = gzip.decompress((CIUDAD / f'e{i}-{j}.gz').read_bytes()); m = int(np.frombuffer(b, '<u4', 1)[0]); P.append(np.c_[x + np.frombuffer(b, '<u2', m, 16) / 32, y - np.frombuffer(b, '<u2', m, 16 + 2 * m) / 32])
    return np.concatenate(P)
def cama(nombre, caja, base):
    D = json.loads(subprocess.run(['node', str(AQUI / 'cama.mjs'), nombre, *map(str, caja)], capture_output=True, check=True).stdout); x, y = pasos(max(D['rutas'], key=len), 4.); e = np.gradient(np.c_[x, y], axis=0); e /= np.hypot(*e.T)[:, None]
    q = perfil(gaussian_filter1d(cinco(caja)(x, y), 3)); T = cKDTree(np.c_[x, y]); A = sp.vstack([filas(x + e[:, 1] * o, y - e[:, 0] * o) for o in (0, -ORILLA, ORILLA)]).tocsr(); b = np.tile(q, 3) - A @ base.ravel()
    a_, b_ = [], []
    for l in D['lineas']:
        X, Y = pasos(l, 4.); d = T.query(np.c_[X, Y])[0] if len(X) > 1 else np.zeros(1)
        if d.min() < 120 and np.median(d) > 6: k = (d[1:] > 9) & (d[:-1] > 9); a_.append(np.c_[X[:-1], Y[:-1]][k]); b_.append(np.c_[X[1:], Y[1:]][k])
    a_, b_ = np.concatenate(a_), np.concatenate(b_); H = casas(caja); d = T.query(H)[0]; H = H[(d < 200) & (d > 5)]; R = np.concatenate([np.c_[pasos(p, 10.)] for p in arroyos() if len(p) > 2]); d = T.query(R)[0]; R = R[(d < 200) & (d > 12)]
    G, K = np.meshgrid(Q['x'] + 30. * np.arange(NX), Q['y'] - 30. * np.arange(NY)); d = T.query(np.c_[G.ravel(), K.ravel()], distance_upper_bound=ANCHO + 1)[0]; col = np.flatnonzero(d < ANCHO); n = len(col); pos = -np.ones(NX * NY, int); pos[col] = np.arange(n)
    f = np.repeat(np.arange(n), 4); v = pos[np.stack([col - 1, col + 1, col - NX, col + NX], 1).ravel()]; L = sp.csr_matrix((np.ones((v >= 0).sum()), (f[v >= 0], v[v >= 0])), shape=(n, n)) - 4 * sp.identity(n)
    M = sp.vstack([A[:, col], CASAS * filas(*H.T)[:, col], OTRAS * (filas(*b_.T) - filas(*a_.T))[:, col], ARROYOS * filas(*R.T)[:, col], POCO * sp.diags(1 + (d[col] / 45) ** 2), LISO * L]).tocsr()
    s = lsqr(M, np.r_[b, np.zeros(M.shape[0] - len(b))], atol=1e-9, btol=1e-9, iter_lim=8000)[0]; s = np.round(s * 10).astype(int); print(f'{nombre}: {(s != 0).sum()} puntos, de {s.min() / 10} a {s.max() / 10} m; la calle se aparta {abs(b).mean():.1f} m en promedio del terreno sin tocar')
    return [[int(c % NX), int(c // NX), int(k)] for c, k in zip(col, s) if k]
if __name__ == '__main__':
    F = AQUI / 'camas.json'; z = lee(CIUDAD)
    if F.exists():
        for i, j, k in sum(json.loads(F.read_text()).values(), []) + (json.loads((AQUI / 'cauces.json').read_text()) if (AQUI / 'cauces.json').exists() else []): z[j, i] -= k / 10
    F.write_text(json.dumps({n: cama(n, c, z) for n, c in CALLES.items()}, ensure_ascii=False, separators=(',', ':')) + '\n')
