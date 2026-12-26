"""Quita de web/hitos/expiatorio.gz los árboles y matas horneados de los arriates (eran bolas con la foto borrosa) y escribe la lista que la página siembra en su lugar.
  python3 matas_fuera.py      (sin Blender; si se vuelve a hornear el templo ya salen sin ellos, y esto solo imprime la lista)"""
import ast, gzip, re, struct, sys
from pathlib import Path
import numpy as np
K = Path(__file__).resolve().parent; A = ast.literal_eval(re.search(r'^ARRIATES = (\[.*?\)\])', (K / 'expiatorio.py').read_text(encoding='utf-8'), re.M).group(1)); F = K.parents[2] / 'web/hitos/expiatorio.gz'
b = gzip.decompress(F.read_bytes()); nv, ni = struct.unpack_from('<II', b); o = 8; C = []
for t in ('<i2',) * 3 + ('<u2',) * 2 + ('<i2',) * 2 + ('i1',): a = np.frombuffer(b, t, nv, o); o += a.nbytes; C.append(np.cumsum(a.astype(np.int64)).astype(t))
I = np.cumsum(np.frombuffer(b, '<i4', ni, o).astype(np.int64)).reshape(-1, 3); P = np.stack(C[:3], 1).astype(np.int64); _, u = np.unique(P, axis=0, return_inverse=True); u = u.ravel(); g = np.arange(u.max() + 1); E = u[I]
while True:   # piezas sueltas, como en publica.py
    m = g[E].min(1); h = g.copy(); [np.minimum.at(h, E[:, k], m) for k in range(3)]; h = h[h]
    if (h == g).all(): break
    g = h
_, q = np.unique(g[E[:, 0]], return_inverse=True); n = q.max() + 1; lo, hi = np.full((n, 3), 1 << 30), np.full((n, 3), -(1 << 30)); V = P[I]; np.minimum.at(lo, q, V.min(1)); np.maximum.at(hi, q, V.max(1)); c = (lo + hi) / 200; nt = np.bincount(q)
d = np.sqrt(((c[:, None, :2] - np.array(A)[None]) ** 2).sum(2)); cerca = d.min(1) < 1.6; fuera = cerca & (lo[:, 2] >= 40) & np.isin(nt, (36, 24, 10)); por = np.bincount(d.argmin(1)[fuera], minlength=len(A))
az = np.random.default_rng(8); L = []
for i, (x, y) in enumerate(A):
    a = 3.3 + az.random(); [az.random() for _ in range(16)]
    L.append([round(x - 1048.1, 1), round(y + 374.2, 1), round(a + .35, 1)])
if fuera.any():
    J = I[~fuera[q]]; us, pr, inv = np.unique(J.ravel(), return_index=True, return_inverse=True); r = np.argsort(pr); pos = np.empty(len(us), np.int64); pos[r] = np.arange(len(us)); w = us[r]; X = pos[inv.ravel()]; dif = lambda v, t: np.diff(v.astype(np.int64), prepend=0).astype(t).tobytes()
    s = gzip.compress(struct.pack('<II', len(w), len(X)) + b''.join(dif(k[w], k.dtype) for k in C) + dif(X, '<i4'), 9, mtime=0)
    if '--seco' not in sys.argv: F.write_bytes(s)
    print('fuera', int(fuera.sum()), 'piezas,', int(nt[fuera].sum()), 'triángulos; quedan', len(w), 'vértices y', len(X), 'índices;', len(s) // 1024, 'KB', file=sys.stderr)
print('piezas por arriate:', dict(zip(*np.unique(por, return_counts=True))), '· cerca y se quedan:', dict(zip(*np.unique(nt[cerca & ~fuera], return_counts=True))), file=sys.stderr); print(len(L), L)
