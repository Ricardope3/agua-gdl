"""Compara de noche cada cara que tapas_negras.py vistió con las caras que la tocan (o con las más cercanas, si solo toca otras tapas).
  python3 tapas_revisa.py [NOMBRE...]      (sin Blender; con el sips de la Mac)
Lo de antes sale de git, de 3290edcc2, el commit anterior a las tapas: si los monumentos se vuelven a hornear, ya no sirve. Solo informa: marca las que pasan de 1.35 veces lo típico de sus vecinas y de 12 niveles de 255. Las huellas de la escalera de Tonalá salen siempre: son como los demás escalones, más claros que las contrahuellas que tocan."""
import gzip, json, struct, subprocess, sys
from collections import Counter
import numpy as np
import tapas_negras as t
ANTES = '3290edcc2'; G = np.array([(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.45, .1, .45), (.1, .45, .45)])
def malla(b):
    b = gzip.decompress(b); nv, ni = struct.unpack_from('<II', b); o = 8; C = []
    for q in t.TIPOS + ('<i4',): a = np.frombuffer(b, q, ni if q == '<i4' else nv, o); o += a.nbytes; C.append(np.cumsum(a.astype(np.int64)).astype(q))
    return C[-1].reshape(-1, 3), np.stack(C[:3], 1).astype(int), np.stack(C[3:5], 1).astype(float)
lee = lambda A, u: A[np.clip(u[..., 1] / 65535 * A.shape[0], 0, A.shape[0] - 1).astype(int), np.clip(u[..., 0] / 65535 * A.shape[1], 0, A.shape[1] - 1).astype(int)]
def revisa(n, s, D, N):
    f = t.W / f'{n}{s}.gz'; I0, P0, U0 = malla(subprocess.run(['git', '-C', str(t.AQUI), 'show', f'{ANTES}:web/hitos/{f.name}'], capture_output=True, check=True).stdout); I, P, U = malla(f.read_bytes()); I = I[:len(I0)]; quieto = (P[I] == P0[I0]).all((1, 2)) if len(I) == len(I0) else np.zeros(1); assert quieto.mean() > .99, f'{f.name} ya no es la malla de {ANTES}'   # lo que cambió basilica_arcos.py no se compara: ni lo que se movió ni el frente de las repisas, ni el escalón que se agregó al final
    repisa = (n == 'basilica') & ((P[I][:, :, 2] >= 267) & (P[I][:, :, 2] <= 291)).all(1); camb = np.where((U[I] != U0[I0]).any((1, 2)) & quieto & ~repisa)[0]; es = np.zeros(len(I), bool); es[camb] = True; K = {}
    for i, q in enumerate(I): [K.setdefault(tuple(P[v]), []).append((i, k)) for k, v in enumerate(q)]
    T = P[I] * .01; m = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(m, axis=1) / 2; m /= np.maximum(2 * ar, 1e-9)[:, None]; padre = {i: i for i in camb}
    def raiz(i):
        while padre[i] != i: i = padre[i]
        return i
    for q in K.values():   # una tapa: los triángulos cambiados que comparten puntos y miran igual
        c = [i for i, _ in q if es[i]]
        for a in c:
            for b in c:
                if a < b and m[a] @ m[b] > .95: padre[raiz(b)] = raiz(a)
    gr = {}; [gr.setdefault(raiz(i), []).append(i) for i in camb]; R = []; lejos = solas = 0
    for g in gr.values():
        w = ar[g] + 1e-9; c = T[g].reshape(-1, 3).mean(0); v = []
        for b, k in {x for i in g for p in I[i] for x in K[tuple(P[p])] if not es[x[0]]}:
            l = np.full(3, .1); l[k] = .8; q = l @ U[I[b]]
            if lee(D, q) >= t.NEGRO: v.append(lee(N, q))
        if not v:
            r = np.linalg.norm(np.clip(c, T.min(1), T.max(1)) - c, axis=1); r[es | (ar < 1e-4)] = 1e9; q = np.array([G[0] @ U[I[b]] for b in np.argsort(r)[:40]]); v = lee(N, q)[lee(D, q) >= t.NEGRO][:12]; lejos += len(v) > 0
        if not len(v): solas += 1; continue
        a = (lee(N, np.einsum('kq,tqc->tkc', G, U[I[g]])).mean(1) * w).sum() / w.sum(); b = float(np.median(v)); R.append((n + s, *c.round(1).tolist(), round(a), round(b), round(ar[g].sum(), 2), a > 1.35 * max(b, 1) and a - b > 12))
    return R, lejos, solas
if __name__ == '__main__':
    R = []; lejos = solas = 0
    for n in sys.argv[1:] or json.loads(t.LISTA.read_text()):
        D, N = (t.imagen(t.W / f'{n}-{k}2.webp').astype(float).mean(2) for k in 'dn')
        for s in ('', '-m'):
            if (t.W / f'{n}{s}.gz').exists(): r, a, b = revisa(n, s, D, N); R += r; lejos += a; solas += b
    M = sorted((r for r in R if r[-1]), key=lambda r: -r[4] * r[6]); assert R, 'no comparó nada'
    print(len(R), 'tapas comparadas,', lejos, 'de ellas con lo más cercano;', solas, 'sin nada con qué comparar;', len(M), 'más claras de noche que lo que cierran:', dict(Counter(r[0] for r in M)))
    for r in M: print(f'  {r[0]} en {r[1:4]}: noche {r[4]}, vecinas {r[5]}, {r[6]} m²')
