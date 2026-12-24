"""La malla de teléfono de un monumento con mucha talla: junta vértices vecinos, del que menos se nota al que más (error cuadrático de Garland y Heckbert), hasta que quedan «meta» triángulos.
Un vértice solo se va encima de otro que ya existe y por una arista de su misma carta, así que la malla sigue usando el atlas ya horneado, sin costuras corridas.
  python3 aligera.py ENTRADA.gz META SALIDA.gz   (para probarla sola)"""
import gzip, heapq, struct, sys
import numpy as np
PESO = 1.   # 1: cuenta la distancia que se mueve la superficie, igual en un barrote que en el domo; 0: además, cuánta área lleva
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
    C, I = abre(b); X, p = np.unique(np.stack(C[:3], 1).astype(np.int64), axis=0, return_inverse=True); p = p.ravel(); X = X / 100. * e; I = I[(p[I[:, 0]] != p[I[:, 1]]) & (p[I[:, 1]] != p[I[:, 2]]) & (p[I[:, 0]] != p[I[:, 2]])]
    A, B, D = X[p[I[:, 0]]], X[p[I[:, 1]]], X[p[I[:, 2]]]; n = np.cross(B - A, D - A); ar = np.linalg.norm(n, axis=1); I, n, ar, A = I[ar > 1e-9], n[ar > 1e-9], ar[ar > 1e-9], A[ar > 1e-9]; n /= ar[:, None]
    de = piezas(p[I], len(X)); lo, hi = np.full((de.max() + 1, 3), 1e9), np.full((de.max() + 1, 3), -1e9)
    for k in range(3): np.minimum.at(lo, de, X[p[I[:, k]]]); np.maximum.at(hi, de, X[p[I[:, k]]])
    largo = np.linalg.norm(hi - lo, axis=1)
    def cuad(n, d, w): x, y, z = n.T; return np.stack([x * x, x * y, x * z, x * d, y * y, y * z, y * d, z * z, z * d, d * d, np.ones_like(d)], 1) * w[:, None]
    Q = np.zeros((len(X), 11)); q = cuad(n, -(n * A).sum(1), ar / 2)
    for k in range(3): np.add.at(Q, p[I[:, k]], q)
    # las orillas de cada carta y de la malla pesan como si llevaran una pared
    U, V = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]).T; f = np.tile(np.arange(len(I)), 3); par = np.sort(np.stack([U, V], 1), 1); _, inv, cu = np.unique(par, axis=0, return_inverse=True, return_counts=True); s = cu[inv.ravel()] == 1; a, c = X[p[U[s]]], X[p[V[s]]]; m = np.cross(c - a, n[f[s]]); l = np.linalg.norm(m, axis=1); m /= l[:, None]; q = cuad(m, -(m * a).sum(1), l * l * .5); q[:, :10] *= np.where(largo[de[f[s]]] > 4, 12., 1.)[:, None]   # en lo grande (base, techo) una orilla corrida se ve como rendija
    for t in (U, V): np.add.at(Q, p[t[s]], q)
    van = np.bincount(de).tolist(); minimo = np.where(largo > .3, 2, 0).tolist(); de = de.tolist()   # ninguna pieza de más de 30 cm se borra: un barandal son dos triángulos
    F = I.tolist(); viva = [True] * len(F); quedan = len(F); X = X.tolist(); p = p.tolist(); Q = Q.tolist(); caras = [[] for _ in X]
    for i, t in enumerate(F):
        for w in t: caras[p[w]].append(i)
    ver = [0] * len(X)
    def costo(u, v): a = Q[u]; b = Q[v]; x, y, z = X[v]; q = [a[k] + b[k] for k in range(11)]; h = X[u]; return max(0., q[0] * x * x + q[4] * y * y + q[7] * z * z + q[9] + 2 * (q[1] * x * y + q[2] * x * z + q[5] * y * z + q[3] * x + q[6] * y + q[8] * z)) / q[10] ** PESO + 1e-6 * ((h[0] - x) ** 2 + (h[1] - y) ** 2 + (h[2] - z) ** 2)
    def vecinos(u): return {p[w] for i in caras[u] for w in F[i]} - {u}
    def normal(a, b, c): ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    for vuelta in range(6):
        monte = [(costo(u, v), u, v, ver[u], ver[v]) for u in range(len(X)) if caras[u] for v in vecinos(u)]; heapq.heapify(monte); antes = quedan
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
            caras[u] = []; Q[v] = [Q[u][k] + Q[v][k] for k in range(11)]; ver[u] += 1; ver[v] += 1
            for w in vecinos(v): heapq.heappush(monte, (costo(v, w), v, w, ver[v], ver[w])); heapq.heappush(monte, (costo(w, v), w, v, ver[w], ver[v]))
        if quedan <= meta or quedan == antes: break
    return cierra(C, np.array([t for t, s in zip(F, viva) if s]))
if __name__ == '__main__':
    import time; t0 = time.time(); b = aligera(gzip.decompress(open(sys.argv[1], 'rb').read()), int(sys.argv[2])); g = gzip.compress(b, 9, mtime=0); open(sys.argv[3], 'wb').write(g); nv, ni = struct.unpack_from('<II', b); print(ni // 3, 'triángulos', nv, 'vértices', len(g) // 1024, 'KB', round(time.time() - t0, 1), 's')
