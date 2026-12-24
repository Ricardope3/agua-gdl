"""Aprieta web/hitos/lejos.gz sin cambiar su formato: 128 colores por monumento (día y noche juntos) y las caras acomodadas por color, cada una junto a sus vecinas. Los mismos triángulos.
  python3 aprieta.py [CARPETA]      (publica.py lo llama al final; correrlo dos veces da lo mismo)"""
import gzip, hashlib, json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
COLORES = 128; PESO = np.array([1, 1.2, .8, .8, .95, .65], np.float32)
z = lambda b: len(gzip.compress(b, 9)); dif = lambda v, t: np.diff(v.astype(int), prepend=0).astype(t).tobytes()
def lee(W):
    b = gzip.decompress((W / 'lejos.gz').read_bytes()); o = 0; M = {}
    def toma(t, n): nonlocal o; a = np.frombuffer(b, t, n, o); o += a.nbytes; return np.cumsum(a.astype(np.int64)).astype(t)
    for n, h in json.load(open(W / 'hitos.json'))['hitos'].items(): M[n] = np.stack([toma('<i2', h['lv']) for _ in range(3)], 1), toma('<u2', 3 * h['lt']).reshape(-1, 3), np.stack([toma('u1', h['lt']) for _ in range(6)], 1)
    assert o == len(b), 'lejos.gz y hitos.json no son de la misma vez'; return M
def paleta(C):
    u, inv, n = np.unique(C, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel()
    if len(u) <= COLORES: return u, inv
    u = u.astype(np.float32) * PESO; L = [np.arange(len(u))]; error = lambda g: ((u[g] - np.average(u[g], axis=0, weights=n[g])) ** 2 * n[g][:, None]).sum() if len(g) > 1 else -1; E = [error(L[0])]
    while len(L) < COLORES:   # se parte en dos el grupo más disparejo; luego, k-medias
        i = int(np.argmax(E)); g = L.pop(i); E.pop(i); o = g[np.argsort(u[g][:, u[g].var(0).argmax()], kind='stable')]; w = np.cumsum(n[o]); m = min(max(1, int(np.searchsorted(w, w[-1] / 2))), len(o) - 1); L += [o[:m], o[m:]]; E += [error(o[:m]), error(o[m:])]
    c = np.stack([np.average(u[g], axis=0, weights=n[g]) for g in L]); cerca = lambda: ((u[:, None] - c[None]) ** 2).sum(2).argmin(1)
    for _ in range(12):
        q = cerca()
        for j in range(len(c)):
            if (q == j).any(): c[j] = np.average(u[q == j], axis=0, weights=n[q == j])
    return (c / PESO + .5).clip(0, 255).astype(np.uint8), cerca()[inv]
def lugar(c):   # colores parecidos, seguidos
    C = c.astype(int); r = [int(C.sum(1).argmin())]; f = set(range(len(c))) - set(r)
    while f: l = sorted(f); j = l[int(((C[l] - C[r[-1]]) ** 2).sum(1).argmin())]; r.append(j); f.remove(j)
    k = np.empty(len(c), int); k[r] = np.arange(len(c)); return k
def vecinas(I, grupos):   # la cara que sigue es la que más vértices comparte con las últimas, y empieza por el más a la mano
    sale = []; visto = {}; t = 0
    for g in grupos:
        por = defaultdict(list); [por[v].append(f) for f in g for v in I[f]]; libre = dict.fromkeys(g); ult = []
        while libre:
            f, mejor = None, 0
            for v in ult[::-1][:6]:
                for h in por[v]:
                    if h in libre and (m := sum(x in ult[-4:] for x in I[h])) > mejor: mejor, f = m, h
            if f is None: f = next(iter(libre))
            del libre[f]; T = I[f]; r = min(range(3), key=lambda j: sum(abs(visto.get(T[(j + q) % 3], 1e5) - (visto.get(T[(j + q - 1) % 3], 1e5) if q else visto.get(ult[-1], 0) if ult else 0)) for q in range(3))); T = T[r:] + T[:r]
            for x in T:
                if x not in visto: visto[x] = t; t += 1
            ult = (ult + T)[-12:]; sale.append((f, T))
    return np.array([f for f, _ in sale]), np.array([T for _, T in sale])
def empaca(P, I, C): return b''.join(dif(P[:, i], '<i2') for i in range(3)) + dif(I.ravel(), '<u2') + b''.join(dif(C[:, i], 'u1') for i in range(6))
def renumera(P, I):
    u, pr, inv = np.unique(I.ravel(), return_index=True, return_inverse=True)
    if len(u) != len(P): return P, I
    r = np.argsort(pr); k = np.empty(len(u), int); k[r] = np.arange(len(u)); return P[u[r]], k[inv.ravel()].reshape(-1, 3)
def caras(P, I, C):   # las mismas caras, con el mismo derecho y el mismo color, en el orden que sea
    v = P[I].astype(int) @ np.array([1, 1 << 17, 1 << 34]); m = v.argmin(1)[:, None]; return sorted(map(tuple, np.c_[np.take_along_axis(v, (m + np.arange(3)) % 3, 1), C].tolist()))
def aprieta(W):
    M = lee(W); antes = (W / 'lejos.gz').stat().st_size; L = []
    for n, (P, I, C) in M.items():
        c, q = paleta(C); k = lugar(c)[q]; C2 = c[q]; s = np.argsort(k, kind='stable'); f, T = vecinas(I.tolist(), [g.tolist() for g in np.split(s, np.flatnonzero(np.diff(k[s])) + 1)]); x = P[I].mean(1); e = np.lexsort((x[:, 2], x[:, 0] // 400, x[:, 1] // 400, k))
        ops = [(P, I, C2), (P, T, C2[f]), (*renumera(P, T), C2[f]), (*renumera(P, I[e]), C2[e])]
        i = min(range(4), key=lambda i: z(empaca(*ops[i]))); b = empaca(*ops[i]); L.append(b); assert caras(*ops[i]) == caras(P, I, C2), n
        print(f'{n:16} {z(empaca(P, I, C)) // 1024:4} -> {z(b) // 1024} KB, color más lejano {np.abs(C2.astype(int) - C.astype(int)).max()}', flush=True)
    b = gzip.compress(b''.join(L), 9, mtime=0)
    if len(b) > antes * .99: return print('lejos', antes // 1024, 'KB: ya estaba apretado')
    (W / 'lejos.gz').write_bytes(b); j = json.load(open(W / 'hitos.json')); j['version'] = hashlib.sha1(b''.join(f.read_bytes() for f in sorted(W.iterdir()) if f.name != 'hitos.json')).hexdigest()[:8]; json.dump(j, open(W / 'hitos.json', 'w'), separators=(',', ':')); print('lejos', antes // 1024, '->', (W / 'lejos.gz').stat().st_size // 1024, 'KB')
if __name__ == '__main__': aprieta(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / 'web/hitos')
