"""El cauce de los ríos con agua todo el año. La malla de 30 m los rellena: junto al río Santiago el fondo quedaba 15 m arriba del que da INEGI a 5 m, subía y bajaba, y cada poza se dibujaba con su orilla.
Aquí el fondo es lo más hondo que hay a 20 m del trazo en los 5 m de INEGI, y río abajo nunca sube. Se busca el menor cambio de la malla que lo da, sin mover casas ni calles: cerca de ellas el río se queda más o menos como estaba,
ningún punto baja de lo que INEGI da a 30 m de él y el suelo de los monumentos no se toca. Escribe cauces.json (columna, renglón, decímetros), que hornea.py suma después de camas.json.
    python3 cauces.py          # rehace cauces.json; quita antes del terreno publicado lo que cauces.json ya le había sumado, así que se hornea (hornea.py) después de cama.py y otra vez después de este"""
import json, subprocess, sys
import numpy as np
from scipy import sparse as sp
from scipy.optimize import isotonic_regression
from scipy.sparse.linalg import lsqr
from scipy.spatial import cKDTree
from cama import AQUI, CIUDAD, HOJAS, NX, NY, OX, OY, Q, REPO, arroyos, casas, filas, lee, pasos
sys.path.insert(0, str(AQUI.parent / 'hitos'))
from sitios import SUELOS
ANCHO, FONDO, HONDO = 90, 6, 20         # hasta dónde se mueve el terreno, la mitad de lo parejo del fondo y a qué distancia se busca lo más hondo
CASAS, CALLES, PENDIENTE, POCO, LISO = 3., 4., 20, .06, .05   # cuánto pesa no mover casas, no mover calles, no cambiarles la cuesta, cambiar poco y cambiar sin picos
def cinco(x, y, _h=[]):
    """La altura de los 5 m de INEGI en puntos sueltos; nan donde no hay hoja."""
    if not _h:
        for h in sorted(HOJAS.rglob('*_mt.hdr')): k = {a[0].upper(): a[1] for a in (l.split() for l in h.read_text('latin1').splitlines()) if len(a) > 1}; _h.append((h.with_suffix('.bil'), int(k['NCOLS']), int(k['NROWS']), float(k['ULXMAP']) - OX, float(k['ULYMAP']) - OY))
    s, p = np.zeros(len(x)), np.zeros(len(x))
    for f, w, m, ux, uy in _h:
        q = np.flatnonzero((x > ux + 5) & (x < ux + 5 * w - 10) & (y < uy - 5) & (y > uy - 5 * m + 10))
        if not len(q): continue
        z = np.memmap(f, '<f4', 'r', shape=(m, w)); i, j = (uy - y[q]) / 5, (x[q] - ux) / 5; I, J = i.astype(int), j.astype(int); a, b = i - I, j - J; c = [z[I, J], z[I, J + 1], z[I + 1, J], z[I + 1, J + 1]]; v = (c[0] * (1 - b) + c[1] * b) * (1 - a) + (c[2] * (1 - b) + c[3] * b) * a; ok = np.all([(k > 0) & (k < 6000) for k in c], 0); s[q[ok]] += v[ok]; p[q[ok]] += 1
    return np.where(p > 0, s / np.maximum(p, 1), np.nan)
def lados(x, y): e = np.gradient(np.c_[x, y], axis=0); return e / np.maximum(np.hypot(*e.T), 1e-6)[:, None]
def adentro(x, y, m): return (x > Q['x'] + m) & (x < Q['x'] + 30 * (NX - 2) - m) & (y < Q['y'] - m) & (y > Q['y'] - 30 * (NY - 2) + m)
def rios():
    """Cada tramo con agua todo el año, cada 10 m: x, y, rumbo y la altura del fondo."""
    for clase, p in arroyos(True):
        if clase or len(p) < 4: continue
        x, y = pasos(p, 10.)
        if len(x) < 4: continue
        k = adentro(x, y, ANCHO + 60); x, y = x[k], y[k]
        if len(x) < 4: continue
        e = lados(x, y); h = np.stack([cinco(x + e[:, 1] * o, y - e[:, 0] * o) for o in range(-HONDO, HONDO + 1, 5)]).min(0); k = ~np.isnan(h); x, y, e, h = x[k], y[k], e[k], h[k]
        if len(x) > 3: yield x, y, e, isotonic_regression(h, increasing=bool(h[0] < h[-1])).x
def cauces(z):
    R = list(rios()); x, y, h = (np.concatenate([r[k] for r in R]) for k in (0, 1, 3)); e = np.concatenate([r[2] for r in R]); T = cKDTree(np.c_[x, y]); A = sp.vstack([filas(x + e[:, 1] * o, y - e[:, 0] * o) for o in (0, -FONDO, FONDO)]).tocsr(); b = np.tile(h, 3) - A @ z.ravel()
    G, K = np.meshgrid(Q['x'] + 30. * np.arange(NX), Q['y'] - 30. * np.arange(NY)); d = T.query(np.c_[G.ravel(), K.ravel()], distance_upper_bound=ANCHO + 1)[0].reshape(NY, NX)
    for cx, cy, l, w, g in SUELOS.values(): d[np.hypot(G - cx, K - cy) < np.hypot(l, w) / 2 + 180] = np.inf
    d = d.ravel(); col = np.flatnonzero(d < ANCHO); n = len(col); pos = -np.ones(NX * NY, int); pos[col] = np.arange(n); f = np.repeat(np.arange(n), 4); v = pos[np.stack([col - 1, col + 1, col - NX, col + NX], 1).ravel()]; L = sp.csr_matrix((np.ones((v >= 0).sum()), (f[v >= 0], v[v >= 0])), shape=(n, n)) - 4 * sp.identity(n)
    losas = sorted({(int(a // 500) * 500 + 250, int(c // 500) * 500 + 250) for a, c in zip(x, y)}); S = json.loads(subprocess.run(['node', str(AQUI / 'cauces.mjs')], input=json.dumps(losas).encode(), capture_output=True, check=True).stdout); a_, b_, an = [], [], []
    for l in S:
        X, Y = pasos(l[1:], 4.)
        if len(X) > 1: k = (T.query(np.c_[X, Y], distance_upper_bound=150)[0] < 150) & adentro(X, Y, 70); k = k[1:] & k[:-1]; a_.append(np.c_[X[:-1], Y[:-1]][k]); b_.append(np.c_[X[1:], Y[1:]][k]); an.append(np.full(k.sum(), max(l[0], 3)))
    a_, b_, an = np.concatenate(a_), np.concatenate(b_), np.concatenate(an); r = (b_ - a_) / 4; r = np.c_[r[:, 1], -r[:, 0]] * an[:, None]; H = casas((x.min() - 2000, x.max() + 2000, y.min() - 2000, y.max() + 2000)); H = H[(T.query(H, distance_upper_bound=150)[0] < 150) & adentro(*H.T, 70)]
    # el fondo pesa entero, menos cerca de una calle o una casa
    c = cKDTree(np.r_[a_, a_ + r, a_ - r, H]).query(np.c_[x, y], distance_upper_bound=40)[0]; w = sp.diags(np.tile(np.clip((c - 15) / 40, .02, 1), 3))
    M = sp.vstack([w @ A[:, col], CASAS * filas(*H.T)[:, col], *[CALLES * filas(*(a_ + o * r).T)[:, col] for o in (-1, 0, 1)], *[PENDIENTE * (filas(*(b_ + o * r).T) - filas(*(a_ + o * r).T))[:, col] for o in (-1, 0, 1)], POCO * sp.diags(1 + (d[col] / 45) ** 2), LISO * L]).tocsr()
    # ningún punto baja de lo más hondo que INEGI da a 30 m de él ni sube de lo más alto: donde el trazo del río va por la ladera y no por el fondo, el terreno manda y el río no abre una zanja
    X, Y = G.ravel()[col], K.ravel()[col]; c = np.stack([cinco(X + r * np.cos(t), Y + r * np.sin(t)) for r, m in ((0, 1), (10, 8), (20, 12), (30, 16)) for t in np.arange(m) * 2 * np.pi / m]); z0 = z.ravel()[col]; ok = ~np.isnan(c).any(0); bajo = np.where(ok, np.minimum(c.min(0) - z0, 0), 0); alto = np.where(ok, np.maximum(c.max(0) - z0, 0), 0)
    # cerca del río lo que se mueve va hacia la altura de INEGI en ese punto; hacia la orilla de la franja, hacia lo que ya había
    p = POCO * (1 + (d[col] / 45) ** 2); m = np.where(ok, c[0] - z0, 0) * np.clip(1.5 - d[col] / 60, 0, 1); r, s, fijo = np.r_[w @ b, np.zeros(M.shape[0] - len(b) - 2 * n), p * m, LISO * (L @ m)], np.zeros(n), np.zeros(n, bool)
    for _ in range(12):
        l = np.flatnonzero(~fijo); s[l] = lsqr(M[:, l], r - M[:, fijo] @ s[fijo], atol=1e-7, btol=1e-7, iter_lim=3000)[0]; f = (s < bajo - .05) | (s > alto + .05); s = np.clip(s, bajo, alto); fijo |= f
        if not f.any(): break
    s = np.round(s * 10).astype(int); print(f'{len(R)} tramos, {len(x) / 100:.0f} km; {(s != 0).sum()} puntos, de {s.min() / 10} a {s.max() / 10} m')
    return [[int(q % NX), int(q // NX), int(k)] for q, k in zip(col, s) if k]
if __name__ == '__main__':
    F = AQUI / 'cauces.json'; z = lee(CIUDAD)
    if F.exists():
        for i, j, k in json.loads(F.read_text()): z[j, i] -= k / 10
    F.write_text(json.dumps(cauces(np.round(z, 1)), separators=(',', ':')) + '\n')
