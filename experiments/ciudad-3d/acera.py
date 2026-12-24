"""La calle más cercana a un punto y si el punto cae dentro de un edificio: lo usan tren_y_gente.py y vendedores.py para no parar a nadie en el arroyo ni dentro de una casa.
Las calles son las de Overture que usa el mapa (~/Movies/agua-gdl/mapa-pintado/ciudad/calles.parquet) y los edificios, los que dibuja (~/Movies/agua-gdl/ciudad-3d/edificios.bin)."""
import struct
from pathlib import Path
import duckdb, numpy as np
from scipy.spatial import cKDTree
import vida as V
from vida import CLASE, MAPA, partes, pts

A, B, W = [], [], []
for c, gg in duckdb.connect().execute(f"select class, g from '{MAPA}/calles.parquet'").fetchall():
    k = CLASE.get(c, 0)
    if not 4 < k < 12: continue
    t, ps = partes(bytes(gg))
    for l in ps:
        if t == 2: l = pts(l[:, 0], l[:, 1]); A.append(l[:-1]); B.append(l[1:]); W.append(np.full(len(l) - 1, [3, 3.6, 3.6, 5.25, 5.4, 5.55, 5.7][k - 5]))
A, B, W = map(np.concatenate, (A, B, W)); n = np.maximum(1, (np.hypot(*(B - A).T) / 6).astype(int)); I = np.repeat(np.arange(len(A)), n); f = np.concatenate([(np.arange(k) + .5) / k for k in n]); CP = A[I] + (B - A)[I] * f[:, None]; CT = cKDTree(CP)
def calle(P, k=14):   # la calle más pegada a su orilla: punto del eje, distancia y medio ancho
    j = I[CT.query(P, k)[1]]; D = (B - A)[j]; u = np.clip(((P[:, None] - A[j]) * D).sum(2) / np.maximum((D ** 2).sum(2), 1e-6), 0, 1); q = A[j] + D * u[..., None]; e = np.hypot(*np.moveaxis(P[:, None] - q, 2, 0)); m = (e - W[j]).argmin(1); r = np.arange(len(P)); return q[r, m], e[r, m], W[j][r, m]
EDIF = []   # los polígonos de los edificios y su recuadro; se leen una vez
def edificios():
    if not EDIF:
        d = Path('~/Movies/agua-gdl/ciudad-3d/edificios.bin').expanduser().read_bytes(); i = 0; n, P = [], []
        while i < len(d): m = struct.unpack_from('<I', d, i + 8)[0]; P.append(np.frombuffer(d, '<f8', 2 * m, i + 12)); n.append(m); i += 12 + 16 * m
        P = np.concatenate(P).reshape(-1, 2) - V.O; s = np.r_[0, np.cumsum(n)]; EDIF.extend((P, s, np.minimum.reduceat(P, s[:-1]), np.maximum.reduceat(P, s[:-1])))
    return EDIF
def libre(P):   # falso si cae dentro de un edificio
    P = np.asarray(P, float); Q, s, lo, hi = edificios(); ok = np.ones(len(P), bool); L = 25; c = np.floor(P / L).astype(int); a = c.min(0) - 1; n = c.max(0) - a + 2
    M = np.zeros(n + 1, int); np.add.at(M, tuple((c - a + 1).T), 1); M = M.cumsum(0).cumsum(1); u = np.clip(np.floor(lo / L).astype(int) - a, 0, n - 1); v = np.clip(np.floor(hi / L).astype(int) - a + 1, 0, n)
    ids = np.flatnonzero(M[v[:, 0], v[:, 1]] - M[u[:, 0], v[:, 1]] - M[v[:, 0], u[:, 1]] + M[u[:, 0], u[:, 1]])   # los que tienen algún punto en sus cuadros de 25 m
    for i, h in zip(ids, cKDTree(P).query_ball_point((lo[ids] + hi[ids]) / 2, np.hypot(*(hi[ids] - lo[ids]).T) / 2 + .1)):
        if not h: continue
        x, y = Q[s[i]:s[i + 1]].T; x1, y1 = np.roll(x, 1), np.roll(y, 1)
        for k in h:
            m = (y > P[k][1]) != (y1 > P[k][1])
            if (P[k][0] < (x1[m] - x[m]) * (P[k][1] - y[m]) / (y1[m] - y[m]) + x[m]).sum() & 1: ok[k] = False
    return ok
