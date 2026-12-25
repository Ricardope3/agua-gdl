"""La cama de una calle de ladera: cuánto suben o bajan los puntos de 30 m del terreno para que la calle no quede de lado ni a brincos, sin alejar las casas de la altura que les da INEGI y empinando poco las otras calles.
Cada quien construye su calle cortando el cerro; el terreno de 30 m no ve ese corte y el visor la acuesta sobre la ladera. Aquí la altura de la calle sale de los 5 m de INEGI, con una cuesta máxima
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
# la calle (con #2, otra que se llama igual); la caja, en metros de la escena, que se empareja; la cuesta máxima (16 % en Palomar e Independencia #2, donde INEGI da 16 y 18 en 100 m); si van todos sus sentidos o solo el más largo; y sus propios CASAS, OTRAS y QUIEBRE, si lleva (con los de todas, la ese de San Isidro brincaba más que antes)
CALLES = {'Camino a Matatlán': (11500, 18000, -2500, 1000, .12, False), 'Paseo del Palomar': (-11900, -10250, -9800, -8150, .16, True), 'Carr. a Saltillo': (-900, 1300, 10800, 13230, .12, True),
          'Camino a Colimilla': (10700, 13350, 1000, 2750, .12, True), 'Av. Bosques de San Isidro Sur|Bosques de San Isidro Sur': (-3750, -850, 10650, 13400, .12, True, (6, 8, 8)),
          'Carr. MEX 54 - San Esteban': (-2750, -250, 13150, 14050, .12, True), 'Independencia': (11700, 13350, -5100, -4000, .12, True), 'Independencia #2': (11900, 13350, 600, 1500, .16, True)}
CURVA = .004                           # cuánto puede cambiar la cuesta por metro
ANCHO, ORILLA = 120, 2.8               # hasta dónde se mueve el terreno, y a qué distancia del centro va parejo
CASAS, CEDE = 2, .5                    # cuánto pesa que una casa quede a la altura de INEGI, y a los cuántos metros empieza a ceder: así se apartan pocas y no todas un poco
OTRAS, VEREDAS, ARROYOS, POCO, LISO, QUIEBRE = 4, .5, .3, .02, .03, 2   # cuánto pesa no cambiarles la cuesta a otras calles y veredas, no mover arroyos, cambiar poco, cambiar sin picos y que la calle no brinque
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
def perfil(h, tope, d=4.):
    """La altura más parecida a h que no pasa de esa cuesta ni se quiebra."""
    n = len(h); I = sp.identity(n); D = sp.diags([-np.ones(n - 1), np.ones(n - 1)], [0, 1], shape=(n - 1, n)); E = sp.diags([np.ones(n - 2), -2 * np.ones(n - 2), np.ones(n - 2)], [0, 1, 2], shape=(n - 2, n)); O = lambda m: sp.csr_matrix((m, n))
    A = sp.vstack([sp.hstack([I, -I]), sp.hstack([-I, -I])] + [sp.hstack([g * M, O(M.shape[0])]) for M in (D, E) for g in (1, -1)]).tocsr()
    return linprog(np.r_[np.zeros(n), np.ones(n)], A_ub=A, b_ub=np.r_[h, -h, np.full(2 * (n - 1), tope * d), np.full(2 * (n - 2), CURVA * d * d)], bounds=[(None, None)] * n + [(0, None)] * n, method='highs').x[:n]
def junta(U, H):
    """Dos sentidos a menos de 25 m llevan una sola altura, la de en medio: la malla de 30 m no puede dar dos. Donde uno se acaba, el otro sigue solo."""
    S = []
    for i, u in enumerate(U):
        s, n = H[i].copy(), np.ones(len(H[i]))
        for j, v in enumerate(U):
            if j != i: d, k = cKDTree(np.c_[v[0], v[1]]).query(np.c_[u[0], u[1]]); p = ((35 - d) / 10).clip(0, 1) * ((d < 5) | (k > 0) & (k < len(v[0]) - 1)); s += p * H[j][k]; n += p
        S.append(s / n)
    return S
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
def cama(nombre, caja, base, tope, todos, pesos=None):
    CASAS_, OTRAS_, QUIEBRE_ = pesos or (CASAS, OTRAS, QUIEBRE)
    D = json.loads(subprocess.run(['node', str(AQUI / 'cama.mjs'), nombre.split(' #')[0], *map(str, caja)], capture_output=True, check=True).stdout); h5 = cinco((caja[0] - 160, caja[1] + 160, caja[2] - 160, caja[3] + 160)); U = []
    for r in D['rutas'] if todos else [max(D['rutas'], key=len)]:   # cada sentido por su lado, solo lo que cae en la caja; en sus orillas la cama se une al terreno en 80 m
        x, y = pasos(r, 4.); k = np.flatnonzero((x > caja[0] + 30) & (x < caja[1] - 30) & (y > caja[2] + 30) & (y < caja[3] - 30))
        for g in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1):
            if len(g) < 25: continue
            e = np.gradient(np.c_[x[g], y[g]], axis=0); e /= np.hypot(*e.T)[:, None]; s = np.arange(len(g)) * 4.; u = np.minimum(s / 80 if g[0] else 1, (s[-1] - s) / 80 if g[-1] < len(x) - 1 else 1).clip(0, 1); U.append([x[g], y[g], e, u, gaussian_filter1d(h5(x[g], y[g]), 3)])
    for u, q in zip(U, junta(U, [perfil(h, tope) for h in junta(U, [u[4] for u in U])])): q = gaussian_filter1d(q, 3); z = filas(u[0], u[1]) @ base.ravel(); u[3] = z + (q - z) * u[3]
    x, y, q = (np.concatenate([u[k] for u in U]) for k in (0, 1, 3)); e = np.concatenate([u[2] for u in U]); T = cKDTree(np.c_[x, y]); A = sp.vstack([filas(x + e[:, 1] * o, y - e[:, 0] * o) for o in (0, -ORILLA, ORILLA)]).tocsr(); b = np.tile(q, 3) - A @ base.ravel()
    a_, b_, w_ = [], [], []
    for l in D['lineas']:
        X, Y = pasos(l[1:], 4.); d = T.query(np.c_[X, Y])[0] if len(X) > 1 else np.zeros(1)
        if d.min() < 120 and np.median(d) > 6: k = (d[1:] > 9) & (d[:-1] > 9); a_.append(np.c_[X[:-1], Y[:-1]][k]); b_.append(np.c_[X[1:], Y[1:]][k]); w_.append(np.full(k.sum(), OTRAS_ if l[0] else VEREDAS))
    a_, b_, w_ = np.concatenate(a_), np.concatenate(b_), np.concatenate(w_); H = casas(caja); d = T.query(H)[0]; H = H[(d < 200) & (d > 5)]; R = np.concatenate([np.c_[pasos(p, 10.)] for p in arroyos() if len(p) > 2]); d = T.query(R)[0]; R = R[(d < 200) & (d > 12)]
    G, K = np.meshgrid(Q['x'] + 30. * np.arange(NX), Q['y'] - 30. * np.arange(NY)); d = T.query(np.c_[G.ravel(), K.ravel()], distance_upper_bound=ANCHO + 1)[0]; col = np.flatnonzero(d < ANCHO); n = len(col); pos = -np.ones(NX * NY, int); pos[col] = np.arange(n)
    f = np.repeat(np.arange(n), 4); v = pos[np.stack([col - 1, col + 1, col - NX, col + NX], 1).ravel()]; L = sp.csr_matrix((np.ones((v >= 0).sum()), (f[v >= 0], v[v >= 0])), shape=(n, n)) - 4 * sp.identity(n)
    # cerca de la calle, casas y puntos van hacia la altura de INEGI; hacia la orilla de la franja, hacia lo que ya había. Ningún punto baja de lo más hondo que INEGI da a 30 m de él ni sube de lo más alto
    z0 = base.ravel(); X, Y = G.ravel()[col], K.ravel()[col]; v = np.stack([h5(X + r * np.cos(t), Y + r * np.sin(t)) for r, m in ((0, 1), (10, 8), (20, 12), (30, 16)) for t in np.arange(m) * 2 * np.pi / m]); bajo, alto = np.minimum(v.min(0) - z0[col], 0), np.maximum(v.max(0) - z0[col], 0)
    cerca = lambda d: np.clip(1.5 - d / 60, 0, 1); m = (v[0] - z0[col]) * cerca(d[col]); F = filas(*H.T); g = (h5(*H.T) - F @ z0) * cerca(T.query(H)[0]); p = POCO * (1 + (d[col] / 45) ** 2); D_ = sp.diags(w_) @ (filas(*b_.T) - filas(*a_.T))
    # el quiebre de la calle: la segunda diferencia de su altura, cada 4 m, en el centro y en las dos orillas
    o = len(x); t = np.repeat(np.arange(len(U)), [len(u[0]) for u in U]); J = np.flatnonzero(t[2:] == t[:-2]); J = np.concatenate([J, J + o, J + 2 * o]); J = QUIEBRE_ * (sp.identity(3 * o, format='csr')[J] - 2 * sp.identity(3 * o, format='csr')[J + 1] + sp.identity(3 * o, format='csr')[J + 2])
    w = np.ones(len(H)); r = np.r_[b, J @ b, np.zeros(D_.shape[0] + len(R)), p * m, LISO * (L @ m)]; N = sp.vstack([A[:, col], (J @ A)[:, col], D_[:, col], ARROYOS * filas(*R.T)[:, col], sp.diags(p), LISO * L]).tocsr(); s = np.zeros(n)
    for _ in range(8):   # la casa que ya cedió pesa menos
        M, q = sp.vstack([N, CASAS_ * sp.diags(w) @ F[:, col]]).tocsr(), np.r_[r, CASAS_ * w * g]; fijo = np.zeros(n, bool)
        for _ in range(12):
            l = np.flatnonzero(~fijo); s[l] = lsqr(M[:, l], q - M[:, fijo] @ s[fijo], atol=1e-8, btol=1e-8, iter_lim=8000)[0]; f = (s < bajo - .05) | (s > alto + .05); s = np.clip(s, bajo, alto); fijo |= f
            if not f.any(): break
        w = 1 / np.sqrt(1 + ((F[:, col] @ s - g) / CEDE) ** 2)
    s = np.round(s * 10).astype(int); print(f'{nombre}: {(s != 0).sum()} puntos, de {s.min() / 10} a {s.max() / 10} m; la calle se aparta {abs(b).mean():.1f} m en promedio del terreno sin tocar')
    return [[int(c % NX), int(c // NX), int(k)] for c, k in zip(col, s) if k]
if __name__ == '__main__':
    F = AQUI / 'camas.json'; z = lee(CIUDAD)
    if F.exists():
        for i, j, k in sum(json.loads(F.read_text()).values(), []) + (json.loads((AQUI / 'cauces.json').read_text()) if (AQUI / 'cauces.json').exists() else []): z[j, i] -= k / 10
    D = {}
    for n, c in CALLES.items():   # cada una parte de lo que dejó la anterior: Saltillo y San Isidro comparten puntos
        D[n] = cama(n, c[:4], z, *c[4:])
        for i, j, k in D[n]: z[j, i] += k / 10
    F.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')) + '\n')
