"""La malla de teléfono de un monumento con mucha talla: junta vértices vecinos, del que menos se nota al que más (error cuadrático de Garland y Heckbert), hasta que quedan «meta» triángulos.
Un vértice solo se va encima de otro que ya existe y por una arista de su misma carta, así que la malla sigue usando el atlas ya horneado, sin costuras corridas.
  python3 aligera.py ENTRADA.gz META SALIDA.gz   (para probarla sola)"""
import ctypes, gzip, hashlib, heapq, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
COSTURA = .5
FIJA = 2.
CIEGO = .02
# cuántos pixeles de la foto toma cada triángulo desde una cámara (c: ojo, derecha, arriba, adelante, puntos por metro a un metro), con lo de enfrente tapando lo de atrás
OJO = r'''#include <math.h>
#include <stdint.h>
#define N 1000
static float Z[N * N]; static int32_t I[N * N];
void mira(const double *X, const int64_t *T, int64_t nt, const double *c, double *suma) {
  for (int i = 0; i < N * N; i++) { Z[i] = 1e30f; I[i] = -1; }
  for (int64_t t = 0; t < nt; t++) { double p[3][3], x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; int atras = 0;
    for (int k = 0; k < 3; k++) { const double *v = X + 3 * T[3 * t + k]; double d[3] = { v[0] - c[0], v[1] - c[1], v[2] - c[2] }, z = d[0] * c[9] + d[1] * c[10] + d[2] * c[11]; if (z < .3) { atras = 1; break; }
      p[k][0] = N / 2. + (d[0] * c[3] + d[1] * c[4] + d[2] * c[5]) / z * c[12]; p[k][1] = N / 2. - (d[0] * c[6] + d[1] * c[7] + d[2] * c[8]) / z * c[12]; p[k][2] = 1 / z; x0 = fmin(x0, p[k][0]); x1 = fmax(x1, p[k][0]); y0 = fmin(y0, p[k][1]); y1 = fmax(y1, p[k][1]); }
    if (atras || x1 < 0 || y1 < 0 || x0 >= N || y0 >= N) continue; double ax = p[1][0] - p[0][0], ay = p[1][1] - p[0][1], bx = p[2][0] - p[0][0], by = p[2][1] - p[0][1], D = ax * by - bx * ay; if (fabs(D) < 1e-12) continue; D = 1 / D;
    int X0 = fmax(0, floor(x0 - .5)), X1 = fmin(N - 1, ceil(x1)), Y0 = fmax(0, floor(y0 - .5)), Y1 = fmin(N - 1, ceil(y1));
    for (int y = Y0; y <= Y1; y++) for (int x = X0; x <= X1; x++) { double px = x + .5 - p[0][0], py = y + .5 - p[0][1], u = (px * by - bx * py) * D, v = (ax * py - px * ay) * D; if (u < 0 || v < 0 || u + v > 1) continue; float z = 1 / ((1 - u - v) * p[0][2] + u * p[1][2] + v * p[2][2]); int k = y * N + x; if (z < Z[k]) { Z[k] = z; I[k] = t; } } }
  for (int i = 0; i < N * N; i++) if (I[i] >= 0) suma[I[i]]++; }'''
def visto(X, T):   # pixeles que toma cada triángulo entre todas las cámaras: 32 rumbos a tres alturas, ocho desde arriba y 48 a la altura de los ojos, a diez metros
    np.seterr(all='ignore'); d = Path(tempfile.gettempdir()) / f'aligera-{hashlib.sha1(OJO.encode()).hexdigest()[:10]}.dylib'
    if not d.exists(): q = d.with_suffix(f'.{id(X)}'); subprocess.run(['cc', '-O3', '-shared', '-x', 'c', '-', '-o', str(q)], input=OJO.encode(), check=True); q.replace(d)
    L = ctypes.CDLL(str(d)); X = np.ascontiguousarray(X, np.float64); T = np.ascontiguousarray(T, np.int64); suma = np.zeros(len(T)); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); lo, hi = X.min(0), X.max(0); m = (lo + hi) / 2; r = np.linalg.norm((hi - lo)[:2]) / 2; h = hi[2] - max(lo[2], 0.)
    def foto(ojo, a, ancho): f = a - ojo; f /= np.linalg.norm(f); R = np.cross(f, [0, 0, 1.]); R /= np.linalg.norm(R); L.mira(p(X), p(T), ctypes.c_int64(len(T)), p(np.concatenate([ojo, R, np.cross(R, f), f, [500 / ancho]])), p(suma))
    lejos = 1.7 * max(r, h) + 30; baja = X[(X[:, 2] > .5) & (X[:, 2] < 4)][:, :2] - m[:2]
    for n, alt in ((32, 3), (32, 13), (32, 28), (8, 58)):
        for i in range(n): g, a = 2 * np.pi * (i + alt / 7) / n, np.radians(alt); foto(m * [1, 1, 0] + [0, 0, max(lo[2], 0.) + h * .4] + lejos * np.array([np.cos(g) * np.cos(a), np.sin(g) * np.cos(a), np.sin(a)]), m * [1, 1, 0] + [0, 0, max(lo[2], 0.) + h * .4], max(r, h * .6) / lejos * 1.1)
    for i in range(48): g = 2 * np.pi * i / 48; q = np.array([np.cos(g), np.sin(g)]); s = np.abs(baja @ [-q[1], q[0]]) < 4; k = m[:2] + q * (((baja[s] @ q).max() if s.any() else r) + 10); foto(np.r_[k, 1.7], np.r_[k - q * 10, 5.], 1.)
    return suma
TIPOS = ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('i1',)
def abre(b):
    nv, ni = struct.unpack_from('<II', b); o = 8; C = []
    for t in TIPOS: q = np.frombuffer(b, t, nv, o); o += q.nbytes; C.append(np.cumsum(q.astype(np.int64)).astype(t))
    return C, np.cumsum(np.frombuffer(b, '<i4', ni, o).astype(np.int64)).reshape(-1, 3)
def cierra(C, I):
    us, pr, inv = np.unique(I.ravel(), return_index=True, return_inverse=True); r = np.argsort(pr); pos = np.empty(len(us), np.int64); pos[r] = np.arange(len(us)); w = us[r]; dif = lambda v, t: np.diff(v.astype(np.int64), prepend=0).astype(t).tobytes(); X = pos[inv.ravel()]
    return struct.pack('<II', len(w), len(X)) + b''.join(dif(c[w], c.dtype) for c in C) + dif(X, '<i4')
def piezas(T, n):   # a qué pieza suelta pertenece cada triángulo, por los vértices que comparten
    g = np.arange(n)
    while True:
        m = g[T].min(1); h = g.copy()
        for k in range(3): np.minimum.at(h, T[:, k], m)
        h = h[h]
        if (h == g).all(): return np.unique(g[T[:, 0]], return_inverse=True)[1].ravel()
        g = h
def aligera(b, meta, e=1.):
    C, I = abre(b); X, p = np.unique(np.stack(C[:3], 1).astype(np.int64), axis=0, return_inverse=True); p = p.ravel(); X = X / 100. * e; viejo = np.flatnonzero((p[I[:, 0]] != p[I[:, 1]]) & (p[I[:, 1]] != p[I[:, 2]]) & (p[I[:, 0]] != p[I[:, 2]])); I = I[viejo]
    A, B, D = X[p[I[:, 0]]], X[p[I[:, 1]]], X[p[I[:, 2]]]; n = np.cross(B - A, D - A); ar = np.linalg.norm(n, axis=1); s = ar > 1e-9; I, n, ar, A, viejo = I[s], n[s], ar[s], A[s], viejo[s]; n /= ar[:, None]
    peso = visto(X, p[I]); peso = peso * ar.sum() / peso.sum() + CIEGO * ar
    de = piezas(p[I], len(X)); lo, hi = np.full((de.max() + 1, 3), 1e9), np.full((de.max() + 1, 3), -1e9)
    for k in range(3): np.minimum.at(lo, de, X[p[I[:, k]]]); np.maximum.at(hi, de, X[p[I[:, k]]])
    largo = np.linalg.norm(hi - lo, axis=1); fijo = np.zeros(len(X), bool); w, k = np.unique(p[I.ravel()], return_index=True); g = de[k // 3]   # la punta y el pie de cada pieza no se mueven (en las de más de FIJA metros, tampoco sus otros extremos): es su perfil contra el cielo
    for k in range(3):
        o = np.lexsort((X[w, k], g)); a = np.flatnonzero(np.r_[True, np.diff(g[o]) > 0]); b = np.r_[a[1:], len(o)] - 1; q = g[o[a]]; s = (largo[q] > .3) & ((largo[q] > FIJA) | ((hi - lo)[q].argmax(1) == k)); fijo[w[o[a[s]]]] = fijo[w[o[b[s]]]] = True
    fijo[p[C[7].view(np.uint8) > 240]] = True; fijo = fijo.tolist()   # el agua de las fuentes se queda como está
    def cuad(n, d, w): x, y, z = n.T; return np.stack([x * x, x * y, x * z, x * d, y * y, y * z, y * d, z * z, z * d, d * d, np.ones_like(d)], 1) * w[:, None]
    Q = np.zeros((len(X), 11)); q = cuad(n, -(n * A).sum(1), peso / 2)
    for k in range(3): np.add.at(Q, p[I[:, k]], q)
    # las aristas que se ven (dobleces y orillas) se miden aparte: lo que nota el ojo es lo que barre una arista al moverse, su largo por lo que se corre. Una costura del atlas en un muro liso cuenta la mitad
    U, V = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]).T; f = np.tile(np.arange(len(I)), 3); _, k, c = np.unique(np.sort(np.stack([p[U], p[V]], 1), 1), axis=0, return_inverse=True, return_counts=True); k = k.ravel(); o = np.argsort(k, kind='stable'); a = np.r_[0, np.cumsum(c)[:-1]]; g, h = f[o[a]], f[o[a + np.minimum(c, 2) - 1]]; se = np.minimum(1, peso / ar)
    doblez = np.where(c == 2, np.clip(1 - (n[g] * n[h]).sum(1), 0, 1), 1.); _, r, q = np.unique(np.sort(np.stack([U, V], 1), 1), axis=0, return_inverse=True, return_counts=True); costura = np.zeros(len(c), bool); costura[k[q[r.ravel()] == 1]] = True
    u, v = p[U[o[a]]], p[V[o[a]]]; t = X[v] - X[u]; l = np.linalg.norm(t, axis=1); t /= l[:, None]; w = l * np.maximum(np.where(doblez > .03, doblez, 0), costura * COSTURA) * np.maximum(.02, np.maximum(se[g], se[h])); x, y, z = t.T; A0 = X[u]; at = (A0 * t).sum(1)[:, None]; b = at * t - A0
    q = np.stack([1 - x * x, -x * y, -x * z, b[:, 0], 1 - y * y, -y * z, b[:, 1], 1 - z * z, b[:, 2], (A0 * A0).sum(1) - at[:, 0] ** 2, np.ones_like(x)], 1) * w[:, None]; O = np.zeros((len(X), 11))
    for k in (u, v): np.add.at(O, k, q)
    van = np.bincount(de).tolist(); minimo = np.where(largo > .3, 2, 0).tolist(); de = de.tolist()   # ninguna pieza de más de 30 cm se borra: un barandal son dos triángulos
    F = I.tolist(); viva = [True] * len(F); quedan = len(F); X = X.tolist(); p = p.tolist(); Q = Q.tolist(); O = O.tolist(); caras = [[] for _ in X]
    for i, t in enumerate(F):
        for w in t: caras[p[w]].append(i)
    ver = [0] * len(X)
    def costo(u, v):   # metros cuadrados de foto que cambian
        x, y, z = X[v]; h = X[u]; s = 1e-6 * ((h[0] - x) ** 2 + (h[1] - y) ** 2 + (h[2] - z) ** 2) ** .5
        for a, b, w in ((Q[u], Q[v], 1.), (O[u], O[v], O[u][10] + O[v][10])):
            if w: s += (w * max(0., (a[0] + b[0]) * x * x + (a[4] + b[4]) * y * y + (a[7] + b[7]) * z * z + a[9] + b[9] + 2 * ((a[1] + b[1]) * x * y + (a[2] + b[2]) * x * z + (a[5] + b[5]) * y * z + (a[3] + b[3]) * x + (a[6] + b[6]) * y + (a[8] + b[8]) * z))) ** .5
        return s
    def vecinos(u): return {p[w] for i in caras[u] for w in F[i]} - {u}
    def normal(a, b, c): ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    for vuelta in range(6):
        monte = [(costo(u, v), u, v, ver[u], ver[v]) for u in range(len(X)) if caras[u] and not fijo[u] for v in vecinos(u)]; heapq.heapify(monte); antes = quedan
        while monte and quedan > meta:
            c, u, v, a, b = heapq.heappop(monte)
            if ver[u] != a or ver[v] != b or not caras[u]: continue
            pasa, otras, junto, mal = {}, [], 0, False
            for i in caras[u]:
                t = F[i]; j = [p[w] for w in t]
                if v in j:
                    junto += 1; wu, wv = t[j.index(u)], t[j.index(v)]
                    if pasa.setdefault(wu, wv) != wv: mal = True; break
                else: otras.append(i)
            if mal or not junto or van[de[caras[u][0]]] - junto < minimo[de[caras[u][0]]] or len(vecinos(u) & vecinos(v)) != junto: continue
            if junto == 2:   # de orilla a orilla por en medio, no: una solera se quedaría sin ancho
                cu = {}
                for i in caras[u]:
                    for w in F[i]: cu[p[w]] = cu.get(p[w], 0) + 1
                if 1 in cu.values(): continue
            for i in otras:
                t = F[i]; j = [p[w] for w in t]
                if t[j.index(u)] not in pasa: mal = True; break
                a0 = normal(*(X[k] for k in j)); a1 = normal(*(X[v if k == u else k] for k in j)); d = a0[0] * a1[0] + a0[1] * a1[1] + a0[2] * a1[2]; l0 = a0[0] ** 2 + a0[1] ** 2 + a0[2] ** 2; l1 = a1[0] ** 2 + a1[1] ** 2 + a1[2] ** 2
                if d <= 0 or d * d < .10 * l0 * l1: mal = True; break
            if mal: continue
            for i in caras[u]:
                t = F[i]
                if any(p[w] == v for w in t):
                    viva[i] = False; quedan -= 1; van[de[i]] -= 1
                    for w in t:
                        if p[w] != u: caras[p[w]].remove(i)
                else: F[i] = [pasa.get(w, w) for w in t]; caras[v].append(i)
            caras[u] = []; Q[v] = [a + b for a, b in zip(Q[u], Q[v])]; O[v] = [a + b for a, b in zip(O[u], O[v])]; ver[u] += 1; ver[v] += 1
            for w in vecinos(v):
                if not fijo[v]: heapq.heappush(monte, (costo(v, w), v, w, ver[v], ver[w]))
                if not fijo[w]: heapq.heappush(monte, (costo(w, v), w, v, ver[w], ver[v]))
        if quedan <= meta or quedan == antes: break
    viva = np.array(viva); return cierra(C, np.array(F)[viva]), viejo[viva]
if __name__ == '__main__':
    import time; t0 = time.time(); b, _ = aligera(gzip.decompress(open(sys.argv[1], 'rb').read()), int(sys.argv[2])); g = gzip.compress(b, 9, mtime=0); open(sys.argv[3], 'wb').write(g); nv, ni = struct.unpack_from('<II', b); print(ni // 3, 'triángulos', nv, 'vértices', len(g) // 1024, 'KB', round(time.time() - t0, 1), 's')
